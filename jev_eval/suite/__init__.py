"""Stable evaluation suite: frozen fixtures x registered models -> manifest-locked runs -> versioned scorecards.

    python3 -m jev_eval.suite list
    python3 -m jev_eval.suite run     --fixture legal_t1_v1 --model pplx-decider-v1.1-27b --mode main [--pilot]
    python3 -m jev_eval.suite score   --fixture legal_t1_v1 [--model ID] [--mode main]
    python3 -m jev_eval.suite compare --fixture legal_t1_v1 --mode main
    python3 -m jev_eval.suite verify

See jev_eval/suite/README.md for the fixture, model-registry and local-model contracts.
"""
