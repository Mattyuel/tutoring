# GATE Holiday Program: ASET preparation (Year 5–6), 9 sessions

**For:** one capable Year 6 student (starting Year 6 in 2027) preparing for the WA **Academic
Selective Entrance Test (ASET)**, expected in **Term 1, 2027** (check the date and the application
closing date: see `curriculum/gate-aset.md`).
**Shape:** summer holidays (January 2027), **3 weeks × 3 sessions**, about **100 min** each (Session 1 includes the 26-min Diagnostic),
plus a **longer home set** (~45 min) after every session.
**Folder:** `worksheets/gate/session-NN/` → IDs `GATE-S01-WS`, `-WL`, `-EX`, `-HW`, `-AK`
(Session 1 also has `-DX` Diagnostic and `-EL` Error Log; Session 10 = February pack, Session 11 = Mock B)
(build: `node tools/build.mjs worksheets/gate/session-NN`).

## Student profile (no personal details: first-name notes belong in `students/`)
- **Strong:** reading comprehension. → *Practise, don't re-teach*: 12 min of timed items per
  session, pushed to the hardest inference and tone items.
- **Weak:** **spelling and vocabulary**. → Tier 2 + question-word lists, "My words" from the
  student's own misspellings, *Word power* roots, spelling from memory in the warm-up and home set, and
  spelling marked in the writing criteria. (On the ASET, spelling counts only through the writing test.)
- **Mid:** maths. → The largest block every session (18 min QR): one new skill with worked
  examples, then mixed revision of all earlier skills.
- Abstract reasoning and timed writing: unknown → measured by the **Session 1 Diagnostic**.

## Principles (revised 30 Dec 2026 after `programs/gate-review.md`)
- Pitch at or above GATE level: Year 6–7 content, demanding reasoning. Original material only:
  never reproduce or imitate real ASET items or commercial papers.
- **Spend time where the marks are.** The student is strong at reading, so reading is *practised*
  (timed items) rather than *taught* after Session 2. QR (mid maths) and AR (the most trainable
  test) get the most time. The **Session 1 Diagnostic** (`GATE-S01-DX`) sets the split, and the
  tutor moves time towards the weakest test using the table in the S01 answer key.
- **Retrieval with feedback, spaced and mixed.** Every QR block is half new skill and half **mixed
  revision** of earlier skills. Every warm-up **re-tests** rewritten versions of earlier traps and
  of items from the student's **Error Log** (`GATE-S01-EL`, logged at the end of every session).
  Home sets are ~30 % spaced revision.
- **AR speed is drilled with one routine** on every item: *Cover the options → Name the rule
  (SNAP-R) → Sketch the answer → Match*. A rule note goes in the margin. Each skill session ends D
  with an **AR Sprint: 12 items in 7 min** (ASET pace is about 34 s per item).
- **Vocabulary for transfer.** Word lists are **Tier 2** words (useful in any text) plus
  **question words** (*infer, imply, tone…*) plus **"My words"** (the student's own misspellings
  from the Error Log). Topic jargon is glossed in the texts, not learnt. Spelling is learnt from memory with
  immediate checking (dictation, then compare), never by copying.
- **Writing improves through models and revision.** Every writing task has a 3-minute plan box. The
  answer key has an annotated **model response** (~180–220 words, written to the /22 rubric). The
  home set includes **rewriting one paragraph** after feedback, using the model. Warm-ups include
  **sentence combining**. Grammar is never taught in isolation.
- **Spacing beyond January.** The **February pack** (Session 10: four weekly timed mixed sets) and
  **Mock B** (Session 11, about 10 days before the test) keep skills warm until test day.
- Multiple-choice items have **five options (A–E), one per line** (write `**A** … · **B** …` and run
  `python3 tools/gate_options.py <file>`), and each has a **time target**. Answer keys explain the correct answer
  **and why each distractor is wrong**, using the trap codes on the Error Log.
- Reading: a main text (300–500 words) + **one** short companion text of a different type (house
  text-set rule relaxed for this program); one **cross-text question** replaces *Compare the texts*.
  Text types rotate 🔬 🌏 ✍️ 📣, all facts accurate (sources in the answer key), WA contexts.
- **House rules this program overrides:** *Connections* shrinks to one mixed QR item on the
  reading text's content. *Compare the texts* becomes a cross-text MC item. Extension sheets are QR, AR and
  timed-reading banks, not long writing tasks.
