# AGENTS.md

Agent guidance for this repository. Project description, layout, results and reproduction commands are
in `README.md` — this file is instructions, not an overview.

---

## Evaluation discipline

**Scope.** These rules apply when this repository evaluates a model, grades work against reference
labels, or reports a metric. Ordinary coding changes do not need them. They exist because of specific
failures recorded in `data/ka/VALIDITY-ADDENDUM.md` and `data/CORRECTION-ADDENDUM-2026-09-18.md`; those
files are motivating evidence for the rules, not permanent claims about any model.

### Before any run

**1. Freeze the contract before dispatch.** Before any provider call, freeze in writing: the task, the
input-sufficiency requirements, the labels, and the label-boundary rules. Audit the rules for overlap and
contradiction — rules that prescribe conflicting labels for the same case require an explicit precedence
or boundary. Overlap alone is not a defect. Keep four things distinct and never let one stand in for
another: fidelity to the supplied evidence, an unsupported generated assertion, real-world falsity, and
legal criticality.

**2. Get a second reader for the reference.** Have someone other than the author check proposed labels
and material dates, attribution, negation, scope and modality before a substantive benchmark. If that
review is unavailable, **do not self-authorise the fallback**: declare the exploratory limitation and
obtain approval for it before dispatch, rather than treating self-authored labels as gold. Agreement
with your own labels is not correctness.

### Fixtures, baselines and measurement

**3. Audit the fixtures, not just the outputs.** For invented benchmarks verify: every named axis is
actually exercised; faithful examples preserve material meaning; ambiguous examples are genuinely
indeterminate *under the stated task definition*; and no class is trivially identifiable from style,
length or token overlap. A **materially below-chance AUC can reveal an inverted shortcut**: inspect
reversed-score separation and sample uncertainty rather than dismissing it. Matching input hashes and the
absence of label ids are not semantic reference validation.

**4. Test baselines on hand-checkable fixtures.** Verify text-extraction boundaries so instruction or
metadata text is never parsed as candidate content — this repo already shipped one bug of that kind.
Compare model and baselines on identical units, and report class balance, confusion counts and the
relevant constant or simple baselines. Do not claim a model advantage against an untested baseline.

**5. Be precise about what a metric is.** State targets and direction explicitly, and check arithmetic
against the actual table before reporting (a reversed Brier comparison shipped three times here).
Distinguish confidence discrimination, calibration, ordinal error and operational threshold utility.
Namespace local ids by matter or case; declare overlapping memberships and statistical dependence; do not
present non-standard resampling percentiles as justified confidence intervals without a defensible
coverage argument — disclose the method and its limits — and never treat repeats as independent samples.

### What a finding may claim

**6. Separate three statements in every finding.** *Observed result*, *plausible explanation*, and *what
evidence would distinguish the explanations*. Repeated agreement is not determinism; a correlation is not
a proven mechanism; in-sample threshold selection is not qualification; a failure to reproduce an
unblinded reference is disagreement, not automatically model error.

**7. Never say a document is silent on a point unless you have read every document that governs it.**
"It does not mention X" is a claim about the whole set, not about the part you happened to open. Name the
set you read, and check it is complete. If you have read only some of it, say that — a partial reading is
not a finding of absence. This is the same mistake as treating a missing field as proof of a missing
feature, one level up.

**8. A run that fails is not a run that shows nothing.** Write two separate sentences: what the run does
not establish, and what it still shows. An incomplete, provisional or failed result often holds real
evidence of strengths and defects. Label those findings provisional or draft-only. Do not let "it failed"
stand in for "nothing was learned".

### Reporting, provenance and corrections

**9. Report against the predeclared objective**, including any validity control that changed or failed.
Scores remain "agreement with the frozen labels" until substantive reference quality is established. If
fixture or rule defects emerge, **hold the interpretation** — preserve the original runs, labels and
scores, and identify any later offline reassessment as a **new version** rather than editing the old one.

**10. Keep provenance fields separate.** Requested model slug, observed returned build, outbound attempts,
retries and failed calls are five different facts; record each. Test retry and request-cap semantics
offline, because a library's "retry count" usually means requests *in addition to* the first. Beyond an
approved batch: no new calls, no fallback, no tuning, no substitute data. Read-only local access, an API
key on disk and a `.gitignore` boundary are **not** evidence of source- or provider-use permission.

**11. Propagate corrections everywhere.** A corrected claim must be fixed in reports, summaries, messages
and recommendations — not only the document where it was found. Generate numbers from checked artifacts
where possible, but inspect semantic conclusions independently: machine-generated numbers do not validate
their own interpretation. Finish with one consistency check against the actual fixtures and tables, never
by recomposing from earlier prose.

### Conduct

**12. Stay proportionate.** When a validity failure changes the answer, report the hold and the smallest
corrective proposal — do not grow an analysis programme or keep polishing a failed claim. Deliver one
concise report with limits and reproducible pointers. Escalate a real blocker; do not send serial
self-correction narratives.
**13. To communicate to users always use TLDR format replies 
---

**Try to falsify your headline before reporting it.** Find the strongest counterexample in the actual
inputs, reference labels or results. If it undermines your conclusion, narrow the conclusion—not the
counterexample.

**Reporting default.** One report, structured as: what ran, what the numbers are, what survived, what was
retracted, what remains a hypothesis, and the exact commands to reproduce. Point at artifacts rather than
restating them.
