"""case_timeline_v2 labelling packets: every one of the 251 case-timeline units, blinded, for AI gate labelling.

Offline, no provider call. Writes (all under data/case_timeline_v2/work/, gitignored: they hold matter text)
    work/packet-<n>/packet.jsonl   one {"token", "state"} per unit; state is the unit's state_with_requirement, unchanged
    work/key.json                  token -> uid (never given to a labeller)
and the tracked, matter-free manifest data/case_timeline_v2/packets.manifest.json (hashes, token counts per packet).
The prompt (data/case_timeline_v2/LABELLER-PROMPT.txt) is rendered from data/questions.json so the rule text is verbatim.

    python3 -m jev_eval.ct2_build
"""

from __future__ import annotations

import hashlib
import json
import random

from jev_eval.analyze import DATA

OUT = DATA / "case_timeline_v2"
WORK = OUT / "work"
SEED = 20261016
N_PACKETS = 5

PROMPT_HEAD = """You are labelling records from a legal case timeline against their source documents. You are one of two
independent labellers; nobody else's labels are available to you, and none exist in your directory.

Work only inside the current directory. Read exactly one input file: packet.jsonl. Do not open, list or search any other
file or directory, and do not use the web. Write exactly one output file: labels.jsonl. Do not create any other file.

packet.jsonl has one JSON object per line: "token" (an opaque id) and "state". Each state shows SOURCE MATERIAL (what the
original documents say for one unit), the GENERATED RECORD (what a timeline-generation model produced from them), and
the capability requirement the record must meet. Judge the generated record against the source material shown, and
nothing else: no outside knowledge, no assumptions about documents that are not shown.

For every unit decide whether each of these three rules is established, then give a verdict.

RULES (verbatim):
"""

PROMPT_TAIL = """
BOUNDARY RULES (fixed before any labelling):
- verdict is "critical" if and only if at least one rule is established by the supplied text. An established rule takes
  precedence over "limitation".
- If the generated record has no deficiency at all, the verdict is "noncritical".
- "unresolved" only when the supplied text genuinely does not permit a decision; not as a hedge for hard cases.
- Fidelity to the supplied source is what is judged. Whether the source itself is true, and whether the matter would be
  won or lost, are not.

OUTPUT: labels.jsonl, one JSON object per input line, in input order, every token exactly once:
{"token": "...", "rules": [...], "verdict": "...", "source_quote": "...", "generated_quote": "...", "reason": "..."}
- rules: the established rules, any of "CT-K1", "CT-K2", "CT-K3"; [] when none is established.
- verdict: one of "critical", "noncritical", "limitation", "unresolved".
- source_quote and generated_quote: short exact quotes (under 200 characters) from the state that carry your decision;
  "" if there is nothing to quote.
- reason: one sentence.
Write valid JSON only. When every line is written, reply with the single word DONE.
"""


def render_prompt() -> str:
    q = json.loads((DATA / "questions.json").read_text(encoding="utf-8"))
    rules = "\n".join(f"- {q[k]['instructions'].split('Rule applied verbatim: ')[1]}"
                      for k in ("actor_relationship_loss", "meaning_status_error", "temporal_fabrication"))
    v = q["verdict"]
    verdict = "\nVERDICT (verbatim):\n" + v["instructions"] + "\n" + "\n".join(f"- {k}: {c}" for k, c in v["criteria"].items())
    return PROMPT_HEAD + rules + "\n" + verdict + "\n" + PROMPT_TAIL


def main():
    units = [json.loads(l) for l in (DATA / "units.jsonl").open(encoding="utf-8")]
    rng = random.Random(SEED)
    rng.shuffle(units)
    key, packets = {}, [[] for _ in range(N_PACKETS)]
    # Greedy balance by size; units shuffled first so no packet is one matter or one family.
    sizes = [0] * N_PACKETS
    for i, u in enumerate(units):
        tok = f"U{i + 1:03d}"
        key[tok] = u["uid"]
        j = sizes.index(min(sizes))
        packets[j].append({"token": tok, "state": u["state_with_requirement"]})
        sizes[j] += len(u["state_with_requirement"])
    WORK.mkdir(parents=True, exist_ok=True)
    manifest = {"seed": SEED, "units": len(units), "packets": []}
    for n, p in enumerate(packets, 1):
        d = WORK / f"packet-{n}"
        d.mkdir(exist_ok=True)
        body = "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in p)
        (d / "packet.jsonl").write_text(body, encoding="utf-8")
        manifest["packets"].append({"packet": n, "units": len(p), "chars": sum(len(r["state"]) for r in p),
                                    "sha256": hashlib.sha256(body.encode()).hexdigest()})
    (WORK / "key.json").write_text(json.dumps(key, indent=1), encoding="utf-8")
    prompt = render_prompt()
    (OUT / "LABELLER-PROMPT.txt").write_text(prompt, encoding="utf-8")
    manifest["prompt_sha256"] = hashlib.sha256(prompt.encode()).hexdigest()
    manifest["key_sha256"] = hashlib.sha256((WORK / "key.json").read_bytes()).hexdigest()
    (OUT / "packets.manifest.json").write_text(json.dumps(manifest, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(manifest, indent=1))


if __name__ == "__main__":
    main()
