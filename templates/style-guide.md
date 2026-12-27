# Worksheet Style Guide

## Audience
Advanced, motivated students. Pitch at or above year level. Avoid busywork: every
question should practise a skill, deepen understanding, or require reasoning.

## Timing (one-hour worksheet)
| Section | Maths | English |
|---|---|---|
| Warm-up / Retrieval (earlier weeks) | 5–8 min | 5 min |
| Learn / Worked examples | 5–10 min | — |
| Reading the content text | — | 10–12 min |
| Core practice (fluency → reasoning) | 25–30 min | 20–25 min (comprehension, language) |
| Problem solving / Writing task | 10–15 min | 15–20 min |
| Challenge (beyond year level) | 10–15 min | 10–15 min |
| **Fast-finisher bank** (graded extra work) | 30–40 min | 30–40 min |

Show `⏱ ~N min` against each section heading. **Total material ≈ 90–100 min** so that
even a very fast student never runs out. The core alone should fill an hour for a
typical advanced student; Challenge + Fast-finisher bank absorb any spare time and can
roll over into homework or the next session.

### Page caps and the Extension Sheet
- The fast-finisher bank (`## ⚡ Fast-finisher bank`) or Keep going bank (`## ⚡ Keep going`) stays at the
  end of `worksheet.md`, but the build **splits it into a separate PDF**, the **Extension Sheet**
  (ID `…-EX`). The core worksheet PDF ends at the self-check.
- **Page caps** (the build warns when exceeded): worksheet **≤ 16 pages**, Extension Sheet ≤ 8,
  homework ≤ 4, answers ≤ 10. If the core is over, trim questions or move lower-priority items
  (e.g. extra text-feature or companion-text questions) into the Keep going / fast-finisher bank.

### Fast-finisher bank
- Sits at the end of every worksheet, after the self-check.
- 8–12 items, graded ⭐⭐ → ⭐⭐⭐⭐ (⭐⭐⭐⭐ = competition / next-year level).
- Maths: extra mixed practice, then non-routine and competition-style problems
  (Australian Maths Competition style), plus one open investigation.
- English: extra analysis questions on the same text, a second short related text or
  source, sentence-craft drills, and an extended creative or research task.
- All answers go in `answers.md`.

## Difficulty ladder (within each section)
1. ⭐ Fluency — can you do it?
2. ⭐⭐ Understanding — can you explain or apply it in a familiar context?
3. ⭐⭐⭐ Reasoning / unfamiliar problems — multi-step, justify, generalise.

Most questions should be ⭐⭐ or ⭐⭐⭐ for these students.

## Building week-on-week
- Warm-up revisits **1–2 earlier weeks** (spaced retrieval), not just last week.
- Name prior concepts explicitly ("Remember from Week 2…").
- Homework mixes ~70 % this week and ~30 % earlier weeks.

## Text variety (all English worksheets, including the Year 3 track)
- **Text set every week:** one **main text** plus **at least two shorter companion texts** of
  *different types* on the same topic, so each week covers ≥ 3 types from:
  🔬 science information · 🌏 HASS information (history, geography, civics, economics) ·
  ✍️ creative (narrative, poem, diary, monologue, script) · 📣 persuasive (letter, advertisement,
  opinion column, speech, poster) · procedure.
- Companion texts are short (Year 3: 80–150 words; Year 4: 100–200; Year 8: 150–300) and each has
  2–4 questions. Include a **"Text types this week"** introduction and a **"Compare the texts"** task
  (purpose, audience, structure, language features).
- **Main text rotates:** the programs tag each week 🔬 / 🌏 / ✍️ / 📣. Never the same main type two
  weeks running; across any four weeks aim for all four.
- Creative and persuasive texts still carry accurate real-world content (the science or HASS of
  the week) — the "wholistic" approach applies to every text.

## The "wholistic" English approach
- Every English worksheet is built around an **original, factually accurate content text**
  (Year 4: 350–550 words; Year 8: 700–1000 words) taken from the same year's
  Science or HASS curriculum (see `curriculum/year-XX.md`).
- Questions cover three layers:
  1. **Content** — what did you learn about the world? (literal + inferential)
  2. **Craft** — how does the text work? (structure, language choices, the literacy focus)
  3. **Connection** — apply / evaluate / link to the student's world or other subjects.
