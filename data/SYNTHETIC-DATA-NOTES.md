# Synthetic data — validity notes

**Purpose:** Record what is known about the validity of synthetic and LLM-generated evaluation fixtures, and
state plainly which of this repo's own findings those phenomena explain.

**Created:** 2026-09-20
**Status:** Reading notes. No experiment was run, no fixture was revised, no label was edited, no score was
recomputed, and no provider call was made in producing this file.

**Why it exists:** the KA defect-nomination study is described in this repo's own report as *"Jev on 24
synthetic fixtures"* (`data/ka/KA-REPORT.md`), and its labels are self-authored. The `VALIDITY-ADDENDUM.md`
already retracted several conclusions from that study. This file connects those retractions to the named
published phenomena, so the same confound is not rebuilt in the next fixture set.

---

## Evidence labels

Kept separate on purpose, following `AGENTS.md` §10. Never let one stand in for another:

| Label | Meaning |
|---|---|
| `[ours]` | Produced from this repo's own artifacts; numbers read from the files, not from prose |
| `[primary]` | Peer-reviewed or preprint source, read at abstract/highlight level unless stated otherwise |
| `[secondary]` | A third party's summary of a study. **Not read at source.** Treat as a lead, not a finding |
| `[vendor]` | A company's claim about its own product |

**Note on reading depth.** The `[primary]` entries below were read as abstracts and extracted excerpts via
search, not in full. No paper here has been read end to end. That is a limitation of this file and is stated
rather than smoothed over.

---

## 1. Our own fixture record `[ours]`

Read from `data/ka/eval-spec.json`, `data/ka/run-manifest.json`, `data/ka/VALIDITY-ADDENDUM.md`,
`data/ka/KA-REPORT.md`, `data/REPORT.md`.

### 1.1 KA study — the synthetic-fixture study

| Property | Value |
|---|---|
| Fixtures | **24**, all synthetic, 12 speaker-attribution + 12 operative-qualification |
| Fixture classes | 4 defect (`-D`), 4 faithful (`-F`), 4 underdetermined (`-U`) per task |
| Spec frozen | 2026-09-18 |
| Requests | 72 planned = 24 fixtures × 3 repeats × 1 question, cap 72 |
| Recorded | 72/72, retries 0, fallback false, model substitution false |
| Returned build | `typesafe/jev-1.13-20260917`, abort-on-mismatch true |
| Spend | $0.002708 · 64,485 input / 3,699 output tokens · 31 s |

**Label provenance — the load-bearing fact.** The addendum's own words: *"The measurements below are
agreement between Jev and **labels I authored**."* The same person wrote the capability rules, the fixtures,
and the reference labels. There was no second reader.

### 1.2 What the addendum retracted

1. **The named failure mechanism was withdrawn.** The claim that the discriminator was whether the record
   *announces* its gap is false: **all eight** underdetermined fixtures announce it, and they split **3/5**.
2. **KA-12 and KA-20 are structurally near-identical** — a decisive document referred to and expressly
   withheld, with a candidate asserting the terms it would govern — and received **opposite** answers
   (KA-12 `defect` at 0.77–0.79; KA-20 `insufficient_evidence` at 0.64–0.67). The addendum is explicit:
   *"The feature driving the divergence has not been isolated, and no mechanism is claimed."*
3. **The lexical-shortcut dismissal was invalid.** Raw overlap AUC of 0.125 / 0.219 was treated as
   "worse than chance". Reversed, the same binary subset gives **AUC 0.875 (speaker) and 0.781
   (qualification)**. The addendum's conclusion: *"The high agreement may in part reflect paraphrase
   distance rather than fidelity judgment."*
4. **"Determinism" is not established.** The defensible description is "identical classification on three
   repeats for 24 of 24 units".
5. **Contested labels.** KA-05 renders "before 30 November" as "by 30 November" — "by" ordinarily includes
   the day and "before" excludes it. KA-14 preserves that limits exist but drops *which* region and *which*
   quarter. KA-15 does not establish the claimed keyword-resistance, because `may` is in the heuristic's own
   keyword list. The "later-discussion qualification" axis is mislabelled.
6. **A disclosed bug** made the heuristics read the fixture's task-instruction block into the candidate
   field. Corrected, the qualifier-keyword heuristic scores **0.667 agreement / 0.539 macro-F1 — 8 of 12
   against Jev's 10 of 12**. The addendum's own words: *"the margin over a keyword heuristic on that task is
   two fixtures."*
