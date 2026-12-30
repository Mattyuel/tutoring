# CLAUDE.md — Tutoring Hub

This repository is a hub for one-on-one / small-group tutoring in **Western Australia**.
It holds curriculum references, term programs (scope & sequence), templates, student
notes and finished worksheets. Students are **advanced and well-behaved** — default to
work pitched *at or above* year level, never below.

## Where the students are up to
- Lessons began in **Term 4, 2026 at program Week 31** (Term 4 · Week 1). Weeks 1–30 are
  treated as already mastered: warm-ups, Connections and homework may draw on any of them.
- Week numbers run 1–40 across the school year: Term = ceil(week/10); week-in-term = (week−1) % 10 + 1.
- `week-01` folders are exemplars of the format (kept for reference, also usable as revision).
- Next to write: Week 32 for each year + subject (see the programs' status columns).
- **Year 3 English track** (`programs/year-03-english.md`, `worksheets/year-03/english/`): full WA Year 3
  English worksheets pitched at a typical-to-strong Year 3 level with challenge, built around explicit
  comprehension strategies and a "Big Idea" about the world each week, plus grammar, punctuation and
  spelling. Currently used with a Year 4 student who is behind in comprehension; reusable for any Year 3.
  Follows the style guide's *Year 3 English track* section (which overrides the length/timing rules).
  Weeks 1–30 are **not** assumed mastered on this track.
- **Year 3 Maths** (`programs/year-03-maths.md`, `worksheets/year-03/maths/`): WA Year 3 Maths at a
  typical-to-strong Year 3 level with challenge, same principles and larger print as the Year 3 English
  track. Tutoring starts at Week 34; earlier weeks are **not** assumed mastered (warm-ups are diagnostic).
- **Year 2 Maths** (`programs/year-02-maths.md`, `worksheets/year-02/maths/`): WA Year 2 Maths at a
  typical-to-strong Year 2 level with challenge, for young learners: concrete visual models (ten frames,
  MAB, number lines, arrays, coins, clocks), I do / we do / you do examples, short one-idea questions,
  lots of drawing and circling. Largest print (12.5 pt, 11 mm lines; `<!-- write:N -->` = 15 mm
  handwriting lines). Follows the style guide's *Year 2 Maths* section. Tutoring starts at **Week 1** (runs in
  order, independent of the other tracks); earlier weeks are **not** assumed mastered (warm-ups are diagnostic).
