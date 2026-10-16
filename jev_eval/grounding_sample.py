"""legal_grounding_v1 passage sampler: Supreme Court of India 2023 judgments (AWS Open Data, CC BY 4.0).

Offline; reads the local PDF copy with pdftotext. Per data/grounding/CONTRACT.md:
- body = text strictly after "... of the Court was/were delivered by" and the judge-name line(s) that follow;
  documents without that line are skipped, never guessed;
- running headers, page numbers and A–H margin letters are removed;
- passage = 1–3 consecutive numbered paragraphs, 120–350 words; the first and last numbered paragraphs of a judgment
  are never used (the last absorbs the reporter's "Appeal allowed." sign-off);
- one passage per judgment; 60 main + 10 reserve, seed 20261016; split by judgment, 30 dev / 30 test.

    python3 -m jev_eval.grounding_sample check     # boundary check on 10 random documents -> stdout
    python3 -m jev_eval.grounding_sample build     # writes data/grounding/passages.jsonl (+ reserve)
"""

from __future__ import annotations

import hashlib
import json
import random
import re
import subprocess
import unicodedata
import sys
from pathlib import Path

from jev_eval.analyze import DATA

SRC = Path.home() / ".local/share/jev_eval/sci-judgments/2023/pdf"
OUT = DATA / "grounding"
SEED = 20261016

BOUNDARY = re.compile(r"(?:Judgment|Judgments|Order|Orders)\s+of\s+the\s+Court\s+(?:was|were)\s+delivered(?:\s+by)?\s*:?\s*$")
JUDGE_LINE = re.compile(r"^[A-Z][A-Z .,'’-]{2,80},\s*(?:C\.\s*)?J\.?\s*$")       # "M. R. SHAH, J." / "D. Y. CHANDRACHUD, CJI."
CJI_LINE = re.compile(r"^[A-Z][A-Z .,'’-]{2,80},\s*CJI\.?\s*$")
NOISE = [
    re.compile(r"^[A-H]$"),                                        # margin letters
    re.compile(r"^\d{1,4}$"),                                      # page numbers
    re.compile(r"^SUPREME COURT REPORTS$"),
    re.compile(r"^\[\d{4}\]\s+\d+\s+S\.C\.R\.(\s+\d+)?$"),           # "[2023] 1 S.C.R." / "[2023] 1 S.C.R. 1009"
    re.compile(r"^\[[A-Z][A-Z .,'’-]+(?:J|CJI)\.\]$"),               # "[M. R. SHAH, J.]" running judge header
    re.compile(r"^[A-Z0-9][A-Z0-9 &.,()'’/-]+\s+V(?:S)?\.\s+[A-Z0-9][A-Z0-9 &.,()'’/-]+$"),  # running case-title header
]
PARA_START = re.compile(r"^(\d{1,3})\.\s+\S")


def text_of(pdf: Path) -> str:
    """pdftotext output, NFKC-normalised (ligatures such as "ﬁ" -> "fi"), with stray Indic-script footnote glyphs removed."""
    t = subprocess.run(["pdftotext", "-enc", "UTF-8", str(pdf), "-"], capture_output=True, text=True, check=True).stdout
    return re.sub(r"[\u0900-\u0DFF]", "", unicodedata.normalize("NFKC", t))


NEW_BOUNDARY = re.compile(r"^JUDGMENT\s*/\s*ORDER OF THE SUPREME COURT$")
HEADING = re.compile(r"^(?:J\s*U\s*D\s*G\s*M\s*E\s*N\s*T|O\s*R\s*D\s*E\s*R|JUDGMENT|ORDER)$")
FOOTNOTE_NO = re.compile(r"^\d{1,2}$")                                # footnote numbers; page numbers have 3+ digits
GLUED_MARK = re.compile(r"(?<=[a-z”’])\d{1,2}(?=[\s.,;:”’]|$)")       # "plea1." -> "plea."; never after "." or ","


def is_header(l: str) -> bool:
    """Running page headers: case-title lines (mostly capitals, with ' v. ') and trailing '[JUDGE, J.]' lines."""
    if re.search(r"\[[A-Z][A-Z .,'’-]+(?:J|CJI)\.\]$", l):
        return True
    letters = [c for c in l if c.isalpha()]
    return bool(letters) and sum(c.isupper() for c in letters) / len(letters) > 0.9 and bool(re.search(r"\s[vV][sS]?\.\s", l))


