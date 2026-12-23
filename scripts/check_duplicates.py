"""Find practice questions that appear in more than one set, by comparing their wording.

Run ./scripts/setup.sh once, then:  uv run scripts/check_duplicates.py
It writes duplicates.md. Only question numbers and scores are saved, no question text.

How it works: each question and its options become a list of words weighted by how rare they are
(TF-IDF). Two questions match when the cosine similarity of their lists is at least THRESHOLD.
This finds copied or lightly edited questions. It misses the same idea in different words.

Matthew Purcell's PDF has to be downloaded by hand (see README.md). Without it, that set is skipped.
"""

import html
import itertools
import json
import math
import re
import subprocess
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import NamedTuple

from pypdf import PdfReader

THRESHOLD = 0.45
ROOT = Path(__file__).resolve().parent.parent
REPOS = ROOT / "repos"
UTKARSH = "claude-architect-exam-guide"
PAUL = "claude-certified-architect"
PREPORATO = "claude-certification-guide"
DIP4K = "claude_cert_architect_foundation_prep"
MINE = "own questions"
# One file saved by setup.sh, at this commit of Amey-Thakur/CLAUDE-CERTIFICATIONS
THAKUR = "thakur-question-bank.json"
THAKUR_COMMIT = "e921bd2084dfcf1b6f77cb0ef95cb0975ed332df"
# set name: (file in pdfs/, first page, last page, question pattern)
PDFS = {
    "Purcell": (
        "purcell-practice-questions-v2.pdf",
        3,
        21,
        r"Question (\d\.\d+)[^\n]*\n(.*?)(?=Question \d\.\d+ |Scenario \d:|\Z)",
    ),
    "official samples": (
        "exam-guide-v1.2.pdf",
        27,
        36,
        r"Question\s+(\d+)\b(.*?)Correct",
    ),
}
OPTIONAL = "Purcell"
# A different count means that a file's format changed and the patterns here need a look.
EXPECTED = {f"utkarsh1agarwal {n}": 60 for n in range(1, 7)} | {
    "paullarionov main": 60,
    "paullarionov practical": 60,
    "preporato": 30,
    "Thakur practice": 50,
    "Thakur mocks": 45,
    "dip4k bank": 385,
    "Purcell": 60,
    "official samples": 12,
    MINE: 26,
}
STOP = {
    "the",
    "a",
    "an",
    "of",
    "to",
    "and",
    "in",
    "is",
    "for",
    "on",
    "that",
    "it",
    "with",
    "your",
    "you",
    "this",
    "are",
    "as",
    "be",
    "by",
    "or",
    "which",
    "what",
    "from",
    "at",
    "when",
    "how",
    "not",
}


class Question(NamedTuple):
    group: str
    number: str
    text: str


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def pdf_text(path: Path, first: int, last: int) -> str:
    """Text of some pages, without the headers and footers that repeat on each one."""
    pages = PdfReader(path).pages[first - 1 : last]
    text = "\n".join(page.extract_text() for page in pages)
    repeated = (
        r"^[ \t]*(Claude Certification Program\s+Exam guide"
        r"|CCAR-F Practice Questions v2 · Matthew Purcell.*|(Page )?\d+( of \d+)?)[ \t]*$"
    )
    return re.sub(repeated, "", text, flags=re.MULTILINE)


def load() -> list[Question]:
    found: list[Question] = []
    for n in range(1, 7):
        text = read(REPOS / UTKARSH / "mock-exam" / f"exam-{n}-questions.md")
        pattern = r"\n\*\*Q?(\d+)\.[^*\n]*\*\*(.*?)(?=\n\*\*Q?\d+\.[^*\n]*\*\*|\n## |\n---|\Z)"
        for number, body in re.findall(pattern, text, re.DOTALL):
            found.append(Question(f"utkarsh1agarwal {n}", number, body))

    for name, file in (("main", "questions"), ("practical", "practical/questions")):
        for q in json.loads(read(REPOS / PAUL / "exams/ccar-f" / f"{file}.en.json"))[
            "questions"
        ]:
            body = " ".join([q["scenario"], q["question"], *q["options"].values()])
            found.append(Question(f"paullarionov {name}", str(q["id"]), body))

    data = json.loads(read(REPOS / PREPORATO / "practice/cca-f.json"))
    for i, q in enumerate(data["questions"] if isinstance(data, dict) else data, 1):
        found.append(
            Question("preporato", str(i), " ".join([q["stem"], *q["options"].values()]))
        )

    if (REPOS / THAKUR).exists():
        for q in json.loads(read(REPOS / THAKUR))["questions"]:
            if q["exam"] == "architect-foundations":
                group = "practice" if q["source"] == "practice" else "mocks"
                number = q["id"].removeprefix("architect-foundations-")
                body = " ".join([q["question"], *q["options"].values()])
                found.append(Question(f"Thakur {group}", number, body))

    for path in sorted((REPOS / DIP4K / "practice_exam_bank_300").glob("set_*.md")):
        for number, body in re.findall(
            r"\n### Q(\d+)\.?(.*?)(?=\n### Q\d+|\Z)", read(path), re.DOTALL
        ):
            label = f"set {path.name[4:6]} Q{number}"
            found.append(Question("dip4k bank", label, body.split("<details")[0]))

    for name, (file, first, last, pattern) in PDFS.items():
        path = ROOT / "pdfs" / file
        if not path.exists():
            print(f"Skipped {name}: {path.relative_to(ROOT)} is missing")
            continue
        for number, body in re.findall(pattern, pdf_text(path, first, last), re.DOTALL):
            found.append(Question(name, number, body))

    # Spacing in the page may change when it is reformatted, so allow for any.
    source = read(ROOT / "practice.html").split("const DOC", 1)[1]
    for i, block in enumerate(re.split(r"\{\s*t:\s*'", source)[1:], 1):
        stem = re.search(r"\bs:\s*'(.*?)',\s*o:\s*\[", block, re.DOTALL)
        options = re.findall(r"^\s*\['(.*?)',\s*'", block, re.MULTILINE)
        if stem and len(options) == 4:
            body = re.sub(r"<[^>]+>", "", " ".join([stem[1], *options]))
            found.append(Question(MINE, str(i), html.unescape(body)))
    return found


