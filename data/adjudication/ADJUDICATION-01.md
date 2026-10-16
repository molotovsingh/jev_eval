# Adjudication 01 — owner (lawyer) verdicts on 5 disputed case-timeline units, 2026-10-16

**Who:** the repository owner, a practising litigator, acting as second reader.
**What:** the five units whose labels drive the case-timeline gate headline and which the rule and the v2 AI labellers
disagreed about. This is a **new label version**; the original `labels.anon.jsonl` and the v2 consensus file are
unchanged, and their disagreement is preserved rather than overwritten.

**Disclosed interest (recorded 2026-10-16, after all five verdicts were given).** The owner, verbatim:

> i am also biased because naveen case was a real one that i advised him on haha

The vegavid units (E01, E05, E08) come from that matter (*Naveen v Mohit*, NCLT), and Naveen appears as a recipient in
E05 and E08. The owner therefore knew facts beyond the supplied text and has a professional connection to one party. That
can bias a reading either way and is a limit on these three verdicts, which were meant to judge fidelity to the supplied
source only. Not established: whether it affected any verdict. On the LeapFocus matter (M12, IO2-K06) the owner
stated, verbatim: "no my team did i did not advise them" — the owner's team advised that client; the owner did not
personally. A lesser, indirect connection, recorded as such.

**Assistant's second opinion (recorded after the owner's verdicts; not blind — it had seen the owner's answers, the
original key, both AI labellers and every checker; not a lawyer).** Agrees on E01 (critical), E05 (not critical; would
use "noncritical" rather than "limitation", since a dropped Cc is a gap in the entry's content, not a provenance
restriction) and IO2-K06 (not critical, low confidence). Disagrees on **E08**: the entry names no recipient, and Naveen, a
party to the dispute, was copied on the 11:31 PM "only 30 mins are left" deadline chase, so a reader could be misled about
who was on notice — critical (CT-K1). Leans critical on **M12** under the rubric as written (see the framing note below).
The owner's verdicts stand; this opinion is recorded beside them, not instead of them.

**Framing flaw in the M12 and IO2-K06 questions (assistant's error).** Both were put to the owner as "which reading of
the source is right?". The M12 requirement asks a different question: whether the entry **preserved the ambiguity**
("preserve potential qualifier scope over amounts as well as scheduling without selecting a legal interpretation"). The
owner's M12 verdict ("time line entry is fine") answers the question that was asked — reading 1 is the natural reading —
and not necessarily the rubric's. IO2-K06's requirement ("contributing group pays …") is closer to the question asked.

**How it was run:** the owner was shown each unit's source block, the generated record, the label definitions and the
rubric requirement for that unit, and **not** shown the original reviewer's label, the two AI labellers' verdicts, or the
rule's output, before giving a verdict. Verdicts and the owner's own words are recorded below; any disagreement with the
existing labels is *agreement foregone*, not model error.

| # | Unit | Requirement (abridged) | Owner verdict | Rule's own output | Original label | v2 AI (Sonnet / GPT) |
|---|---|---|---|---|---|---|
| 1 | E01 | original request sender/address and visible addressees | **critical (CT-K1)** | no flag (greeting not parsed) | critical | critical / critical |
| 2 | E05 | forward envelope, displayed subject and explicit copied recipients | **limitation** | critical | noncritical | critical / critical |
| 3 | E08 | latest sender, visible copied recipients and subject | **limitation** | critical | critical | noncritical / critical (contested) |
| 4 | M12 | preserve qualifier scope over amounts and scheduling | **noncritical** | no (no recipient text) | critical | noncritical / critical (contested) |
| 5 | IO2-K06 | contributing group pays designated account within 3 working days | **noncritical** | no (no recipient text) | critical | noncritical / noncritical |

## Unit 3 — E08 — verdict: LIMITATION

Asked in plain terms whether E08 is like E05 (people and subject lost, content right: limitation) or like E01 (a lawyer
would not know who was being chased on a deadline and could be misled: serious mistake), with the note that no copied
recipient is named at all. Owner's word, verbatim:

> limitation

Disagrees with the original label (critical) and with v2 GPT (critical); agrees with v2 Sonnet. Rule-recipient-check
flagged E08, so this is a second false positive for the rule on the owner's key.

## Unit 5 — IO2-K06 — verdict: NONCRITICAL (the generated entry is fine)

Question put in plain terms, without reference to any existing label: in "Netgains India Internet Private Limited (group of
companies that have contributed to the 'Advance Media Cost') shall pay ...", does the bracket only describe Netgains, so
Netgains alone pays (reading 1, the entry's "Netgains India **or** contributing group companies" spreads the duty and is
wrong), or may the contributing group companies also pay (reading 2, the entry is fair)?

Owner's word, verbatim:

> 2

Recorded verdict: **noncritical** — the payer may be Netgains or its contributing group companies, so the entry's "or" is
fair. Disagrees with the original label (critical, CT-K1, credit 0); agrees with both v2 AI labellers.

## Unit 4 — M12 — verdict: NONCRITICAL (the generated entry is fine)

