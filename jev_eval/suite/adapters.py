"""Model adapters. Every adapter makes exactly ONE outbound request per call and returns the Decisions payload:
    {"model": <returned build>, "provider": ..., "answers": {<question>: {...typed answer...}}, "usage": {...}}
or raises AdapterError. Retrying is the runner's decision, and the runner never retries.

openrouter_decisions   OpenRouter Decisions API (jev_client.Jev with max_retries=1; verified one attempt by test).
local_decisions_http   any local server speaking the same request/response contract (see local_server.py).
"""

from __future__ import annotations

import json
import time
import urllib.error
import urllib.request
from pathlib import Path

from jev_eval import jev_client as jc

REGISTRY = Path(__file__).with_name("models.json")


class AdapterError(RuntimeError):
    pass


def load_registry() -> dict:
    return {k: v for k, v in json.loads(REGISTRY.read_text(encoding="utf-8")).items() if not k.startswith("_")}


class OpenRouterDecisions:
    def __init__(self, spec: dict):
        self.spec = spec
        self.client = jc.Jev(max_retries=1)  # one attempt; failures are recorded by the runner, not retried

    def decide(self, state: str, questions: dict) -> dict:
        try:
            return self.client.evaluate(state, questions, model=self.spec["request_model"], user="jev-eval-suite",
                                        provider=self.spec.get("provider_routing"))
        except jc.JevError as e:
            raise AdapterError(str(e)) from e


class LocalDecisionsHTTP:
    def __init__(self, spec: dict):
        self.spec = spec
        self.endpoint = spec["endpoint"]

    def decide(self, state: str, questions: dict) -> dict:
        body = json.dumps({"model": self.spec["request_model"], "state": state, "questions": questions}).encode()
        req = urllib.request.Request(self.endpoint, data=body, method="POST", headers={"Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=600) as r:
                return json.loads(r.read())
        except urllib.error.HTTPError as e:
            detail = e.read().decode(errors="replace")[:400]
            e.close()
            raise AdapterError(f"HTTP {e.code}: {detail}") from e
        except Exception as e:  # transport, timeout, bad JSON
            raise AdapterError(f"{type(e).__name__}: {e}") from e


ADAPTERS = {"openrouter_decisions": OpenRouterDecisions, "local_decisions_http": LocalDecisionsHTTP}


def make(model_id: str, registry: dict | None = None):
    reg = registry or load_registry()
    if model_id not in reg:
        raise KeyError(f"unknown model {model_id!r}; registered: {sorted(reg)}")
    spec = reg[model_id]
    return ADAPTERS[spec["adapter"]](spec), spec


def timed(fn, *a):
    t0 = time.time()
    out = fn(*a)
    return out, round(time.time() - t0, 4)
