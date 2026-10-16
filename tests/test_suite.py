"""Tests for the stable evaluation suite (jev_eval/suite). Standard library only.

    python3 -m unittest tests.test_suite            # ~1 minute (the case-timeline golden test bootstraps)

Each test guards one contract: fixture hash lock; runner one-attempt / cap / build-pin / resume-lock semantics at the
real HTTP boundary; the local-model contract; the ECE float-binning regression; and reproduction of the numbers
published in data/legal/LEGAL-REPORT.md and data/DECIDER-ARM-CONTRACT.md (computed earlier by independent scripts).
"""

from __future__ import annotations

import json
import tempfile
import threading
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from jev_eval.suite import adapters, fixtures, leaderboard, local_server, rule_recipients, runner, scoring

LEGAL_Q = {"supported": {"type": "noul", "instructions": "Is the claim supported?"}}


class ScriptedServer:
    """A Decisions-contract HTTP server whose n-th response is scripted: ("ok", build) or ("fail", status)."""

    def __init__(self, script):
        self.script, self.hits = list(script), 0
        outer = self

        class H(BaseHTTPRequestHandler):
            def do_POST(self):
                self.rfile.read(int(self.headers.get("Content-Length", 0)))
                kind, arg = outer.script[min(outer.hits, len(outer.script) - 1)]
                outer.hits += 1
                if kind == "fail":
                    body, code = b'{"error": "scripted"}', arg
                else:
                    body, code = json.dumps({"model": arg, "provider": "test", "usage": {"cost": 0},
                                             "answers": {"supported": {"type": "noul", "noul": 0.9}}}).encode(), 200
                self.send_response(code); self.send_header("Content-Length", str(len(body))); self.end_headers()
                self.wfile.write(body)

            def log_message(self, *a):
                pass

        self.srv = ThreadingHTTPServer(("127.0.0.1", 0), H)
        threading.Thread(target=self.srv.serve_forever, daemon=True).start()
        self.url = f"http://127.0.0.1:{self.srv.server_address[1]}/v1/decisions"

    def close(self):
        self.srv.shutdown()
        self.srv.server_close()


