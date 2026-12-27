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

Branding (name, footer text, colours) lives in `brand.json`; layout in `worksheet.css`.

## Extension Sheets and page caps
If `worksheet.md` contains `## ⚡ Fast-finisher bank` or `## ⚡ Keep going`, everything from that
heading onwards is built as a separate **Extension Sheet** (`…-EX.pdf`) with its own masthead and ID;
the core worksheet stops before it. The build prints each PDF's page count and warns (⚠) when a cap
is exceeded: WS 16 · EX 8 · HW 4 · AK 10 (set in `PAGE_CAP` in `build.mjs`).

## Word List sheets
A `## 📝 Word List` section (after the self-check) is split out of `worksheet.md` into its own
**Spelling & Vocabulary** sheet (`…-WL.pdf`, cap 4 pages), the same way as the Extension Sheet.