- Abstract reasoning puzzles are **original greyscale SVGs** drawn with `tools/gate_ar.py` from a
  `diagrams/make.py` script in each session; the script asserts every intended answer is the
  *only* matching option (`check_unique`). Quantitative answers are checked in Python.
- Writing: ASET-style **25-minute response to a visual stimulus** most sessions (original
  greyscale drawing), varied forms. **Avoid cliché images** (oceans, jetties, beaches, lighthouses,
  doors in fields, empty chairs, keys, horizons): use everyday, specific, slightly odd scenes that
  suggest a story without handing one over; plus quote and statement prompts for flexibility.
  Marked on our **/22 rubric** (see `curriculum/gate-aset.md`).

## Session template, Sessions 1–6 (worksheet.md)

| Part | ⏱ | Contents |
|---|---|---|
| A · Warm-up & re-test | 6 | 3–4 **re-test items** (new versions of earlier sessions' trap items, mixed tests) + 1 Error Log item chosen by the tutor + 2 **sentence-combining** items + 3 **spelling from memory** (tutor dictates words from the last list). *Session 1: the Diagnostic replaces A.* |
| B · Reading | 12 | One-line strategy reminder (a short think-aloud in S01–S02 only); main text + 1 short companion; **10 timed MC items** (⭐ → ⭐⭐⭐) including one cross-text item; *Word power* root box (3 min, kept) |
| C · Quantitative reasoning | 18 | New skill: 1–2 worked examples, then **6 graded items**; then **6 mixed-revision items** (earlier sessions' QR skills; in S01, general Year 5–6 number and measurement) + **1 Connections item** on the reading text's content |
| D · Abstract reasoning | 15 | New rule type: one worked example using the routine; 4–5 graded puzzles; then the **AR Sprint: 12 puzzles in 7 min** (mixed rule types, including earlier ones) |
| E · Timed mini-test | 12 | 12 mixed MC items at ASET pace, answer grid, flag and return (S01: shortened, because the diagnostic opened the session) |
| F · Writing | 25 | Stimulus, **3-min plan box**, timed write, criteria checklist |
| G · Challenge | 8 | Beyond-GATE QR and AR (3-rule AR, competition-style QR) |
| Error Log & self-check | 3 | Log each wrong item on `GATE-S01-EL` with its trap code; pace record |
| 📝 Word List | 15 | `-WL`: **8 Tier 2 words** from the texts + **4 question words** + **3 "My words" rows** (blank; from the Error Log). Meanings, usage, cloze, *say it → cover → write from memory → check* |
| ⚡ Fast-finisher bank | 30–40 | `-EX`: graded **QR and AR** banks ⭐⭐ → ⭐⭐⭐⭐, plus one timed reading set; no long writing tasks |

Sessions 7–8 keep their timed-set format with the same warm-up, word-list, error-log and
model-answer changes. Session 9 and Session 11 are full mocks.

**Home set (`homework.md`, ~45 min, ≤ 8 pages):**
- **Rewrite one paragraph** of the session's writing after feedback, using the model in the key (8 min).
- Spelling from memory: the list words plus "My words", by dictation and check.
- A **mixed** timed QR set (8–10 items).
- A timed **AR sprint** (10–12 puzzles).
- A short reading text with 6–8 timed items.
- ~30 % spaced retrieval from earlier sessions.

**Answer key (`answers.md`, ≤ 14 pages):** full reasoning, a distractor note with trap code per MC
item, an **annotated model writing response** + band notes, re-test suggestions for the next warm-up,
and *Teacher notes* (sources, misconceptions, pace targets, what to record in the student's notes).

## Session-by-session plan

### Week 1: Skills and strategies (untimed → lightly timed)
| S | Main text (type) | Reading focus | QR focus | AR focus | Writing (25 min) | Retrieval | Status |
|---|---|---|---|---|---|---|---|
| 01 | *The Rocks That Breathe*: Shark Bay stromatolites and the oxygen revolution (🔬) + poem (✍️) + World Heritage visitor notice (📣) | Questions first; literal vs inference; **prove it** with a line; distractor types | Number sense: order of operations, mental strategies, place value, **working backwards** from the options | **Series**: one rule at a time (rotation, shading cycle, count); SNAP-R checklist | Visual stimulus (a footy stuck high in a gum tree, a ladder far too short) → **narrative** | — (diagnostic) | ✅ revised |
| 02 | *Water Uphill*: C. Y. O'Connor and the Goldfields Water Supply Scheme (🌏) + diary entry (✍️) + newspaper opinion 1903-style (📣) | **Vocabulary in context** (substitution test); author's purpose and tone | Fractions, decimals, **percentages**: of a quantity, discounts, increase and decrease, comparing | **3 × 3 matrices**: one rule per row and column; position and shading | Visual stimulus (a packed skate park beside an empty, fenced-off one) → **persuasive** | 01 | ✅ revised |
| 03 | *Night of the Cyclone*: story extract set in a Pilbara town (✍️) + Bureau-style cyclone explainer (🔬) + council preparedness flyer (📣) | Character inference, figurative language, **theme**; mood and tone words | **Patterns and algebraic thinking**: sequence rules, unknowns, balance problems, "think of a number" | **Odd one out & analogies**: identify the shared rule, then test each figure | Visual stimulus (a strange machine) → **informative/explanatory** | 01–02 | ✅ revised |

### Week 2: Deepen and speed up (timed sections)
| S | Main text (type) | Reading focus | QR focus | AR focus | Writing (25 min) | Retrieval | Status |
|---|---|---|---|---|---|---|---|
| 04 | *Turn Back the Clocks?* An opinion column on daylight saving in WA (📣) + explainer on time zones and the Earth's tilt (🔬) + short story about the 2009 referendum night (✍️) | **Fact vs opinion**, evaluating evidence and argument, persuasive devices, bias | **Measurement & geometry**: area, perimeter, volume, angles, time zones and durations | **Rotations & reflections**: mirror images, rotating by 90° and 180°, tracking a corner marker | Visual stimulus (an overflowing school lost-property box with one very strange object) → **descriptive/narrative with a twist** | 01–03 | ✅ revised |
| 05 | *The Tortoise That Nearly Vanished*: western swamp tortoise recovery, with a data table (🔬) + Noongar seasons information (🌏) + poem in the tortoise's voice (✍️) | Reading **tables and graphs inside texts**; synthesising across texts; precise vocabulary | **Data, chance & logic**: tables, graphs, mean, probability, Venn and grid logic, truth-teller puzzles | **Two-rule matrices**; adding and subtracting overlays; counting elements | **Quote prompt** ("The smallest step is still a step") → **reflective** | 02–04 | ✅ revised |
| 06 | *From Pilbara to Port*: the iron ore journey, economics and geography (🌏) + letter to the editor (📣) + a train driver's monologue (✍️) | Text **structure**, paragraph purpose, comparing viewpoints; first **half-length timed reading set** (18 items, 18 min) | **Rates, speed, ratio, money**: distance–time, unit rates, best buys, sharing in a ratio | **Spatial**: nets, paper folding and holes, cube views | Visual stimulus (a country roadhouse sign with half its letters missing) → **persuasive speech** | 03–05 | ✅ revised |

### Week 3: Timed mixed practice and the mock
| S | Main text (type) | Focus | Format | Writing (25 min) | Retrieval | Status |
|---|---|---|---|---|---|---|
| 07 | *Fireball over the Nullarbor*: story extract set at a remote roadhouse the night a fireball streaks overhead (✍️) + the Nullarbor's geography and history (🌏) + meteors, meteorites and how camera networks track them (🔬) | **Pacing**: 1 min per item, flag and return; choosing which items to skip | Mixed practice A: reading 20 items/20 min · QR 20/20 · AR 20/12 · writing; short strategy reviews between sets | Visual stimulus (a prize-winning giant pumpkin in a wheelbarrow, its ribbon lying on the ground) → free choice of form | 01–06 | ✅ revised |
| 08 | *Should Kids Have a Vote?* A debate pair: two opinion pieces (📣) + civics explainer on how WA elections work (🌏) + satirical short story (✍️) | **Error analysis**: own trap types from Sessions 1–7; checking strategies; last-minute accuracy | Mixed practice B: reading 20/20 · QR 20/20 · AR 20/12 · writing, then a traps clinic | Visual stimulus (a school hall where every chair faces the back wall) → **persuasive or narrative** | 01–07 | ✅ revised |
| 09 | **Full mock ASET** (original): 5 short texts of mixed types (main 🌏 + 🔬 ✍️ 📣 + a table-based text) | Test conditions, then a review | Sitting 1: Reading 35 items/35 min, Writing 25 min · break · Sitting 2: QR 35/35, AR 35/20 · score sheet, Error Log review by trap code, pointer to the February pack and Mock B with a score → double-up table | Visual stimulus (a lunchbox left on a train seat with a note taped to the lid) | 01–08 | ✅ revised |

*Session 1: the Diagnostic (`-DX`) replaces Part A, Part E is dropped and Part G moves to the
Extension Sheet. The mock is a whole session (~2 h with a break). Session 9's Extension Sheet is a post-mock
"fix-it" bank keyed to trap codes; its home set is a paragraph rewrite of the mock writing,
spelling from memory and a trap-targeted timed set.*

### February: keep it warm (spaced practice until the test)
| S | Contents | Status |
|---|---|---|
| 10 | **February pack**: four weekly timed mixed sets (Set A–D, ~35 min each: reading 10/10 min, QR 12/12 min, AR sprint 14/8 min, Error Log review). Texts: honey possum (🔬), the Ord River scheme and Lake Argyle (🌏), "Side B" (✍️), "Plant the Shade First" (📣); Set A's re-test box is seeded from S09. **Double-up bank** (Extension Sheet: 10 reading, 12 QR, 14 AR) for the weakest test. Home set: two writing weeks (paper planes on a clothesline; a verandah of gumboots) with model responses | ✅ written |
| 11 | **Mock B**: a second full original mock (same format as Session 9), about 10 days before the test; the home set is the final-10-days plan and test-day checklist. Texts: Hartog and Vlamingh plates (🌏), Coolgardie safe (🔬), "Second Violin" (✍️), a "Play Street" speech (📣), a canteen waste-audit table; stimulus: a potted lemon tree in a shopping trolley at a bus shelter | ✅ written |

## Word lists (revised: 8 Tier 2 + 4 question words + 3 "My words")
Some words recur across sessions on purpose (spaced retrieval), e.g. *consequence, reluctant, opponent, perspective, concede, valid*.

| S | Tier 2 | Question words |
|---|---|---|
| 01 | ordinary, evidence, accumulate, estimate, therefore, fragile, ancestor, patient | infer, literal, relevant, paraphrase |
| 02 | ambitious, unprecedented, controversy, criticism, vindicated, commemorate, extravagant, formidable | context, purpose, tone, sarcastic |
| 03 | apprehensive, composure, relentless, ominous, reluctant, consequence, sustain, recognise | theme, mood, figurative, convey |
| 04 | advocate, stubborn, majority, inevitable, suspect, opponent, legislation, rejuvenated | bias, objective, generalisation, concession |
| 05 | presumed, astonished, specimen, estimate, decline, reserve, tolerate, evolve | synthesise, interpret, represent, approximately |
| 06 | extraordinary, immense, remote, resource, significant, volatile, fluctuate, consequence | perspective, attitude, chronological, primarily |
| 07 | desolate, luminous, startled, expanse, arid, fragment, preserve, trajectory | effect, suggest, support, cautious |
| 08 | opponent, burden, sway, responsibility, compulsory, valid, abolish, abstain | claim, concede, rebuttal, satire |
| 09 | astonishing, competition, necessarily, disappointed, responsibility, restoration, practical, feat | except, suggest, objection, rhetorical |
| 10 | vulnerable, dependent, scarce, ambitious, meticulous, reluctant, temporary, priority | implication, perspective, concede, justify |
| 11 | weathered, deliberately, expedition, perishable, ingenious, reluctant, essential, objection | ironic, theme, anticipate, valid |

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
| Reading | Structure, paragraph purpose; comparing texts | **06**, every session's cross-text item |
| Reading | Timed sets | every Part B (10 timed items), 06 (15), 07, 08, **09** and **11** (full), 10 (Feb sets) |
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
| Spelling & vocabulary | Roots, Tier 2 + question-word lists, My words, spelling from memory | every session, home set and the February pack |
| Test skills | Diagnostic, Error Log, re-tests in warm-ups | **01** (DX, EL), every warm-up, 10 |
| QR | Mixed revision (interleaved) | every QR block from 01, home sets, 10 |
| AR | Sprint at ASET pace (12 in 7 min) | every skill session from 01, 10 (14 in 8 min) |
| Writing | 3-min plan, model response, paragraph rewrite, sentence combining | every writing task, home set and warm-up |