class RunnerContract(unittest.TestCase):
    """Runner semantics against a real local HTTP endpoint, on a 2-item temporary fixture (2 repeats -> 4 jobs)."""

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        items = self.tmp / "items.jsonl"
        items.write_text("".join(json.dumps({"item_id": f"x{i}", "passage": "P", "claim": "C"}) + "\n" for i in range(2)))
        qf = self.tmp / "q.json"
        qf.write_text(json.dumps(LEGAL_Q))
        self.fx = fixtures.Fixture(id="legal_test_tmp", description="test", modes={"main": fixtures.Mode("main", 2, "")},
                                   files={"items": (items, fixtures.sha256_file(items)), "questions": (qf, fixtures.sha256_file(qf))})
        fixtures.FIXTURES[self.fx.id] = self.fx

    def tearDown(self):
        fixtures.FIXTURES.pop(self.fx.id, None)

    def _run(self, server, model_spec=None, **kw):
        spec = model_spec or {"adapter": "local_decisions_http", "endpoint": server.url, "request_model": "t", "required_build": None}
        return runner.run(self.fx.id, "m", "main", workers=1, root=self.tmp / "runs", registry={"m": spec}, **kw)

    def _lines(self, name):
        p = runner.run_dir(self.fx.id, "m", "main", self.tmp / "runs") / name
        return [json.loads(l) for l in p.read_text().splitlines() if l.strip()]

    def test_failed_request_is_one_attempt_recorded_and_counted(self):
        s = ScriptedServer([("fail", 500), ("ok", "b1")])
        try:
            out = self._run(s)
        finally:
            s.close()
        self.assertEqual(s.hits, 4)  # 4 jobs, 4 outbound requests: the failure was not retried
        self.assertEqual((out["ok"], out["failed"], out["ledger_requests"]), (3, 1, 4))
        receipts = list((runner.run_dir(self.fx.id, "m", "main", self.tmp / "runs") / "receipts").glob("*.json"))
        self.assertEqual(len(receipts), 4)
        self.assertEqual(sum(1 for r in self._lines("results.jsonl") if not r["ok"]), 1)

    def test_request_cap_is_exact(self):
        s = ScriptedServer([("ok", "b1")])
        try:
            out = self._run(s, request_cap=2)
        finally:
            s.close()
        self.assertEqual(s.hits, 2)
        self.assertEqual(out["skipped"], 2)

    def test_build_change_stops_dispatch(self):
        s = ScriptedServer([("ok", "b1"), ("ok", "b2"), ("ok", "b2"), ("ok", "b2")])
        try:
            out = self._run(s)
        finally:
            s.close()
        self.assertEqual(s.hits, 2)  # pinned to b1 by the first success; b2 stopped the run
        self.assertEqual(out["pinned_build"], "b1")
        self.assertTrue(any("b2" in r for r in out["stopped"]))

    def test_local_weights_mismatch_refuses_before_any_request(self):
        weights = self.tmp / "w.gguf"
        weights.write_bytes(b"weights v2")
        s = ScriptedServer([("ok", "b1")])
        spec = {"adapter": "local_decisions_http", "endpoint": s.url, "request_model": "t", "required_build": None,
                "weights_file": str(weights), "weights_sha256": fixtures.hashlib.sha256(b"weights v1").hexdigest()}
        try:
            with self.assertRaises(runner.RunRefused):
                self._run(s, model_spec=spec)
        finally:
            s.close()
        self.assertEqual(s.hits, 0)

    def test_resume_with_changed_model_spec_is_refused(self):
        s = ScriptedServer([("ok", "b1")])
        try:
            self._run(s, request_cap=1)
            changed = {"adapter": "local_decisions_http", "endpoint": s.url, "request_model": "other", "required_build": None}
            with self.assertRaises(runner.RunRefused):
                self._run(s, model_spec=changed)
        finally:
            s.close()


class FixtureLock(unittest.TestCase):
    def test_changed_fixture_file_is_refused(self):
        tmp = Path(tempfile.mkdtemp())
        f = tmp / "items.jsonl"
        f.write_text('{"item_id": "a"}\n')
        fx = fixtures.Fixture(id="legal_lock_tmp", description="", modes={}, files={"items": (f, fixtures.sha256_file(f))})
        fx.verify()
        f.write_text('{"item_id": "b"}\n')
        with self.assertRaises(fixtures.FixtureIntegrityError):
            fx.verify()


class LocalModelContract(unittest.TestCase):
    def test_reference_server_answers_every_question_type_validly(self):
        srv = local_server.make_server(local_server.constant, "local/constant", port=0)
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        try:
            adapter = adapters.LocalDecisionsHTTP({"endpoint": f"http://127.0.0.1:{srv.server_address[1]}/v1/decisions",
                                                   "request_model": "local/constant"})
            questions = fixtures.get("case_timeline_v1").questions()  # 3 noul + choice + score
            payload = adapter.decide("state", questions)
        finally:
            srv.shutdown()
            srv.server_close()
        self.assertIsNone(runner.validate(payload, questions))
        self.assertEqual(payload["model"], "local/constant")


class EceRegression(unittest.TestCase):
    def test_mean_of_exactly_point_eight_bins_in_top_bin(self):
        # 0.7999999999999999 is how sum/len represents a mean of exactly 0.8; it must share 0.8's bin. With two items
        # in one bin ECE is |0.8 - 0.5| = 0.3; split across two bins (the old bug) it would be 0.5.
        self.assertAlmostEqual(scoring._ece([0.7999999999999999, 0.8], [0.0, 1.0]), 0.3)