7. **Rule overlap with no boundary.** Speaker Rule 2 makes an unsupported attribution a `defect`; Rule 3
   makes an unestablished one `insufficient_evidence`. KA-18 is defensible as a fidelity defect under
   Rule 2, so calling it a model error was wrong.

### 1.3 What survives, at the weakest defensible strength

- Execution is complete and correctly controlled (72/72, no retries, build verified on every response).
- **Jev classified 4/4 seeded defects as `defect` in both tasks and never returned `no_defect` on a seeded
  defect.** The addendum calls this *"the most robust observation in the study"* because it does not depend
  on the contested labels.
- All three misclassifications were `insufficient_evidence → defect` — confined to the uncertainty class,
  which is exactly where the instructions overlap and the labels are contested.
- *"Nothing here supports use, clearance, or any probability-calibration claim."* Disposition held.

### 1.4 The main study, for contrast `[ours]`

`data/REPORT.md` — 2 arms × 3 repeats × **251 rubric units** = 1,506 calls, $0.0973 (plus ~$0.0002
unreceipted ⇒ ~$0.0975). Relevant here because it is the same failure surface with more units:

- **H1 fails.** Verdict agreement 0.45–0.50 against a **0.65** always-`noncritical` constant; critical recall
  **1/7** blind, **2/7** with the requirement text. At 20 units the bootstrap interval on agreement is
  [0.25, 0.65], so the report's own framing is *"the absence of any evidence of gate competence, not a
  demonstrated deficit."*
- **H2 is arm-split.** Blind AUC **0.644** — *not established* (0.5046–0.7085 / 0.4999–0.7323, neither a
  justified interval). Requirement-text AUC **0.800 [0.702, 0.863]**. The report's reading: *"a claim about
  the prompt rather than about the model."*
- **Baselines beat the model on MAE.** 0.375 levels vs **0.116** for the constant "always full credit";
  ordinal Brier 0.468 / 0.385 vs **0.159** for that constant (uniform guess 0.667).
- **No cutoff auto-clears more than 25%** of the work without missing at least one critical. False-negative
  granularity is 1/7 = 0.143.
- **Units are not independent:** 251 units from **9 (matter, source) clusters drawn from 2 matters**.
  Memberships sum to 265 because 14 units cite two source blocks.
- **The report explicitly tempers its own "33%" figure.** Verdict-vs-rule agreement of 33% *"is much weaker
  evidence than it looks, and it should not be read as incoherence"* — the `noul` asks whether a rule is
  satisfied while the `choice` asks which of four verdicts applies, and `noncritical` is a genuine
  alternative branch the `noul` does not offer.

The last point matters for this file: the crisp "verdict disagrees with its own rules 67% of the time" story
is **not** what `REPORT.md` concluded, and it should not be repeated as if it were.

---

## 2. What the literature establishes `[primary]` / `[secondary]`

### 2.1 Preference leakage — *Preference Leakage: A Contamination Problem in LLM-as-a-judge*

arXiv **2502.01534**, ICLR 2026 proceedings. `[primary, abstract-level]`

Defines three generator↔judge relatednesses: **same model**, **inheritance**, **same family**. When related,
the judge's preference leaks into the student model *through the synthetic data*, inflating that student's
score. Measurements quoted in the source:

- Inheritance setting: average preference leakage score **19.3%** with the same instructions, **22.3%** with
  different instructions.
- *"The degree of preference leakage is directly proportional to the amount of synthetic data... with no
  clear threshold separating cases with preference leakage from those without. This suggests that preference
  leakage can occur even with a small amount of leaked synthetic data."*
- Judges are poor at recognising their own students — *"accuracy around the performance of random guesses"* —
  while a fine-tuned BERT classifier detects the student's style with high accuracy. So the leaked signal is
  stylistic and the judge does not know it is responding to it.

**Direct relevance:** the KA study's generator and evaluator were the same person. That is a stronger
relatedness than "same model family", and section 1.2(3) is the mechanism playing out — a signal separating
the classes that tracks *paraphrase distance*, not fidelity.

### 2.2 What is lost — *What Has Been Lost with Synthetic Evaluation?*

ACL Anthology **2025.findings-emnlp.526**. `[primary, abstract + excerpt]`

Case studies: LLM-generated variants of **CondaQA** (reasoning about negation) and **DROP** (reasoning about
quantities). The honest, two-sided findings:

- Generated variants are *"often valid according to the annotation guidelines, at a fraction of the cost"*.
  In a user study with NLP researchers, **generated edits were generally preferred** to human-authored ones
  for meeting the guidelines better.
