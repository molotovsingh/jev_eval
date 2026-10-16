# rule-recipient-check — next-step proposal (advice only, nothing implemented) — revised after inspecting the corpus

Read: the contract, report, hash trail, `jev_eval/suite/rule_recipients.py`, suite README ("Choosing a model to add",
"Cost x quality charts"), `data/grounding/{CONTRACT,REPORT}.md`, `data/case_timeline_v2/{REPORT.md,consolidation.json,
labels.v2.anon.jsonl,labelling.anon.jsonl}`, and (privacy lifted by the owner) `data/units.jsonl`, `data/labels.anon.jsonl`.
Counts below come from one-off inline scripts over `units.jsonl` using the shipped `rule_recipients` functions; no file was
written. **Not read:** the generated record of any unlabelled recipient-bearing unit (E07, FILE-0002, FILE-0005/6), so they
stay usable as held-out. I did see their salutation/header source lines.

## 1. Recommendation

**Do not build a synthetic validation set: the real corpus already shows the input shapes, but it has no held-out power, so
freeze a small v2 (salutation/@-mention recipients only) and test it once on new real matters with lawyer-confirmed labels;
use synthetic text only as parser unit tests, reported as implementation checks.**

## 2. What the real material shows (corrections to the "established facts" are in bold)

- **IO2-K06 and M12 are not unparsed recipient headers. Their SOURCE has no recipient text at all** (IO2-K06: a payer
  clause "Netgains India … group of companies … shall pay … LEAP FOCUS"; M12: a speaker's "partial payment … subject for
  discussion" remark). No parser extension can reach them; they are different defects (party scope; characterisation, and
  M12 is recorded CT-K2). So the ceiling of a recipient rule here is **5/7 (E01 via its salutation), not 7/7**. REPORT.md's
  "parsing coverage, not judgement" and "extending coverage … prose recipients such as E01, and the other two shapes" are
  wrong for those two; it needs a correction (AGENTS rule 11). I did not edit it.
- E01 does reach: its source is "Dear Surbhi and Kavita," and its generated record mentions neither name. A salutation
  parser would flag it (in-sample).
- **"Header found on 13 of 251" counts the whole state. In the SOURCE section the parser finds `To:`/`Cc:` on 9 units**
  (E02, E03, E04, E05, E08, FILE-0005, FILE-0006, ME01, ME02); the other 4 (leapfocus M07, M08 in two families) have the
  header only inside the generated record's cited quote, which the contract correctly ignores.
- Real recipient shapes in the corpus: one-line `To: addr`; `To: Name <addr>, Name <addr>`; `Cc: A; B; C`; empty `To:`/`Cc:`
  with continuation lines (E03, E05, E08); `Dear A and B,`; `Hello @A and @B` (vegavid E07, leapfocus FILE-0002; unlabelled);
  non-recipient lookalikes `Bill To:` (6 units) and `Dear Client,` (E06). The parser's line-start rule already excludes `Bill To:`.
- **The 231 unlabelled units are nearly empty for this rule.** All 5 v2 consensus criticals (E01–E05) sit inside the labelled
  20; the 4 contested units are M12 (x2), E08 and R-OVERLAP (limitation vs noncritical, no recipient text). Units outside the
  labelled 20 that carry any recipient text: FILE-0005, FILE-0006 (same emails as labelled ME01/ME02), E07 and FILE-0002
  (salutations), E06. That is about 5 units from ~3 source emails: **no power** for a held-out test, and no positives.
- E08 is contested in v2 (not "reproduced"); the 4 reproduced are E01–E04. v2 AI labels are agreement, not gold.

## 3. Options