class GateRule(unittest.TestCase):
    def test_frozen_gate_rule_cases(self):
        # The DECIDER-ARM-CONTRACT rule, case by case. A Drex-shaped row (3/7, agreement above Jev's) must qualify:
        # a batch note once missed exactly that case.
        rule = leaderboard.gate_rule
        self.assertTrue(rule(0.80, [0.70, 0.90], 0, 0.50).startswith("candidate"))   # interval clears 0.65
        self.assertEqual(rule(0.75, [0.55, 0.90], 2, 0.50), "no")                    # Decider: 2/7 only equals Jev
        self.assertTrue(rule(0.60, [0.40, 0.80], 3, 0.50).startswith("candidate"))   # Drex: 3/7, no agreement loss
        self.assertEqual(rule(0.40, [0.20, 0.60], 3, 0.50), "no")                    # Jev 1.14: 3/7, agreement loss
        self.assertEqual(rule(0.65, [0.45, 0.85], 3, None), "no")                    # no reference run: cannot claim


class PublishedNumbers(unittest.TestCase):
    """Scorer output vs numbers published from the original (independent) analysis scripts."""

    def card(self, fixture, model, mode):
        return scoring.scorecard(fixture, model, mode)["metrics"]

    def test_legal_t1(self):
        expected = {  # LEGAL-REPORT.md and its ARMS-v1 / ARMS-v2 addenda, test half
            ("jev-1.13", "main"): (0.9917, 0.8906, 25, 0),
            ("scaledown-classify-1", "main"): (0.9536, 0.8281, 21, 0),
            ("pplx-decider-v1.1-27b", "main"): (0.9932, 0.9062, 26, 0),
            ("jev-1.13", "claim_only"): (0.5483, 0.5, 32, 32),
            ("pplx-decider-v1.1-27b", "claim_only"): (0.4004, 0.5, 32, 32),
        }
        for (model, mode), (a, acc, caught, fa) in expected.items():
            h = self.card("legal_t1_v1", model, mode)["headline_test"]
            with self.subTest(model=model, mode=mode):
                self.assertEqual((h["auc_unsupported"], h["all_item_accuracy"], h["unsupported_caught"],
                                  h["supported_wrongly_flagged"]), (a, acc, caught, fa))

    def test_legal_paired_point_differences(self):
        # ARMS-v2: Jev minus Decider, test half. Intervals are the suite's own (seeded) definition, so only the point
        # differences are pinned to the published values.
        got = {r["metric"]: r["diff"] for r in scoring.paired("legal_t1_v1", "main", "jev-1.13", "pplx-decider-v1.1-27b")["results"]}
        self.assertEqual(got, {"AUC": -0.0015, "accuracy": -0.0156})

    def test_case_timeline(self):
        expected = {  # DECIDER-ARM-CONTRACT.md results table (B_req ECE as corrected there)
            ("jev-1.13", "req"): (0.5, "2/7", 0.6454, 0.0807),
            ("pplx-decider-v1.1-27b", "req"): (0.75, "2/7", 0.8446, 0.0081),
        }
        for (model, mode), (gate, recall, credit, ece) in expected.items():
            h = self.card("case_timeline_v1", model, mode)["headline"]
            with self.subTest(model=model, mode=mode):
                self.assertEqual((h["gate_agreement"], h["critical_recall"], h["credit_exact"], h["credit_ece"]),
                                 (gate, recall, credit, ece))


