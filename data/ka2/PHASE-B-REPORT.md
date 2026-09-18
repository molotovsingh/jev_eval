# Phase B report — KA Maker design-to-template gap audit

**Disposition: execution complete; promising-signal thresholds NOT met.**

36 of 36 outbound attempts used, no abort, model pin `typesafe/jev-1.13-20260917` verified on every
response, **$0.012482**, 18 s, three repeats per requirement, one question each, zero retries.
Reference labels are the reviewer's, not mine; the reviewer authored the KA Maker design, so they are
not independent gold.

---

## 1. Headline

| | |
|---|---|
| Agreement with the reviewed reference | **10 of 12** (0.8333), identical at repeat level |
| Confusion | reviewed `explicit`: **6/6** correct · reviewed `partial`: **4/6** correct, **2 returned `explicit`** |
| Macro-F1, predeclared four-label convention | **0.4143** (dragged by two zero-support classes) |
| Macro-F1, two present labels | **0.8286** |
| Constant baseline (`all partial`) | agreement 0.5000 · macro-F1 0.1667 / 0.3333 |
| Repeat flips | **0** — unanimous on all 12 requirements |
| Ties | 0 |

**Predeclared disposition:**

- majority agreement on at least 10 of 12 — **PASS** (exactly 10)
- no majority false-explicit against a reviewed `partial` — **FAIL** (2: `KA-A05`, `KA-A09`)
- ⇒ **promising signal NOT met.** This is a diagnostic aid question, not qualification.

Neither absent class was returned by the model either, so `not_explicit` and
`not_assessable_from_template` have zero support on both sides and are reported as **unassessed**, not
as good performance. No forced examples were created.

## 2. The two disagreements

Both are the same cell: reviewed `partial`, returned `explicit`, unanimously, at high confidence.

| Unit | Requirement | Reviewed | Returned | P(explicit) per repeat | P(partial) |
|---|---|---|---|---|---|
| `KA-A05` | supporting and contrary evidence, incl. a support relationship not yet assessed | partial | explicit | 0.90 / 0.89 / 0.89 | 0.10 / 0.11 / 0.11 |
| `KA-A09` | corrections and supersession: what changed and why | partial | explicit | 0.68 / 0.69 / 0.71 | 0.32 / 0.31 / 0.29 |

**Observed result.** Jev returned `explicit` for both, unanimously.

**Plausible explanation, not established.** These are the two requirements whose `partial` judgement rests
on the absence of a *relationship-specific contract* — a per-link basis and support-review state (`A05`),
and a change-specific record with a change-type distinction (`A09`) — while the template does contain the
typed reference arrays (`supports` / `opposes`; `supersedes` / `prior_*`). A reading in which a typed
reference array represents the relationship, and only its detail is missing, yields `explicit`. That is
also the reading the reviewer's own Rule 4 invites: a defined generic mechanism counts, and neither an
enum nor a typed edge is required unless the requirement calls for one.

**What would distinguish the explanations.** A question variant that names the required granularity
directly — "does the template carry a per-link basis for the supporting relationship, or only a
reference to it?" — would separate *Jev cannot see the granularity* from *Jev reads a typed reference as
sufficient*. Nothing in this run separates those two.

**Not claimed.** Two units do not establish a mechanism, and no calibration or accuracy claim follows
from agreement with a reference whose author wrote the design under audit.

## 3. What this means for using Jev on this audit

**Its errors run one way, and it is the unhelpful way.** Jev returned `explicit` for 8 of 12 requirements
against the reviewer's 6, and **never** returned `partial` where the reviewer said `explicit`. For a gap
audit, that bias hides gaps rather than inventing them: an `explicit` verdict from this configuration
should be treated as advisory, and a `partial` verdict as informative.

So the honest reading is: useful as a second opinion that agreed on 10 of 12 and surfaced where the
boundary is contested, **not** usable to certify that a required structure is present.

## 4. Practical deliverable — evidence-linked gap list

Reviewed labels, with the smallest proposed remedy and whether it is a template change or a runtime
obligation. Full detail with quotations and resolved JSON pointers in `PHASE-B-PACKET.md`.

**Represented strengths (6 `explicit`):** `A03` assertion versus finding · `A04` attribution and capacity ·
`A06` qualification attachment and preserved ambiguity · `A07` canonical address and revision-specific
references · `A08` contribution and run provenance · `A12` matter isolation as declared identity.

**Gaps (6 `partial`):**

| ID | Gap | Smallest proposed remedy | Owner |
|---|---|---|---|
| `A01` | no explicit shared disputed-issue identity | clarify ownership before adding a collection; a new table is not assumed necessary | design clarification |
| `A02` | position characterisation not expressly mapped to fields | document the existing generic `kind` as the carrier, or add a field; no enum mandated | template |
| `A05` | no relationship-specific basis or support-review state | minimal relation contract or annotation | template |
| `A09` | no change-specific record or reason; change types not distinguished | define a change record or reason; enum optional | template |
| `A10` | no revision-level pinned input manifest or base | specify the revision-level contract | template (byte retention is external) |
| `A11` | no per-contribution-unit disposition or target map | per-unit disposition map; a separate linked coverage artifact is acceptable | template |

`A12`'s enforcement, `A09`/`A10` non-erasure and byte retention, and `A02`'s "silence is not an
admission" are **runtime or read-interpretation obligations**, recorded in the unscored runtime-boundary
note and not counted as satisfied by any field.

## 5. Recommendation

**Stop. Do not broaden.** The gap list is usable now against the reviewed reference, independent of Jev.

If the Jev question is pursued, the single smallest next step is the granularity experiment in §2 —
one requirement pair, two question wordings, no reference change. That is a separately authorised
decision and not proposed here. A broader test would be premature: the two misses are adjacent in kind,
and the absent classes were never exercised.

## 6. Limits

- **Reference quality.** The reviewer authored the design being audited. Two labels (`A05`, `A09`) are
  the entire disagreement and both are boundary calls about required granularity, not factual disputes.
  Post-run reference challenges would be separate versioned findings.
- **Tiny task.** 12 requirements, 3 repeats, one model version, one configuration. Agreement here is
  agreement with these labels, nothing more.
- **Unanimity is repeat consistency, not determinism**, and no causal mechanism is inferred from it.
- **Absent classes unassessed.** No `not_explicit` or `not_assessable_from_template` reference exists, so
  that region of the label space is untested in both directions.
- **No calibration claim.** Probabilities are reported because the API returns them, not as calibrated.

## 7. Provenance and reproduction

```
Phase A proposal (author labels, pre-review)   data/ka2/versions/phase-a-proposed-2026-09-18/
Reviewed packet + gap list                     data/ka2/PHASE-B-PACKET.md
Frozen spec (v2.0, review provenance, hashes)  data/ka2/eval-spec.json
Reviewed requirements                          data/ka2/requirements.json
Frozen model-visible states                    data/ka2/units.jsonl
Request plan (36)                              data/ka2/plan.json
Receipts, one per request                      data/ka2/receipts/KA-A*/ 
Results / metrics / run manifest               data/ka2/{results.jsonl,metrics.json,run-manifest.json}

python3 -m jev_eval.ka2_audit      # rebuild packet + spec; 94 concrete pointers must resolve
python3 tests/test_ka2_controls.py # pre-dispatch controls; must pass
python3 -m jev_eval.ka2_metrics    # regenerate every number above offline
```

Instruction hash delivered to the model: `7725fcd56844a5062d62c947756ba26d7beac7ddd3fcf3c50160e5447b99e904`.
Nothing in Pi Lab was modified; no commit was made.
