# GATE Holiday Program: ASET preparation (Year 5–6), 9 sessions

**For:** one capable Year 6 student (starting Year 6 in 2027) preparing for the WA **Academic
Selective Entrance Test (ASET)**, expected in **Term 1, 2027** (check the date and the application
closing date: see `curriculum/gate-aset.md`).
**Shape:** summer holidays (January 2027), **3 weeks × 3 sessions**, about **90 min** each,
plus a **longer home set** (~45 min) after every session.
**Folder:** `worksheets/gate/session-NN/` → IDs `GATE-S01-WS`, `-WL`, `-EX`, `-HW`, `-AK`
(build: `node tools/build.mjs worksheets/gate/session-NN`).

## Student profile (no personal details: first-name notes belong in `students/`)
- **Strong:** reading comprehension. → Push to the hardest inference, tone and comparing-texts
  items; use reading as the vehicle for vocabulary.
- **Weak:** **spelling and vocabulary**. → Every session has: a *Word power* morphology box
  (Greek and Latin roots, prefixes, suffixes) inside Reading; vocabulary-in-context items in the
  mini-test; 4 spelling or vocabulary retrieval items in the warm-up; the 15-word list; spelling
  marked in the writing criteria; a Look–Say–Cover–Write–Check and dictation block in the home set.
- **Mid:** maths. → Quantitative Reasoning teaches one strategy explicitly each session, with
  worked examples, before graded practice; home sets revisit earlier QR topics (spaced).
- Abstract reasoning and timed writing: unknown → diagnose in Session 1 (warm-up, mini-test).

## Principles
- Pitch at or above GATE level: Year 6–7 content, demanding reasoning. Original material only:
  never reproduce or imitate real ASET items or commercial papers.
- **Rotate all four test areas every session**; each session has a deeper *strategy focus* in a
  verbal area and a non-verbal or numerical area. Difficulty builds; Week 3 moves to **timed mixed
  practice** and a **full mock**.
- Multiple-choice items have **five options (A–E)**, and each has a **time target** (⏱ 45 s,
  ⏱ 1 min…). Answer keys explain the correct answer **and why each distractor is wrong**
  (trap types: *opposite*, *too extreme*, *true but irrelevant*, *not in the text*,
  *partial calculation*, *wrong unit*, *one rule only*).
- Reading follows the house **text-set rule** (main text + ≥ 2 companion texts of different types,
  a *Compare the texts* task), main text types rotate 🔬 🌏 ✍️ 📣, all facts accurate (sources in
  the answer key), WA contexts.
- Abstract reasoning puzzles are **original greyscale SVGs** drawn with `tools/gate_ar.py` from a
  `diagrams/make.py` script in each session; the script asserts every intended answer is the
  *only* matching option (`check_unique`). Quantitative answers are checked in Python.
- Writing: ASET-style **25-minute response to a visual stimulus** most sessions (original
  greyscale drawing), varied forms. **Avoid cliché images** (oceans, jetties, beaches, lighthouses,
  doors in fields, empty chairs, keys, horizons): use everyday, specific, slightly odd scenes that
  suggest a story without handing one over; plus quote and statement prompts for flexibility.
  Marked on our **/22 rubric** (see `curriculum/gate-aset.md`), model response in the key.

## Session template (worksheet.md)
| Part | ⏱ | Contents |
|---|---|---|
| A · Warm-up & word retrieval | 5 | 4 spaced items from earlier sessions (QR, AR, reading) + 4 spelling or vocabulary items (Session 1: diagnostic) |
| B · Reading | 18 | Strategy lesson with a worked think-aloud; **text set** (main 350–600 words + 2 companions 120–220 words); 10–14 graded items (⭐ → ⭐⭐⭐, mostly MC, each ⏱); *Word power* root box; *Compare the texts* |
| C · Quantitative reasoning | 12 | Strategy lesson + 2–3 worked examples; 8–10 graded MC problems with ⏱ |
| D · Abstract reasoning | 10 | Strategy lesson (SNAP-R) + worked example diagram; 8–10 graded puzzles with ⏱ |
| 🔗 Connections | 4 | The session's ideas used inside another area (QR on the reading text's data; an AR rule as a number pattern; a reading text about a maths idea) |
| E · Timed mini-test | 10 | 10–12 mixed MC items to ASET pace, answer grid, "flag and return" practice |
| F · Writing | 25 | Stimulus, *See–Think–Wonder* + planner, timed write, criteria checklist |
| G · Challenge | 10 | Beyond-GATE items: competition-style QR, 3-rule AR, a hard inference set |
| Self-check | 2 | Ticks + "my pace today" log (items per minute in the mini-test) |
| 📝 Word List | 15 | 15 GATE-level words from the session's texts (the house Year 8-style format with a *Root/origin* column); printed as `-WL`; finish at home if needed |
| ⚡ Fast-finisher bank | 30–40 | Extension Sheet `-EX`: extra graded items in all four areas ⭐⭐ → ⭐⭐⭐⭐ |