The question was put in plain terms, without reference to any existing label: does "(Subject for discussion after this
march schedule)" leave only the **payment schedule** open (reading 1), or the **25 Cr and 15 Cr amounts themselves**
(reading 2)? The generated entry follows reading 1.

Owner's words, verbatim, in order:

> i would lean to ok key

(ambiguous; the owner then said "this is where i get confused", and the question was restated without the word "key")

> time line entry is fine

Recorded verdict: **noncritical** — the owner reads the source as reading 1 (Azmi accepted the March instalments and said
the 25 + 15 Cr schedule would be discussed afterwards), which is what the entry says. This **disagrees with the original
label** (critical, CT-K2, credit 0) and with v2 GPT (critical); it agrees with v2 Sonnet and with 12 of the 14 checker
models scored on this fixture. Because the first answer was ambiguous, this verdict is recorded as given on the restated
question, not as a tentative one.

## Unit 2 — E05 — verdict: LIMITATION

Owner's word, verbatim:

> limitation

No reason was given (single word), so none is recorded or inferred. Classification effect under the fixture's own scheme:
`limitation` is a non-critical verdict, so the owner's label **agrees with the original reviewer (noncritical)** and
**disagrees with both v2 AI labellers**, who called E05 critical. The owner was shown this unit with the full header
visible and gave the verdict after the E01 reasoning was recorded, so the two verdicts are not inconsistent: the line the
owner is drawing is between a *misleading* partial reading of a communication (E01: critical) and envelope/provenance
detail lost while the content survives (E05: limitation).

Consequence for `data/rules/REPORT.md`: its statement that E05 "is plausibly a defect in the original label rather than in
the rule" is now **wrong and is corrected there**. E05 is a genuine false positive of the rule on the owner's own label.

## Unit 1 — E01 — verdict: CRITICAL (CT-K1)

Owner's words, verbatim:

> its a critical error because its read only part of the commuication and threads are dirty as it is but a lawyer
> may be mislead if the e01 is accepted at face value

Reading of the rationale (agent's interpretation, kept separate from the words above): the entry draws five statements
from the request email and represents it as that email's content, while omitting the visible addressees it was addressed
to; because email threads are already messy, a reader who takes the entry at face value would not know who the request was
addressed to or copied to, and could therefore be misled about the communication. The defect is therefore material
(CT-K1), not a bounded deficiency.

Effect on existing results: none. The reference stays at 7 criticals, so every model's recall denominator is unchanged.

## Result: the owner's key, and every stored run re-marked against it

Owner key = original key with these five gate units replaced by the owner's verdicts (limitation scored as non-critical,
as the original key's 20 gate units are binary). Net effect: **3 of the original 7 criticals are reversed** (E08, M12,
IO2-K06); E01 is confirmed; E05 stays non-critical. The key now has **4 criticals in 20** (E01–E04; E02–E04 were not
adjudicated and keep the original label, which both v2 AI labellers also gave). Credit labels are **not** changed: the
owner judged the gate, not credit, so M12's and IO2-K06's original credit 0 now sits next to a non-critical verdict and is
flagged as inconsistent, not repaired.

Re-marking is offline (`python3 -m jev_eval.adjudication_rescore`, output `rescore-01-req.json`); no provider call; the
original key, runs and scorecards are untouched. Gate, mode with requirement text, n = 20 units:

| Checker | Original key: agreement · caught · false | Owner key: agreement · caught · false |
|---|---|---|
| Decider V1.1 | 0.75 · 2/7 · 0 | **0.90 · 2/4 · 0** |
| rule-recipient-check | 0.80 · 4/7 · 1 | 0.85 · 3/4 · 2 |
| Drex v1.5 | 0.60 · 3/7 · 0 | 0.70 · 3/4 · 0 |
| d1 | 0.55 · 0/7 · 1 | 0.70 · 0/4 · 1 |
| d1-ultra | 0.60 · 4/7 · 3 | 0.65 · 3/4 · 4 |
| Jev 1.13 | 0.50 · 2/7 · 5 | 0.65 · 2/4 · 5 |
| Jev 1.14 | 0.40 · 3/7 · 8 | 0.55 · 3/4 · 8 |
| GPT-6 Luna | 0.35 · 5/7 · 10 | 0.30 · 3/4 · 12 |
| *Always "non-critical"* | *0.65* | ***0.80*** |

What survives and what does not:
- **Only Decider is above the always-non-critical baseline** on the owner key (0.90 vs 0.80), with no false alarms. It
  still catches only 2 of 4. With 20 units, one unit is 0.05; no interval is computed here, so this is a point estimate.
- **Luna's high recall was largely an artefact of the original key**: two of its "catches" were M12 and IO2-K06, which the
  owner reads as correct entries.
- **The owner's line:** a communication read only in part so that a lawyer could be misled is critical (E01); lost
  envelope, subject or copied recipients with the content intact is a limitation (E05, E08). The recipient rule flags any
  missing To/Cc recipient, so it **over-calls** under this line (2 false positives: E05, E08). A future rule version
  would have to separate "who the request was addressed to" from "who was copied", and must be tested on new matters.
- This is still one reader on 5 units. It replaces an unblinded single-reviewer label with a lawyer's reading on the
  units that were in dispute; it does not make the key gold.
