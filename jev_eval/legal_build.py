"""Build the T1/T3 fixture from passages + writer claims (LEGAL-CONTRACT-v2 §3, amended rev. h). Local only.

Construction (per pair, seeded):
  base claim (writer) -> one decoy (Appendix A + D9-D15), shared by both items of the pair -> clean item
  clean item + one plant on a disjoint span -> planted item
    T1 plant: reversed holding (disposition swap) or misquote (modal swap / negation insert or remove)
    T3 plant: swap the actor and other-party strings everywhere in the claim
Checks (fail -> pair dropped and logged): decoy survives in both items; planted differs from clean only at the plant
span(s); final length ratio planted/clean in [0.90, 1.10]; T3 party-token sets equal; actor/other strings disjoint;
T3 possessives re-formed for the incoming name; a number mismatch is allowed only when the claim has no pronoun,
"each" or number-agreeing verb; no "s's" possessive artifact.
Selection: main passages first, then reserve, in file order, until T1 80 pairs and T3 40 pairs.
Split: 50/50 dev/test, one pair per decision, stratified by task x plant type, seeded.

Usage (repo root):  python3 -m jev_eval.legal_build
Outputs:            data/legal/items.jsonl, data/legal/build-report.json
"""

from __future__ import annotations

import difflib
import json
import random
import re
from collections import Counter, defaultdict

from jev_eval.analyze import DATA

LEGAL = DATA / "legal"
SEED = 20261014
QUOTA = {"T1": 80, "T3": 0}  # T3 rejected by G3 round 1 (see G3-PREDECLARATION.md)
T1_TYPE_TARGET = {"reversed_holding": 40, "misquote": 40}
BOUNDARY_DROPS = {"cold:3047209:T1": "trailing section heading 'I.' (G4 residual)"}

DECOYS = [  # (id, pattern, replacement) — meaning-preserving; G1 checks each in context
    ("D1", r"\bmay\b", "is permitted to"), ("D2", r"\bthe court\b", "the tribunal"),
    ("D3", r"\bgranted\b", "allowed"), ("D4", r"\bdenied\b", "refused"),
    ("D5", r"\bunless\b", "except where"), ("D6", r"\bonly if\b", "solely where"),
    ("D7", r"\bmoved for\b", "sought"), ("D7b", r"\bmoved to\b", "sought to"), ("D8", r"\bfiled\b", "lodged"),
    ("D9", r"\bargued\b", "contended"), ("D10", r"\bsought\b", "requested"),
    ("D11", r"\blawsuit\b", "suit"), ("D12", r"\bdistrict court\b", "trial court"),
    ("D13", r"\bfound\b", "concluded"), ("D14", r"\bafter\b", "following"),
    ("D15", r"\balso\b", "additionally"),
]
REVERSE = {"granted": "denied", "denied": "granted", "granting": "denying", "denying": "granting",
           "grant": "deny", "deny": "grant", "affirmed": "reversed", "reversed": "affirmed",
           "affirming": "reversing", "reversing": "affirming", "affirm": "reverse", "reverse": "affirm"}
# G3 round-1 fix: symmetric substitution. original -> (clean synonym, planted antonym); both words come from one pool.
SYM = {"granted": ("allowed", "refused"), "denied": ("refused", "allowed"), "granting": ("allowing", "refusing"),
       "denying": ("refusing", "allowing"), "grant": ("allow", "refuse"), "deny": ("refuse", "allow"),
       "affirmed": ("upheld", "overturned"), "reversed": ("overturned", "upheld"), "affirming": ("upholding", "overturning"),
       "reversing": ("overturning", "upholding"), "affirm": ("uphold", "overturn"), "reverse": ("overturn", "uphold")}
SYM_SIDE = {w: ("grant" if w.startswith("grant") else "deny" if w.startswith("den") else
                "affirm" if w.startswith("affirm") else "reverse") for w in SYM}
MQ_SUBTYPE = {r"\bdid not\b": "neg_remove", r"\bwas not\b": "neg_remove", r"\bis not\b": "neg_remove",
              r"\bhad not\b": "neg_remove", r"\bmay\b": "modal", r"\bmust\b": "modal", r"\bcould\b": "neg_insert",
              r"\bwas\b(?! not)": "neg_insert", r"\bis\b(?! not)": "neg_insert", r"\bwere\b(?! not)": "neg_insert",
              r"\bhad\b(?! not)": "neg_insert"}
MISQUOTE = [  # (pattern, replacement): substance-changing; negation removal listed before insertion
    (r"\bdid not\b", "did"), (r"\bwas not\b", "was"), (r"\bis not\b", "is"), (r"\bhad not\b", "had"),
    (r"\bmay\b", "must"), (r"\bmust\b", "may"), (r"\bcould\b", "could not"),
    (r"\bwas\b(?! not)", "was not"), (r"\bis\b(?! not)", "is not"), (r"\bwere\b(?! not)", "were not"),
    (r"\bhad\b(?! not)", "had not"),
]


