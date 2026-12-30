# tools/ — the publish pass

`build.mjs` turns worksheet Markdown into branded, print-ready **A4 PDFs**.

```bash
node tools/build.mjs                                  # everything in worksheets/
node tools/build.mjs worksheets/year-08/maths/week-01 # one week
node tools/build.mjs --html                           # also keep the HTML
```

Output goes to `dist/year-XX/<subject>/week-NN/<DOC-ID>.pdf` (committed so PDFs can be downloaded from GitHub).

**Needs:** [pandoc](https://pandoc.org) ≥ 2.11 and Node 18+ with Playwright (`npm install`, then `npx playwright install chromium`).

## Unique document IDs

Every document is stamped with an ID in the masthead and on every page footer:

```
Y08-MA-W01-WS  rev 2d50fd
│   │  │   │       └── first 6 hex of the SHA-1 of the source .md (changes whenever content changes)
│   │  │   └── WS worksheet · WL word list · EX extension sheet · HW homework · AK answer key
│   │  └── week number
│   └── MA maths · EN english
└── year level
```

**GATE holiday program** (`worksheets/gate/session-NN/`) uses `GATE-S01-WS` (`-WL`, `-EX`, `-HW`,
`-AK`; Session 1 also builds `diagnostic.md` → `-DX` and `error-log.md` → `-EL`), with masthead chips
*Year 5–6 · GATE · ASET prep · Session N of 9 · Week W* (Session 10 = *February · Maintenance sets*,
Session 11 = *Mock B*, set in `GATE_CHIPS`), the `GT` colour in `brand.json`, Year 4 print sizes
(`body.year-06.gate`), and caps WS 20 · EX 10 · HW 8 · AK 14 · DX 10 · EL 3 (`PAGE_CAP_GATE`; WS 24 for the S09–S11 test booklets), raised because GATE multiple-choice options print one per line (`tools/gate_options.py` splits `**A** … · **B** …` runs; the build indents them under the stem): longer home sets and distractor-by-distractor answer keys. Output:
`dist/gate/session-NN/`.

So a printed sheet can always be matched to the exact source version (`git log -S` or compare the rev to a rebuild).

## What the pass does
- Branded masthead (subject colour, year/week/doc-type chips, ID box) + Name / Date / Score boxes.
- Answer keys get a "Teacher copy" flag instead of name boxes.
- `______` runs → answer blanks; lines of only underscores → full-width writing lines.
- `> Working:` blockquotes → dashed working boxes.
- `<!-- lines:N -->`, `<!-- work:N -->`, `<!-- draw:N -->` → ruled lines / working / drawing boxes; `<!-- write:N -->` → 15 mm handwriting lines (Year 2).
- Year-specific print sizes: `body.year-02` (12.5 pt, 11 mm lines), `year-03` (11.5 pt, 9.5 mm), Year 4 (9 mm), `year-08` (8 mm).
- Blockquotes starting with a `###` heading → reading-passage cards (serif type).
- `## …Challenge`, `## …Connections` / `### …Connections`, `## …Fast-finisher` headings get distinct colours; the Fast-finisher bank starts on a new page.
- Diagrams: any `![caption](diagrams/name.svg)` is embedded with its caption.
- Footer on every page: brand · ID · rev · page X of Y.

## Abstract-reasoning diagrams (GATE)
`tools/gate_ar.py` draws greyscale puzzles: `sequence`, `matrix`, `odd_one_out`, `analogy`,
`figure_row`, built from `Item(kind, x, y, r, fill, rot, flip)` marks in a 100 × 100 cell (fills:
white, light, mid, dark, hatch, cross, dots). Each session keeps a `diagrams/make.py` (run it from
the repo root: `python3 worksheets/gate/session-NN/diagrams/make.py`) that builds the SVGs and calls
`check_unique(answer, options, 'C')`, which compares what is *drawn* (so a square turned 90° counts as
the same figure) and fails if the intended answer isn't the only match or two options look alike.

Branding (name, footer text, colours) lives in `brand.json`; layout in `worksheet.css`.

## Extension Sheets and page caps
If `worksheet.md` contains `## ⚡ Fast-finisher bank` or `## ⚡ Keep going`, everything from that
heading onwards is built as a separate **Extension Sheet** (`…-EX.pdf`) with its own masthead and ID;
the core worksheet stops before it. The build prints each PDF's page count and warns (⚠) when a cap
is exceeded: WS 16 · EX 8 · HW 4 · AK 10 (set in `PAGE_CAP` in `build.mjs`; the GATE program uses WS 20 · EX 10 · HW 8 · AK 14 · DX 10 · EL 3, `PAGE_CAP_GATE`, and WS 24 for S09–S11).

## Word List sheets
A `## 📝 Word List` section (after the self-check) is split out of `worksheet.md` into its own
**Spelling & Vocabulary** sheet (`…-WL.pdf`, cap 4 pages), the same way as the Extension Sheet.