- Vocabulary tasks favour subject-specific and Tier 2 words; Year 8 adds etymology.
- The writing task reuses the content so the student consolidates knowledge while writing.
- Include a short glossary box for genuinely technical words.

## Connections (required)
- A `### 🔗 Connections` section (inside Practice for maths; after Part C for English),
  3–6 questions, ~10 min.
- The new concept must be **applied inside an earlier topic**, not just revised next to it:
  - algebra week → perimeter/area of shapes with algebraic sides; equations from angle sums
  - percentages week → % increase in area when sides grow; GST on a measurement problem
  - English text on cells → maths (scale, magnification), science diagram interpretation
- Draw on the program's *Connections plan* and earlier weeks' content (or the previous
  year level's content in Week 1).

## Diagrams
- Hand-written SVG in the week's `diagrams/` folder; embed with
  `![Descriptive caption that also works as alt text](diagrams/name.svg)`.
- Style: **greyscale only — dark and light shading, no colours** (worksheets are often printed in black and white).
  White background; black or near-black (`#1a1a1a`–`#333`) text and outlines; fills in a few
  clearly different shades: dark `#262626`, mid `#9a9a9a`, light `#e6e6e6`, plus white. Where two
  areas must be told apart, use **dark vs light** (or a hatch pattern), never two similar greys.
  Inter/Arial text 12–15 px, 1.5–2.5 px strokes, labels outside shapes with leader lines,
  "not to scale" where relevant.
- Questions, captions and labels must refer to **shading, patterns, letters or labels**, never to
  colours ("the dark end of the magnet", "the black dots", "the shaded triangle").
- `python3 tools/greyscale-svg.py <files>` converts any coloured SVG to greyscale by brightness;
  always re-check the render afterwards for areas that ended up as similar greys.
- Diagrams print at most 260 px tall. Name a diagram `<name>-large.svg` (e.g. a map students label) to print it larger (88 % width, up to 560 px). Don't use `{style=…}` attributes — they show as text on GitHub.
- Never let a diagram give away an answer; every diagram must be referenced by a question.
- Good uses: factor trees, Venn diagrams, number lines, labelled shapes with unknowns,
  timelines, process diagrams (formation stages), labelled science diagrams, maps.

## Homework (~20–30 min)
- Maths: mixed practice + one rich problem; includes spaced revision.
- English: a short related text, extension research, or vocabulary + sentence work; often
  a "teach someone at home" prompt to consolidate content knowledge.

## Answers (`answers.md`)
- Full worked solutions for maths (show method, not just the answer).
- Model answers for English, plus *marking notes*: what a strong response includes.
- *Teacher notes*: common misconceptions, how to extend, sources for facts.

## Weekly Spelling & Vocabulary list (all English worksheets)
Every English week (Years 3, 4 and 8 and any future year) ends with a **15-word list** in
`worksheet.md`, placed **after the self-check and before the `## ⚡` bank**. The build prints it as
its own **Spelling & Vocabulary sheet** (ID `…-WL`, cap 4 pages), so it never pushes the core
worksheet over its page cap.

**Choose the 15 words from this week's texts and spelling focus:**

| Year | Spelling words | Vocabulary (topic + Tier 2) | Meanings | Cloze passage |
|---|---|---|---|---|
| 3 | ~8 from the week's spelling pattern | ~7 key words from the texts | child-friendly, ≤ 10 words | 80–120 words, 10 gaps |
| 4 | ~6 pattern or tricky words | ~9 topic and Tier 2 words | plain, ≤ 12 words | 120–160 words, 10–12 gaps |
| 8 | tricky letter strings within the list | 15 Tier 2/3 words from the text set (add a *Root/origin* column) | precise | 150–220 words, 12 gaps |

**Exact format** (copy it):

```markdown
## 📝 Word List · Spelling & Vocabulary ⏱ ~15 min
*This week's 15 words: <n> spelling words (<pattern>) and <n> words from our texts.*

| # | Word | Meaning | Use it in a sentence |
|---|---|---|---|
| 1 | **night** | the time when it is dark | We saw bright stars in the **night** sky. |
…15 rows…

### Cloze passage
Fill each gap with a word from the list. Use each word only once.

> **Word bank:** night · bright · …(the words used, shuffled)
>
> A short passage on this week's topic with numbered gaps: The sun went down and (1) __________ fell…

### Look · Say · Cover · Write · Check
| Word | Write it | ✓ | Write it again | ✓ |
|---|---|---|---|---|
| night | | | | |
…all 15 words…
```

- Usage sentences use the word **in the sense taught**, link to the week's topic, and bold the word.
- The cloze passage is **new text** (not copied from the week's texts) on the same topic, and its
  gaps use list words only; give the word bank (Years 3–4) or omit it for Year 8 as a challenge
  option ("try without the word bank first").
- Put the cloze answers in `answers.md` under a `### Word List` heading (numbered), plus any
  usage notes (e.g. homophones, tricky spellings to watch).

## Answer space
Size every answer space from the model answer in `answers.md` — never one generic line.
- `<!-- lines:N -->` on its own line after the question → N ruled lines (invisible on GitHub).
- `<!-- work:N -->` → a dashed working box N lines tall (maths calculations, factor trees).
- `<!-- draw:N -->` → the same box labelled "Draw here" (drawing tasks).
- `<!-- write:N -->` → N wide handwriting lines (15 mm, dashed midline) for Year 2 sentence answers.
- Inline `________` only for one word / one number answers.

| Answer type | Year 4 (≈7 words/line) | Year 8 (≈10 words/line) |
|---|---|---|
| Single word / number | inline blank | inline blank |
| One sentence | 2 lines | 1–2 lines |
| Explain / justify (2–3 sentences) | 3–4 lines | 3 lines |
| Inference / evaluation with evidence | 4–5 lines | 4–5 lines |
| Paragraph (≈100 words) | ~16 lines | ~11 lines |
| Paragraph (150–200 words) | — | ~20 lines |
| Extended piece (250 words) | ~35 lines | ~24 lines |
| Maths: 1–2 step calculation | work:2–3 | work:2–3 |
| Maths: multi-step / factor trees / proofs | work:5–8 | work:4–8 |

Rule of thumb: word target ÷ words-per-line, + 10–20 % spare. Rule lines are 9 mm apart for Year 4 and 8 mm for Year 8.

## Publishing
Run `node tools/build.mjs worksheets/year-XX/<subject>/week-NN` → branded PDFs in `dist/`
with unique IDs (`Y08-MA-W01-WS rev xxxxxx`). See `tools/README.md`.
Markdown conventions the build relies on:
- `# Year … — Week …` then `## Topic: …` (or `## Content text: …`) then `**Name:** …` line.
- `> Working:` (alone in a blockquote) → working box. Reading passages = blockquote starting with `###`.
- Headings containing *Challenge*, *Connections*, *Fast-finisher* get special styling.
- **Leave a blank line before every table.** A table directly under a text line (e.g. `**Band notes**`) prints as raw `|` pipes.

## Formatting
- Title block: Year, Subject, Week, Topic, Name/Date lines.
- Learning intentions ("By the end of this worksheet I can…") and a short self-check at the end.
- Australian spelling; metric units; `$` = AUD; WA contexts welcome.
- Markdown tables for data; keep diagrams describable in text (or put images in `materials/images/`).

## Year 3 English track (comprehension & world knowledge)
Used for `worksheets/year-03/english/`. These are **full Year 3 worksheets pitched at a typical-to-strong
Year 3 level, with challenge** — usable for any Year 3 class or student. They are currently also used
with a Year 4 student who is behind in reading comprehension, so every week teaches comprehension
**explicitly** and builds a solid, correct picture of how the world works. Never make them sparse:
a capable Year 3 should be busy and stretched.

**Length:** core ≈ 60–70 min, plus a **⚡ Keep going** bank (~25 min, ⭐ → ⭐⭐⭐). Total ≈ 90 min.

**Every week has this shape**
| Part | ⏱ | What it does |
|---|---|---|
| A · Warm-up | 5 | Retrieval: last week's Big Idea, spelling words, a sentence to edit (Week 31: diagnostic) |
| B · Before reading | 7 | **Big Idea** box; "What do I already think?" prediction (revisited later); **6–8 key words** with meanings; the week's **Reading toolkit card** with a worked "I do" think-aloud |
| C · Read in chunks | 15 | Text **500–700 words** in **4–5 headed chunks** (100–150 words each) with real facts, numbers, a little history of the idea, and Year 3–4 vocabulary. After each chunk a **🛑 Stop and check** (2–3 questions incl. the strategy) |
| D · After reading | 15 | **12–16 questions**: 👆 Right there (give the chunk), 🔍 Think and search, 💭 Author and me, plus **vocabulary in context** and **text features** (headings, captions, glossary, diagrams). Roughly ⅓ each |
| E · Big Idea check | 6 | Misconception ("Sam thinks… Is Sam right?"), true / false / not in the text (6–8 items), explain the diagram, revisit the prediction |
| F · Grammar & punctuation | 10 | Rule box with examples from the text, 3–4 practice tasks incl. **editing a short paragraph** and writing own sentences |
| G · Spelling | 8 | Pattern + related patterns (sort), suffixes/homophones linked to the pattern, look–say–cover–write–check (10–12 words), **two dictation sentences** |
| H · Writing | 12 | An explanation or recount of **80–120 words** with a planner and a word bank (sentence starters only as an optional support box); 5–6 item checklist |

**Text rules:** clear, mostly 8–18-word sentences with some longer ones; precise vocabulary taught
in context (bold + glossary); headings for every chunk; everyday comparisons (a ball, a torch, a
merry-go-round); a diagram that matches the words exactly; name and correct the misconception.
Facts correct, simplified but not dumbed down (real numbers rounded sensibly).

**Questions:** say where to look for 👆 questions; one thing per question; mix formats (write,
tick, circle, match, order, draw, table). Include at least two 💭 inference questions that need
reasoning, and one question that asks *how the writer helps the reader understand*.

**Answer space:** Year 3 handwriting ≈ 5–6 words per line; ruled lines are 10 mm apart.

**Answer key extras:** a *How to run it* note per part (read-aloud vs independent, prompts, what to do
if stuck), misconceptions to listen for, and *What to record* in the student's notes file.

## Year 2 Maths (young learners)
Used for `worksheets/year-02/maths/`. Full WA Year 2 worksheets pitched at a typical-to-strong Year 2
level with challenge. The Year 3 track's principles apply (explicit teaching, correct ideas, never
sparse), adjusted for 7–8-year-olds.

**Length:** core ≈ 50–60 min, plus a short **Challenge** and a **⚡ Keep going** bank (~25–30 min,
⭐ → ⭐⭐⭐). Total ≈ 90 min. Page caps as usual; Year 2 pages hold less, so keep the core ≤ 16 pages.

**Every week has this shape**
| Part | ⏱ | What it does |
|---|---|---|
| A · Warm-up | 6–8 | Retrieval and **diagnosis** (earlier weeks not assumed mastered): 4–6 short items, "do what you can" |
| B · Learn | 8–10 | One idea at a time: **I do** (worked example with a picture), **we do** (finish it together), **you do** (one to try) |
| C · Practice | 20–25 | ⭐ → ⭐⭐ → ⭐⭐⭐, each item one idea; mix circle, shade, draw, match, tick, write a number |
| 🔗 Connections | 5–8 | The new idea inside an earlier topic, with a picture |
| D · Problem solving | 8–10 | 2–3 word problems with a "draw it" box; one "explain your thinking" with sentence-size space |
| Challenge | 5–10 | Year 3 stretch from the program |
| Self-check | 2 | 3–4 "I can…" statements with faces or ticks |

**Writing and reading load:** instructions ≤ 12 words, bold the key word (**circle**, **draw**,
**shade**). One question per line or table cell. Read-aloud is expected; vocabulary words appear in
a small word box with a picture where possible.

**Visual models every week:** ten frames, MAB (flats, longs, minis), number lines and hundred charts,
part–part–whole boxes, arrays (dots), fraction strips and shapes, real **Australian coins and notes**
(5c, 10c, 20c, 50c, $1, $2 coins; $5, $10, $20, $50, $100 notes — draw coins as labelled circles with
the value printed clearly, sized by real relative size), analogue clocks with clear hands.
Diagram labels **15–18 px**, strokes 2–3 px; leave white space around every diagram.

**Answer space:** Year 2 lines are **11 mm** apart (≈ 4 words per line); use `<!-- write:N -->`
(15 mm handwriting lines with a dashed midline) for sentence answers, `<!-- work:N -->` or
`<!-- draw:N -->` (N × 11 mm) for drawing and working. Number answers go in roomy inline blanks
(`______`, at least 6 underscores).

**Answer key extras:** *How to run it* per part (what to say, which materials to have on the table —
MAB, counters, coins, a clock), misconceptions to listen for (see `curriculum/year-02.md`), and
*What to record* in the student's notes file (diagnostic results from the warm-up).