- **GATE holiday program** (`programs/gate-holiday.md`, `curriculum/gate-aset.md`, `worksheets/gate/session-NN/`):
  9 × 90-min sessions (3 weeks × 3, January 2027) preparing a Year 6 student for WA's **ASET** (Reading
  Comprehension, Communicating Ideas in Writing, Quantitative Reasoning, Abstract Reasoning), expected
  Term 1 2027. Sessions run in order, independent of the week numbers; skill lessons → timed mixed
  practice → full mock (Session 9), then a February pack of weekly timed sets (Session 10) and Mock B
  (Session 11) before the test. Session 1 opens with a Diagnostic (`-DX`) and hands out the program-long
  Error Log (`-EL`). Time is weighted to QR and AR (reading is the student's strength); word lists are Tier 2
  + question words + the student's own misspellings; the program overrides the house *Connections* and
  *Compare the texts* rules (see its Principles and `programs/gate-review.md`). Longer home sets (~45 min). Multiple-choice options print one per line, so GATE page caps are higher (WS 20, 24 for the S09–S11 booklets; HW 8; see `tools/README.md`). Original material only (never
  imitate real ASET or commercial items). Abstract-reasoning SVGs are drawn with `tools/gate_ar.py`
  from each session's `diagrams/make.py`, which asserts each answer is unique. Next to write: see the program's status column.

## Route the request → read these docs first

| If the request is about… | Read first | Then write to |
|---|---|---|
| A new worksheet (any year/subject) | `templates/style-guide.md`, the matching `programs/year-XX-<subject>.md`, the previous week's worksheet in `worksheets/` | `worksheets/year-XX/<subject>/week-NN/` |
| What a year level should be learning | `curriculum/wa-overview.md`, `curriculum/year-XX.md` | — |
| Planning / changing the week-by-week sequence | `programs/README.md`, `programs/year-XX-<subject>.md`, `curriculum/year-XX.md` | `programs/` |
| A specific student (progress, gaps, adjusting difficulty) | `students/README.md`, `students/<name>.md` | `students/<name>.md` |
| Formatting / layout / a new worksheet type | `templates/` (all files) | `templates/` |
| Reading passages, images, reference facts, reusable texts | `materials/README.md` | `materials/` |
| Homework or answer keys | `templates/style-guide.md` (Homework & Answers sections) | same `week-NN/` folder as the worksheet |
| Diagrams for a worksheet | `templates/style-guide.md` (Diagrams section), existing `worksheets/**/diagrams/*.svg` for style | `worksheets/year-XX/<subject>/week-NN/diagrams/` |
| The GATE / ASET holiday program (sessions, test info) | `curriculum/gate-aset.md`, `programs/gate-holiday.md`, the previous session in `worksheets/gate/`, `templates/style-guide.md` | `worksheets/gate/session-NN/` (IDs `GATE-S01-WS`…) |
| Printing / PDFs / branding / document IDs | `tools/README.md` | run `node tools/build.mjs`, output in `dist/` |

`XX` is the two-digit year level (`02`, `03`, `04`, `08`). `<subject>` is `maths` or `english`.
The GATE program is the exception: `worksheets/gate/session-NN/` (no year or subject folder).

## Repository map

```
curriculum/   WA Curriculum (SCSA) summaries per year level, all learning areas
programs/     40-week full-year scope & sequence per year + subject (the "spine")
templates/    Style guide + Markdown templates for worksheets, homework, answers, notes
worksheets/   Finished work: year-XX/<subject>/week-NN/{worksheet,homework,answers}.md + diagrams/
              (GATE program: gate/session-NN/, same three files)
tools/        Publish pass: build.mjs (Markdown → branded A4 PDF with unique IDs), CSS, brand
dist/         Generated PDFs (rebuild, don't hand-edit)
students/     Per-student notes (private — keep this repo private)
materials/    Shared reading passages, fact sheets, images, data sets
```

## Non-negotiable rules for worksheets

1. **Follow the program.** Each week's topic comes from `programs/year-XX-<subject>.md`.
   If you deviate, update the program file in the same change.
2. **Build week-on-week.** Every worksheet opens with a short *Warm-up / Retrieval*
   section that revisits earlier weeks (interleaving). Read the previous 1–2 weeks first.
3. **Never let a fast student run out.** Core work = ~60 min for an advanced student,
   with time estimates on each section. Then a *Challenge* section beyond year level,
   **plus a Fast-finisher bank of ~30–40 min of harder, graded extra work**. Total
   material per worksheet should be ~90–100 min. Too much is fine; too little is not.
   The fast-finisher / Keep going bank is printed as a **separate Extension Sheet** (the build
   splits it out). **Page caps:** core worksheet ≤ 16 pages, Extension Sheet ≤ 8, homework ≤ 4.
4. **Every week = three files:** `worksheet.md`, `homework.md` (~20–30 min),
   `answers.md` (full worked solutions / model answers + marking notes).
5. **English is "wholistic".** Every English worksheet is built around an
   information-rich text about science, civics & citizenship, history, geography or
   economics (drawn from the same year's WA Science/HASS curriculum). Students learn
   literacy skills *and* real-world content in the same lesson. See the style guide.
   **Variety:** every week has a **text set** — a main text plus at least two shorter companion
   texts of **different types** on the same topic (so ≥ 3 of: 🔬 science information,
   🌏 HASS information, ✍️ creative (story/poem/diary/script), 📣 persuasive (letter, ad, opinion,
   speech), procedure), with a "Compare the texts" task. The **main** text type rotates week to
   week (never the same type twice in a row) — see the tags in the English programs.
   **Word list:** every English week also ends with a **15-word Spelling & Vocabulary list**
   (meanings, usage sentences, a cloze passage and Look–Say–Cover–Write–Check), placed after the
   self-check; the build prints it as its own sheet (`…-WL`). See the style guide's word-list section.
6. **Australian English & WA context.** Australian spelling (colour, organise,
   metre), metric units, AUD, and WA places/examples where natural.
7. **Accuracy matters.** Facts in reading passages must be correct. If unsure of a
   figure, leave it out or round it and phrase cautiously; never invent statistics.
   Record sources for non-obvious facts in `answers.md` under *Teacher notes*.
8. **Connections every week.** Each worksheet has a `Connections` section where the
   new concept is used *inside* earlier topics (e.g. algebra week → perimeter and area
   with algebraic side lengths; primes week → side length of a square from its area).
   Use the program's *Connections plan* and the Retrieval column.
9. **Diagrams wherever they help.** Hand-written SVGs in the week's `diagrams/` folder,
   embedded as `![caption](diagrams/name.svg)`. Every diagram must be used by a question.
   Diagrams are **greyscale only** (dark/light shading, hatching) and text never refers to
   colours — see the style guide's Diagrams section.
10. **Publish.** After writing or changing a week, run `node tools/build.mjs <week folder>`
    and commit the regenerated PDFs in `dist/`. Render a page to PNG and look at it
    before committing (check diagrams and layout).
11. **Student privacy.** Use first names only in `students/`; never put student
   details into worksheets or external services.

## Conventions

- Markdown only (renders on GitHub, converts cleanly to PDF/Word with pandoc).
- Week folders are zero-padded: `week-01`, `week-02` …
- Answer space is **sized to the expected answer** (see style guide → *Answer space*):
  `<!-- lines:N -->` = N ruled lines, `<!-- work:N -->` = maths working box, `<!-- draw:N -->` = drawing box (N lines tall), `<!-- write:N -->` = N wide handwriting lines (Year 2),
  short inline `________` blanks only for one-word/one-number answers.
- After writing a new week, tick it off in the program file's status column.