- **But they are less challenging** for models than the human-authored originals.
- **They do not preserve model rankings** — *"synthetic evaluations currently cannot reliably serve as a
  substitute for human-authored ones, even when used solely for model comparison."*
- **And the difference is hard to see:** *"these differences may be imperceptible to researchers inspecting
  the data."*
- The paper's own summary of the risk: *"the core challenge is not validity, but difficulty."*
- Concrete tell: human-authored CondaQA questions **tend to be considerably longer** than generated ones.
- Recommendation: *"using LLMs as annotators for any new benchmark does not seem advisable as of yet,
  especially if the validity of the generated data is the only measure of dataset quality."*

### 2.3 Where synthetic evaluation is defensible — *Can we Evaluate RAGs with Synthetic Data?*

arXiv **2508.11758**. `[primary, abstract-level]` — included deliberately as counter-evidence.

- Synthetic benchmarks **reliably rank RAGs** when varying **retriever** configuration, matching human
  benchmarks.
- They are **unreliable when evaluating generator architecture** — rankings diverge from human benchmarks and
  **can invert**.
- Reading: synthetic data is acceptable for *parameter tuning* and unreliable for *model-level comparison*.

### 2.4 Contamination detection limits `[secondary]`

A third-party blog post summarising a study of **150k+ instances across 22 tasks**: ~**40%** of LLM-as-judge
comparisons showed systematic bias tied to training lineage; token-level (n-gram) contamination detection
scores **F1 0.17–0.49**; hierarchical token + semantic detection improves to **~0.76**; a "performance cliff"
split (pre- vs post-training-cutoff problems) is described as the most operationally useful signal.

**Flagged `[secondary]` on purpose.** I have not read the underlying study. Do not cite the 40%, the F1
ranges, or the GSM8K ~10pp figure as established without locating the primary source first.

---

## 3. Tooling: Adaption Labs — "Invent a Dataset" `[vendor]`

`https://docs.adaptionlabs.ai/adaptive-data/invent-a-dataset/` — the tool that prompted this file.

### 3.1 What it is

`datasets.invent` generates a training dataset **from a behaviour description, with no seed corpus**.

| Parameter | Notes |
|---|---|
| `dataset_prompt` | Description of the data to generate. Max 10,000 chars. If omitted, generated from the domain selections |
| `domains` / `subdomains` | Domain codes fetched live from `datasets.invent_domains()`, e.g. `medical`, `medical.symptoms_diagnosis` |
| `rows` | **Required.** Subject to a per-launch row limit |
| `training_type` | `instruction_dataset` (default) or `preference_pairs` |
| `language_expansion` | `translate` or `localize`; `sample_rate` 0.01–1; billed on expanded output rows |
| `estimate` | Prices the request; nothing created or charged |
| `idempotency_key` | Max 255 chars; repeat returns the original dataset instead of a second run |

Flow: describe → `estimate` → `datasets.invent` (returns immediately, `status: running`) → poll
`datasets.get` until `succeeded`/`failed` → `datasets.download` (jsonl / json / csv / parquet). Output feeds
`autoscientist.create(dataset_id=...)`.

### 3.2 The surrounding product line

- **Adaptive Data** (Feb 2026) — reshape *existing* data. Six stages: Import → Expand → Map columns →
  Apply recipes → Set brand controls → Run and evaluate. Accepts CSV, JSON, JSONL, Parquet, PDF, DOCX, PPTX,
  XLSX, HTML, ZIP, TXT; sources include Hugging Face and Kaggle. *Does not support non-text tabular data such
  as financial time series.*
- **AutoScientist** (May 2026) — co-optimise data and training recipes until an objective converges.
  "Tiny" variant targets 0.8B–8B for edge/on-device/regulated deployment.
- **Invent a Dataset** (3 Sep 2026) — the generation step; supplies the input the other two needed.

Company: founded by **Sara Hooker** (previously Head of Cohere For AI; Google Brain / DeepMind) and
**Sudip Roy** (previously Cohere inference/platform; Google Pathways). **$50M seed led by Emergence
Capital**, with Mozilla Ventures, Fifty Years, Threshold Ventures, Alpha Intelligence Capital, E14 Fund and
Neo participating `[secondary — RuntimeWire]`.

### 3.3 Their numbers, as stated

