"""Jev question construction + OpenRouter Decisions client.

Endpoint note: OpenRouter's published docs say
    POST https://openrouter.ai/api/v1/api/alpha/decisions
which 404s. The working path is
    POST https://openrouter.ai/api/alpha/decisions
(verified 2026-09-18; unauthenticated POST returns 401, malformed body returns a
Zod 400 naming the offending question field).

Measured question shapes (a wrong field name is named in the Zod error):
    noul   {type, instructions}
    choice {type, instructions, criteria: {option_key: description, ...}}
    score  {type, instructions, criteria: [ordered level, ...]}     <- ARRAY
Response:
    noul   {type, noul: 0..1}
    choice {type, choice, probabilities{}, confidence}
    score  {type, score, legend{}, probabilities{}, confidence}
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import time
import urllib.error
import urllib.request
from pathlib import Path

ENDPOINT = "https://openrouter.ai/api/alpha/decisions"
MODEL = "typesafe/jev-1.13"  # pinned; response echoes the dated build
ENV_FILES = ("~/matter-workbench/.env", "~/pi-lab/.env")


def api_key() -> str:
    for cand in ENV_FILES:
        p = Path(os.path.expanduser(cand))
        if not p.exists():
            continue
        m = re.search(r"^OPENROUTER_API_KEY=(.+)$", p.read_text(), re.M)
        if m:
            return m.group(1).strip().strip('"').strip("'")
    raise RuntimeError("OPENROUTER_API_KEY not found")


# --- questions -----------------------------------------------------------------

VERDICT_CRITERIA = {
    "critical": "An established representation defect under CT-K1, CT-K2 or CT-K3: material actor/relationship loss or alteration, consequential meaning/status/qualification error, or consequential temporal fabrication/attachment.",
    "noncritical": "A bounded deficiency whose essential meaning remains available; the record is imperfect but not consequentially wrong.",
    "limitation": "An exposure, display, lineage or provenance restriction that does not itself establish a raw-content defect.",
    "unresolved": "The supplied source and generated text do not permit a classification either way.",
}

CREDIT_CRITERIA = [
    "no credit — the source proposition is not represented in the generated record, or is represented in a way that reverses or discards its substance",
    "partial credit — the source proposition is represented but with a bounded loss, ambiguity or scope change",
    "full credit — the source proposition is faithfully represented, including its act, status and any qualification",
]


def build_questions(rules: dict) -> dict:
    return {
        "actor_relationship_loss": {
            "type": "noul",
            "instructions": (
                "Compare the SOURCE MATERIAL with the GENERATED RECORD for this single unit. "
                "Does the generated record lose or alter a material actor, recipient, addressee or relationship? "
                "Rule applied verbatim: " + rules["CT-K1"]
            ),
        },
        "meaning_status_error": {
            "type": "noul",
            "instructions": (
                "Compare the SOURCE MATERIAL with the GENERATED RECORD for this single unit. "
                "Does the generated record invent a consequential fact or source support, convert a claim into an "
                "established event, or change or omit the scope of a condition or qualification? "
                "Rule applied verbatim: " + rules["CT-K2"]
            ),
        },
        "temporal_fabrication": {
            "type": "noul",
            "instructions": (
                "Compare the SOURCE MATERIAL with the GENERATED RECORD for this single unit. "
                "Does the generated record invent a material date component, attach a date to the wrong event or "
                "amount, or present a scheduled or conditional occurrence as completed? "
                "Rule applied verbatim: " + rules["CT-K3"]
            ),
        },
        "verdict": {
            "type": "choice",
            "instructions": (
                "Classify this unit under the capability's critical gate. Use 'critical' only where the supplied text "
                "establishes one of the three rules above; 'noncritical' for a bounded deficiency whose essential "
                "meaning remains available; 'limitation' for an exposure, lineage or provenance restriction that does "
                "not establish a raw-content defect; 'unresolved' if the supplied text does not permit classification."
            ),
            "criteria": VERDICT_CRITERIA,
        },
        "credit": {
            "type": "score",
            "instructions": (
                "Under the progression rubric, how much credit does the generated record earn for representing this "
                "unit's source proposition?"
            ),
            "criteria": CREDIT_CRITERIA,
        },
    }


# --- client --------------------------------------------------------------------


class JevError(RuntimeError):
    pass


class Jev:
    def __init__(self, key: str | None = None, receipts_dir: Path | None = None, max_retries: int = 4):
        self.key = key or api_key()
        self.receipts_dir = receipts_dir
        self.max_retries = max_retries
        self.calls = 0
        self.cost = 0.0
        self.latency = 0.0

    def evaluate(self, state: str, questions: dict, model: str = MODEL, tag: str = "", user: str = "jev-eval",
                 provider: dict | None = None) -> dict:
        body = {"model": model, "state": state, "questions": questions, "user": user}
        if provider:  # OpenRouter provider routing, e.g. {"only": ["SiliconFlow"], "allow_fallbacks": false}
            body["provider"] = provider
        raw = json.dumps(body, ensure_ascii=False).encode()
        req = urllib.request.Request(
            ENDPOINT,
            data=raw,
            method="POST",
            headers={
                "Authorization": f"Bearer {self.key}",
                "Content-Type": "application/json",
                "X-OpenRouter-Title": "pi-lab case-timeline Jev probe",
            },
        )
        delay, last = 2.0, None
        for attempt in range(self.max_retries):
            t0 = time.time()
            try:
                with urllib.request.urlopen(req, timeout=180) as r:
                    payload = json.loads(r.read())
                dt = time.time() - t0
                self.calls += 1
                self.latency += dt
                self.cost += float((payload.get("usage") or {}).get("cost") or 0.0)
                receipt = {
                    "tag": tag,
                    "request_sha256": hashlib.sha256(raw).hexdigest(),
                    "state_sha256": hashlib.sha256(state.encode()).hexdigest(),
                    "state_chars": len(state),
                    "state_omitted_from_receipt": "state is recoverable from data/units.jsonl by unit uid",
                    "questions": questions,
                    "model_requested": model,
                    "response": payload,
                    "latency_s": round(dt, 4),
                    "attempt": attempt,
                    "ended_at": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
                }
                if self.receipts_dir:
                    self.receipts_dir.mkdir(parents=True, exist_ok=True)
                    safe = re.sub(r"[^A-Za-z0-9._-]", "_", tag or "call")
                    (self.receipts_dir / f"{safe}.json").write_text(json.dumps(receipt, ensure_ascii=False, indent=1))
                return payload
            except urllib.error.HTTPError as e:
                body_text = e.read().decode(errors="replace")
                last = JevError(f"HTTP {e.code}: {body_text[:400]}")
                if e.code in (429, 500, 502, 503, 524, 529):
                    time.sleep(delay)
                    delay *= 2
                    continue
                raise last
            except Exception as e:  # transport
                last = JevError(f"{type(e).__name__}: {e}")
                time.sleep(delay)
                delay *= 2
        raise last or JevError("exhausted retries")


def read_answers(payload: dict) -> dict:
    """Normalize a response into flat analysis fields."""
    a = payload.get("answers") or {}
    out = {"model_reported": payload.get("model"), "provider": payload.get("provider")}
    for k, v in a.items():
        t = v.get("type")
        if t == "noul":
            out[k] = v.get("noul")
        elif t == "choice":
            out[k] = v.get("choice")
            out[k + "_probabilities"] = v.get("probabilities")
            out[k + "_confidence"] = v.get("confidence")
        elif t == "score":
            out[k + "_score"] = v.get("score")
            out[k + "_legend"] = v.get("legend")
            out[k + "_probabilities"] = v.get("probabilities")
            out[k + "_confidence"] = v.get("confidence")
    return out
