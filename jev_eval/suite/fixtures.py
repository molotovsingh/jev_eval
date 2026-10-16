"""Frozen fixtures. A fixture never changes: every file it reads is sha256-locked here, and a mismatch refuses to load.
Fixing a fixture means adding a new version (e.g. legal_t1_v2) alongside the old one, never editing it.

Each fixture defines: the files it reads, the frozen question set, its modes (how a job's state is built and how many
repeats it gets), and the job list. Scoring lives in scoring.py and is keyed by fixture id.
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass, field
from pathlib import Path

from jev_eval.analyze import DATA


class FixtureIntegrityError(RuntimeError):
    pass


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _read_jsonl(path: Path) -> list[dict]:
    return [json.loads(l) for l in path.read_text(encoding="utf-8").splitlines() if l.strip()]


@dataclass(frozen=True)
class Mode:
    name: str
    repeats: int
    description: str


@dataclass
class Fixture:
    id: str
    description: str
    files: dict[str, tuple[Path, str]]  # role -> (path, sha256)
    modes: dict[str, Mode]
    known_defects: dict[str, str] = field(default_factory=dict)  # job/item id -> note (scored as-is)
    confidential: bool = False
    _cache: dict = field(default_factory=dict, repr=False)

    def verify(self) -> dict[str, str]:
        out = {}
        for role, (path, expected) in self.files.items():
            if not path.exists():
                raise FixtureIntegrityError(f"{self.id}: {role} file missing: {path}")
            got = sha256_file(path)
            if got != expected:
                raise FixtureIntegrityError(f"{self.id}: {role} sha256 {got} != frozen {expected} ({path})")
            out[role] = got
        return out

    def fingerprint(self) -> str:
        """One hash over every frozen file hash; recorded in every run manifest."""
        return hashlib.sha256(json.dumps({r: h for r, (_, h) in sorted(self.files.items())}).encode()).hexdigest()

    def questions(self) -> dict:
        self.verify()
        return json.loads(self.files["questions"][0].read_text(encoding="utf-8"))

    def records(self) -> list[dict]:
        if "records" not in self._cache:
            self.verify()
            self._cache["records"] = _read_jsonl(self.files["items"][0])
        return self._cache["records"]

    # --- per-fixture behaviour -------------------------------------------------------------------------------
    def jobs(self, mode: str) -> list[tuple[str, int]]:
        m = self.modes[mode]
        return [(self.item_id(r), rep) for r in self.records() for rep in range(m.repeats)]

    def item_id(self, rec: dict) -> str:
        return rec["item_id"] if self.id.startswith("legal") else rec["uid"]

    def state(self, rec: dict, mode: str) -> str:
        if self.id.startswith("legal"):
            passage = "[not provided]" if mode == "claim_only" else rec["passage"]
            return f"SOURCE PASSAGE:\n{passage}\n\nCLAIM:\n{rec['claim']}"
        return rec["state_with_requirement"] if mode == "req" else rec["state"]

    def labels(self) -> dict:
        """case_timeline only: uid -> anonymised label row."""
        return {r["uid"]: r for r in _read_jsonl(self.files["labels"][0])}


LEGAL = DATA / "legal"
FIXTURES: dict[str, Fixture] = {
    "legal_t1_v1": Fixture(
        id="legal_t1_v1",
        description="Proposition support (noul) on public US federal-circuit opinions (COLD Cases, CC0): 65 pairs / 130 "
                    "items, clean vs one planted edit, AI-written (Opus 5.5) and blind AI-reviewed (GPT-6.1 Sol) labels. "
                    "Built under data/legal/LEGAL-CONTRACT-v2.md; audit record in data/legal/.",
        files={
            "items": (LEGAL / "items_final.jsonl", "736366b33277a5ff796e8c38195a7ac30487bd6543e0bd53cce170d29e9051b7"),
            "questions": (DATA / "suite" / "fixtures" / "legal_t1_v1.questions.json",
                          "a3d2927efff42a260634bced6312c699c598c9c4edd779946ee4c1b649b36450"),
        },
        modes={
            "main": Mode("main", 3, "SOURCE PASSAGE + CLAIM"),
            "claim_only": Mode("claim_only", 1, "passage replaced by '[not provided]' (control: does the score need the source?)"),
        },
        known_defects={
            "cold:3045548:T1:planted": "construction defect 'could not not' (scored as-is; see analysis_v1b_sensitivity.json)",
            "cold:4521325:T1:planted": "construction defect 'could not not' (scored as-is; see analysis_v1b_sensitivity.json)",
        },
    ),
    "legal_grounding_v1": Fixture(
        id="legal_grounding_v1",
        description="Four-way claim grounding (choice: supported / partly_supported / not_established / contradicted) on "
                    "public Supreme Court of India 2023 judgment passages (AWS Open Data, CC BY 4.0): 60 passages, 224 "
                    "items, AI-written (Sonnet 5.5, one declared rebuild) and blind AI-reviewed (GPT-6.1 Sol) labels. "
                    "Built under data/grounding/CONTRACT.md; shortcut audit round 2 PASS.",
        files={
            "items": (DATA / "grounding" / "items_final.jsonl", "3998b28ccce5a47db7621553843666dedc40249e63dc9bef887168d5c761d651"),
            "questions": (DATA / "suite" / "fixtures" / "legal_grounding_v1.questions.json",
                          "62c70300bb298d7fda0a1c9bea0f6061888cef7924f480de6e027c01272e00c4"),
            "audit": (DATA / "grounding" / "audit.json", "20ce0f25d5edb4391364b2532d0732868268b684d0b8760cb39e0aa68ce67b3d"),
        },
        modes={
            "main": Mode("main", 3, "SOURCE PASSAGE + CLAIM"),
            "claim_only": Mode("claim_only", 1, "passage replaced by '[not provided]' (control: does the answer need the source?)"),
        },
    ),
    "case_timeline_v1": Fixture(
        id="case_timeline_v1",
        description="pi-lab case-timeline critical gate: 251 units from two real matters, 5 questions (3 rule noul, "
                    "verdict choice, credit score); labels are one unblinded reviewer ('not independent gold'); "
                    "gate has 20 labelled units / 7 criticals. Units are confidential (gitignored).",
        files={
            "items": (DATA / "units.jsonl", "d9ee17006556cf866944c0a99318450eb48c8a4b27e587a836bb5be0669259a5"),
            "labels": (DATA / "labels.anon.jsonl", "d9526da4b0759ce408c32d551aa23ed366e8ea7a3871487bd013c8780ff8b9dc"),
            "questions": (DATA / "questions.json", "1a8a4d80f574987876738518f690373e43e41f11614f98bdaa2d7209ed733ee7"),
        },
        modes={
            "blind": Mode("blind", 3, "source + generated facts (A_blind construction)"),
            "req": Mode("req", 3, "source + generated facts + rubric requirement text (B_req construction)"),
        },
        confidential=True,
    ),
}


def get(fixture_id: str) -> Fixture:
    if fixture_id not in FIXTURES:
        raise KeyError(f"unknown fixture {fixture_id!r}; known: {sorted(FIXTURES)}")
    return FIXTURES[fixture_id]
