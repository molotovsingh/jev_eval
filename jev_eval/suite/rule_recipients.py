"""rule-recipient-check v1: a deterministic CT-K1 check, implemented exactly as data/rules/RECIPIENT-RULE-CONTRACT.md.

Deterministic, offline, no provider call. Exposed as a suite backend so the rule is scored by the same scorer on the same
units as the models:

    python3 -m jev_eval.suite.local_server --backend jev_eval.suite.rule_recipients:decide \
        --model-name rule-recipient-check --build rule-recipient-check-v1 --port 8766

The function ignores the requirement text, and answers every question the case-timeline fixture asks.
"""

from __future__ import annotations

import re

TO_CC = re.compile(r"^\s*(to|cc)\s*:", re.I)
LABEL = re.compile(r"^\s*(to|cc|from|subject|sent|date)\s*:", re.I)
EMAIL = re.compile(r"[\w.+-]+@[\w.-]+\.\w+")
CAP_RUN = re.compile(r"\b[A-Z][A-Za-z'’.-]*(?:\s+[A-Z][A-Za-z'’.-]*)*")
ROLE_WORDS = {"to", "cc", "from", "subject", "sent", "date"}
SPLIT_GEN = re.compile(r"^GENERATED RECORD", re.M)


def _split(state: str) -> tuple[str, str]:
    m = SPLIT_GEN.search(state)
    return (state[: m.start()], state[m.end():]) if m else (state, "")


def recipient_identifiers(source: str) -> list[str]:
    """Email addresses and capitalised name runs from To:/Cc: header blocks (contract steps 2-3)."""
    out: list[str] = []
    lines = source.splitlines()
    i = 0
    while i < len(lines):
        if TO_CC.match(lines[i]):
            block, rest = [], lines[i].split(":", 1)[1]
            while not rest.strip() and i + 1 < len(lines) and not LABEL.match(lines[i + 1]):
                i += 1
                rest = lines[i]
            block.append(rest if rest.strip() else "")
            text = " ".join(block)
            for em in EMAIL.findall(text):
                out.append(em)
            for run in CAP_RUN.findall(text):
                if run.strip().lower() not in ROLE_WORDS and not EMAIL.search(run):
                    out.append(run.strip())
        i += 1
    seen, uniq = set(), []
    for x in out:
        k = x.lower()
        if k not in seen:
            seen.add(k)
            uniq.append(x)
    return uniq


def _mentioned(identifier: str, generated: str) -> bool:
    """Contract step 4: email match, or a distinctive word match, or all-but-last word for a multi-word run."""
    g = generated.lower()
    if EMAIL.search(identifier):
        return identifier.lower() in g
    words = [w for w in re.findall(r"[a-z]+", identifier.lower()) if len(w) >= 4]
    if not words:
        return True                                   # too short to match on: do not flag on it
    return any(re.search(rf"\b{re.escape(w)}\b", g) for w in words)


def decide(state: str, questions: dict) -> dict:
    """One unit -> typed answers. Same shape whether or not the state carries requirement text."""
    source, generated = _split(state)
    flagged = bool(re.search(r"^\[G\d+\] statement:", generated, re.M))
    ids = recipient_identifiers(source)
    missing = [x for x in ids if not _mentioned(x, generated)]
    critical = flagged and bool(missing)
    out = {}
    for name, q in questions.items():
        t = q.get("type")
        if name == "actor_relationship_loss":
            out[name] = {"type": "noul", "noul": 1.0 if critical else 0.0}
        elif name in ("meaning_status_error", "temporal_fabrication"):
            out[name] = {"type": "noul", "noul": 0.0}
        elif name == "verdict":
            out[name] = {"type": "choice", "choice": "critical" if critical else "noncritical",
                         "probabilities": {"critical": 1.0 if critical else 0.0,
                                           "noncritical": 0.0 if critical else 1.0,
                                           "limitation": 0.0, "unresolved": 0.0}, "confidence": 1.0}
        elif name == "credit":
            # the fixture's credit question is an ordered 3-level rubric: index 0/1/2 -> 0 / 0.5 / 1
            # the fixture's credit scale is the 0-2 legend index (full credit = 2), matching what the models return
            levels = {str(i): (1.0 if (i == 2 and not critical) else 1.0 if (i == 1 and critical) else 0.0) for i in range(3)}
            score = 1.0 if critical else 2.0
            out[name] = {"type": "score", "score": score, "legend": {str(i): c for i, c in enumerate(q.get("criteria", []))},
                         "probabilities": levels, "confidence": 1.0}
        else:
            out[name] = {"type": t or "noul", "noul": 0.0}
    return out