def body_lines(text: str) -> list[str] | None:
    lines = [l.strip() for l in text.replace("\f", "\n").split("\n")]
    start = next((i for i, l in enumerate(lines) if BOUNDARY.search(l) or NEW_BOUNDARY.match(l)), None)
    if start is None:
        return None
    body, in_footnotes = [], False
    for l in lines[start + 1:]:
        if not l:
            continue
        if FOOTNOTE_NO.match(l):                       # page-bottom footnote numbers: skip them and their text
            in_footnotes = True
            continue
        if in_footnotes:
            if re.match(r"^[A-H]$", l) or re.match(r"^\d{3,4}$", l) or is_header(l) or l == "SUPREME COURT REPORTS":
                in_footnotes = False                   # margin letters, page number or header: footnotes are over
            else:
                continue
        if any(p.match(l) for p in NOISE) or is_header(l):
            continue
        body.append(GLUED_MARK.sub("", l))
    while body and (HEADING.match(body[0]) or JUDGE_LINE.match(body[0]) or CJI_LINE.match(body[0])):
        body.pop(0)
    return body


def paragraphs(body: list[str]) -> list[tuple[int, str]]:
    out, cur_no, cur = [], None, []
    for l in body:
        m = PARA_START.match(l)
        if m and (cur_no is None or int(m.group(1)) == cur_no + 1):   # only the next number starts a paragraph
            if cur_no is not None:
                out.append((cur_no, cur))
            cur_no, cur = int(m.group(1)), [l]
        elif cur_no is not None:
            cur.append(l)
    if cur_no is not None:
        out.append((cur_no, cur))
    joined = []
    for no, ls in out:
        s = ""
        for l in ls:
            if s.endswith("-") and l[:1].islower() and len(s) > 1 and s[-2].isalpha():
                s = s[:-1] + l                                       # de-hyphenate a word broken across lines
            else:
                s = (s + " " + l) if s else l
        joined.append((no, re.sub(r"\s+", " ", s).strip()))
    return joined


def passage_for(paras: list[tuple[int, str]], rng: random.Random) -> tuple[str, list[int]] | None:
    usable = paras[1:-1]                                            # never the first or the last numbered paragraph
    starts = list(range(len(usable)))
    rng.shuffle(starts)
    for s in starts:
        chosen, words = [], 0
        for no, t in usable[s:s + 3]:
            chosen.append((no, t))
            words += len(t.split())
            if words >= 120:
                break
        if 120 <= words <= 350:
            return " ".join(t for _, t in chosen), [no for no, _ in chosen]
    return None


def check(n=20):
    pdfs = sorted(SRC.glob("*.pdf"))
    rng = random.Random(SEED + 1)
    for pdf in rng.sample(pdfs, n):
        text = text_of(pdf)
        lines = [l.strip() for l in text.replace("\f", "\n").split("\n")]
        i = next((k for k, l in enumerate(lines) if BOUNDARY.search(l) or NEW_BOUNDARY.match(l)), None)
        print(f"=== {pdf.name}")
        if i is None:
            print("   NO BOUNDARY -> skipped")
            continue
        print("   before:", " | ".join(x for x in lines[max(0, i - 3):i] if x))
        print("   line  :", lines[i])
        body = body_lines(text)
        paras = paragraphs(body)
        print("   body starts:", " ".join(body[:2])[:160])
        print("   paragraphs:", len(paras), "| numbers", [p[0] for p in paras][:6], "...", [p[0] for p in paras][-3:])
        got = passage_for(paras, random.Random(SEED))
        print("   passage:", (got[1], got[0][:400]) if got else None)


def build():
    pdfs = sorted(SRC.glob("*.pdf"))
    rng = random.Random(SEED)
    rng.shuffle(pdfs)
    rows, skipped = [], {"no_boundary": 0, "no_passage": 0}
    for pdf in pdfs:
        if len(rows) >= 70:
            break
        body = body_lines(text_of(pdf))
        if body is None:
            skipped["no_boundary"] += 1
            continue
        got = passage_for(paragraphs(body), rng)
        if got is None:
            skipped["no_passage"] += 1
            continue
        passage, nos = got
        rows.append({"passage_id": f"sci2023:{pdf.stem}", "source_pdf": pdf.name,
                     "source_pdf_sha256": hashlib.sha256(pdf.read_bytes()).hexdigest(),
                     "paragraphs": nos, "words": len(passage.split()), "passage": passage})
    main, reserve = rows[:60], rows[60:]
    for i, r in enumerate(main):
        r["split"] = "dev" if i % 2 == 0 else "test"
    OUT.mkdir(parents=True, exist_ok=True)
    for name, rs in (("passages.jsonl", main), ("passages_reserve.jsonl", reserve)):
        (OUT / name).write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rs), encoding="utf-8")
    print(json.dumps({"main": len(main), "reserve": len(reserve), "skipped_while_sampling": skipped}, indent=1))


if __name__ == "__main__":
    {"check": check, "build": build}[sys.argv[1]]()
