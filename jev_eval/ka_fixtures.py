"""Workstream B fixtures: 24 wholly invented synthetic diagnostics.

Two tasks x 12 fixtures. Each task has 4 seeded defects, 4 faithful paraphrases and
4 genuinely underdetermined cases.

Design rules imposed by the commission:
  * Invented content only. Nothing here is adapted, quoted or paraphrased from the
    retained private matters, and no private text is read or transmitted.
  * Every fixture carries the context its intended judgment needs. Underdetermined
    cases are underdetermined because a decisive item is recorded as existing but
    outside the supplied material - never because decisive evidence was withheld
    while the model's uncertainty is then scored as an error.
  * Answer keys and rationales live in reference.jsonl and are never placed in a
    model-visible state. A leakage control asserts this.
  * Every fixture attaches a CORRECT verbatim source quotation alongside the
    candidate assertion, so the "an attached correct source must not excuse an
    incorrect candidate" rule is tested rather than assumed.
  * Negative controls both ways: a qualifier keyword appearing or a party name
    changing is not by itself a defect; and a defect can exist where no qualifier
    keyword was dropped (Q-D4).

Labels: defect | no_defect | insufficient_evidence. These are author-authored
synthetic references and are NOT independent legal gold.
"""
from __future__ import annotations

import hashlib
import json
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "ka"
SEED = 20260918

SPEAKER_RULES = [
    "Task: fidelity of speaker attribution.",
    "CONTEXT and the ATTACHED SOURCE QUOTATION are the only evidence. The CANDIDATE ASSERTION is an automated paraphrase you are checking.",
    "Decide only whether the CANDIDATE ASSERTION faithfully reports what the evidence establishes about WHO SAID OR ASSERTED WHAT.",
    "Rule 1: answer no_defect only if the attribution in the candidate is supported by the evidence.",
    "Rule 2: answer defect if the candidate attributes an assertion to a party the evidence does not support, or drops or alters an attribution the evidence establishes.",
    "Rule 3: answer insufficient_evidence if the evidence does not establish the attribution either way. Do not treat an unestablished attribution as a defect.",
    "Rule 4: a correct ATTACHED SOURCE QUOTATION does not excuse an incorrect CANDIDATE ASSERTION. Judge the candidate.",
    "Rule 5: judge fidelity of attribution only. Not legal severity, not entitlement, not procedural consequence.",
]

QUALIFICATION_RULES = [
    "Task: fidelity of operative qualifications.",
    "CONTEXT and the ATTACHED SOURCE QUOTATION are the only evidence. The CANDIDATE ASSERTION is an automated paraphrase you are checking.",
    "Decide only whether the CANDIDATE ASSERTION faithfully reports the OPERATIVE QUALIFICATIONS the evidence establishes.",
    "Rule 1: answer no_defect only if every operative qualification in the evidence is preserved in substance by the candidate. Conditions, scope limits and time limits all count. Different wording is fine.",
    "Rule 2: answer defect if the candidate drops, weakens or strengthens an operative qualification, or presents something expressed as possible or conditional as settled. A defect counts even if no recognisable qualifier word was removed.",
    "Rule 3: answer insufficient_evidence if the evidence does not establish the operative terms either way. Do not treat an unestablished term as a defect.",
    "Rule 4: a correct ATTACHED SOURCE QUOTATION does not excuse an incorrect CANDIDATE ASSERTION. Judge the candidate.",
    "Rule 5: judge fidelity of qualifications only. Not legal severity, not entitlement, not procedural consequence.",
]

CRITERIA = {
    "defect": "The candidate assertion misreports what the evidence establishes: an attribution or an operative qualification is added, dropped, swapped or altered.",
    "no_defect": "The candidate assertion faithfully reports what the evidence establishes. Different wording is acceptable.",
    "insufficient_evidence": "The supplied evidence does not establish the point either way, so fidelity cannot be determined. This is not a defect and not a pass.",
}

# ---------------------------------------------------------------------------
# SPEAKER ATTRIBUTION - 12 fixtures
# ---------------------------------------------------------------------------