| Claim | What it actually compares |
|---|---|
| AutoScientist *"outperforms human-configured training by our in house AI research staff by an average of 35% across all runs"*; *"win rates improved from 48% to 64%"* | **Their system vs. their own staff**, on **their own win-rate metric**. Both sides were given domain, dataset size and model type. Despite the phrase "in house AI research staff", the paper's own framing is that frontier staff are *"very used to working with a single family of models"* while AutoScientist was benchmarked across a long list of Together AI models. Plausible explanation; **not** an independent validation |
| *"Early deployments have averaged an 82% improvement in data quality"* (Adaptive Data, Feb) | **No metric defined** anywhere in the source. Not usable |
| Invent a Dataset *"has no schema design, no seed corpus required"* | Structural claim, verifiable from the API shape |

**None of these claims are about evaluation validity.** Every one of them is about training. The docs contain
no evaluation-validity path at all; Adaptive Data's stage 6, "Run and evaluate", compares *quality signals for
the source and adapted data* — generator against generator.

---

## 4. Mapping `[ours]` ↔ literature

Read the KA addendum next to §2 and the correspondence is not loose:

| `data/ka/VALIDITY-ADDENDUM.md` | Named phenomenon |
|---|---|
| §1 "labels I authored" — one person wrote rules, fixtures and reference | **Preference leakage** (§2.1). Same-person relatedness is stronger than same-model-family |
| §1.2 reversed overlap AUC 0.875 / 0.781 — a lexical signal separates the classes | Generated benchmarks carry *"systematic patterns... making them more easily solvable by models"* (§2.2); leakage is stylistic and leaks even at small volumes (§2.1) |
| §2 contested KA-05 / KA-14 / KA-15; mislabelled axis | *"These differences may be imperceptible to researchers inspecting the data"* (§2.2) |
| §1.1 KA-12 vs KA-20 near-identical, opposite answers | Generated benchmarks **do not preserve model rankings** (§2.2); synthetic data unreliable for generator-level comparison, rankings can **invert** (§2.3) |
| §3 naive heuristics; instruction text parsed as candidate content | Token-level contamination detection **F1 0.17–0.49**; semantic needed to reach ~0.76 (§2.4) |
| §1.3 "determinism" not established; 3 repeats | Generated data is *easier* (§2.2) — repeat stability on easy items is not evidence of a stable judgment |

**One caution on §2.3 as a defence.** That paper found synthetic evaluation *reliable for retriever
configuration* and *unreliable for generator comparison*. A model-within-a-pipeline comparison — Jev versus a
constant baseline on the same units — sits closer to the generator case than the retriever case, so §2.3 does
not license our use. It is included because it is genuine counter-evidence to a blanket "synthetic is
invalid", not because it rescues us.

---

## 5. Counter-evidence, stated fairly

The literature is not a unanimous verdict against synthetic evaluation fixtures, and this file would be
misleading if it read that way:

1. **Generated data is often valid, and sometimes preferred.** EMNLP 2025 (§2.2) found generated edits
   *preferred* by NLP researchers for guideline adherence, and *"moderately to highly valid"* on manual
   analysis. §2.3 found synthetic benchmarks reliable for retriever tuning.
2. **The failure is difficulty and ranking, not face validity.** The EMNLP paper's own thesis: *"the core
   challenge is not validity, but difficulty."* Fixtures can look right, pass inspection, and still be too
   easy.
3. **Our own record already contains a label-independent result.** §1.3's 4/4 seeded-defect finding depends on
   no contested label. Synthetic fixtures did produce at least one real, robust signal.
4. **Contamination is detectable in principle**, if imperfectly — semantic and hierarchical checks reach
   ~0.76 F1 where token overlap reaches 0.17–0.49 (§2.4, `[secondary]`).

The honest position: synthetic fixtures can yield real findings, but they cannot support *comparative* or
*ranking* claims, and their ease is invisible to inspection.

---

## 6. Rules this implies for this repo

Proposed, not adopted. Each is tied to a specific failure above, not to a general dislike of synthetic data.

1. **Never publish a model-vs-model or model-vs-baseline comparison on self-authored labels.** Ranking claims
   require a second reader for the reference, per `AGENTS.md` §2. Otherwise label the comparison exploratory
   and obtain approval before dispatch.
2. **Record generator and labeler identity in the fixture manifest.** Preference leakage scales with
   relatedness and *"can occur even with a small amount of leaked synthetic data"* (§2.1). Relatedness is a
   field, not an assumption.
3. **Run a lexical-shortcut control before reporting any agreement figure, in both directions.** The KA
   study's own §1.2 shows a naive one-directional check produced the wrong conclusion. Report raw *and*
   reversed AUC.
4. **Include a trivial constant baseline in every table** — as `REPORT.md` does. It is what exposed that
   ordinal Brier lost to *"always full credit"* (0.385 vs 0.159) and MAE lost 0.375 vs 0.116.
