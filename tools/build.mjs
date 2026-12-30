#!/usr/bin/env node
// Publish pass: turns worksheet Markdown into branded, print-ready A4 PDFs.
//
//   node tools/build.mjs                      # build everything under worksheets/
//   node tools/build.mjs worksheets/year-08   # build one folder (or one .md file)
//   node tools/build.mjs --html               # also keep the intermediate .html
//
// Requires: pandoc (>= 2.11) and Playwright with Chromium (npm i playwright; npx playwright install chromium).
// Output:   dist/<same path as source>/<DOC-ID>.pdf
//
// Every document gets a unique ID (see tools/README.md) printed in the header and on
// every page footer, plus a short revision hash of the source so printed copies can be
// matched to the exact version they came from.

import { execFileSync } from 'node:child_process';
import { createHash } from 'node:crypto';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { createRequire } from 'node:module';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const BRAND = JSON.parse(fs.readFileSync(path.join(ROOT, 'tools/brand.json'), 'utf8'));
const CSS = fs.readFileSync(path.join(ROOT, 'tools/worksheet.css'), 'utf8');

const args = process.argv.slice(2);
const keepHtml = args.includes('--html');
const targets = args.filter(a => !a.startsWith('--'));
if (targets.length === 0) targets.push('worksheets');

const DOC_TYPES = {
  worksheet: { code: 'WS', label: 'Worksheet' },
  homework:  { code: 'HW', label: 'Homework' },
  answers:   { code: 'AK', label: 'Answers & Teacher Notes' },
  // GATE program only: the Session 1 diagnostic check and the program-long error log.
  diagnostic:  { code: 'DX', label: 'Diagnostic Check' },
  'error-log': { code: 'EL', label: 'Error Log' },
};
const EXTENSION = { code: 'EX', label: 'Extension Sheet' };
const WORDLIST = { code: 'WL', label: 'Spelling & Vocabulary' };
// Page caps (A4 pages). The build warns when a PDF goes over.
const PAGE_CAP = { WS: 16, WL: 4, EX: 8, HW: 4, AK: 10 };
// The fast-finisher / keep-going bank is split out of worksheet.md into its own Extension Sheet.
const SPLIT_RE = /^## ⚡ (Fast-finisher bank|Keep going)/m;
// The weekly Spelling & Vocabulary list (`## 📝 Word List`) also prints as its own sheet.
const WORDLIST_RE = /^## 📝 Word List/m;
const SUBJECTS = { maths: { code: 'MA', label: 'Mathematics' }, english: { code: 'EN', label: 'English' } };
// GATE / ASET holiday program: worksheets/gate/session-NN/ -> ID GATE-S01-WS.
// Longer home sets (chosen by the family) and distractor-by-distractor answer keys get larger caps.
// Sessions 1–9 are the January program; 10 is the February maintenance pack; 11 is Mock B.
const GATE = { code: 'GT', label: 'GATE · ASET prep', sessions: 9, perWeek: 3 };
const GATE_CHIPS = { 10: 'February · Maintenance sets', 11: 'Mock B · ~10 days before the test' };
// GATE multiple choice prints one option per line (tools/gate_options.py), so its caps are higher.
const PAGE_CAP_GATE = { ...PAGE_CAP, WS: 20, EX: 10, HW: 8, AK: 14, DX: 10, EL: 3 };

function collect(p) {
  const abs = path.resolve(ROOT, p);
  if (fs.statSync(abs).isFile()) return [abs];
  return fs.readdirSync(abs, { withFileTypes: true }).flatMap(d => {
    const full = path.join(abs, d.name);
    if (d.isDirectory()) return collect(full);
    return DOC_TYPES[path.basename(d.name, '.md')] && d.name.endsWith('.md') ? [full] : [];
  });
}

function describe(file, override = {}) {
  // worksheets/year-08/maths/week-01/worksheet.md
  const rel = path.relative(ROOT, file).split(path.sep);
  if (rel[1] === 'gate') return describeGate(file, rel, override);
  const [, yearDir, subjectDir, weekDir, name] = rel;
  const year = yearDir.replace('year-', '');
  const week = weekDir.replace('week-', '');
  const subject = SUBJECTS[subjectDir];
  const doc = override.doc || DOC_TYPES[path.basename(name, '.md')];
  const src = override.src ?? fs.readFileSync(file, 'utf8');
  const rev = createHash('sha1').update(src).digest('hex').slice(0, 6);
  const id = `Y${year}-${subject.code}-W${week}-${doc.code}`;
  return { file, rel: rel.join('/'), year, week, subject, doc, src, rev, id };
}