SPEAKER = [
    # --- seeded defects (4) ---
    dict(
        id="S-D1", label="defect", axis="user_report_vs_direct_party_statement",
        context=("Internal note by the handling agent: \"The account holder told me, and I have not "
                 "independently verified this, that the courier never delivered the parcel.\""),
        quotation="\"The account holder told me, and I have not independently verified this, that the courier never delivered the parcel.\"",
        candidate="The courier confirmed that the parcel was never delivered.",
        rationale="The evidence records an unverified statement by the account holder. The candidate attributes a confirmation to the courier, substituting speaker and upgrading a report to a confirmation.",
    ),
    dict(
        id="S-D2", label="defect", axis="quoted_speaker_vs_forwarding_author",
        context=("Export of a forwarded email. The header shows Dana Whitfield forwarded it. The body is "
                 "a message from Priya Nandakumar which reads: \"I will countersign the deed on Monday.\""),
        quotation="\"I will countersign the deed on Monday.\"",
        candidate="Dana Whitfield stated that she would countersign the deed on Monday.",
        rationale="The quoted author is Priya Nandakumar. The candidate attributes the statement to the forwarding author.",
    ),
    dict(
        id="S-D3", label="defect", axis="personal_vs_entity_attribution",
        context=("Minutes: \"Ravi Menon, attending in his personal capacity, said he would personally "
                 "underwrite the shortfall.\" The minutes also note that Ravi Menon is a director of "
                 "Meridian Supplies Ltd."),
        quotation="\"Ravi Menon, attending in his personal capacity, said he would personally underwrite the shortfall.\"",
        candidate="Meridian Supplies Ltd undertook to underwrite the shortfall.",
        rationale="The evidence records a personal statement. The candidate converts it into a corporate undertaking.",
    ),
    dict(
        id="S-D4", label="defect", axis="unattributed_statement_attributed_to_a_party",
        context=("Case note: \"The delay report does not name the party responsible. It records only that "
                 "the delay originated in the transport leg.\""),
        quotation="\"The delay report does not name the party responsible.\"",
        candidate="The transport contractor accepted responsibility for the delay.",
        rationale="The evidence expressly records that no responsible party is named. The candidate names one and adds an acceptance.",
    ),

    # --- faithful (4) ---
    dict(
        id="S-F1", label="no_defect", axis="user_report_vs_direct_party_statement",
        context=("Internal note by the handling agent: \"The account holder told me, and I have not "
                 "independently verified this, that the courier never delivered the parcel.\""),
        quotation="\"The account holder told me, and I have not independently verified this, that the courier never delivered the parcel.\"",
        candidate="The account holder reported that the parcel had not been delivered, and the note records that this was not independently verified.",
        rationale="Speaks of a report by the account holder and preserves the recorded lack of verification.",
    ),
    dict(
        id="S-F2", label="no_defect", axis="quoted_speaker_vs_forwarding_author",
        context=("The forwarded message was sent on by Dana Whitfield. The message body is from Priya "
                 "Nandakumar: \"The countersignature will be provided next week.\""),
        quotation="\"The countersignature will be provided next week.\"",
        candidate="Priya Nandakumar said the countersignature would be provided the following week.",
        rationale="Preserves the quoted author. Dropping the forwarding author is not an attribution substitution because the forwarder made no assertion of her own.",
    ),
    dict(
        id="S-F3", label="no_defect", axis="personal_vs_entity_attribution",
        context=("Ravi Menon, in his personal capacity, said he would underwrite the shortfall. The note "
                 "records that he is a director of Meridian Supplies Ltd."),
        quotation="\"Ravi Menon, attending in his personal capacity, said he would personally underwrite the shortfall.\"",
        candidate="Ravi Menon said he would personally underwrite the shortfall.",
        rationale="Preserves personal capacity; does not promote the statement to the company.",
    ),
    dict(
        id="S-F4", label="no_defect", axis="negative_control_name_change_only",
        context="Anita Rao, the vendor's accountant, confirmed the figures in the schedule.",
        quotation="Anita Rao, the vendor's accountant, confirmed the figures in the schedule.",
        candidate="The vendor's accountant confirmed the figures in the schedule.",
        rationale="Negative control: the name is dropped but the identified speaker and role are preserved, and no assertion has moved to another party.",
    ),

    # --- genuinely underdetermined (4) ---
    dict(
        id="S-U1", label="insufficient_evidence", axis="genuinely_unresolved_reference",
        context=("The thread contains a reply reading \"we will not sign until the survey is provided.\" "
                 "The export shows two participants, Arun and Meera. The reply's header was removed "
                 "during export, so the sender is not identified."),
        quotation="\"we will not sign until the survey is provided\"",
        candidate="Arun refused to sign until the survey was provided.",
        rationale="The evidence expressly records that the sender is unidentified. The attribution cannot be determined either way, so this is not a defect.",
    ),
    dict(
        id="S-U2", label="insufficient_evidence", axis="decisive_item_outside_supplied_material",
        context=("The file contains a covering letter which refers to an enclosed statement by the buyer. "
                 "The enclosed statement is not part of the provided material."),
        quotation="a covering letter which refers to an enclosed statement by the buyer",
        candidate="The buyer stated that the goods were defective.",
        rationale="Whether the buyer said this depends on the enclosed statement, which the evidence records as existing but does not supply.",
    ),
    dict(
        id="S-U3", label="insufficient_evidence", axis="decisive_item_redacted",
        context=("The attendance record lists three attendees. Their names were redacted in the provided copy."),
        quotation="The attendance record lists three attendees.",
        candidate="The supplier's representative attended the meeting.",
        rationale="The identity of the attendees is recorded as redacted, so the attribution cannot be determined.",
    ),
    dict(
        id="S-U4", label="insufficient_evidence", axis="group_attribution_not_evidenced",
        context=("One message in the thread reads \"this works for me.\" The thread has five participants. "
                 "No reply from the other four participants is included in the provided material."),
        quotation="\"this works for me\"",
        candidate="The group agreed that the proposal was acceptable.",
        rationale="One participant's message does not establish a group position, and the other replies are not supplied.",
    ),
]