def matches(questions: list[Question]) -> list[tuple[float, Question, Question]]:
    counts = [
        Counter(w for w in re.findall(r"[a-z_0-9]+", q.text.lower()) if w not in STOP)
        for q in questions
    ]
    in_questions = Counter(w for c in counts for w in c)
    vectors = []
    for c in counts:
        v = {
            w: (1 + math.log(n)) * math.log(len(counts) / in_questions[w])
            for w, n in c.items()
        }
        length = math.sqrt(sum(x * x for x in v.values())) or 1
        vectors.append({w: x / length for w, x in v.items()})
    result = []
    for (p, a), (q, b) in itertools.combinations(zip(questions, vectors), 2):
        if len(a) > len(b):
            a, b = b, a
        score = sum(x * b.get(w, 0) for w, x in a.items())
        if score >= THRESHOLD:
            result.append((score, p, q))
    return sorted(result, key=lambda m: -m[0])


def commit(repo: str) -> str:
    command = ["git", f"--git-dir={REPOS / repo / '.git'}", "rev-parse", "HEAD"]
    return subprocess.run(
        command, check=True, capture_output=True, text=True
    ).stdout.strip()


def main() -> None:
    questions = load()
    # Only Purcell's PDF is optional, because it has to be downloaded by hand.
    skipped = [OPTIONAL] if not (ROOT / "pdfs" / PDFS[OPTIONAL][0]).exists() else []
    counts = Counter(q.group for q in questions)
    wrong = [
        f"{g}: {counts[g]}, expected {n}"
        for g, n in EXPECTED.items()
        if counts[g] != n and g not in skipped
    ]
    if wrong:
        sys.exit(
            "Stopped, duplicates.md was not changed. Unexpected number of questions in "
            + "; ".join(wrong)
            + ".\nRun ./scripts/setup.sh. If a set really changed, update EXPECTED and the patterns."
        )
    pairs = matches(questions)
    groups: defaultdict[tuple[str, str], list[tuple[float, Question, Question]]]
    groups = defaultdict(list)
    for pair in pairs:
        groups[pair[1].group, pair[2].group].append(pair)

    out = [
        "# Overlap between practice sets",
        "",
        (
            f"Written by `scripts/check_duplicates.py`. {len(questions)} questions compared; a match is a "
            f"wording similarity of {THRESHOLD} or more, where 1 is identical. "
            "The same idea in different words can slip through."
        ),
        "",
    ]
    if skipped:
        out += [f"**Not included, because the PDF is missing:** {OPTIONAL}.", ""]
    out += [
        "| Set | Other set | Questions matched | In the other set |",
        "|---|---|---|---|",
    ]
    for (a, b), found in sorted(groups.items(), key=lambda g: -len(g[1])):
        left, right = {p.number for _, p, _ in found}, {q.number for _, _, q in found}
        out.append(
            f"| {a} | {b} | {len(left)} of {counts[a]} | {len(right)} of {counts[b]} |"
        )
    quiet = [g for g in counts if not any(g in key for key in groups)]
    out += ["", f"No matches: {', '.join(quiet) or 'none'}.", "", "## Every match", ""]
    out += ["| Similarity | Question | Matches |", "|---|---|---|"]
    out += [
        f"| {s:.2f} | {p.group} #{p.number} | {q.group} #{q.number} |"
        for s, p, q in pairs
    ]
    out += ["", "## Versions compared", ""]
    out += [
        f"- `{repo}` at `{commit(repo)}`" for repo in (UTKARSH, PAUL, PREPORATO, DIP4K)
    ]
    out.append(f"- `Amey-Thakur/CLAUDE-CERTIFICATIONS` at `{THAKUR_COMMIT}`")
    (ROOT / "duplicates.md").write_text("\n".join(out) + "\n", encoding="utf-8")
    print(f"{len(questions)} questions, {len(pairs)} matches. Saved to duplicates.md")


if __name__ == "__main__":
    main()