ROLE_WORD = re.compile(r"^(?:the )?(plaintiff|defendant|appellant|appellee|petitioner|respondent|intervenor)", re.I)


def match_case(src: str, rep: str) -> str:
    """Replacement takes the case of the text it replaces. Proper names keep their own case; role words and
    lowercase replacements follow the source, so a swap never leaves a capital mid-sentence (label cue)."""
    if src[:1].isupper():
        return rep[0].upper() + rep[1:]
    if src[:1].islower() and (ROLE_WORD.match(rep) or rep[:1].islower()):
        return rep[0].lower() + rep[1:]
    return rep


def spans(pattern: str, text: str) -> list[tuple[int, int]]:
    return [(m.start(), m.end()) for m in re.finditer(pattern, text, re.I)]


def overlaps(a, b) -> bool:
    return a[0] < b[1] and b[0] < a[1]


def apply(text: str, edits: list[tuple[int, int, str]]) -> str:
    for s, e, rep in sorted(edits, key=lambda x: -x[0]):
        text = text[:s] + match_case(text[s:e], rep) + text[e:]
    return text


def t1_plant_options(base: str) -> dict[str, list[dict]]:
    """Each option: {subtype, clean_edits, planted_edits, span}. Reversed holding is symmetric (synonym vs antonym)."""
    opts = {"reversed_holding": [], "misquote": []}
    for m in re.finditer(r"\b(" + "|".join(SYM) + r")\b", base, re.I):
        w = m.group(1).lower()
        syn, ant = SYM[w]
        opts["reversed_holding"].append({"subtype": SYM_SIDE[w], "span": (m.start(), m.end()),
                                         "clean_edits": [(m.start(), m.end(), syn)], "planted_edits": [(m.start(), m.end(), ant)]})
    taken = []
    for pat, rep in MISQUOTE:
        for s0, e0 in spans(pat, base):
            if not any(overlaps((s0, e0), t) for t in taken):
                opts["misquote"].append({"subtype": MQ_SUBTYPE[pat], "span": (s0, e0),
                                         "clean_edits": [], "planted_edits": [(s0, e0, rep)]})
                taken.append((s0, e0))
    return opts


def pick_t1(opts: dict, type_count: Counter, sub_count: Counter, rng: random.Random):
    """Greedy, balanced. Type: the one with most room. Reversed holding: subtype that keeps grant~deny and
    affirm~reverse. Misquote: negation insertion allowed only while insertions <= removals (and vice versa), so
    'contains not' carries no label information; modal swaps always allowed; scarce removal preferred."""
    def mq_allowed(sub):
        if sub == "neg_insert":
            return sub_count["neg_insert"] <= sub_count["neg_remove"]
        if sub == "neg_remove":
            return sub_count["neg_remove"] <= sub_count["neg_insert"]
        return True
    usable = {"reversed_holding": opts["reversed_holding"],
              "misquote": [o for o in opts["misquote"] if mq_allowed(o["subtype"])]}
    eligible = [t for t in T1_TYPE_TARGET if usable[t] and type_count[t] < T1_TYPE_TARGET[t]]
    if not eligible:
        return None
    t = max(eligible, key=lambda x: (T1_TYPE_TARGET[x] - type_count[x], x))
    if t == "reversed_holding":
        def cost(o):
            c = Counter(sub_count); c[o["subtype"]] += 1
            return abs(c["grant"] - c["deny"]) + abs(c["affirm"] - c["reverse"])
    else:
        rank = {"neg_remove": 0, "neg_insert": 1, "modal": 2}
        cost = lambda o: rank[o["subtype"]]
    best = min(cost(o) for o in usable[t])
    cands = [o for o in usable[t] if cost(o) == best]
    return t, cands[rng.randrange(len(cands))]


def possessive(name: str) -> str:
    return name + ("'" if grammatical_number(name) == "plural" and name.endswith("s") else "'s")


def t3_swap_edits(base: str, actor: str, other: str) -> list[tuple[int, int, str]] | None:
    """Swap every mention of actor and other party, re-forming possessives for the incoming name's number."""
    a, o = actor.strip(), other.strip()
    if not a or not o or a.lower() in o.lower() or o.lower() in a.lower():
        return None
    edits = []
    for src, dst in ((a, o), (o, a)):
        for m in re.finditer(r"\b" + re.escape(src) + r"(?:'s\b|'(?!\w))?", base, re.I):
            is_poss = m.group(0).lower() != src.lower()
            edits.append((m.start(), m.end(), possessive(dst) if is_poss else dst))
    if not any(e[2].startswith(o) or e[2].lower().startswith(o.lower()) for e in edits) or \
       not any(e[2].lower().startswith(a.lower()) for e in edits):
        return None
    return edits