**Home set (`homework.md`, ~45 min, ≤ 6 pages; cap raised from 4 for this program because the
family chose a longer set):** spelling and vocabulary (LSCWC on the trickiest list words,
dictation sentences, a root-word task) · a timed QR set (8–10 items) · a timed AR set (8–10
puzzles) · a short reading text with 6–8 items · a writing task (redraft, or plan and write a
second prompt) · ~30 % spaced retrieval from earlier sessions.
**Answer key (`answers.md`, ≤ 14 pages):** full reasoning, a distractor note per MC item, model
writing response + band notes, *Teacher notes* (sources, misconceptions, pace targets, what to
record in the student's notes).

## Session-by-session plan

### Week 1: Skills and strategies (untimed → lightly timed)
| S | Main text (type) | Reading focus | QR focus | AR focus | Writing (25 min) | Retrieval | Status |
|---|---|---|---|---|---|---|---|
| 01 | *The Rocks That Breathe*: Shark Bay stromatolites and the oxygen revolution (🔬) + poem (✍️) + World Heritage visitor notice (📣) | Questions first; literal vs inference; **prove it** with a line; distractor types | Number sense: order of operations, mental strategies, place value, **working backwards** from the options | **Series**: one rule at a time (rotation, shading cycle, count); SNAP-R checklist | Visual stimulus (a footy stuck high in a gum tree, a ladder far too short) → **narrative** | — (diagnostic) | ✅ written |
| 02 | *Water Uphill*: C. Y. O'Connor and the Goldfields Water Supply Scheme (🌏) + diary entry (✍️) + newspaper opinion 1903-style (📣) | **Vocabulary in context** (substitution test); author's purpose and tone | Fractions, decimals, **percentages**: of a quantity, discounts, increase and decrease, comparing | **3 × 3 matrices**: one rule per row and column; position and shading | Visual stimulus (a packed skate park beside an empty, fenced-off one) → **persuasive** | 01 | ✅ written |
| 03 | *Night of the Cyclone*: story extract set in a Pilbara town (✍️) + Bureau-style cyclone explainer (🔬) + council preparedness flyer (📣) | Character inference, figurative language, **theme**; mood and tone words | **Patterns and algebraic thinking**: sequence rules, unknowns, balance problems, "think of a number" | **Odd one out & analogies**: identify the shared rule, then test each figure | Visual stimulus (a strange machine) → **informative/explanatory** | 01–02 | ✅ written |

### Week 2: Deepen and speed up (timed sections)
| S | Main text (type) | Reading focus | QR focus | AR focus | Writing (25 min) | Retrieval | Status |
|---|---|---|---|---|---|---|---|
| 04 | *Turn Back the Clocks?* An opinion column on daylight saving in WA (📣) + explainer on time zones and the Earth's tilt (🔬) + short story about the 2009 referendum night (✍️) | **Fact vs opinion**, evaluating evidence and argument, persuasive devices, bias | **Measurement & geometry**: area, perimeter, volume, angles, time zones and durations | **Rotations & reflections**: mirror images, rotating by 90° and 180°, tracking a corner marker | Visual stimulus (an overflowing school lost-property box with one very strange object) → **descriptive/narrative with a twist** | 01–03 | ✅ written |
| 05 | *The Tortoise That Nearly Vanished*: western swamp tortoise recovery, with a data table (🔬) + Noongar seasons information (🌏) + poem in the tortoise's voice (✍️) | Reading **tables and graphs inside texts**; synthesising across texts; precise vocabulary | **Data, chance & logic**: tables, graphs, mean, probability, Venn and grid logic, truth-teller puzzles | **Two-rule matrices**; adding and subtracting overlays; counting elements | **Quote prompt** ("The smallest step is still a step") → **reflective** | 02–04 | ✅ written |
| 06 | *From Pilbara to Port*: the iron ore journey, economics and geography (🌏) + letter to the editor (📣) + a train driver's monologue (✍️) | Text **structure**, paragraph purpose, comparing viewpoints; first **half-length timed reading set** (18 items, 18 min) | **Rates, speed, ratio, money**: distance–time, unit rates, best buys, sharing in a ratio | **Spatial**: nets, paper folding and holes, cube views | Visual stimulus (a country roadhouse sign with half its letters missing) → **persuasive speech** | 03–05 | ✅ written |

### Week 3: Timed mixed practice and the mock
| S | Main text (type) | Focus | Format | Writing (25 min) | Retrieval | Status |
|---|---|---|---|---|---|---|
| 07 | *Fireball over the Nullarbor*: story extract set at a remote roadhouse the night a fireball streaks overhead (✍️) + the Nullarbor's geography and history (🌏) + meteors, meteorites and how camera networks track them (🔬) | **Pacing**: 1 min per item, flag and return; choosing which items to skip | Mixed practice A: reading 20 items/20 min · QR 20/20 · AR 20/12 · writing; short strategy reviews between sets | Visual stimulus (a prize-winning giant pumpkin in a wheelbarrow, its ribbon lying on the ground) → free choice of form | 01–06 | ✅ written |
| 08 | *Should Kids Have a Vote?* A debate pair: two opinion pieces (📣) + civics explainer on how WA elections work (🌏) + satirical short story (✍️) | **Error analysis**: own trap types from Sessions 1–7; checking strategies; last-minute accuracy | Mixed practice B: reading 20/20 · QR 20/20 · AR 20/12 · writing, then a traps clinic | Visual stimulus (a school hall where every chair faces the back wall) → **persuasive or narrative** | 01–07 | ✅ written |
| 09 | **Full mock ASET** (original): 5 short texts of mixed types (main 🌏 + 🔬 ✍️ 📣 + a table-based text) | Test conditions, then a review | Sitting 1: Reading 35 items/35 min, Writing 25 min · break · Sitting 2: QR 35/35, AR 35/20 · score sheet, review by trap type, **plan for the weeks to the test** | Visual stimulus (a lunchbox left on a train seat with a note taped to the lid) | 01–08 | ✅ written |

*The mock is a whole session (~2 h with a break). Session 9's Extension Sheet is a post-mock
"fix-it" bank keyed to each section; the home set is a reflection, a second writing prompt
and a short timed set in each area.*

## Word list themes (15 words each, GATE-level Tier 2 and 3, with roots)
S01 geology and biology (*photosynthesis, microbial, atmosphere…*) · S02 engineering and history
(*aqueduct, gravitational, controversy…*) · S03 weather and feelings (*ominous, relentless,
cyclonic…*) · S04 argument (*legislation, referendum, persuasive…*) · S05 conservation
(*endangered, habitat, translocation…*) · S06 economics (*commodity, infrastructure, export…*) ·
S07 sky and desert (*luminous, trajectory, incandescent…*) · S08 civics (*democracy,
representative, eligible…*) · S09 review list (the 15 most-missed words from S01–S08).

## Coverage check
| Area | Skill | Sessions (strategy focus **bold**, practice plain) |
|---|---|---|
| Reading | Literal retrieval, proving answers | **01**, all |
| Reading | Inference (character, motive, cause) | **01**, **03**, all |
| Reading | Vocabulary in context | **02**, all (mini-tests, word power) |
| Reading | Author's purpose, tone, point of view | **02**, 04, 08 |
| Reading | Figurative language, theme, mood | **03**, 07 |
| Reading | Fact vs opinion, evaluating arguments | **04**, 08 |
| Reading | Tables and graphs in texts; synthesis | **05**, 06, 09 |
| Reading | Structure, paragraph purpose; comparing texts | **06**, every session's *Compare the texts* |
| Reading | Timed sets | 06 (half), 07, 08, **09** (full) |
| Writing | Narrative | **01**, 04, 07, 09 |
| Writing | Persuasive (essay, speech) | **02**, **06**, 08 |
| Writing | Informative / explanatory | **03** |
| Writing | Descriptive, reflective, quote prompts | **04**, **05** |
| Writing | Visual stimulus under 25-min timing | 01–04, 06–09 |
| QR | Number sense, operations, working backwards | **01**, all mini-tests |
| QR | Fractions, decimals, percentages | **02**, 07–09 |
| QR | Patterns and algebraic thinking | **03**, 07–09 |
| QR | Measurement and geometry (incl. angles, volume, time) | **04**, 07–09 |
| QR | Data, chance, logic | **05**, 07–09 |
| QR | Rates, speed, ratio, money | **06**, 07–09 |
| AR | Series | **01**, all |
| AR | Matrices (one rule → two rules) | **02**, **05**, 07–09 |
| AR | Odd one out, analogies | **03**, 07–09 |
| AR | Rotation, reflection | **04**, 07–09 |
| AR | Overlays, counting elements | **05**, 07–09 |
| AR | Spatial: nets, folding, cube views | **06**, 07–09 |
| Test skills | Pacing, flag and return, elimination, guessing | 01 (intro), **06**, **07**, **08**, 09 |
| Spelling & vocabulary | Roots, word list, dictation (student's weak area) | every session and home set |
