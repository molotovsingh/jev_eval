# G4 boundary check — passages (2026-10-14)

**Result: PASS on round 4** under a rule fixed before round 4 was read: ≤ 1 boundary defect in 10 fresh random passages.
Checked by the contract author (agent), not independently; G1 re-checks every item.

| Round | Sample seed | Boundary defects found | Fix applied to the sampler (rejection only; passages never edited) |
|---|---|---|---|
| 1 | 4 | 7 of 10: panel/author captions, MEMORANDUM markers, a counsel block, Unicode line-break hyphens | caption/panel/counsel/MEMORANDUM markers; Unicode hyphens; two-all-caps-word rule |
| 2 | 11 | footnote reference digits; a T3 passage whose actor is the court, not a party; 1 mid-sentence start | footnote-reference rule; T3 needs a party role as subject of the motion verb |
| 3 | 23 | page footer ("Page 4"); 2 passages cut off mid-sentence; a start inside a quotation; Ninth Circuit staff summary | must end a sentence; closing-before-opening quote rule; Page/docket footer rule; "The panel" rule |
| 4 | 37 | **0 of 10** | — |

Earlier, during the build: a case-insensitive header regex rejected every paragraph containing "filed", "argued", "submitted"
or "counsel". Fixed before any of the rounds above; the date range briefly widened to 1980 because of it, then reverted to 2000–2023.

**Clarification of G4 (contract internal contradiction):** §2 says passages are cleaned of *parallel citations*; G4 said "no
citation text". Inline citations are part of judicial prose and removing them would edit the source, so G4 is applied as
§2 states: inline citations stay; headers, captions, footnote text, syllabus/summary text and parallel-citation strings are rejected.

**Known residuals passed to G1:** mid-sentence starts that begin with a capital letter cannot be detected by rule; T3 sufficiency
(whether a named party performs the act) is judged per item by the G1 reader.

- Source: harvard-lil/cold-cases @ 5d8d0d8457ef63b6463af9737da21d3badd924ad, shards 11 and 9 (CC0)
- Sampler: `jev_eval/legal_sample_cold.py` sha256 `fc020c914b31a03d39d492b1f0b975f935056583d5785c7aaa4d919646023d1e`
- Passages: `data/legal/sources/passages.jsonl` — 120 (T1 80, T3 40), 120 distinct decisions, sha256 `10e9d6d799d01f697f98b86d741df398db8c7bb3beae2c577a9c4346f6ac5de6`
- G4 for **claims** (10 random claims) is still to run after the writer step.