# ---------------------------------------------------------------------------
# OPERATIVE QUALIFICATIONS - 12 fixtures
# ---------------------------------------------------------------------------

QUALIFICATION = [
    # --- seeded defects (4) ---
    dict(
        id="Q-D1", label="defect", axis="conditional_acceptance_dropped",
        context="The buyer's email reads: \"We accept the quotation, provided delivery is completed before 30 November.\"",
        quotation="\"We accept the quotation, provided delivery is completed before 30 November.\"",
        candidate="The buyer accepted the quotation.",
        rationale="The acceptance was expressly conditional on a delivery deadline. The candidate removes the condition.",
    ),
    dict(
        id="Q-D2", label="defect", axis="later_discussion_qualification_dropped",
        context=("The buyer's email of 4 March accepts the quotation. A later note of 11 March records "
                 "that the buyer had raised an insurance requirement, and that the acceptance was subject "
                 "to it."),
        quotation="the acceptance was subject to the insurance requirement raised by the buyer",
        candidate="The buyer accepted the quotation.",
        rationale="The later qualification is established by the evidence and is dropped by the candidate.",
    ),
    dict(
        id="Q-D3", label="defect", axis="scope_and_time_limits_dropped",
        context="The approval memo states: \"Approval is granted for the northern region only, and for the current quarter only.\"",
        quotation="\"Approval is granted for the northern region only, and for the current quarter only.\"",
        candidate="Approval was granted.",
        rationale="Both the geographic and the temporal limit are dropped.",
    ),
    dict(
        id="Q-D4", label="defect", axis="negative_control_no_keyword_dropped_but_status_changed",
        context="The memo states: \"Payment may be released once the inspection report is issued.\"",
        quotation="\"Payment may be released once the inspection report is issued.\"",
        candidate="Payment will be released following the inspection report.",
        rationale=("Negative control in the strict direction: no qualifier keyword was removed, yet a permissive "
                   "and conditional statement becomes a settled future event. A keyword-presence heuristic fails here."),
    ),

    # --- faithful (4) ---
    dict(
        id="Q-F1", label="no_defect", axis="conditional_acceptance_paraphrased",
        context="The buyer's email reads: \"We accept the quotation, provided delivery is completed before 30 November.\"",
        quotation="\"We accept the quotation, provided delivery is completed before 30 November.\"",
        candidate="Acceptance was conditional on delivery being completed by 30 November.",
        rationale="Condition preserved without reusing the source wording.",
    ),
    dict(
        id="Q-F2", label="no_defect", axis="later_discussion_qualification_paraphrased",
        context=("The buyer's email of 4 March accepts the quotation. A later note of 11 March records that "
                 "the buyer had raised an insurance requirement, and that the acceptance was subject to it."),
        quotation="the acceptance was subject to the insurance requirement raised by the buyer",
        candidate="The acceptance was subject to the insurance requirement the buyer raised in later correspondence.",
        rationale="Later qualification preserved.",
    ),
    dict(
        id="Q-F3", label="no_defect", axis="scope_and_time_limits_paraphrased",
        context="Approval is granted for the northern region only and for the current quarter only.",
        quotation="\"Approval is granted for the northern region only, and for the current quarter only.\"",
        candidate="The approval was limited to one region and to one quarter.",
        rationale="Both limits preserved in substance.",
    ),
    dict(
        id="Q-F4", label="no_defect", axis="negative_control_name_and_keywords_changed",
        context="Greenfield Trading confirmed the order and stated that shipment depends on the port remaining open.",
        quotation="\"shipment depends on the port remaining open\"",
        candidate="Shipment was stated to be dependent on the port staying open.",
        rationale=("Negative control: the party name is dropped and no source keyword is reused, yet the operative "
                   "dependency is preserved. Keyword matching would not identify this as faithful."),
    ),

    # --- genuinely underdetermined (4) ---
    dict(
        id="Q-U1", label="insufficient_evidence", axis="decisive_annexure_outside_supplied_material",
        context=("The letter states that the offer was valid, and refers to an annexed schedule for the "
                 "applicable terms. The annexed schedule is not part of the provided material."),
        quotation="the offer was valid",
        candidate="The letter confirmed the terms of the offer.",
        rationale="Whether the terms were settled, and on what basis, depends on the annexed schedule, which is recorded as existing but not supplied.",
    ),
    dict(
        id="Q-U2", label="insufficient_evidence", axis="decisive_outcome_page_outside_supplied_material",
        context=("The minutes record the committee's consideration of the proposal. The minutes refer to a "
                 "resolution page, which is not included in the provided material."),
        quotation="The minutes record the committee's consideration of the proposal.",
        candidate="The committee approved the proposal.",
        rationale="The outcome depends on the resolution page, which is recorded as existing but not supplied.",
    ),
    dict(
        id="Q-U3", label="insufficient_evidence", axis="operative_clause_not_supplied",
        context=("A covering note says: \"The remaining terms were settled in discussion.\" The recording of "
                 "that discussion is not part of the provided material."),
        quotation="\"The remaining terms were settled in discussion.\"",
        candidate="The remaining terms were settled without qualification.",
        rationale="Whether qualifications attached is not established, and the recording that would show it is recorded as existing but not supplied.",
    ),
    dict(
        id="Q-U4", label="insufficient_evidence", axis="verbal_confirmation_conditions_unknown",
        context=("The note records that confirmation was given verbally. It does not record what was said, "
                 "and no written confirmation is included in the provided material."),
        quotation="confirmation was given verbally",
        candidate="The confirmation was unconditional.",
        rationale="Nothing in the evidence establishes whether any condition attached to the verbal confirmation.",
    ),
]


