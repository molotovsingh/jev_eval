"""Serve a local decision model behind the Decisions contract, so the suite can run it like any remote model.

    python3 -m jev_eval.suite.local_server --backend constant --model-name local/constant-0.5 --port 8765
    python3 -m jev_eval.suite.local_server --backend mypkg.mymodule:decide --model-name local/my-model@<weights-sha>

Contract (what the suite's local_decisions_http adapter sends and expects):
  POST /v1/decisions   {"model": str, "state": str, "questions": {name: {"type": "noul"|"choice"|"score", ...}}}
  200                  {"model": <build string>, "provider": "local", "answers": {name: <typed answer>},
                        "usage": {"input_tokens": int|null, "cost": 0}}
  typed answers        noul   {"type": "noul", "noul": p}                               p in [0, 1]
                       choice {"type": "choice", "choice": key, "probabilities": {key: p}, "confidence": p}
                       score  {"type": "score", "score": expected level, "legend": {level: text},
                               "probabilities": {level: p}, "confidence": p}
  The build string should identify the weights (e.g. include a weights sha) so a run can pin it.

A backend is a callable decide(state: str, questions: dict) -> dict[name, typed answer]. The "constant" backend answers
0.5 / uniform for everything: it is a reference implementation and a trivial-model baseline, not a model.
"""

from __future__ import annotations

import argparse
import importlib
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer


def constant(state: str, questions: dict) -> dict:
    out = {}
    for name, q in questions.items():
        if q["type"] == "noul":
            out[name] = {"type": "noul", "noul": 0.5}
        elif q["type"] == "choice":
            keys = list(q["criteria"])
            p = 1 / len(keys)
            out[name] = {"type": "choice", "choice": keys[0], "probabilities": {k: p for k in keys}, "confidence": p}
        else:
            levels = list(range(len(q["criteria"])))
            p = 1 / len(levels)
            out[name] = {"type": "score", "score": sum(levels) / len(levels), "confidence": p,
                         "legend": {str(i): c for i, c in enumerate(q["criteria"])}, "probabilities": {str(i): p for i in levels}}
    return out


def load_backend(spec: str):
    if spec == "constant":
        return constant
    mod, fn = spec.split(":")
    return getattr(importlib.import_module(mod), fn)


def make_server(backend, model_name: str, host: str = "127.0.0.1", port: int = 8765) -> ThreadingHTTPServer:
    class Handler(BaseHTTPRequestHandler):
        def do_POST(self):
            if self.path != "/v1/decisions":
                self.send_error(404); return
            try:
                body = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))))
                answers = backend(body["state"], body["questions"])
                payload = {"model": model_name, "provider": "local", "answers": answers,
                           "usage": {"input_tokens": None, "cost": 0}}
                data, code = json.dumps(payload).encode(), 200
            except Exception as e:  # report backend failures as HTTP 500 so the runner records them
                data, code = json.dumps({"error": f"{type(e).__name__}: {e}"}).encode(), 500
            self.send_response(code)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

        def log_message(self, *a):
            pass

    return ThreadingHTTPServer((host, port), Handler)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--backend", default="constant")
    ap.add_argument("--model-name", required=True)
    ap.add_argument("--host", default="127.0.0.1")
    ap.add_argument("--port", type=int, default=8765)
    a = ap.parse_args()
    srv = make_server(load_backend(a.backend), a.model_name, a.host, a.port)
    print(f"serving {a.model_name} on http://{a.host}:{a.port}/v1/decisions", flush=True)
    srv.serve_forever()


if __name__ == "__main__":
    main()