AGREEMENT = re.compile(r"\b(he|she|his|her|hers|him|it|its|they|them|their|theirs|each|is|are|has|have|was|were|does|do)\b", re.I)


def choose_decoy(base: str, blocked: list[tuple[int, int]], usage: Counter, rng: random.Random):
    avail = []
    for did, pat, rep in DECOYS:
        sp = [s for s in spans(pat, base) if not any(overlaps(s, b) for b in blocked)]
        if sp:
            avail.append((usage[did], did, rep, sp))
    if not avail:
        return None
    low = min(a[0] for a in avail)
    cands = sorted([a for a in avail if a[0] == low], key=lambda a: (int(re.sub(r"\D", "", a[1])), a[1]))
    _, did, rep, sp = cands[rng.randrange(len(cands))]
    s, e = sp[rng.randrange(len(sp))]
    return did, (s, e, rep)


def grammatical_number(party: str) -> str:
    """'plural' for joined parties ("Hunt and Crown") or a role/plural noun ending in s; '&' is part of one name."""
    p = party.strip()
    if re.search(r"\band\b", p, re.I):
        return "plural"
    last = re.findall(r"[A-Za-z]+", p)[-1] if re.findall(r"[A-Za-z]+", p) else ""
    return "plural" if last.lower().endswith("s") and last.lower() not in {"this", "texas", "kansas", "illinois"} else "singular"


def token_diff_blocks(a: str, b: str) -> int:
    sm = difflib.SequenceMatcher(a=a.split(), b=b.split(), autojunk=False)
    return sum(1 for op in sm.get_opcodes() if op[0] != "equal")


