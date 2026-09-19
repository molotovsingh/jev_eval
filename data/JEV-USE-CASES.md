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

## Sources

1. Cloudflare AI docs — https://developers.cloudflare.com/ai/models/typesafe/jev/
2. Beam Agentic Insights — https://beam.ai/agentic-insights/jev-typesafe-ai-agents
3. tao.media — https://www.tao.media/jev-explained-the-ai-model-that-makes-decisions-instead-of-writing-answers/
4. Michał Chromiak — https://mchromiak.github.io/articles/2026/Sep/17/Jev-Typed-Decisions-for-Enterprise-AI/
5. TypeSafe AI (stealth) — https://typesafe.ai/
