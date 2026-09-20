# Jev — Validated Use Cases & Research Notes

**Purpose:** Maintain a running list of valid use cases for TypeSafe's Jev, drawn from published sources and cross-checked against the jev_eval evaluation findings.

**Date started:** 2026-09-19
**Status:** Curated from public sources. Not evaluated by this repo's gate methodology.

---

## What Jev is (recap)

A **System One decision model** from TypeSafe AI. Takes structured state + typed questions, returns typed decisions with calibrated probabilities in ~100 ms. Cannot return out-of-schema values (cannot hallucinate options, cannot produce type errors). Can still pick the *wrong* option.

| Question type | What you ask | What Jev returns |
|---|---|---|
| `noul` | Is this true/false? | Probability 0–1 |
| `choice` | Which option best fits? | Chosen option + per-option probabilities |
| `score` | Where does this fall on a scale? | Score + per-level probabilities + confidence |

**Cost:** ~$0.042 per million input tokens, output free. **Speed:** 40–200× faster than frontier LLMs on comparable tasks (TypeSafe claims, unverified independently).

---

## Validated use cases (from published sources)

### 1. Refund / policy review
- **State:** Ticket + order data + refund policy text
- **Questions:** `refund_requested?` (noul), `policy_supports_refund?` (noul)
- **Pattern:** Auto-approve when both probabilities > 0.95; otherwise route to human
- **Source:** [Cloudflare AI docs](https://developers.cloudflare.com/ai/models/typesafe/jev/)

### 2. Support department routing
- **State:** Support ticket message
- **Questions:** `department?` (choice from account/billing/technical/other)
- **Pattern:** Direct ticket to department with highest probability; confidence gate for ambiguous cases
- **Source:** [Cloudflare AI docs](https://developers.cloudflare.com/ai/models/typesafe/jev/)

### 3. Account risk assessment & escalation
- **State:** Account metadata + recent events
- **Questions:** `risk_level` (score: low/moderate/high), `escalate?` (noul)
- **Pattern:** Score + escalation flag → auto-handle low risk, review moderate, escalate high
- **Source:** [Cloudflare AI docs](https://developers.cloudflare.com/ai/models/typesafe/jev/)

### 4. AI agent tool selection
- **State:** Conversation context + available tool list
- **Questions:** `which_tool?` (choice from valid tool names)
- **Pattern:** Prevents hallucinated tool calls — Jev can only return tools you list
- **Source:** [Beam Agentic Insights](https://beam.ai/agentic-insights/jev-typesafe-ai-agents)

### 5. Document field extraction verification (hybrid)
- **State:** Extracted field value + source context
- **Questions:** `value_correct?` (noul yes/no)
- **Pattern:** LLM extracts → Jev verifies as typed yes/no with confidence
- **Source:** [Beam Agentic Insights](https://beam.ai/agentic-insights/jev-typesafe-ai-agents)

### 6. Input/output guardrail screening
- **State:** Incoming message or outgoing response
- **Questions:** `policy_violation?` (noul), `jailbreak?` (noul)
- **Pattern:** Fast yes/no gate; low probability → let through; high → block/flag
- **Source:** [Beam Agentic Insights](https://beam.ai/agentic-insights/jev-typesafe-ai-agents)

### 7. Status change confirmation
- **State:** Agent trace, chat transcript, order JSON
- **Questions:** `refund_issued?` (noul), `cancelled?` (noul), `escalated?` (noul)
- **Pattern:** Confirm whether specific events occurred in unstructured text
- **Source:** [Cloudflare AI docs](https://developers.cloudflare.com/ai/models/typesafe/jev/), [tao.media](https://www.tao.media/jev-explained-the-ai-model-that-makes-decisions-instead-of-writing-answers/)

### 8. Invoice / document classification
- **State:** Document text or structured data
- **Questions:** `document_type?` (choice), `amount_valid?` (noul), `risk_score` (score)
- **Pattern:** Classify and score documents against rubric
- **Source:** [tao.media](https://www.tao.media/jev-explained-the-ai-model-that-makes-decisions-instead-of-writing-answers/), [Michał Chromiak](https://mchromiak.github.io/articles/2026/Sep/17/Jev-Typed-Decisions-for-Enterprise-AI/)

### 9. Compliance / rubric scoring
- **State:** Policy document, communication, or record
- **Questions:** Multiple score questions mapped to rubric levels
- **Pattern:** Score records against rubric; automate compliance alerts per level
- **Source:** [Beam Agentic Insights](https://beam.ai/agentic-insights/jev-typesafe-ai-agents), [Michał Chromiak](https://mchromiak.github.io/articles/2026/Sep/17/Jev-Typed-Decisions-for-Enterprise-AI/)

### 10. Security incident triage
- **State:** Alert data, log lines, incident context
- **Questions:** `suspicious?` (noul), `severity` (score), `requires_analyst?` (choice)
- **Pattern:** Triage alerts; route high severity to analyst, auto-close low
- **Source:** [Michał Chromiak](https://mchromiak.github.io/articles/2026/Sep/17/Jev-Typed-Decisions-for-Enterprise-AI/)

### 11. Agent-trace observability
- **State:** Agent execution trace
- **Questions:** `task_completed?` (noul), `tool_used_correctly?` (noul), `confidence` (score)
- **Pattern:** Verify whether an AI agent completed its task and executed tools correctly
- **Source:** [tao.media](https://www.tao.media/jev-explained-the-ai-model-that-makes-decisions-instead-of-writing-answers/)

---

## Integration pattern (universal)

```
Messy State → Jev → typed probabilities → your business rules → action
```

Jev provides **judgment signals**; code provides **deterministic rules**; humans handle **low-confidence ambiguity**.

---

## Cross-check against jev_eval findings

| Claim from external sources | What jev_eval found | Reconciliation |
|---|---|---|
| "Jev is a reliable decision layer" | Rule-level probabilities are well-calibrated; verdict channel is not | **Partially confirmed.** Rule-level (noul/score) works; verdict aggregation does not |
| "Cannot hallucinate" | Not tested directly; structural check shows verdict independent of rules | Consistent — no out-of-schema returns observed |
| "Threshold-based automation works" | No usable operating point for critical gate; 17.1–23.9% prompt-fragility | **Refuted for gate use.** Safe for low-stakes routing where false positives are cheap |
| "Calibrated probabilities" | AUC 0.80 with requirement text; blind arm not established | **Confirmed with rubric text**, unconfirmed without |
| "40–200× faster than frontier LLMs" | Not measured in this repo | **Unverified** — requires independent benchmark |

---

## Expansion candidates (use cases worth testing in jev_eval)

Per the repo's evaluation discipline — freeze a contract before dispatch. Candidate criteria:

1. **Known answer set** — Jev requires predefined options/score levels
2. **Repeated same decision** — amortizes prompt engineering
3. **Actable confidence score** — downstream threshold or routing

| Candidate use case | Answer set known? | Repeated? | Actable? | Notes |
|---|---|---|---|---|
| Refund eligibility (ecommerce) | Yes | Yes | Yes | Published example; easy to fixture |
| Ticket routing | Yes | Yes | Yes | Natural rubric exists |
| Policy compliance scoring | Yes | Yes | Yes | Maps to jev_eval's existing rubric format |
| Document classification | Yes | Yes | Yes | Score + choice combo |
| AI agent tool selection | Yes (tool list) | Yes | Yes | Strong mismatch to "verdict ≠ rules" finding |
| Input screening (jailbreak/policy) | Yes | Yes | Yes | Binary noul; cheap per call |

**Do not expand into:** content generation, open-ended reasoning, plan generation — Jev is not shaped for these.

---

## Maintenance log

| Date | Change |
|---|---|
| 2026-09-19 | Initial document created from Cloudflare AI docs, Beam Agentic Insights, tao.media, Michał Chromiak blog |
| 2026-09-19 | Added Exa/TinyFish expanded research: LangChain guardrail pattern, ActionBox HITL gate, composite scoring, cascade pattern, browser-agent sub-second routing. Added auditability caveats, enterprise deployment notes, `daf-jev` toolkit reference |
| 2026-09-19 | Added real-world evaluation findings from Juan Macías (X/Twitter): Spanish legal corpus test (544 docs, 98.2% agreement, Brier 0.030), task-tracking AUC 0.977, calibration-band design pattern, 33k token ceiling, batching effects, prompt-injection resistance, Cohere Rerank 3.5 head-to-head |
| 2026-09-20 | Added "Adjacent model class" section: Jev clone wave (Laya, Bespoke Nimble, Kev-0.5B, Jevlike, OpenJev/SemIf, DiffusionGemmaJev) and adjacent same-species models (Needle 3, CUA-S1-FORMS, parallel constrained decoding, ProgramAsWeights). Includes cataloguing contradictions — Laya's own tables disagree on ECE; all Jev figures in clone comparisons are third-party published, not measured head-to-head |

---

## Independent real-world evaluations (published on X/Twitter, 2026-09-17)

Both findings below come from the same researcher (Juan Macías) testing Jev on real data — not vendor demos. These are the strongest external data points currently available and should be treated as independent validation attempts, not vendor claims.

### A. Spanish legal corpus — classification + reranking

**Test:** 544 public resolutions from a Spanish regional data-protection authority (AEPD). Two jobs: (1) replace an existing regex classifier; (2) rerank hybrid search results.

#### Classification job
- **98.2% agreement** with the existing deterministic rule.
- Of the 10 disagreements, **Jev was correct in 9** — the rule had false positives from negation and shared-keyword matches.
- Cost: **1.33M input tokens, $0.056, 71 seconds**, zero service errors.

#### Brier calibration
- Separate battery on **109 labelled yes/no judgments**: **Brier score 0.030**.
- **All 96 answers outside the 0.2–0.8 band were correct.** All 4 errors fell inside the band.
- Design implication: **don't pick a threshold — carve out the band and abstain in it**. In the corpus, only 4/544 documents landed there, so abstention cost almost nothing.

#### Reranking

| Ranking | p@5 | nDCG@10 |
|---|---|---|
| RRF fusion, no rerank | 0.60 | 0.678 |
| Cohere Rerank 3.5 | 0.88 | 0.753 |
| **Jev** | **0.92** | **0.881** |

- Jev beat Cohere Rerank 3.5 on both metrics over the same input, same candidate pool.
- However: **TF-IDF cosine similarity hit AUC 0.962** on a separate task-tracking test — nearly identical. "We added AI was not the reason it worked."
- Pool size matters differently: going from 50→200 candidates cost Cohere 0.16 precision, Jev only **0.04**. Jev degrades more gracefully.
- **64% of relevant material never reached the reranker** regardless of pool size. The bottleneck is ordering, not recall.

#### Where it breaks
- **No evidence span.** You get a number, not the sentence. Legal work needs citations in code, not generated.
- **Window decides.** Same document scored 0.97 and 0.08 depending on which slice was sent; both were correct for what they saw.
- **~33k token hard ceiling.** Some documents were 113 KB; chunk or don't bother.
- **Can't count.** Deadlines, business days, arithmetic → soft signals where it should be certain. Fix: extract fields, compute in code.
- **Contradictory evidence lowers probability** rather than picking; your code must handle it.
- **HTML parsing gotcha:** a stray `<br>` inside a proper name caused both regex and query to fail; Jev's semantic judgment caught it.

#### Critical deployment finding
- The legal corpus test was cleared for production; the reranking test was **shelved** because it required sending user queries (lawyer inputs) off-premises under professional-secrecy obligations. **Data residency, not accuracy, was the blocker.** Beta service; everything assumes it may go away.

**Sources:** [juanmacias on X — Legal Corpus](https://x.com/juanmacias/status/2100463318209048850), [juanmacias on X — Task Tracking](https://x.com/juanmacias/status/2100475612586545412)

### B. Task tracking system — link recommendation screening

**Test:** Real backlog. 288 human-verified task-link pairs (rejected ones are hard negatives).

| Metric | Result |
|---|---|
| **AUC** | **0.977** |
| Precision above 0.5 probability | **97%** |
| Below 0.10 band | **0/184 pairs were real** (auto-discard band) |
| After auto-discard, pending items scored | 1,871 in 117 seconds, ~$0.10 |
| Errors in 0.2–0.8 band | **100% of errors** (same band pattern as legal test) |
| Answers outside 0.2–0.8 band | **96/96 correct** |
| TF-IDF cosine similarity (baseline) | **AUC 0.962** |

**Critical caveat for expansion candidates:** TF-IDF nearly matched Jev on this task. The "AI" wasn't the reason it worked — the domain had enough lexical overlap. Only useful where a rule can't reach and generative is overkill.

**Other measured properties:**
- Spanish and English scored identically.
- Repeat calls: answer barely moves (σ ≤ 0.01) — very stable.
- **Prompt injection resistance:** Ignored all 8 planted injections.
- **Batching efficiency:** 12 questions in one request = **9.5× fewer input tokens**, same answers.
- Latency flat at ~1s whether running 1 or 24 concurrent requests.

**Design model (from author):**
> "It's not a reasoner and doesn't pretend to be. It's a fast, cheap, calibrated judgment you call like a function — route this, rank these, classify that, pick the right span, screen this input — while the maths, the rules and the control flow stay in your code where you can test them."

**Sources:** [juanmacias on X — Legal Corpus](https://x.com/juanmacias/status/2100463318209048850), [juanmacias on X — Task Tracking](https://x.com/juanmacias/status/2100475612586545412)

## Adjacent model class: non-generative decision models (the post-Jev wave)

**Added:** 2026-09-20. **Evidence status:** catalogued from public sources only. Nothing in this section was measured, replicated or independently verified by this repo.

Jev did not arrive alone. Within roughly 48 hours of launch, at least six independent open-source models appeared that reproduce the **shape** of a non-generative decision model: declare the caller's allowed options up front, read their scores in one forward pass, return a probability per option, never generate text. The category is now referred to as **non-generative** or **discriminative decision models**. "System One Model" remains TypeSafe's coinage, though at least one adjacent project (trycua's `CUA-S1-FORMS`) has adopted the term.

**Evidence labels used below** — deliberately kept separate, per this repo's provenance rules:
- `[vendor]` — first-party claim about its own model
- `[self-reported]` — clone/downstream author's own numbers, not reproduced by anyone else
- `[third-party published]` — measured by someone other than the model's author

### Why the class was replicable this fast

The interface is the easy part, and at least one clone says so plainly. OpenJev's README: it *"reproduces that interface pattern with open models; it does not reproduce Jev's undisclosed model or training."*

What is reproducible from outside is: (a) declaring options up front, (b) scoring them from a frozen model's logits instead of sampling tokens, and (c) softmaxing to a distribution. What is **not** reproducible from outside is RLCD — the claim that the probabilities are *honest*. That is precisely the claim this repo tested on Jev and found only conditionally supported (see H2 in the cross-check table above).

### The clone wave

| Model | Base / method | Primitives | Calibration claim | Evidence |
|---|---|---|---|---|
| **Laya** (Convai Innovations) | ModernBERT-large, 421M, +2-layer decision head; RLCD with strictly proper scoring rules | choice / score / noul | Claims RLCD; ECE 0.081 in one table, 0.213 in another | `[self-reported]` |
| **Bespoke Nimble** | LoRA on Qwen3.5-9B, synthetic contrastive data curation, constrained decoding | choice | 66%→90% after curation (Jev 93%); ~100ms on H100 | `[self-reported]` |
| **Kev-0.5B** | LoRA + readout head on Qwen2.5-0.5B | choice | none claimed; pitched as MacBook-local | `[self-reported]` |
| **Jevlike** | ~40KB byte-embedding option-attention scorer, trained on your labels | choice | none claimed; no HTTP server | `[self-reported]` |
| **OpenJev / SemIf** | Qwen3.5-4B and 35B-A3B as a 3-class NLI cross-encoder on the last token | entail/contradict/neutral | none claimed; ranking by argmax entailment | `[self-reported]` |
| **DiffusionGemmaJev** | DiffusionGemma basis; an open vLLM PR makes it a "calibrated multiple-choice machine" | yes/no, choice, scale | confidence from logprobs + entropy | `[self-reported]` |

Also in the wave: **OpenJev** logit-readout variants (`TheoLeeCJ` on RTX 3090; kotobalabs `open-jev-deberta-v3-large` trained on banking77 / SST-5 / BoolQ), **mini-jev** (Qwen3-4B, reads the option letter's logits, CLINC150), and a **browser-only OpenJev** that runs both paths side by side.

### Adjacent — same species, not clones

| Project | What it is | Relevance |
|---|---|---|
| **Cactus Needle 3** | 8–29 MB on-device automation model; tool calls + structured extraction; byte-level grammar constrains every token; calibrated confidence head with a 0.1 floor | Same "refuses to chat" shape, different question (which tool + arguments, not what is true). Ships a confidence signal as the primary control surface, like Jev |
| **CUA-S1-FORMS** (trycua) | "First in a family of small System One computer-use models" | Adopts TypeSafe's term for a computer-use agent model |
| **Parallel constrained decoding** (MLX, Apple Silicon) | Prefill context once into KV cache, broadcast across schema fields, softmax over valid candidate tokens only | Non-generative structured extraction. Reports latency only (5.6× / 7.0×) and **no accuracy numbers** |
| **ProgramAsWeights** | Compile an English-specified AI function once, run a small neural program locally on CPU | Adjacent direction: small, specialised, locally runnable rather than one universal chat model |

### Contradictions and caveats found while cataloguing

Recorded because they would be easy to flatten into a false summary:

1. **Laya's own tables disagree with each other.** One table reports Calibration ECE as *Jev 0.246 vs Laya 0.081*; another reports *Jev 0.144 vs Laya 0.213*. Same comparison, opposite winner, on pages in the same project. The routed table also lists Jev typed-decisions accuracy as 0.727 while another lists 0.580 soft accuracy — do not mix rows across tables.
2. **Laya's calibration mechanism is described two incompatible ways.** Latent.Space reports Laya's confidence as "entropy-based, not calibrated" and notes the author "claims RLCD without justification"; Laya's own model card claims RLCD with strictly proper scoring rules (log + spherical, plus ranked probability score for ordinal). Unresolved.
3. **Every Jev figure in the clone comparisons is `[third-party published]`, never measured head-to-head.** Laya states explicitly it had "no TypeSafe API access" and that "sample sizes and prompts differ; treat as indicative, not a controlled head-to-head." Comparisons against a proxy are not comparisons against the model.
4. **There is still no standard benchmark for this category.** The substantive criticism raised in the ecosystem is that demos emphasised speed more than quality.
5. **Training data is acknowledged to be 100% synthetic** in several of these projects — including Laya. Synthetic corpora are a fixture property, not a neutral detail.
6. **A priority dispute exists and is not adjudicated.** Laya's author cites arXiv:2503.23303 (March 2025) and open weights predating Jev, and characterises Jev as the same concept launched "without technical papers, without open weights, and with zero open training datasets." That is a claim by one party; this repo takes no position.

### Relevance to jev_eval

- These clones have **no `verdict` channel at all** — they stop at the probability distribution. That structurally sidesteps the exact defect this repo found in Jev (`verdict` agreed with its own rule answers only 33% of the time).
- The open question for the whole class is therefore the same one H2 asked: **are the probabilities usable downstream?** A clone gets the interface for free and inherits the calibration problem entirely.
- **Open-weight clones are the only way to test that claim properly here.** Jev is a waitlisted closed API; Laya (`Apache-2.0`) and OpenJev (`MIT`) are not. If H2 is revisited, a frozen off-the-shelf encoder is a cleaner baseline than a prompt-wrapped LLM.
- **Not yet a use case.** Nothing here belongs in the "Validated use cases" section above until a frozen contract exists and it has been run under this repo's gate methodology.

## Sources

1. Cloudflare AI docs — https://developers.cloudflare.com/ai/models/typesafe/jev/
2. Beam Agentic Insights — https://beam.ai/agentic-insights/jev-typesafe-ai-agents
3. tao.media — https://www.tao.media/jev-explained-the-ai-model-that-makes-decisions-instead-of-writing-answers/
4. Michał Chromiak — https://mchromiak.github.io/articles/2026/Sep/17/Jev-Typed-Decisions-for-Enterprise-AI/
5. TypeSafe AI (stealth) — https://typesafe.ai/
6. Latent.Space — "Here are 6 Clones of Jev in 2 Days" — https://www.latent.space/p/ainews-here-are-6-clones-of-jev-in
7. explainx.ai — "Six Jev Clones Shipped in Two Days" — https://www.explainx.ai/blog/six-jev-clones-two-days-2026
8. Laya (Convai Innovations) — https://huggingface.co/convaiinnovations/laya · https://laya.convaiinnovations.com/
9. OpenJev open-source alternatives roundup (Apidog) — https://apidog.com/blog/openjev-open-source-jev-alternatives/
10. Cactus Needle 3 — https://cactuscompute.com/needle
