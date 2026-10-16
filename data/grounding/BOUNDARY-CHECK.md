# legal_grounding_v1 — passage boundary check (contract: "hand check of boundaries on 10 random documents")

Run: `python3 -m jev_eval.grounding_sample check` (20 random documents, seed 20261017). Read by the assistant; recorded
before any writer call. Defects found and fixed, in order:

| Round | Defect | Fix |
|---|---|---|
| 1 | 3/10 documents had no detected boundary: newer PDFs use "JUDGMENT / ORDER OF THE SUPREME COURT" / "JUDGMENT" / judge line | Added that boundary and heading skip |
| 1 | Newer running headers ("X v. Y … 229", "ANR. [JUDGE, J.]") not removed | Header rule: mostly-capital lines containing " v. ", and lines ending "[NAME, J.]" |
| 1 | Page-bottom footnotes (bare 1–2 digit lines, then text) merged into judgment paragraphs; markers glued to words ("plea1") | Skip footnote text until the next margin letter, page number or header; strip glued markers |
| 2 | Marker rule deleted real numbers after "." ("06.09.2022" -> "06..2022", "No.1" -> "No.") | Markers only after a lower-case letter or closing quote; table-tested on 11 cases (dates, "No.1", "9.1", "A6", "Rs.10", "Article 21" intact) |
| 2 | "The following Judgment of the Court was delivered :" (no "by") not detected | "by" optional |
| 3 | Ligatures ("ﬁ") and a stray Indic-script footnote glyph | NFKC normalisation; Indic-script code points removed (English judgments only) |

Final check: 20/20 boundaries detected; 3 documents yield no 120–350-word passage (short judgments; skipped by design).
Three full passages read end to end: no headnote, counsel, header, margin-letter or footnote text; paragraph numbers
and dates intact. Known residue left as in source: occasional missing space after a full stop ("CW-1.The"), passages
that largely quote earlier judgments (kept: attribution of quoted text is part of the task).
