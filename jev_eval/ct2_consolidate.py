"""case_timeline_v2: validate both labellers' outputs, form consensus labels, run the predeclared validity controls.

Mechanical, per data/case_timeline_v2/CONTRACT.md. Offline, no provider call.
Reads   ~/.local/share/jev_eval/ct2/{sonnet,gpt}/packet-<n>/labels.jsonl and data/case_timeline_v2/work/key.json
Copies  both labellers' raw outputs to data/case_timeline_v2/work/outputs/ (gitignored: they quote matter text)
Writes  (tracked, matter-free)
    data/case_timeline_v2/labelling.anon.jsonl   uid, each labeller's verdict and rules, consensus status
    data/case_timeline_v2/labels.v2.anon.jsonl   the v2 gate labels in labels.anon.jsonl's schema (credit copied from v1)
    data/case_timeline_v2/consolidation.json     validity, agreement, kappa, controls, per-family counts, HOLD/PASS

    python3 -m jev_eval.ct2_consolidate
"""

from __future__ import annotations

import json
import shutil
from collections import Counter
from pathlib import Path

from jev_eval.analyze import DATA

OUT = DATA / "case_timeline_v2"
SRC = Path.home() / ".local/share/jev_eval/ct2"
ROLES = {"writer": "sonnet", "reviewer": "gpt"}
VERDICTS = {"critical", "noncritical", "limitation", "unresolved"}
RULES = {"CT-K1", "CT-K2", "CT-K3"}
N_PACKETS = 5


def read_role(role_dir: str, key: dict) -> tuple[dict, dict]:
    """token-keyed valid labels for one labeller, and a count of every way a line or token failed validity."""
    got, bad = {}, Counter()
    dest = OUT / "work" / "outputs" / role_dir
    dest.mkdir(parents=True, exist_ok=True)
    for n in range(1, N_PACKETS + 1):
        f = SRC / role_dir / f"packet-{n}" / "labels.jsonl"
        if not f.exists():
            bad["missing_packet_output"] += 1
            continue
        shutil.copyfile(f, dest / f"packet-{n}.labels.jsonl")
        for line in f.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            try:
                r = json.loads(line)
            except json.JSONDecodeError:
                bad["invalid_json"] += 1
                continue
            tok, v, rules = r.get("token"), r.get("verdict"), r.get("rules")
            if tok not in key:
                bad["unknown_token"] += 1
            elif tok in got:
                bad["duplicate_token"] += 1
                got[tok] = None  # a token labelled twice counts as no label
            elif v not in VERDICTS or not isinstance(rules, list) or not set(rules) <= RULES:
                bad["invalid_value"] += 1
            elif (v == "critical") != bool(rules):
                bad["critical_iff_rules_violated"] += 1
            else:
                got[tok] = {"verdict": v, "rules": sorted(set(rules))}
    got = {k: v for k, v in got.items() if v is not None}
    bad["tokens_without_valid_label"] = len(key) - len(got)
    return got, dict(bad)


def kappa(pairs: list[tuple[bool, bool]]) -> float | None:
    n = len(pairs)
    if not n:
        return None
    po = sum(a == b for a, b in pairs) / n
    pa, pb = sum(a for a, _ in pairs) / n, sum(b for _, b in pairs) / n
    pe = pa * pb + (1 - pa) * (1 - pb)
    return None if pe == 1 else round((po - pe) / (1 - pe), 4)


def main():
    key = json.loads((OUT / "work" / "key.json").read_text(encoding="utf-8"))
    labs, validity = {}, {}
    for role, d in ROLES.items():
        labs[role], validity[role] = read_role(d, key)

    v1 = {r["uid"]: r for r in map(json.loads, (DATA / "labels.anon.jsonl").open(encoding="utf-8"))}
    original = {u: r["recorded_classification"] for u, r in v1.items()
                if r.get("recorded_classification") and (r.get("entry") or "").startswith("unit/")}

    rows, both = [], []
    for tok, uid in sorted(key.items(), key=lambda kv: kv[1]):
        w, r = labs["writer"].get(tok), labs["reviewer"].get(tok)
        status = "missing" if not (w and r) else "consensus" if w["verdict"] == r["verdict"] else "contested"
        if w and r:
            both.append((uid, w, r))
        rows.append({"uid": uid, "family": uid.split(":")[1], "writer": w, "reviewer": r, "status": status,
                     "consensus_verdict": w["verdict"] if status == "consensus" else None,
                     "original_v1_label": original.get(uid)})

    cons = {r["uid"]: r["consensus_verdict"] for r in rows if r["status"] == "consensus"}
    orig_crit = [u for u, c in original.items() if c == "critical"]
    orig_non = [u for u, c in original.items() if c != "critical"]
    k = kappa([(w["verdict"] == "critical", r["verdict"] == "critical") for _, w, r in both])
    controls = {
        "a_original_criticals_reproduced": {"value": sum(cons.get(u) == "critical" for u in orig_crit), "of": len(orig_crit), "need_at_least": 5},
        "b_original_noncriticals_called_critical": {"value": sum(cons.get(u) == "critical" for u in orig_non), "of": len(orig_non), "need_at_most": 2},
        "c_writer_reviewer_kappa_critical_vs_not": {"value": k, "of": len(both), "need_at_least": 0.60},
    }
    ok = (controls["a_original_criticals_reproduced"]["value"] >= 5
          and controls["b_original_noncriticals_called_critical"]["value"] <= 2
          and k is not None and k >= 0.60)

    fam = {}
    for r in rows:
        f = fam.setdefault(r["family"], Counter())
        f["units"] += 1
        f[r["status"]] += 1
        if r["consensus_verdict"]:
            f["consensus_" + r["consensus_verdict"]] += 1
    summary = {
        "contract": "data/case_timeline_v2/CONTRACT.md",
        "decision": "PASS: v2 labels may be used to rescore" if ok else "HOLD: a validity control failed; do not rescore as headline",
        "controls": controls,
        "validity": validity,
        "status_counts": dict(Counter(r["status"] for r in rows)),
        "consensus_verdicts": dict(Counter(cons.values())),
        "four_way_agreement": round(sum(w["verdict"] == r["verdict"] for _, w, r in both) / len(both), 4) if both else None,
        "per_family": {f: dict(c) for f, c in sorted(fam.items())},
        "original_20_vs_consensus": dict(Counter(f"{original[u]}->{cons.get(u, 'contested/missing')}" for u in original)),
    }

    (OUT / "labelling.anon.jsonl").write_text("".join(json.dumps(r, sort_keys=True) + "\n" for r in rows), encoding="utf-8")
    v2 = []
    for r in rows:
        base = v1.get(r["uid"], {})
        v2.append({"uid": r["uid"], "recorded_credit": base.get("recorded_credit"),
                   "recorded_review_status": "v2_ai_consensus" if r["consensus_verdict"] else f"v2_{r['status']}",
                   "recorded_classification": r["consensus_verdict"], "recorded_rule": None,
                   "entry": "unit/v2-consensus" if r["consensus_verdict"] else None, "linked_unit": None, "linked_uid": None})
    (OUT / "labels.v2.anon.jsonl").write_text("".join(json.dumps(r) + "\n" for r in v2), encoding="utf-8")
    (OUT / "consolidation.json").write_text(json.dumps(summary, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main()