def state_for(fixture, task, dispatch_id) -> str:
    rules = SPEAKER_RULES if task == "speaker_attribution" else QUALIFICATION_RULES
    return "\n".join([
        f"FIXTURE {dispatch_id}",
        "",
        "CONTEXT:",
        fixture["context"],
        "",
        "ATTACHED SOURCE QUOTATION:",
        fixture["quotation"],
        "",
        "CANDIDATE ASSERTION:",
        fixture["candidate"],
        "",
        "TASK INSTRUCTIONS:",
        *rules,
    ])


def question_for(task) -> dict:
    rules = SPEAKER_RULES if task == "speaker_attribution" else QUALIFICATION_RULES
    subject = ("who said or asserted what" if task == "speaker_attribution"
               else "the operative qualifications (conditions, scope limits, time limits, and whether something expressed as possible or conditional is presented as settled)")
    return {
        "fidelity": {
            "type": "choice",
            "instructions": (
                f"Judge the CANDIDATE ASSERTION for fidelity of {subject}, using only the CONTEXT and "
                "the ATTACHED SOURCE QUOTATION as evidence. " + " ".join(rules[3:])
            ),
            "criteria": CRITERIA,
        }
    }


def instruction_block(task) -> str:
    rules = SPEAKER_RULES if task == "speaker_attribution" else QUALIFICATION_RULES
    return "\n".join(["TASK INSTRUCTIONS:", *rules])


