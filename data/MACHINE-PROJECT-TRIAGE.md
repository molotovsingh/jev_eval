# Machine project triage — where Jev might have a use case

**Created:** 2026-09-20 · **Scope:** `~/` (132 top-level dirs surveyed; worktrees collapsed)
**Status:** Sweep complete — see [Conclusion](#conclusion--sweep-complete). Coverage re-checked against disk: 39 clones and 13 worktrees present, none missing from this file.
**Status:** Hypotheses only. Nothing here has been evaluated, contracted, or run. No project has been modified.

Entries are 2–4 sentences by design: what it is, whether Jev is relevant, and one hypothesis. A hypothesis is
not a finding.

---

## How "Jev relevant?" is judged

Jev returns typed decisions (yes/no, one-of-N, ordered score) with a calibrated probability, in one forward
pass, no text. It fits a project when **all** of these hold:

1. **Repeated decision** — the same judgment is made over and over, not once.
2. **Known answer set** — options or levels can be enumerated up front.
3. **Actable confidence** — a probability can route to auto / human / escalate.
4. **Rule too brittle, full LLM overkill** — regex fails on wording; a generative call costs too much per row.
5. **Cheap wrong call** — a mistake routes to review, not to a filing.

If 2 is false, Jev cannot be used at all. If 4 is false, use the rule. This is the whole filter.

---

# Tier A — decision-shaped work already sitting in code

These projects already make repeated discrete judgments; the decision is currently made by a rule many of them
already know to be brittle, or by a full LLM call on every row.

### matter-workbench (+13 worktrees, + react-ui-claude) — AI-assisted legal workbench
Turns messy case documents into a structured, source-backed workspace a lawyer can review. It is the shared
legal backend/API plus a privileged operator workbench and a React UI; Junior is the lawyer-facing surface and
Pi Lab is the capability foundry. **Jev:** yes, and it is already the test bed — the repo's own `jev_eval` study ran Jev against
251 of its rubric units. **Hypothesis:** the useful shape is rule-level probabilities feeding code-defined
thresholds, not Jev's verdict field; the verdict channel is what failed there.

### junior (+3 worktrees) — chat-first junior counsel
The only surface a lawyer ever sees: chat-first junior counsel for Indian legal practice, litigation first
(D38). Every question a lawyer types has to become an answer, a clarification, or a refusal. **Jev:** marginal
to yes — the routing decision ("answer now / ask / escalate / out of scope") is a `choice` with a known set.
**Hypothesis:** Jev as the front-door router, with the actual answer still written by a generative model.

### legal-events-core — proprietary extraction engine
Core LLM pipeline, adapters and proprietary prompts for extracting legal events from documents. **Jev:** yes —
event-type classification and extraction verification are exactly Jev's `choice` and `noul` shapes.
**Hypothesis:** Jev as a second-pass verifier on extracted events; a wrong call costs a review, not a filing.

### legal-events-production — production-track extractor
Forked production version of the legal events extraction system, self-described as pre-production at Phase 3.
**Jev:** yes, same shape as the core repo. **Hypothesis:** the same verifier pattern, but this is where the
threshold question actually bites — what probability auto-accepts an event and what goes to a human.

### legal-source-service — legal-source sidecar
Loopback sidecar that Matter Workbench's backend calls to retrieve and serve legal sources. **Jev:** yes —
retrieval candidate selection and "does this source actually support this proposition" are `choice` and `noul`.
**Hypothesis:** Jev as a reranker over retrieved sources, which is the single most externally-evidenced Jev use
case (an independent test reported Jev beating Cohere Rerank 3.5 on p@5 and nDCG@10).

### clerck (+ clerck_ui) — in-house litigation evidence platform
(firmcase-os) Team-facing flow: create matter → ingest client evidence → review timeline and claims → approve
outputs → export court/LiquidText packs. Built "defensibility first": immutable raw evidence blobs,
append-only audit events, traceable derived artifacts, explicit workflow states. **Jev:** yes — and it is the
strongest fit on this list. It already types every **claim record as `quote` / `paraphrase` / `inference`**,
which is a `choice` with a known answer set, and its AI runtime already does **task-tier routing**. It also has
an intake context gate (`dispute_template`, `context_inputs`, `narrative`) run before drafting. **Hypothesis:**
Jev decides claim type and task tier in front of the generative step; a wrong call routes to the reviewer who is
already in the workflow, and the `quote`-vs-`inference` boundary is exactly the fuzzy call a rule cannot hold.

### matter-workbench-v2 (+1 worktree) — local-first legal workbench (v2 line)
A separate clone, not a worktree of `matter-workbench`: a browser talking to a Node server on `127.0.0.1` that
turns a folder of case files into structured, source-backed artifacts — matter creation, document batches,
extraction, a **cited list of dates**, cross-record search, and matter-aware Q&A through the unibox. Built
around deterministic file contracts, stable `FILE-NNNN` ids, CSV logs and JSON records. **Jev:** yes — "does
this cited date actually come from this document" and "is this record worth surfacing" are `noul` and `choice`.
**Hypothesis:** Jev as the fidelity check on generated dates and citations, run before a lawyer sees them; the
repo's own `jev_eval` study already measured this exact shape on 251 rubric units.

### pdf-extraction-eval — PDF→text benchmark harness
Benchmark harness for PDF-to-text extraction on hard archival Indian Supreme Court Reports scans, with a
leaderboard and OCR-quality scoring. **Jev:** yes — "is this extracted text faithful to the page" is `noul`,
and the repo already scores quality. **Hypothesis:** Jev as a semantic quality judge alongside the existing
lexical metrics, to catch the failure mode where text is present but wrong.

### ovisocr2-test — local page-parser test bed
Self-contained, fully reversible test bed for running OvisOCR2, a 0.8B page-level document parser, locally on
Apple Silicon via mlx-vlm. **Jev:** yes, same as above. **Hypothesis:** this is the cheap place to test the
extraction-verifier idea, because the bed is disposable and nothing downstream depends on it.

### stenographer — recordkeeping agent
Documentation-only agent for scoped interview records, transcript batches, provenance and routine verification.
It explicitly exists to reduce the lead agent's recordkeeping load without taking substantive legal judgment.
**Jev:** yes — provenance and routine verification are `noul` questions with a known answer set, and this agent
is already scoped away from substance. **Hypothesis:** Jev handles the routine verification calls so the agent
spends generative tokens only on the parts that need them.

### search_agent_evaluation — "Search Agent Eliminator"
Reproducible, cost-bounded elimination harness that tests deployable web-research configurations against
workflow-specific minimum gates, including GTM research: company discovery, enrichment, qualification and
buying-signals. **Jev:** yes — "is this company qualified" is the canonical decision-model question.
**Hypothesis:** Jev as the qualification gate inside the harness; the harness already has the labelled cases
that a contract would need.

### contacts — domain-to-contacts research
Given a company domain, compares contact-data services against a benchmark implementation. **Jev:** yes —
match/no-match between a domain and a contact is `noul`, and the benchmark supplies ground truth.
**Hypothesis:** Jev as the matcher, with the existing benchmark as the frozen reference.

### testapp — provider-blind conformance harness
Points at any OpenAI-style provider, learns it only from that provider's published docs, and runs a small
conformance suite. **Jev:** marginal — "does this response conform to the documented contract" is `noul`.
**Hypothesis:** probably not worth it, because conformance here is structural and a rule handles it; the
interesting check is behaviour under malformed input, which is not a probability question.

### toy-distill — teacher-supervised fine-tuning lab
Minimal lab where a larger hosted model writes examples for a small open-weight student (Gemma 3 4B).
**Jev:** yes — filtering teacher output for quality is `noul` or a `score`. **Hypothesis:** Jev as the data
filter, but see the warning: filtering generated training data with a model reintroduces the synthetic-data
validity problem documented in `data/SYNTHETIC-DATA-NOTES.md`.

### llm-eval-design — List of Dates evaluation workbench
Local single-user browser app for Run 001 of the List of Dates evaluation. **Jev:** yes — deciding whether a
chronology entry is faithful is the same fidelity question the main eval studied. **Hypothesis:** reuse, don't
invent — the frozen rubric and the retracted conclusions from `data/ka/VALIDITY-ADDENDUM.md` apply here directly.

### mail-memory — local-first Gmail preservation
Standalone local-first service for preserving, synchronizing, indexing and querying Gmail without Hermes
owning the data. **Jev:** yes — per-message triage (matter-relevant? actionable? privileged?) is a repeated
classification with a known set. **Hypothesis:** Jev as the triage classifier at ingest, which is the cheapest
place to stop irrelevant mail from ever reaching the index.

### the-brief — newsletter pipeline
The Brief v4 newsletter pipeline; Hermes is the thin operator for the 07:00 schedule. **Jev:** yes — "include
this item or not, and how important is it" is a `score` with levels. **Hypothesis:** Jev as the item selector,
but only if the selection rubric can be written down, since an unstated rubric is not an answer set.

### hermes — thin operator
Operator around the newsletter schedule; a small codebase with docs and an essay. **Jev:** no, not on its own —
it is a scheduler and operator, not a decision surface. **Hypothesis:** Jev could enter only through the work
Hermes schedules, not through Hermes itself.

### castform-legal — legal-domain model training
Trains legal-domain models for Indian Supreme Court judgments; notes that legaldb holds proprietary training
data, judgments, gold standards and agent traces. **Jev:** yes as a labeller, which is the dangerous version.
**Hypothesis:** using Jev to generate gold standards would make the labels and the evaluator related, which is
preference leakage; Jev is better used as a cross-check against human-written gold, not as a source of it.

### legaldb (+ legaldb_masterline, + legaldb-ui) — Indian case law intelligence
Ingests and searches 35,000+ Indian Supreme Court judgments (1950–2025) with SQLite and FTS5, with a Next.js
frontend. **Jev:** yes — reranking FTS5 results is a `choice` over candidates. **Hypothesis:** Jev as a rerank
stage on top of FTS5, since lexical search cannot tell "mentions the phrase" from "supports the proposition".

### statutes — Indian Central Acts corpus
Structured, searchable corpus of Indian Central Acts with an HTTP API designed to be pinged by other apps,
primarily Matter Workbench. **Jev:** yes, same reranking shape as legaldb. **Hypothesis:** section-level
selection — "which section governs this question" — is a `choice` with a bounded answer set.

### indiak — Indian Kanoon parser
FastAPI service wrapping indiankanoon.org behind a stable JSON contract, scraping-first by design.
**Jev:** marginal — parsing is structural. **Hypothesis:** Jev enters after parsing: deciding whether a scraped
result is the judgment actually being sought, which is not a parsing question.

### matter-briefcase — agent-runtime design docs for the Matter product
Not a running service: a thinking repo holding `AGENTIC_DIRECTIONS.md` plus a follow-up external context scan,
arguing that pi should sit *behind* the app as a bounded backend agent runtime, and **not** inside it as a
visible terminal or an unrestricted coding agent. Its cautions are the substance — disable broad coding tools,
expose only Matter tools, stream app-native progress, persist traces carefully, enforce budgets outside the
prompt, and start with `/agent_summarize_matter` before anything like `/agent_draft_demand_notice`. **Jev:**
yes, and it is the most direct fit in this document — the entire thesis is bounded tools plus approvals plus
traceability, which is the guardrail position TypeSafe itself leads with. **Hypothesis:** mount Jev as the
approval check in front of the bounded tool surface so a proposed action is typed before it executes; read it
against our own result that the *gate* use is refuted (H1), so it would be an advisory signal feeding the
existing approval step, never an automated yes.
*(Checkout removed 2026-09-20 as a dead worktree — dead since 2026-05-21. Preserved in `~/worktree-archive/zips/matter-briefcase.zip`; branch `briefcase` still exists in `~/matter-workbench-react-ui-claude`.)*

---

# Tier B — plausible, but the contract is not obvious

### pi-lab — capability foundry
Standalone research repo for developing, evaluating and improving expertise-dependent agent capabilities,
starting from subject-matter judgment, governed representative data and real professional work. **Jev:** yes —
this is the natural home for a decision-model capability alongside the generative ones. **Hypothesis:** add Jev
as a named capability with its own frozen contract rather than as an implementation detail of another one.

### aks-env (and Mother, + tier1 / seam-hardening / throwaway-validation worktrees) — secret access and AI-spend governance
Local secret access layer solving `.env` sprawl, plus Mother, a governance and access-control plane sitting
between apps/agents and the LLM providers that bill for them. **Jev:** yes, on the Mother side — "should this
call be allowed, and at what tier" is a policy decision. **Hypothesis:** Jev as a guardrail input, but note the
repo's own finding that no threshold auto-cleared more than 25% of work without missing a critical, so it would
add signal rather than replace the rule.

### recorder_agent — agent-discussion chronicler
Keeps agent-discussion chronicles, transcripts, digests and auto-generated digests. **Jev:** marginal — this is
mechanical capture and summarisation, and the substantive verification work lives in `stenographer`, which has
its own entry above. **Hypothesis:** none beyond what `stenographer` carries; the decision content is
provenance verification, not chronicling.

### general_assist_agent — mesh assistance workspace
A general assistance workspace connected to the remote-pi mesh: peer agents may send it coding requests, and its
stated policy is to assist any coding activity that does not breach the sandbox of the repo. **Jev:** no — its
job is *executing* peer requests, and the one boundary it has (the sandbox) is a hard rule, not a judgment.
**Hypothesis:** none; a probabilistic gate in front of a peer request would make the sandbox softer, not more
reliable.

### news_agent — news research agent
Agent with an advisory model document, feedback notes, research and session notes. **Jev:** yes — relevance and
advisory-category assignment are repeated `choice`/`score` decisions. **Hypothesis:** Jev as the relevance gate
before items reach the generative summariser.

### super_advisor_agent — mesh reviewer
Reviewer session on the remote-pi mesh that vets, advises on and critiques other agents' requests and plans
before they become work. **Jev:** yes — "should this plan proceed" is a decision with a small answer set.
**Hypothesis:** Jev as the first-pass triage so the generative reviewer only sees plans that need judgment,
though a bare yes/no here may be too lossy for the actual review.

### agent-mesh — mesh without a Pi session
Runs the remote-pi agent mesh without a Pi session; ships a local message broker that lets coding agents on one
machine talk. **Jev:** no — routing here is address-based and deterministic. **Hypothesis:** none; Jev needs a
judgment, and mesh routing has none.

### firstagent / firstagent-runtime — agent engineering learning repo
A chaptered guide plus a small live-only research brief agent. **Jev:** yes as a teaching example — a
non-generative decision model is a useful contrast to the agent patterns the chapters cover. **Hypothesis:** use
it as a worked example of separating typed decisions from generated text, not as production infrastructure.

### aks-kb — knowledge base
First-principles framing of what problem is actually being solved, derived from evidence left on disk such as
user, memory and product-inventory documents. **Jev:** no. **Hypothesis:** none — this is synthesis and framing,
which is exactly what a decision model cannot do.

### llm-pricing-sot — pricing source of truth
Single source of truth for LLM pricing by model and host. **Jev:** no. **Hypothesis:** none; prices are facts,
and facts belong in code.

### codedb-evaluation / opencode-benchmarks — tool evaluation harnesses
Evaluation harnesses with results and scripts for CodeDB and for opencode. **Jev:** marginal. **Hypothesis:**
neither is a decision problem unless the benchmark's own scoring is made semantic, at which point the concern
from the synthetic-data notes applies.

---

# Tier C — not relevant

These are infrastructure, personal, or generative-only. Listed for completeness, no hypothesis offered.

`terminal_browser` (terminal browser) · `specdrivendev` (spec-driven dev) · `env-key-manager` (key manager) ·
`mail_drive` (Gmail→Drive PoC) · `mail-memory-gog-backup` (encrypted backup) · `pi_sdk_powered` and
`pi_sdk_powered-v3` (Pi SDK apps) · `prime` (small Flask app) · `perfinance` (Firefly III research) ·
`awstest` (Textract pipeline test) · `asset_study_beta` (Index Study Lab scaffold) · `conductor` (workspaces and
archived contexts) · `agents` (single Claude dir) · `extentions` (an Alignment Interview doc) · `firstcut`,
`reviwe_agent`, `openclaw`, `ZCodeProject`, `kbmaker`, `legal_chronical`, `matters-from-update` (empty)

**Empty dirs are worth noting as a category:** several are scaffolds that never received content. They are not
projects and should not be counted when auditing how much work is actually live.

---

# Tier D — personal, not triaged

`mama` holds personal legal correspondence (notices and replies under personal names). `lawzeus-secrets` is a
SOPS secrets store, not a project. `dehradun-schools`,
`Venture_Planning`, `PromptTesting`, `RTE_Prompts`, `Scn Reply`, `sops-practice`, `airtolinux`, `Library`,
`Projects` and the `matters` corpus were not assessed on merit, since they are personal, one-off or documentation.
Flagging rather than guessing.

---

# Conclusion — sweep complete

## Coverage

Every git repo present on the machine was checked against this document, and the gaps found in that check are
closed. **Seven repos were missing from the first cut.** Four of them, in three entries, have been added:
**`clerck`** and **`clerck_ui`** (one entry), **`matter-workbench-v2`**, and **`general_assist_agent`**. Two were
folded into their parents: **`legaldb-ui`** into `legaldb`, **`matter-workbench-react-ui-claude`** into
`matter-workbench`. **`lawzeus-secrets`** was moved to Tier D as a secrets store rather than a project.

Counted: **34 entries** with a what/Jev/hypothesis verdict · **21** named in Tier C · **12** in Tier D.
Separately verified against disk: **39 clones and 13 worktrees present**, and **no repo is missing from this
file**. Groups folded into a single entry (`clerck` + `clerck_ui`, `legaldb` + `legaldb-ui` + `legaldb_masterline`,
`matter-workbench` + `matter-workbench-react-ui-claude`) are named inside their parent entry rather than counted
twice.

**Two corrections to earlier figures, both retracted.** A previous summary in chat said "40 projects with a
hypothesis"; the file contains **34**. An earlier draft of this section said "31 ... = 64 repos", written before
the three missing repos were added and based on the pre-cleanup 132-directory census, which counted worktrees as
projects. Neither figure is supported by the file and neither is repeated.

## What the sweep actually found

1. **The binding constraint is fixtures, not inference.** Four projects already hold the thing Jev needs and
   most lack: a frozen reference. `search_agent_evaluation` has minimum gates, `contacts` has a benchmark,
   `pdf-extraction-eval` has a leaderboard, and the legal repos have labelled corpora. Everywhere else nobody
   has written down the answer set — and without an answer set Jev cannot be called at all.
2. **The two strongest entries were missing until this pass.** `clerck` already types claims as
   `quote`/`paraphrase`/`inference` and already does task-tier routing; `matter-workbench-v2` generates cited
   lists of dates. Both are decision-shaped already, and both were absent from the first cut of this document.
3. **Most of Tier A is thinner than the tier name implies.** A large share of it means "a decision happens
   somewhere in this repo", not "the decision has a contract". Only three entries name a specific question that
   could be frozen tomorrow: `clerck` claim type, `legal-events-core` event type, and `matter-workbench-v2`
   date/citation fidelity.

## What this does not claim

No project was modified. Nothing here was evaluated, contracted or run. Every "hypothesis" is a hypothesis.
The relevance call is a reading of each README against the five criteria at the top of this document, not a
measurement — and `matter-briefcase` is the proof: the first cut of this file said "needs a read before a
hypothesis would be honest" and left it blank, which was the correct thing to do rather than invent one.

---

## The one thing this survey suggests

**Four projects already have the thing Jev needs and most projects lack: a frozen reference.** 
`search_agent_evaluation` has minimum gates, `contacts` has a benchmark, `pdf-extraction-eval` has a
leaderboard, and `pdf-extraction-eval` and the legal repos have labelled corpora. Everywhere else the blocker
is not model access, it is that nobody has written down the answer set — and without an answer set Jev cannot
be called at all. So the constraint on this whole list is fixture work, not inference.

*(Kept for the record. The full conclusion is above, following Tier D.)*

## Caveats

- Descriptions come from each repo's own README or top-level files. No project was run, built or read in depth.
- "Jev relevant?" is a reading of the README against the five criteria above, not a measurement.
- Worktrees were collapsed: as of 2026-09-20 the `matter-workbench` line has 13 worktrees and `junior` has 3,
  down from 16 and 15 after a cleanup of dead checkouts. They are branches of two projects, not dozens.
- Groups listed under one heading (`legaldb` + `legaldb-ui`, `clerck` + `clerck_ui`) share a verdict; splitting
  them would not change it, since the UI holds no decision the API does not.
- Costs, latency, and accuracy are unaddressed here by design. Any of these would need its own frozen contract
  before it meant anything.