class RecipientRule(unittest.TestCase):
    """rule-recipient-check v1 against its frozen contract: recipient parse and the mention test. Offline, no model."""

    STATE = """CASE RECORD UNDER REVIEW — x / relationship_qualifier_preservation / unit A01

SOURCE MATERIAL (what the original documents say for this unit):
[S] FILE-0001 p1.b1: "From: Mohit Sirohi
To: surbhinavale@indiafilings.com
Cc: KAVITHA K; Naveen; Mohit"

GENERATED RECORD (what the timeline-generation model produced):
[G1] statement: Mohit stated that he had attached the rent agreement.
     attribution: Mohit Sirohi
"""

    def test_flags_a_dropped_recipient(self):
        # To/Cc list three recipients; the generated statement mentions none of them -> critical, CT-K1 only.
        out = rule_recipients.decide(self.STATE, {"verdict": {"type": "choice", "criteria": ["critical", "noncritical"]},
                                                  "actor_relationship_loss": {"type": "noul"},
                                                  "meaning_status_error": {"type": "noul"},
                                                  "temporal_fabrication": {"type": "noul"},
                                                  "credit": {"type": "score", "criteria": ["a", "b", "c"]}})
        self.assertEqual(out["verdict"]["choice"], "critical")
        self.assertEqual(out["actor_relationship_loss"]["noul"], 1.0)
        self.assertEqual(out["meaning_status_error"]["noul"], 0.0)      # the rule asserts no CT-K2 defect
        self.assertEqual(out["temporal_fabrication"]["noul"], 0.0)
        self.assertEqual(out["credit"]["score"], 1.0)                   # partial credit on the fixture's 0-2 scale

    def test_mentions_in_the_generated_record_clear_it(self):
        # same source, but the generated record names the Cc recipients (and echoes the To address) -> not critical,
        # full credit (2.0 on the fixture's scale)
        state = self.STATE.replace("Mohit stated that he had attached the rent agreement.",
                                   "Mohit emailed surbhinavale@indiafilings.com with Kavitha and Naveen copied "
                                   "about the rent agreement.")
        out = rule_recipients.decide(state, {"verdict": {"type": "choice", "criteria": ["critical", "noncritical"]},
                                             "credit": {"type": "score", "criteria": ["a", "b", "c"]}})
        self.assertEqual(out["verdict"]["choice"], "noncritical")
        self.assertEqual(out["credit"]["score"], 2.0)

    def test_lookalikes_are_not_recipients(self):
        # real shapes from the corpus that must not be parsed as recipients: a billing line, a generic salutation, a
        # bare greeting, and quoted instruction text. None of these alone may flag a unit.
        cases = ["[S] FILE-0001 p1.b1: \"Bill To: Some Customer, 12 Market Road\"",
                 "[S] FILE-0001 p1.b1: \"Dear Client,\"",
                 "[S] FILE-0001 p1.b1: \"Hi,\"",
                 "[S] FILE-0001 p1.b1: \"Please send the documents to the registry.\""]
        for line in cases:
            state = (line + "\n\nGENERATED RECORD (what the timeline-generation model produced):\n"
                     "[G1] statement: Mohit stated that he had attached the rent agreement.\n")
            out = rule_recipients.decide(state, {"verdict": {"type": "choice", "criteria": ["critical", "noncritical"]}})
            self.assertEqual(out["verdict"]["choice"], "noncritical", line)

    def test_salutation_and_mention_shapes_are_out_of_scope_in_v1(self):
        # E01-shaped ("Dear A and B") and E07-shaped ("Hello @A and @B") source lines carry real recipients that this
        # frozen version does not parse. Pinned as the known coverage limit; extending it is a new version.
        for line in ("[S] FILE-0001 p1.b1: \"Dear Surbhi and Kavita,\"",
                     "[S] FILE-0001 p1.b1: \"Hello @Sumit Suresh Joshi and @KAVITHA K\""):
            state = (line + "\n\nGENERATED RECORD (what the timeline-generation model produced):\n"
                     "[G1] statement: Mohit stated that he had attached the rent agreement.\n")
            self.assertEqual(rule_recipients.recipient_identifiers(state), [], line)

    def test_identifiers_too_short_to_match_do_not_flag(self):
        # contract step 4: a recipient with no word of 4+ characters cannot be matched on, so it is not evidence of a
        # dropped recipient. "Cc: Al Bo" must not flag on its own.
        state = ("[S] FILE-0001 p1.b1: \"From: Mohit Sirohi\nCc: Al Bo and J K\"\n\n"
                 "GENERATED RECORD (what the timeline-generation model produced):\n"
                 "[G1] statement: Mohit stated that he had attached the rent agreement.\n")
        ids = rule_recipients.recipient_identifiers(state)
        self.assertTrue(ids, "expected the short names to be parsed as identifiers")
        out = rule_recipients.decide(state, {"verdict": {"type": "choice", "criteria": ["critical", "noncritical"]}})
        self.assertEqual(out["verdict"]["choice"], "noncritical")

    def test_a_dropped_name_alone_fires(self):
        # the email address is echoed but the Cc'd person is not named anywhere -> still critical. Without this case
        # the name-matching branch of the rule would be untestable (an email miss alone already fires).
        state = """SOURCE MATERIAL (what the original documents say for this unit):
[S] FILE-0001 p1.b1: "From: Mohit Sirohi
To: surbhinavale@indiafilings.com
Cc: KAVITHA K"

GENERATED RECORD (what the timeline-generation model produced):
[G1] statement: Mohit emailed surbhinavale@indiafilings.com about the rent agreement.
"""
        out = rule_recipients.decide(state, {"verdict": {"type": "choice", "criteria": ["critical", "noncritical"]}})
        self.assertEqual(out["verdict"]["choice"], "critical")

    def test_an_email_identifier_requires_the_address_itself(self):
        # contract step 4: for an identifier that is an email address, the address must appear. A display name that
        # the header does not contain does not clear it. Pinned so this is not silently loosened later.
        for generated in ("[G1] statement: Mohit emailed Surbhi about the rent agreement.",
                          "[G1] statement: Kavitha Kannan was copied on the email about the rent agreement."):
            state = ("""SOURCE MATERIAL (what the original documents say for this unit):
[S] FILE-0001 p1.b1: "From: Mohit Sirohi
To: kavitha.kannan@indiafilings.com
"

GENERATED RECORD (what the timeline-generation model produced):
""" + generated + "\n")
            out = rule_recipients.decide(state, {"verdict": {"type": "choice", "criteria": ["critical", "noncritical"]}})
            self.assertEqual(out["verdict"]["choice"], "critical", generated)

    def test_prose_recipients_are_out_of_scope(self):
        # E01-shaped: recipients appear only in prose ("Dear X and Y"), no To:/Cc: header. The frozen rule does not
        # parse that, so it must NOT fire. This pins the known coverage limit rather than hiding it.
        state = """SOURCE MATERIAL (what the original documents say for this unit):
[S] FILE-0001 p1.b1: "On Thu, Apr 10, 2025 at 4:05 PM Mohit Sirohi <m@example.com> wrote:
Dear Surbhi and Kavita,"

GENERATED RECORD (what the timeline-generation model produced):
[G1] statement: Mohit stated that he had attached the rent agreement.
"""
        self.assertEqual(rule_recipients.recipient_identifiers(state), [])
        out = rule_recipients.decide(state, {"verdict": {"type": "choice", "criteria": ["critical", "noncritical"]}})
        self.assertEqual(out["verdict"]["choice"], "noncritical")

    def test_a_unit_with_no_generated_statements_is_not_flagged(self):
        no_generated = self.STATE.split("GENERATED RECORD")[0] + "GENERATED RECORD\n(none)\n"
        out = rule_recipients.decide(no_generated, {"verdict": {"type": "choice", "criteria": ["critical", "noncritical"]}})
        self.assertEqual(out["verdict"]["choice"], "noncritical")