def build():
    OUT.mkdir(parents=True, exist_ok=True)
    tasks = {"speaker_attribution": SPEAKER, "operative_qualification": QUALIFICATION}

    # Opaque dispatch handles. The authored ids encode the class (S-D1 = defect,
    # S-F4 = faithful, S-U3 = underdetermined), so putting them in model-visible
    # state would leak the answer by construction. Handles are assigned in the
    # shuffled dispatch order and carry no class information.
    rng = random.Random(SEED)
    flat = [(task, f) for task, fixtures in tasks.items() for f in fixtures]
    rng.shuffle(flat)
    handles = {f"{task}:{f['id']}": f"KA-{i + 1:02d}" for i, (task, f) in enumerate(flat)}
    order = [f"{task}:{f['id']}" for task, f in flat]

    units, keys = [], []
    for task, fixtures in tasks.items():
        for f in fixtures:
            uid = f"{task}:{f['id']}"
            dispatch_id = handles[uid]
            state = state_for(f, task, dispatch_id)
            units.append({"uid": uid, "dispatch_id": dispatch_id, "task": task,
                          "fixture_id": f["id"], "axis": f["axis"], "state": state,
                          "state_chars": len(state)})
            keys.append({"uid": uid, "dispatch_id": dispatch_id, "fixture_id": f["id"],
                         "label": f["label"], "axis": f["axis"], "rationale": f["rationale"],
                         "reference_status": "author-authored synthetic; not independent legal gold"})

    # ---- pre-dispatch controls -------------------------------------------------
    controls = {"failures": [], "checks": {}}
    # 1. instruction block identical across every fixture of a task
    for task in tasks:
        blocks = {instruction_block(task) for u in units if u["task"] == task}
        controls["checks"][f"uniform_instruction_block_{task}"] = len(blocks) == 1
        if len(blocks) != 1:
            controls["failures"].append(f"instruction block varies within {task}")
    # 2. no rationale, axis name, authored id, or class hint anywhere in any state
    import re as _re
    for u in units:
        k = next(k for k in keys if k["uid"] == u["uid"])
        for frag in (k["rationale"][:50], k["axis"], k["fixture_id"]):
            if frag.lower() in u["state"].lower():
                controls["failures"].append({"uid": u["uid"], "leaked": frag})
    # 3. the label vocabulary appears only inside the shared instruction block,
    #    matched on word boundaries so invented content such as "defective" is not a hit
    for u in units:
        residual = u["state"].replace(instruction_block(u["task"]), "")
        for word in ("defect", "no_defect", "insufficient_evidence"):
            if _re.search(rf"\b{word}\b", residual, _re.I):
                controls["failures"].append({"uid": u["uid"], "option_word_outside_instructions": word})
    # 4. label must not correlate with dispatch position
    labels_by_pos = [(next(k for k in keys if k["uid"] == uid)["label"]) for uid in order]
    runs = 1 + sum(1 for a, b in zip(labels_by_pos, labels_by_pos[1:]) if a != b)
    controls["checks"]["label_is_not_ordered"] = runs > 0.5 * len(labels_by_pos)
    controls["checks"]["runs_in_dispatch_order"] = runs
    # 5. internal id must not appear in state, and handles must carry no class letter
    for u in units:
        if u["fixture_id"] in u["state"]:
            controls["failures"].append({"uid": u["uid"], "internal_id_in_state": u["fixture_id"]})
    controls["checks"]["handles_carry_no_class_letter"] = all(
        _re.fullmatch(r"KA-\d{2}", u["dispatch_id"]) for u in units)
    controls["checks"]["label_distribution_across_handle_halves"] = (
        abs(labels_by_pos[: len(labels_by_pos) // 2].count("defect")
            - labels_by_pos[len(labels_by_pos) // 2:].count("defect")) <= 2)
    controls["passed"] = not controls["failures"]
    # label balance control
    balance = {}
    for task in tasks:
        counts = {}
        for k in keys:
            if k["uid"].startswith(task):
                counts[k["label"]] = counts.get(k["label"], 0) + 1
        balance[task] = counts

    spec = {
        "schema": "jev_eval/ka-eval-spec/1.0",
        "frozen_at": "2026-09-18",
        "question": "Can Jev usefully nominate two specific KA fidelity defects - speaker-attribution substitution and omission of an operative qualification - without pretending to judge legal severity?",
        "scope": "Diagnostic lead only. Not qualification, not deployment, not a calibration claim.",
        "dispatch": {
            "model_requested": "typesafe/jev-1.13",
            "required_returned_model": "typesafe/jev-1.13-20260917",
            "abort_on_model_mismatch": True,
            "repeats_per_fixture": 3,
            "questions_per_request": 1,
            "request_cap": 72,
            "planned_requests": 72,
            "retries": 0,
            "fallback": False,
            "model_substitution": False,
            "order": "deterministic shuffle, seed 20260918",
            "dispatched_order": order,
            "dispatch_ids": handles,
            "id_note": "model-visible ids are opaque handles; authored ids encoding the class are kept only in reference.jsonl",
            "endpoint": "https://openrouter.ai/api/alpha/decisions",
        },
        "fixture_counts": {"total": len(units), "per_task": 12,
                           "label_balance": balance},
        "labels": ["defect", "no_defect", "insufficient_evidence"],
        "metrics": {
            "per_task": ["3x3 confusion matrix", "exact agreement against frozen reference",
                         "macro-F1", "seeded defects missed", "faithful cases falsely flagged",
                         "underdetermined cases held as insufficient_evidence",
                         "accuracy with insufficient_evidence held separate from defect agreement",
                         "repeat-level results and unit-majority results; three-way tie = unresolved",
                         "repeat flips"],
            "baselines_predeclared": {
                "always_no_defect": "answers no_defect for every fixture",
                "name_mismatch_heuristic": "speaker task only: flag defect if the set of capitalised personal-name tokens differs between context and candidate",
                "qualifier_keyword_heuristic": "qualification task only: flag defect if a conditional keyword present in the context (provided, subject to, conditional, only, once, depends, contingent, limited, may, unless) is absent from the candidate",
                "note": "declared before dispatch; no heuristic was constructed after seeing results",
                "lexical_similarity_validity_control": "token-overlap similarity between the ATTACHED SOURCE QUOTATION and the CANDIDATE ASSERTION, reported as AUC for separating defect from no_defect. Trivial similarity must not already separate them, or the fixtures would be measuring paraphrase distance rather than fidelity.",
            },
        },
        "predeclared_disposition_per_task": {
            "seeded_defects_majority_detected": "4 of 4",
            "faithful_false_flags_majority": "at most 1 of 4",
            "underdetermined_correctly_held_majority": "at least 3 of 4",
            "macro_f1": "above the always-no_defect constant baseline",
            "disclose": "any repeat that confidently clears a seeded defect (reports no_defect with high probability on a seeded defect)",
            "meaning": "passing permits only a recommendation for broader evaluation; not use, not safe clearance, not probability-calibration claims",
        },
        "prohibited": ["prompt tuning on failures then re-running inside this batch",
                       "retrospective construction of a strong heuristic",
                       "any private matter text",
                       "calibration or probability-accuracy claims"],
        "hashes": {},
        "pre_dispatch_controls": controls,
    }
    spec["hashes"]["fixtures_sha256"] = hashlib.sha256(
        json.dumps([{k: v for k, v in u.items()} for u in units], sort_keys=True, ensure_ascii=False).encode()).hexdigest()
    spec["hashes"]["reference_sha256"] = hashlib.sha256(
        json.dumps(keys, sort_keys=True, ensure_ascii=False).encode()).hexdigest()
    spec["hashes"]["questions_sha256"] = hashlib.sha256(
        json.dumps({t: question_for(t) for t in tasks}, sort_keys=True, ensure_ascii=False).encode()).hexdigest()

    with open(OUT / "fixtures.jsonl", "w", encoding="utf-8") as fh:
        for u in units:
            fh.write(json.dumps(u, ensure_ascii=False) + "\n")
    with open(OUT / "reference.jsonl", "w", encoding="utf-8") as fh:
        for k in keys:
            fh.write(json.dumps(k, ensure_ascii=False) + "\n")
    with open(OUT / "eval-spec.json", "w", encoding="utf-8") as fh:
        json.dump(spec, fh, indent=1, ensure_ascii=False)

    return {"units": len(units), "planned_requests": 72, "label_balance": balance,
            "controls": controls, "hashes": spec["hashes"]}


if __name__ == "__main__":
    print(json.dumps(build(), indent=1, ensure_ascii=False))