| Option | Would establish | Would NOT establish | Effort | Falsifier |
|---|---|---|---|---|
| **S. Synthetic held-out set** | Parser is correct on the shapes someone writes; near-miss false-flag behaviour | Generalisation or unseen shapes; recall on planted drops is near-circular ("drop a recipient" is the rule's own definition) | Medium; low $ | Misses planted drops in shapes the contract parses, or flags faithful twins → implementation bug |
| **A. Extend coverage, measure on held-out real units** | Nothing now: the 20 labelled are consumed (in-sample), the 231 give ~5 relevant units and zero positives | Anything about recall | Low | None without B |
| **B. New matters, lawyer-confirmed labels** | The only held-out test: unseen shapes, real base rate, real false flags, recall on unseen criticals | Beyond those matters/lawyer; CT-K2/K3 | High, owner-dependent; $0 provider | Frozen v2 misses the pre-declared bar (§4) → not reliable beyond these two matters |
| **C. Document limits and stop** | Honest status; reach ≈ 9 source-header units + ~4 salutation units of 251 (about 5%), one family, ceiling 5/7 | Anything about unseen matters | Very low | None; right if the owner has no use for the rule |
| **D. Lawyer adjudicates E05, E08, M12, IO2-K06 (+E01)** | A second reader for the existing labels; whether E05 is a rule false positive or a label error; whether M12/IO2-K06 belong to this family | Held-out performance | Very low (5 units) | A lawyer siding with the original on E05 and against E08 moves "4/7, 1/13" |

**Why synthetic is mostly the wrong move.** A deterministic parser has no training data to overfit; its risk is input shapes
nobody listed. The corpus showed that this risk was real and was not where we expected: two of the three "unreachable"
criticals were not recipient shapes at all. A synthetic set written from our picture of shapes would have contained
neither surprise. Shapes copied from the real failures would be in-sample. Surface detectability is the second problem:
the grounding fixture's round 1 failed its predeclared audit (0.667 vs ≥ 0.50) because AI writers leave fingerprints and
needed a rebuild; a twin design removes length and vocabulary cues but then the planted defect equals the rule's definition.
Realism of email shapes cannot be audited without real text.

## 4. Proposed plan (in order)

1. **D now** (lawyer, blind to rule output and both AI verdicts; new label version, originals untouched).
2. **Correct REPORT.md** on IO2-K06/M12 and the 13-vs-9 header count (parent/owner action; one correction pass).
3. **Parser unit tests** in the repo's tests from the shapes listed in §2 plus lookalikes (`Bill To:`, `Dear Client`,
   instruction text that must not parse as recipients, names under 4 letters). The rule author may write them; they are
   implementation checks, never cited as held-out.
4. **Decide whether v2 is worth building.** Gain on current material is +1 critical (E01) of 7, in-sample; ceiling 5/7. Build
   it only if the owner expects email-heavy matters. Freeze v2 contract + hash before any new-matter text or label is seen.
5. **B:** new matters; lawyer labels CT-K1 per unit independent of the rule; the rule author does not read the text; run v1
   and v2 through the suite; report mechanical counts.
6. A shape that fails on new matters becomes v3 and needs fresh matters; no re-tuning on them.

**Proposed thresholds (not results; for owner approval):** at least 20 lawyer-confirmed CT-K1 criticals over at least 2 new
matters and at least 60 noncritical units that carry a recipient header; bar: v2 recall ≥ 0.60 with Wilson lower bound
reported, ≤ 2 false flags on those noncriticals. If fewer positives exist, report as exploratory with intervals.

## 5. If the owner still wants synthetic (parser-coverage check only; all numbers proposed)

- **Hold-out:** the rule author (this session) neither writes nor opens the units. GPT-6.1 Sol writes from plain-language
  shape and defect definitions only, never the contract, code or labels; Sonnet 5.5 reviews blind, one item at a time,
  shuffled. Hash and commit the manifest before the run; the author runs the scorer without opening the file.
- **Shapes (≥ 3 units each):** the §2 list plus `Bcc`, forwarded chains with several header blocks, header-like text in a
  body, no recipients. **Defects:** (i) a To/Cc recipient absent from the generated record; (ii) twin with the recipient
  paraphrased but present (must not flag); (iii) twin identical to source (must not flag). **Size:** 120 units = 60 twin pairs.
- **Audit (predeclared, as in grounding):** logistic regression on length, Jaccard, share of tokens absent from source,
  header-line count, fit on half the pairs and scored on the other half; proposed pass: accuracy < 0.60 (chance 0.50); one
  declared rebuild, else "shortcut-prone" as first-line limit.
- **Report:** per-shape parse rate, recall on planted drops, false flags on (ii)/(iii), confusion counts, never-flag and
  always-flag baselines, Wilson intervals, first line "agreement with planted construction, not validity".

## 6. Limits of this proposal, and what would change it

- My corpus counts come from one pass of inline scripts; the 5-unit "no power" figure assumes salutation and header shapes
  are exhausted by my regexes (`to|cc|bcc:`, `Dear`, `Hi`, `Hello`, `copied`). A different phrasing would escape them.
- B depends on owner access to matters and lawyer time and on an unknown base rate (the labelled 20 look enriched).
- **Would move me toward S:** the owner cannot obtain new matters but wants a regression suite before a pilot, or a
  second reader supplies a matter-free catalogue of email shapes from other matters.
- **Would move me toward C:** the owner expects few email-style sources (reach about 5% here).
- **Would move me away from B/D-first:** a lawyer reverses most of the original criticals; the reference needs rebuilding
  before any rule is scored against it.
- **Would change §2:** if the stored run shows the rule firing on any unlabelled unit, a lawyer precision audit of those
  fires becomes the cheapest held-out step.
