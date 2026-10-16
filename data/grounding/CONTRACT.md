# legal_grounding_v1 — four-way claim grounding on Indian Supreme Court passages: contract

Status: **DRAFT until hashed in `CONTRACT-HASHES.txt`.** Frozen before the first writer call; later changes are logged
amendments with new hashes. Owner instruction: "u decide" (2026-10-16), choosing to un-park the grounding slice of
pi-lab's parked `decision-model-adviser-01` placeholder. That placeholder and pi-lab's records are not edited from here.

## Why

The founder named claim-to-passage grounding as a use for fast decision models (pi-lab `Alignment Interview.md`,
2026-10-13: "direct support, partial support/overstatement, insufficient evidence and contradiction"). `legal_t1_v1`
tested only a yes/no version on US passages and is now at ceiling (d1-ultra 1.000). This fixture tests the four-way
version on Indian Supreme Court text.

## Source (public, no matter data)

- Supreme Court of India judgments, 2023 English PDFs, AWS Open Data Registry `indian-supreme-court-judgments`
  (CC BY 4.0 packaging; judgments reproducible under Copyright Act 1957 s.52(1)(q)). Local copy
  `~/.local/share/jev_eval/sci-judgments/2023/`, `english.tar` sha256 `ce1421ce…5a908`.
- **Passage boundary:** text strictly after the line "The Judgment/Order of the Court was delivered by" (or the
  judge's name line that follows it). The reporter's headnote, "HELD" summary, case-law list, counsel and court
  appearance lines are excluded. Running headers, page numbers and the A–H margin letters are removed. Documents
  without a detectable boundary are skipped, not guessed. A hand check of boundaries on 10 random documents precedes
  sampling (`BOUNDARY-CHECK.md`).
- **Passage:** one to three consecutive numbered paragraphs, 120–350 words, from one judgment; at most one passage per
  judgment; 60 main passages and 10 reserve, seeded sample (seed 20261016). Split by judgment: 30 dev / 30 test.

## Task and labels (the question every model receives, frozen in `questions.json`)

Given SOURCE PASSAGE and CLAIM, choose one:

| Label | Definition |
|---|---|
| `supported` | Every material element of the claim is stated in the passage, with the same attribution (who says or decides it), modality (may/must/shall), scope and outcome. |
| `partly_supported` | The claim's core matches the passage, but at least one material element is added, broadened, or has a material qualification, condition or attribution dropped or altered; nothing in it is contradicted by the passage. |
| `not_established` | The passage neither states nor denies the claim's main proposition. |
| `contradicted` | The passage states something incompatible with a material element of the claim. |

Boundary rules, fixed now:
1. Precedence: `contradicted` > `partly_supported` > `not_established`. A claim with one contradicted element is
   `contradicted` even if other elements are added or supported.
2. Attribution: presenting what the passage attributes only to a party or counsel as the court's holding is
   `partly_supported`; if the passage shows the court rejected that submission, it is `contradicted`.
3. Fidelity to the passage is judged, not real-world truth, legal correctness or currency.
4. Paraphrase that preserves meaning is `supported`; wording differences alone never change the label.

## Claims (AI-written; no human in the loop, by owner instruction)

- Writer: Claude Sonnet 5.5 (`claude-bridge/claude-sonnet-5-5`, high), two packets (dev, test), one claim per target
  label per passage (four per passage), 15–60 words each, plus a one-line note on the mechanism used (kept from the
  reviewer and the models).
- Anti-shortcut writing rules, given to the writer: all four claims about the same passage use the passage's own
  vocabulary and similar length; `not_established` claims stay on the passage's topic (no foreign entities invented
  to make them easy); `contradicted` claims vary their mechanism (reversed outcome, swapped actor, changed number or
  date, negated condition) and are not mostly negation insertions; some `supported` claims contain negation where the
  passage does.
- Independent blind reviewer: GPT-6.1 Sol (`openai-codex/gpt-6.1-sol`, high). Items are presented one at a time,
  each with its own copy of the passage, in one global seeded shuffle across all passages, so the reviewer cannot
  see that each passage has one claim per label; it is not told the label distribution, the targets or the writer's
  notes. It labels each item with the same four definitions. **An item enters the fixture only if the reviewer's label equals the writer's target.** Disagreements
  are kept in a rejected file and reported, not repaired.
- Mechanical checks before review: four claims per passage, length bounds, valid JSON, no claim copied verbatim from
  the passage as a whole sentence for non-`supported` labels.

## Shortcut audit (predeclared, on the dev split only, before any model under test is run)

Features: claim length, Jaccard overlap with the passage, share of claim tokens absent from the passage, negation-token
count, numeral mismatch with the passage. A multinomial logistic regression on these features is fit on dev and scored
on test. **If its test 4-way accuracy is ≥ 0.50** (chance 0.25), the fixture is shortcut-prone: one declared rebuild of
the offending label's generation is allowed; if the audit still fails, results are reported with "shortcut-prone" as
the first-line limitation. Per-label one-vs-rest feature AUCs are reported either way.

## Models and runs

d1-ultra, Decider V1.1, Jev 1.14, span-02 (current claim-checking top four), pinned builds and hosts as in
`jev_eval/suite/models.json`. Three repeats per item (`main`), plus `claim_only` (passage replaced by `[not provided]`,
one repeat) as before. One attempt per call, no retries; failures recorded.

## Metrics (test split headline; dev for information)

- **False clearance rate**: share of non-`supported` items predicted `supported` (the founder's named risk:
  "unsupported-claim false clearances"). Lower is better.
- 4-way accuracy and macro-F1, with the 4×4 confusion matrix.
- `contradicted` vs `not_established` confusion (the founder: "unsupported is not automatically contradicted").
- Binary AUC of P(supported) for supported vs the rest (comparable to `legal_t1_v1`).
- Baselines: majority (0.25 by construction), surface-feature classifier from the audit.
- Item prediction: modal choice over repeats; ties broken by highest mean probability. 95% intervals by 10,000-sample
  passage-group bootstrap (seed 20261016); paired model comparisons on identical items.

All numbers are agreement with two-AI-family consensus labels, not legal correctness.

## Privacy

Public text only; no matter data. Recipients: Anthropic, OpenAI (labelling); Liquid, Perplexity, TypeSafe, Respan
(models under test).
