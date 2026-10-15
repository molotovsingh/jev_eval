const task = `
You are designing an exploratory evaluation protocol. DESIGN ONLY - make no provider calls.

CONTEXT TO READ FIRST (all local, read-only):
- /Users/aksingh/projectless/jev_eval/AGENTS.md  (BINDING evaluation-discipline rules; your design must comply)
- /Users/aksingh/projectless/jev_eval/data/pareto/PARETO-REPORT.md  (the JevBench Pareto analysis this extends)
- /Users/aksingh/projectless/jev_eval/data/pareto/openrouter-decisions-roster.json  (models confirmed callable on OpenRouter's decisions namespace)
- /Users/aksingh/projectless/jev_eval/data/pareto/USE-CASE-SPECIFICITY.md  (where decision models apply in MWB/Pi Lab/Junior/Matter Desk)
- /Users/aksingh/projectless/jev_eval/jev_eval/jev_client.py  (request/response contract for the decisions endpoint)
- /Users/aksingh/matter-workbench/docs/model-routing.md  (MWB task profiles, tiers, fail-closed policy)
- /Users/aksingh/projectless/jev_eval/data/REPORT.md  (existing case-timeline study; method and limits)

OBJECTIVE: design a small, bounded, RECEIPTED live probe that measures, on IDENTICAL MWB-shaped decision items,
across the OpenRouter-reachable decision models: (a) accuracy, (b) probability calibration, (c) end-to-end latency,
(d) cost per 1,000 decisions. This is a gap-filler, not a benchmark.

HARD CONSTRAINTS:
- The JevBench sealed items are NOT available; design a small purpose-authored, hand-checkable item set instead,
  with a frozen contract before dispatch.
- The decisions endpoint takes ONE request per decision; no batching. State a hard request cap and a hard USD cap.
  Each call writes a receipt with request sha256, response, usage and latency.
- The roster is data/pareto/openrouter-decisions-roster.json; models differ in accepted request shapes and echoes.
  OpenAI's Decisions layout differs; the general-LLM rows are out of scope.
- Use only synthetic or public item text - no private matter content (AGENTS 10). No provider call in this task.

SPECIFY CONCRETELY:
1. Predeclared objective; what it will and will NOT establish (AGENTS 6: observed result / plausible explanation /
   what evidence would distinguish).
2. Item set: count, task mix (noul source-support, choice routing, score rubric), gold-label production and review,
   hashing/freeze rule before any call, and an honest power statement.
3. Exact question construction per type and a malformed-body validation step before the batch.
4. Identical-prompt discipline; controls: option-order randomisation, requirement-text on/off arm, repeats for
   self-consistency, one observation per item, cluster bootstrap by item.
5. Metrics with stated direction: accuracy + chance-corrected; ECE and Brier with binning and a noise-floor
   reference; AUC with cluster bootstrap; latency p50/p95; cost per 1,000 from usage.cost x tokens. Keep
   discrimination, calibration, ordinal error and threshold utility distinct.
6. Budget and stop rules: hard request cap, hard USD cap, per-model cap, retry/backoff, failed vs refusal.
7. Receipts/provenance: exact fields, path, sha256s, requested-vs-returned model, attempts, cost; resumability.
8. Exclusions: which roster models cannot be compared on the same items and why.
9. Predeclared analysis plan, including the arbitration rule when two models tie inside the interval.
10. Risks specific to the decisions API (429 bursts, long-item refusals, shape drift, option-order sensitivity,
    non-determinism) and a mitigation for each.

Deliver a markdown design document. End with an explicit list of decisions the human owner must approve before
any dispatch. Be adversarial about the study's own power and label quality. Specify, do not write, code.
`;

const results = await runs.all([
  { key: "probe-design", agent: "reviewer", context: "fresh", task },
]);

return results.map((r) => ({
  key: "probe-design",
  status: r && r.status,
  output: r && (r.output || r.text || r.result || JSON.stringify(r)),
}));
