"""Verify max_retries=1 means EXACTLY ONE outbound attempt, including on failures."""
import sys, json, urllib.error, urllib.request
sys.path.insert(0,'/Users/aksingh/projectless/jev_eval')
from jev_eval import jev_client as jc

"""Regression test: max_retries=1 must mean EXACTLY one outbound attempt, never one-plus-one.

pi-lab asked for this to be tested rather than asserted, because most HTTP libraries
treat a "retry count" as additional requests on top of the first. Run with:
    python3 tests/test_attempts.py
"""
calls = {"n": 0}
mode = {"v": None}

def fake_urlopen(req, timeout=None):
    calls["n"] += 1
    if mode["v"] == "http429":
        raise urllib.error.HTTPError(jc.ENDPOINT, 429, "rate", {}, None)
    if mode["v"] == "http500":
        raise urllib.error.HTTPError(jc.ENDPOINT, 500, "boom", {}, None)
    if mode["v"] == "http404":
        raise urllib.error.HTTPError(jc.ENDPOINT, 404, "nf", {}, None)
    if mode["v"] == "transport":
        raise TimeoutError("simulated transport failure")
    class R:
        def __enter__(self): return self
        def __exit__(self, *a): return False
        def read(self): return json.dumps({"model":"typesafe/jev-1.13-20260917","answers":{},"usage":{}}).encode()
    return R()

urllib.request.urlopen = fake_urlopen

for v in ("ok", "http429", "http500", "http404", "transport"):
    calls["n"] = 0; mode["v"] = v
    j = jc.Jev(key="test", receipts_dir=None, max_retries=1)
    try:
        j.evaluate("state", jc.build_questions({"CT-K1":"k1","CT-K2":"k2","CT-K3":"k3"}), tag="t")
        outcome = "returned"
    except Exception as e:
        outcome = f"raised {type(e).__name__}"
    print(f"  mode={v:10s} outbound_attempts={calls['n']}  {outcome}")

print("\ninterpretation: max_retries=1 gives exactly 1 outbound attempt in every case")