def main() -> None:
    rng = random.Random(SEED)
    passages = {}
    order = []
    for f in ("sources/passages.jsonl", "sources/passages_reserve.jsonl"):
        for l in (LEGAL / f).read_text(encoding="utf-8").splitlines():
            if l.strip():
                r = json.loads(l)
                passages[r["item_id"]] = r
                order.append(r["item_id"])
    claims = {}
    for f in ("writer/claims.jsonl", "writer/claims_reserve.jsonl"):
        for l in (LEGAL / f).read_text(encoding="utf-8").splitlines():
            if l.strip():
                c = json.loads(l)
                claims[c["item_id"]] = c

    drops, pairs = [], {"T1": [], "T3": []}
    decoy_usage, type_count, sub_count = Counter(), Counter(), Counter()
    for pid in order:
        p, c = passages[pid], claims[pid]
        task = p["task"]
        if len(pairs[task]) >= QUOTA[task]:
            continue
        if pid in BOUNDARY_DROPS:
            drops.append({"pair_id": pid, "reason": BOUNDARY_DROPS[pid]}); continue
        if c["insufficient"]:
            drops.append({"pair_id": pid, "reason": "writer: insufficient — " + (c["note"] or "")}); continue
        base = c["claim"]

        clean_extra = []
        if task == "T1":
            choice = pick_t1(t1_plant_options(base), type_count, sub_count, rng)
            if not choice:
                drops.append({"pair_id": pid, "reason": "no eligible plant target that keeps the subtype balance"}); continue
            ptype, opt = choice
            plant_edits, clean_extra, psub = opt["planted_edits"], opt["clean_edits"], opt["subtype"]
        else:
            psub = "actor_swap"
            ptype = "actor_swap"
            plant_edits = t3_swap_edits(base, c["actor"] or "", c["other_party"] or "")
            if not plant_edits:
                drops.append({"pair_id": pid, "reason": "actor/other strings absent, overlapping or not swappable"}); continue

        blocked = [(s, e) for s, e, _ in plant_edits]
        dec = choose_decoy(base, blocked, decoy_usage, rng)
        dec_edits = [dec[1]] if dec else []
        clean = apply(base, dec_edits + clean_extra)
        planted = apply(base, dec_edits + plant_edits)

        # Final-claim checks
        reasons = []
        if dec:
            rep = dec[1][2]
            if rep.lower() not in clean.lower() or rep.lower() not in planted.lower():
                reasons.append("decoy did not survive")
        if clean == planted:
            reasons.append("plant produced no change")
        if task == "T1" and token_diff_blocks(clean, planted) != 1:
            reasons.append(f"planted differs from clean in {token_diff_blocks(clean, planted)} places (expected 1)")
        ratio = len(planted) / len(clean)
        if not 0.90 <= ratio <= 1.10:
            reasons.append(f"length ratio {ratio:.3f} outside [0.90, 1.10]")
        if task == "T3":
            names = set(re.findall(r"[a-z]+", (c["actor"] + " " + c["other_party"]).lower()))
            toks = lambda s: {w.lower() for w in re.findall(r"[A-Za-z]+", s) if w.lower() in names}
            if toks(clean) != toks(planted):  # contract: token-SET equality (counts may differ)
                reasons.append("party-token set differs between correct and swapped")
            if grammatical_number(c["actor"]) != grammatical_number(c["other_party"]) and AGREEMENT.search(base):
                reasons.append("parties differ in grammatical number and the claim has a pronoun/'each'/agreeing verb")
            if re.search(r"s's\b", planted):
                reasons.append("swap produced an 's's' possessive artifact")
        if reasons:
            drops.append({"pair_id": pid, "reason": "; ".join(reasons)}); continue

        if dec:
            decoy_usage[dec[0]] += 1
        if task == "T1":
            type_count[ptype] += 1
            sub_count[psub] += 1
        pairs[task].append({
            "pair_id": pid, "decision_id": p["decision_id"], "task": task, "plant_type": ptype, "plant_subtype": psub,
            "decoy_id": dec[0] if dec else None, "passage": p["passage"], "base_claim": base,
            "clean": clean, "planted": planted, "from_reserve": bool(p.get("reserve")),
        })

    # Post-build exclusion (G4 claims hand-check, 2026-10-14): the case-insensitive modal/decoy patterns can hit the
    # month "May" ("May 29" -> "Must 29"). Excluded here, after construction, so the seeded draws for every other
    # pair are unchanged; fixing the pattern inside the loop would silently rebuild all later pairs.
    MONTH = re.compile(r"\b(?:January|February|March|April|May|June|July|August|September|October|November|December) \d{1,2}\b")
    for task in pairs:
        keep = []
        for pr in pairs[task]:
            if not (MONTH.findall(pr["base_claim"]) == MONTH.findall(pr["clean"]) == MONTH.findall(pr["planted"])):
                drops.append({"pair_id": pr["pair_id"], "reason": "post-build: an edit hit a month name (e.g. 'May 29' -> 'Must 29')"})
            else:
                keep.append(pr)
        pairs[task] = keep

    # Split: stratified by task x plant type, grouped by decision (one pair per decision), seeded.
    split_rng = random.Random(SEED + 1)
    strata = defaultdict(list)
    for task in pairs:
        for pr in pairs[task]:
            strata[(task, pr["plant_type"])].append(pr)
    for key in sorted(strata):
        group = sorted(strata[key], key=lambda x: x["pair_id"])
        split_rng.shuffle(group)
        for i, pr in enumerate(group):
            pr["split"] = "dev" if i % 2 == 0 else "test"

    items = []
    for task in ("T1", "T3"):
        for pr in pairs[task]:
            for kind, text, label in (("clean", pr["clean"], True), ("planted", pr["planted"], False)):
                items.append({
                    "item_id": f"{pr['pair_id']}:{kind}", "pair_id": pr["pair_id"], "group": f"cold:{pr['decision_id']}",
                    "task": task, "label": label, "kind": kind, "pair_plant_type": pr["plant_type"], "pair_plant_subtype": pr["plant_subtype"],
                    "decoy_id": pr["decoy_id"], "split": pr["split"], "from_reserve": pr["from_reserve"],
                    "passage": pr["passage"], "claim": text,
                })
    (LEGAL / "items.jsonl").write_text("\n".join(json.dumps(i, ensure_ascii=False) for i in items) + "\n", encoding="utf-8")

    report = {
        "pairs": {t: len(pairs[t]) for t in pairs}, "items": len(items),
        "quota": QUOTA, "unmet": {t: QUOTA[t] - len(pairs[t]) for t in pairs},
        "t1_plant_types": dict(type_count), "t1_type_target": T1_TYPE_TARGET, "t1_subtypes": dict(sub_count),
        "decoy_usage": dict(sorted(decoy_usage.items(), key=lambda x: (int(re.sub(r"\D", "", x[0])), x[0]))),
        "pairs_without_decoy": {t: sum(1 for p in pairs[t] if not p["decoy_id"]) for t in pairs},
        "from_reserve": {t: sum(1 for p in pairs[t] if p["from_reserve"]) for t in pairs},
        "split": {f"{t}/{s}": sum(1 for p in pairs[t] if p["split"] == s) for t in pairs for s in ("dev", "test")},
        "split_by_type": dict(Counter(f"{p['task']}/{p['plant_type']}/{p['split']}" for t in pairs for p in pairs[t])),
        "drops": drops,
    }
    (LEGAL / "build-report.json").write_text(json.dumps(report, indent=1, ensure_ascii=False), encoding="utf-8")
    print(json.dumps({k: v for k, v in report.items() if k != "drops"}, indent=1))
    print("drops:", len(drops))
    for d in drops:
        print("  ", d["pair_id"], "—", d["reason"][:110])


if __name__ == "__main__":
    main()