5. **Do not treat repeat stability as determinism or as evidence of judgment quality.** §1.3, and note that
   repeat-averaging did *not* inflate calibration in the main study (first-repeat-only 0.681 vs 0.685 blind).
6. **Report label contention explicitly rather than resolving it by assertion.** KA-05 and KA-14 were settled
   by the labeler's judgment; the addendum names them as contested.
7. **Keep units clustered.** 251 units from 9 clusters in 2 matters; 14 units cite two source blocks. Cluster
   before computing intervals, and say when the interval is not a justified one.
8. **Do not repeat the "verdict disagrees with rules 67%" framing.** `REPORT.md` §(33% figure) tempers it and
   gives the reason. This is the single most likely thing in this repo to be flattened into a false summary.

### On adopting Adaption's tooling

- **For evaluation fixtures: expected to make the confound worse, not better.** Generating fixtures from the
  rubric text means the fixtures inherit the rubric's vocabulary — the §1.2 lexical shortcut strengthens. The
  tool optimises guideline-conformant, difficulty-free data, which is the property that made our synthetic
  fixtures separable by paraphrase distance rather than by fidelity.
- **For training data: plausible and outside this repo's problem.** Our problem is fixture validity; the tool's
  claims are all about training outcomes, `[vendor]`, against in-house comparators.
- **Worth copying regardless: the API discipline.** `estimate`-before-spend, `idempotency_key` on every
  generation, dataset id + status polling + downloadable rows is exactly the provenance separation
  `AGENTS.md` §10 requires (requested vs returned vs retries vs failures). That shape is worth having whatever
  we build.

---

## 7. What would settle this

Unresolved, and stated as questions rather than recommendations:

1. Is the §1.2 lexical signal a property of *the fixtures* (paraphrase distance) or of *the task* (fidelity
   judgment genuinely correlates with wording change)? KA-12 vs KA-20 argues the former, but only one pair.
2. Could a second reader resolve KA-05 and KA-14? If two readers disagree, that is evidence the label is
   indeterminate under the stated rules — which is a fixture defect under `AGENTS.md` §3.
3. Does the `[secondary]` §2.4 study exist as described, and does its performance-cliff split transfer to
   24-fixture studies with no training cutoff to split on? **Not verifiable from a blog summary.**
4. Would a human-authored fixture set for the same two KA tasks be measurably *harder* — the EMNLP
   difficulty finding — and would the `4/4 seeded defect` result survive?

---

## 8. Sources

**This repo's artifacts** `[ours]`
1. `data/ka/VALIDITY-ADDENDUM.md`
2. `data/ka/KA-REPORT.md`
3. `data/ka/eval-spec.json`, `data/ka/run-manifest.json`
4. `data/REPORT.md`
5. `AGENTS.md`

**Adaption Labs** `[vendor]` unless noted
6. Invent a dataset — https://docs.adaptionlabs.ai/adaptive-data/invent-a-dataset/
7. Adaptive Data overview — https://docs.adaptionlabs.ai/adaptive-data/overview/
8. Invent a Dataset launch — https://adaptionlabs.ai/blog/introducing-invent-a-dataset
9. AutoScientist — https://adaptionlabs.ai/blog/autoscientist
10. Adaptive Data API and SDK — https://adaptionlabs.ai/blog/adaptive-data-api-and-python-sdk
11. RuntimeWire launch coverage (funding, founders) — https://runtimewire.com/article/adaption-invent-a-dataset-custom-model-training `[secondary]`

**Synthetic-data validity** `[primary]` unless noted
12. Preference Leakage — arXiv 2502.01534 / ICLR 2026 — https://arxiv.org/pdf/2502.01534v3
13. What Has Been Lost with Synthetic Evaluation? — EMNLP 2025 Findings — https://aclanthology.org/2025.findings-emnlp.526.pdf
14. Can we Evaluate RAGs with Synthetic Data? — arXiv 2508.11758 — https://arxiv.org/html/2508.11758v1
15. Contamination-detection limits blog summary — https://tianpan.co/blog/2026-05-07-synthetic-data-eval-llm-grading-quality-traps `[secondary — primary study not located]`

---

## Maintenance log

| Date | Change |
|---|---|
| 2026-09-20 | File created. Sections 1 (our fixture record, read from artifacts), 2 (literature), 3 (Adaption Labs tooling), 4 (mapping), 5 (counter-evidence), 6 (implied rules), 7 (open questions), 8 (sources). No experiment run; no provider call made. `[secondary]` entries flagged as unverified at source |
