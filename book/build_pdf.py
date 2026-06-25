#!/usr/bin/env python3
"""Build a clean, publish-style PDF of the book via pandoc + tectonic (XeTeX).

- Title page (title/subtitle/date), Contents, an "About This Book" note, then the chapters.
- Intro is an unnumbered front chapter; Chapters 1-11 are auto-numbered by the LaTeX book class
  (so we strip the "Chapter N — " text prefix to avoid double numbering).
- Tries a nice book serif (Palatino) and falls back to the default if the font isn't found.

Run from the repo root AFTER `brew install pandoc tectonic`:
    python3 book/build_pdf.py
"""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
CH = os.path.join(HERE, "chapters")
BUILD = os.path.join(HERE, "build")
os.makedirs(BUILD, exist_ok=True)

TITLE = "Buy Then Pray"
SUBTITLE = "An Honest Field Guide to Buying a Small Business"
DATE = "2026"
OUT = os.path.join(ROOT, "Buy-Then-Pray.pdf")

# chapter slug -> (full title, is_intro)
CH_TITLES = [
    ("00-intro", "What Are You Actually Buying?", True),
    ("01-asset-class", "The Asset Class Nobody Priced", False),
    ("02-data-lies", "How the Data Lies to You", False),
    ("03-how-risky", "How Risky Is It, Really?", False),
    ("04-vintage", "When You Buy Beats What You Buy", False),
    ("05-restaurant-myth", "The Restaurant Myth (and Other Lies You Believe)", False),
    ("06-what-default-costs", "What a Default Actually Costs", False),
    ("07-required-return", "What Return Should You Demand?", False),
    ("08-loan-truth", "Did the Loan Tell the Truth?", False),
    ("09-lender", "It's the Lender, Stupid (Or Is It?)", False),
    ("10-data-undefeated", "The Data, Undefeated", False),
    ("11-reading-a-deal", "Reading a Deal", False),
]

ABOUT = (
    "*A narrative companion to a reproducible research program built on the full SBA 7(a)/504 FOIA "
    "loan universe — roughly 1.9 million loans. Every number in this book traces back to that data. "
    "The people and individual deals named in its scenes — Dave, Maria, “the broker” — are "
    "clearly-labeled illustrative composites stitched together from loan-level medians; they are not "
    "real borrowers and their transactions are not real transactions. The lenders, sectors, states, "
    "and vintages, however, are real. When we quote a number, we mean it. When we invent a scene, we "
    "say so.*"
)


def body_md() -> str:
    parts = []
    # Front note as an unnumbered chapter
    parts.append("# About This Book {.unnumbered}\n\n" + ABOUT + "\n")
    for slug, title, is_intro in CH_TITLES:
        raw = open(os.path.join(CH, f"{slug}.md")).read().split("\n")
        # drop the existing first H1; we set our own heading
        out = []
        dropped = False
        for line in raw:
            if not dropped and line.startswith("# "):
                dropped = True
                continue
            out.append(line)
        body = "\n".join(out).strip()
        if is_intro:
            head = f"# {title} {{.unnumbered}}"
        else:
            head = f"# {title}"
        parts.append(f"{head}\n\n{body}\n")
    return "\n\n".join(parts)


def metadata_yaml(mainfont: str | None) -> str:
    lines = [
        "---",
        f'title: "{TITLE}"',
        f'subtitle: "{SUBTITLE}"',
        f'date: "{DATE}"',
        "documentclass: book",
        "classoption: [oneside]",
        'geometry: "margin=1.1in"',
        "fontsize: 11pt",
        "linestretch: 1.12",
        'toc-title: "Contents"',
        "colorlinks: true",
        "linkcolor: black",
        "urlcolor: black",
        "toccolor: black",
    ]
    if mainfont:
        lines.append(f'mainfont: "{mainfont}"')
    lines.append("---")
    return "\n".join(lines) + "\n"


def update_book_md_title():
    """Keep the git BOOK.md front matter title in sync with the new title."""
    p = os.path.join(HERE, "BOOK.md")
    lines = open(p).read().split("\n")
    for i, l in enumerate(lines):
        if l.startswith("# "):
            lines[i] = f"# {TITLE}"
            if i + 1 < len(lines) and lines[i + 1].startswith("## "):
                lines[i + 1] = f"## {SUBTITLE}"
            break
    open(p, "w").write("\n".join(lines))
    print("updated book/BOOK.md title ->", TITLE)


HEADER_TEX = r"""
% Clean, minimalist page style: no running header, page number centered in the footer.
% (Avoids the starred-chapter running-header quirk and reads like a modern trade book.)
\usepackage{fancyhdr}
\pagestyle{fancy}
\fancyhf{}
\fancyfoot[C]{\thepage}
\renewcommand{\headrulewidth}{0pt}
\fancypagestyle{plain}{%
  \fancyhf{}%
  \fancyfoot[C]{\thepage}%
  \renewcommand{\headrulewidth}{0pt}%
}
% A little more space after chapter titles.
\usepackage{titlesec}
\titlespacing*{\chapter}{0pt}{30pt}{28pt}
% Number CHAPTERS only; keep in-chapter section titles as clean, unnumbered headers
% (trade-book feel, not textbook "1.2.3").
\setcounter{secnumdepth}{0}
"""


def run(mainfont):
    body = os.path.join(BUILD, "body.md")
    meta = os.path.join(BUILD, "metadata.yaml")
    hdr = os.path.join(BUILD, "header.tex")
    open(body, "w").write(body_md())
    open(meta, "w").write(metadata_yaml(mainfont))
    open(hdr, "w").write(HEADER_TEX)
    cmd = [
        "pandoc", meta, body, "-o", OUT,
        "--pdf-engine=tectonic",
        "--toc", "--toc-depth=1",
        "--top-level-division=chapter",
        "--number-sections",
        f"--include-in-header={hdr}",
    ]
    print("running:", " ".join(cmd), f"(mainfont={mainfont})")
    r = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)
    if r.returncode != 0:
        sys.stderr.write(r.stdout[-3000:] + "\n" + r.stderr[-3000:] + "\n")
    return r.returncode == 0


if __name__ == "__main__":
    update_book_md_title()
    # try a nice serif first, fall back to default LaTeX font if unavailable
    ok = run("Palatino")
    if not ok:
        print("Palatino failed; retrying with default font...")
        ok = run(None)
    if ok and os.path.exists(OUT):
        sz = os.path.getsize(OUT)
        print(f"\nPDF OK -> {OUT} ({sz/1024:.0f} KB)")
    else:
        sys.exit("PDF build failed.")