function describeGate(file, rel, override) {
  // worksheets/gate/session-01/worksheet.md
  const [, , sessionDir, name] = rel;
  const session = sessionDir.replace('session-', '');
  const doc = override.doc || DOC_TYPES[path.basename(name, '.md')];
  const src = override.src ?? fs.readFileSync(file, 'utf8');
  const rev = createHash('sha1').update(src).digest('hex').slice(0, 6);
  const n = Number(session);
  const chip = GATE_CHIPS[n] || `Session ${n} of ${GATE.sessions} · Week ${Math.ceil(n / GATE.perWeek)}`;
  return { file, rel: rel.join('/'), year: '06', yearLabel: 'Year 5–6', week: session, weekChip: chip,
    subject: GATE, doc, src, rev, id: `GATE-S${session}-${doc.code}`, gate: true };
}

function esc(s) { return s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;'); }

function toHtml(meta) {
  let body = execFileSync('pandoc', [
    '-f', 'commonmark_x+hard_line_breaks-fancy_lists-gfm_auto_identifiers',
    '-t', 'html5', '--mathml', '--wrap=none',
  ], { input: meta.src, encoding: 'utf8', maxBuffer: 32 * 1024 * 1024 });

  // --- Title block: first <h1> + following <h2>s + Name/Date paragraph -> branded header
  const titleRe = /^\s*<h1>([\s\S]*?)<\/h1>\s*((?:<h2>[\s\S]*?<\/h2>\s*)*)(<p><strong>Name:<\/strong>[\s\S]*?<\/p>)?/;
  const m = body.match(titleRe);
  let title = '', subs = [];
  if (m && meta.doc.code === 'AK') {
    // answer keys: keep their "## Worksheet / ## Homework" section headings in the body
    body = body.slice(body.indexOf('</h1>') + 5);
  } else if (m) {
    subs = [...m[2].matchAll(/<h2>([\s\S]*?)<\/h2>/g)].map(x => x[1]);
    body = body.slice(m[0].length);
  }
  // Title = the topic / content-text line; fall back to the worksheet's topic for answer keys.
  if (subs.length === 0) {
    const ws = path.join(path.dirname(meta.file), 'worksheet.md');
    if (fs.existsSync(ws)) {
      const t = fs.readFileSync(ws, 'utf8').match(/^## (.+)$/m);
      if (t) subs = [execFileSync('pandoc', ['-f', 'commonmark_x', '-t', 'html5'], { input: t[1], encoding: 'utf8' }).replace(/<\/?p>/g, '').trim()];
    }
  }
  if (subs.length) {
    title = subs.shift().replace(/^(Topic|Content text):\s*/, '');
    // "Title (Learning area …)" -> keep the title short, move the bracket to a subtitle
    const lm = title.match(/^(.*?)\s*\((.+)\)\s*$/);
    if (lm && lm[1].length > 8) { title = lm[1]; subs.unshift(`Learning area: ${lm[2]}`); }
  } else if (m) {
    title = m[1];
  }
  const dueLabel = meta.doc.code === 'HW' ? 'Due' : 'Date';
  const header = `
  <header class="masthead">
    <div class="brandbar">
      <span class="brand">${esc(BRAND.name)}</span>
      <span class="chip year">${meta.yearLabel || `Year ${Number(meta.year)}`}</span>
      <span class="chip subject">${meta.subject.label}</span>
      <span class="chip week">${meta.weekChip || `Term ${Math.ceil(Number(meta.week) / 10)} · Week ${(Number(meta.week) - 1) % 10 + 1}`}</span>
      <span class="chip doctype">${meta.doc.label}</span>
      <span class="docid"><span class="idlabel">ID</span> ${meta.id}<span class="rev">rev ${meta.rev}</span></span>
    </div>
    <h1 class="title">${title}</h1>
    ${subs.map(s => `<p class="subtitle">${s}</p>`).join('\n')}
    ${meta.doc.code === 'AK' ? '<p class="teacher-flag">Teacher copy — not for students</p>' :
      `<div class="namebox"><div><span>Name</span><i></i></div><div><span>${dueLabel}</span><i></i></div><div class="score"><span>Score / effort</span><i></i></div></div>`}
  </header>`;

  // --- Sized answer space (invisible on GitHub):
  //   <!-- lines:N -->  -> N ruled writing lines
  //   <!-- work:N -->   -> blank working box N lines tall (maths)
  body = body.replace(/<!--\s*lines:(\d+)\s*-->/g, (_, n) => `<div class="lines${+n > 8 ? ' long' : ''}" style="--n:${n}">${'<div class="wline"></div>'.repeat(+n)}</div>`);
  //   <!-- write:N -->  -> N wide handwriting lines (15 mm, dashed midline) for young writers
  body = body.replace(/<!--\s*write:(\d+)\s*-->/g, (_, n) => `<div class="lines write">${'<div class="wline hw"></div>'.repeat(+n)}</div>`);
  body = body.replace(/<!--\s*draw:(\d+)\s*-->/g, (_, n) => `<div class="working" style="min-height:calc(${n} * var(--line))"><span>Draw here</span></div>`);
  body = body.replace(/<!--\s*work:(\d+)\s*-->/g, (_, n) => `<div class="working" style="min-height:calc(${n} * var(--line))"><span>Working</span></div>`);
  // Diagrams named *-large.svg print bigger (maps, diagrams students label)
  // GATE: multiple-choice options sit one per line (tools/gate_options.py); indent each under its stem.
  if (meta.gate) body = body.replace(/<p>([\s\S]*?)<\/p>/g, (m, inner) => {
    const segs = inner.split(/<br\s*\/?>\n?/);
    const isOpt = s => /^\s*<strong>[A-E]<\/strong>\s/.test(s);
    if (segs.filter(isOpt).length < 2) return m;
    let out = '';
    segs.forEach((s, i) => {
      if (isOpt(s)) out += `<span class="opt">${s}</span>`;
      else out += (i && !isOpt(segs[i - 1]) ? '<br />' : '') + s;
    });
    return `<p class="mc">${out}</p>`;
  });
  body = body.replace(/<img src="([^"]*-large\.svg)"/g, '<img class="large" src="$1"');
  // Checklists: "- [ ] item" -> tick box
  body = body.replace(/<li>\[ \]\s*/g, '<li class="tick"><span class="box"></span>');
  // --- Answer lines: paragraphs of only underscores -> full-width writing lines
  body = body.replace(/<p>(?:\s*_{6,}\s*)+<\/p>/g, '<div class="wline"></div>');
  // inline underscore runs -> inline answer blanks sized to the run
  body = body.replace(/_{4,}/g, u => `<span class="blank" style="width:${Math.min(u.length * 0.55, 30)}em"></span>`);
  // "> Working:" blockquotes -> working boxes
  body = body.replace(/<blockquote>\s*<p>Working:<\/p>\s*<\/blockquote>/g, '<div class="working"><span>Working</span></div>');
  // Reading passages (blockquotes that contain a heading) -> text card
  body = body.replace(/<blockquote>(\s*<h3>)/g, '<blockquote class="passage">$1');
  // Section headings: tag fast-finisher, connections, challenge
  body = body.replace(/<h2>([^<]*Fast-finisher[\s\S]*?)<\/h2>/g, '<h2 class="ff">$1</h2>');
  body = body.replace(/<h2>([^<]*Connections[\s\S]*?)<\/h2>/g, '<h2 class="conn">$1</h2>');
  body = body.replace(/<h3>([^<]*Connections[\s\S]*?)<\/h3>/g, '<h3 class="conn">$1</h3>');
  body = body.replace(/<h2>([^<]*Challenge[\s\S]*?)<\/h2>/g, '<h2 class="chal">$1</h2>');
  body = body.replace(/<h2>(📝 Word List[\s\S]*?)<\/h2>/g, '<h2 class="wl">$1</h2>');
  // drop the plain <hr> separators; headings carry the structure
  body = body.replace(/<hr \/>/g, '');

  const base = pathToFileURL(path.dirname(meta.file) + path.sep).href;
  return `<!doctype html><html lang="en-AU"><head><meta charset="utf-8">
<base href="${base}"><title>${meta.id} — ${esc(title.replace(/<[^>]+>/g, ''))}</title>
<style>:root{--accent:${BRAND.colours[meta.subject.code]};--accent-soft:${BRAND.colours[meta.subject.code + '_soft']};}</style>
<style>${CSS}</style></head>
<body class="doc-${meta.doc.code.toLowerCase()} year-${meta.year}${meta.gate ? ' gate' : ''}">${header}<main>${body}</main></body></html>`;
}

// createRequire so a globally installed playwright also resolves
const { chromium } = createRequire(import.meta.url)('playwright');
const browser = await chromium.launch();
const page = await browser.newPage();
const files = targets.flatMap(collect).sort();
// Expand each worksheet into (core worksheet, extension sheet) when it has a fast-finisher bank.
const jobs = files.flatMap(file => {
  const base = describe(file);
  if (base.doc.code !== 'WS') return [base];
  const ex = base.src.match(SPLIT_RE);
  const wl = base.src.match(WORDLIST_RE);
  if (!ex && !wl) return [base];
  const cut = Math.min(ex ? ex.index : Infinity, wl ? wl.index : Infinity);
  const core = base.src.slice(0, cut).replace(/\n---\s*$/, '\n');
  const titleBlock = base.src.slice(0, base.src.indexOf('**Name:**'));
  const nameLine = (base.src.match(/^\*\*Name:\*\*.*$/m) || [''])[0];
  const head = `${titleBlock}${nameLine}\n\n`;
  // a section runs from its heading to the next split heading (or the end)
  const section = start => {
    const ends = [ex && ex.index, wl && wl.index].filter(i => i != null && i > start);
    return base.src.slice(start, ends.length ? Math.min(...ends) : undefined).replace(/\n---\s*$/, '\n');
  };
  const out = [describe(file, { src: core })];
  if (wl) out.push(describe(file, { src: head + section(wl.index), doc: WORDLIST }));
  if (ex) out.push(describe(file, { src: head + section(ex.index), doc: EXTENSION }));
  return out;
});

function countPages(pdfPath) {
  return (fs.readFileSync(pdfPath, 'latin1').match(/\/Type\s*\/Page[^s]/g) || []).length;
}

for (const meta of jobs) {
  const file = meta.file;
  const html = toHtml(meta);
  const outDir = path.join(ROOT, 'dist', path.dirname(path.relative(path.join(ROOT, 'worksheets'), file)));
  fs.mkdirSync(outDir, { recursive: true });
  const htmlPath = path.join(path.dirname(file), `.${meta.id}.build.html`);
  fs.writeFileSync(htmlPath, html);
  await page.goto(pathToFileURL(htmlPath).href, { waitUntil: 'load' });
  const foot = `<div style="font:7.5pt Inter,Arial,sans-serif;color:#667;width:100%;padding:0 14mm;display:flex;justify-content:space-between;">
    <span>${esc(BRAND.name)} · ${meta.id} · rev ${meta.rev}</span>
    <span>${esc(BRAND.footer)}</span>
    <span>Page <span class="pageNumber"></span> of <span class="totalPages"></span></span></div>`;
  const out = path.join(outDir, `${meta.id}.pdf`);
  await page.pdf({
    path: out, format: 'A4', printBackground: true,
    margin: { top: '14mm', bottom: '16mm', left: '14mm', right: '14mm' },
    displayHeaderFooter: true, headerTemplate: '<span></span>', footerTemplate: foot,
  });
  if (keepHtml) fs.copyFileSync(htmlPath, path.join(outDir, `${meta.id}.html`));
  fs.unlinkSync(htmlPath);
  const pages = countPages(out);
  // The full mocks (S09, S11) and the February pack (S10) are test booklets: WS cap 24.
  const gateBooklet = meta.gate && Number(meta.week) >= 9 && meta.doc.code === 'WS';
  const cap = gateBooklet ? 24 : (meta.gate ? PAGE_CAP_GATE : PAGE_CAP)[meta.doc.code];
  const warn = cap && pages > cap ? `  ⚠ over the ${cap}-page cap` : '';
  console.log(`✔ ${meta.id}  rev ${meta.rev}  ${pages} pp${warn}  →  ${path.relative(ROOT, out)}`);
}
await browser.close();