class GroundingScoring(unittest.TestCase):
    """legal_grounding_v1 item scorer, hand-computed: modal choice over successful repeats, tie-break by mean
    probability, ignored rows, and the metric summaries. Expected values are worked out in the test, not read
    back from the scorer."""

    def test_modal_choice_over_successful_repeats(self):
        # contradicted is the mode (2 of 3), so it wins outright; the lone supported repeat does not.
        rows = [
            {"item_id": "a", "ok": True, "answers": {"grounding": "contradicted", "grounding_probabilities": {}}},
            {"item_id": "a", "ok": True, "answers": {"grounding": "contradicted", "grounding_probabilities": {}}},
            {"item_id": "a", "ok": True, "answers": {"grounding": "supported", "grounding_probabilities": {}}},
        ]
        pred, _, _ = scoring.grounding_item_preds(None, rows)
        self.assertEqual(pred, {"a": "contradicted"})

    def test_tie_goes_to_highest_mean_probability(self):
        # 1 supported, 1 not_established -> tied on count. Mean P(not_established) = (0.25 + 0.75) / 2 = 0.5 beats
        # mean P(supported) = (0.50 + 0.25) / 2 = 0.375, so not_established wins and psup is that 0.375 mean.
        rows = [
            {"item_id": "a", "ok": True, "answers": {"grounding": "supported",
                "grounding_probabilities": {"supported": 0.50, "not_established": 0.25}}},
            {"item_id": "a", "ok": True, "answers": {"grounding": "not_established",
                "grounding_probabilities": {"supported": 0.25, "not_established": 0.75}}},
        ]
        pred, psup, _ = scoring.grounding_item_preds(None, rows)
        self.assertEqual(pred, {"a": "not_established"})
        self.assertEqual(psup, {"a": 0.375})

    def test_failed_and_unknown_choices_are_ignored(self):
        # item a: the failed row and the out-of-vocabulary "maybe" row are dropped, leaving supported. item b has no
        # usable row at all, so it gets no prediction.
        rows = [
            {"item_id": "a", "ok": True, "answers": {"grounding": "supported", "grounding_probabilities": {}}},
            {"item_id": "a", "ok": False, "answers": {"grounding": "contradicted", "grounding_probabilities": {}}},
            {"item_id": "a", "ok": True, "answers": {"grounding": "maybe", "grounding_probabilities": {}}},
            {"item_id": "b", "ok": True, "answers": {"grounding": "maybe", "grounding_probabilities": {}}},
            {"item_id": "b", "ok": False, "answers": {"grounding": "supported", "grounding_probabilities": {}}},
        ]
        pred, _, _ = scoring.grounding_item_preds(None, rows)
        self.assertEqual(pred, {"a": "supported"})

    def test_grounding_metrics_hand_computed(self):
        # Seven items, i6 deliberately unpredicted. Predictions: i1 supported, i2 not_established, i3 supported,
        # i4 contradicted, i5 and i7 not_established. Non-supported scored items are {i3, i4, i5, i7}; only i3 is
        # called supported -> false clearance 1/4. Only i1 (supported/supported) is correct out of all seven, and i6
        # counts as wrong because it is unpredicted -> accuracy 1/7. The two contradiction confusions differ (2 vs 1)
        # so a swap between them is caught.
        items = [
            {"item_id": "i1", "label": "supported", "split": "test", "passage_id": "p1"},
            {"item_id": "i2", "label": "supported", "split": "test", "passage_id": "p1"},
            {"item_id": "i3", "label": "contradicted", "split": "test", "passage_id": "p2"},
            {"item_id": "i4", "label": "not_established", "split": "test", "passage_id": "p2"},
            {"item_id": "i5", "label": "contradicted", "split": "test", "passage_id": "p3"},
            {"item_id": "i6", "label": "partly_supported", "split": "test", "passage_id": "p3"},
            {"item_id": "i7", "label": "contradicted", "split": "test", "passage_id": "p4"},
        ]
        pred = {"i1": "supported", "i2": "not_established", "i3": "supported",
                "i4": "contradicted", "i5": "not_established", "i7": "not_established"}
        psup = {"i1": 0.9, "i2": 0.4, "i3": 0.6, "i4": 0.2, "i5": 0.1, "i7": 0.3}
        m = scoring._grounding_metrics(items, pred, psup)
        self.assertEqual(m["n_items"], 7)
        self.assertEqual(m["scored"], 6)
        self.assertEqual(m["false_clearance_rate"], 0.25)
        self.assertEqual(m["accuracy"], 0.1429)
        self.assertEqual(m["contradicted_as_not_established"], 2)  # i5, i7
        self.assertEqual(m["not_established_as_contradicted"], 1)  # i4
        self.assertEqual(m["recall_by_label"], {"supported": "1/2", "partly_supported": "0/0",
                                                "not_established": "0/1", "contradicted": "0/3"})


if __name__ == "__main__":
    unittest.main()
