"""Render three evidence page images per source paper for the report appendix.

Sources are the publisher PDFs already present in the project. The script only
renders pages; it does not alter the PDFs or invent content.
"""

import re
from pathlib import Path

import fitz

ROOT = Path(r"d:\Master Exers\Big Data\Recomendation_System")
PAPERS = ROOT / "docs" / "References" / "Papers"
DEST = (
    ROOT
    / "docs"
    / "Project"
    / "Main"
    / "report"
    / "Research_Methods"
    / "MauBaoCao_Latex_Test"
    / "figures"
)

SPECS = [
    ("01_TOIS2022_DataLeakage_RS_OfflineEvaluation.pdf", "ji"),
    ("02_TOIS2023_Reproducing_PopularityBias_EvaluationStrategies.pdf", "daniil"),
    ("03_RecSys2025_TimeToSplit.pdf", "gusak"),
    ("04_RecSys2026_ConvergentValidity_OfflineEvaluation.pdf", "parajuli"),
    ("05_TOIS2022_Bias_Debias_Survey.pdf", "chen"),
]

CONCLUSION = re.compile(r"\b(?:CONCLUSION|CONCLUSIONS|DISCUSSION AND CONCLUSION)\b", re.I)
METHOD = re.compile(
    r"\b(?:METHODOLOGY|METHOD|METHODS|APPROACH|EXPERIMENTAL SETUP|"
    r"EXPERIMENTAL DESIGN|EVALUATION SETUP|PROPOSED METHOD)\b",
    re.I,
)


def find_pages(doc):
    n = len(doc)
    texts = [doc[i].get_text() for i in range(n)]

    conclusion_hits = [
        i for i, t in enumerate(texts) if i >= n // 2 and CONCLUSION.search(t)
    ]
    conclusion = conclusion_hits[0] if conclusion_hits else n - 2

    method_hits = [
        i
        for i, t in enumerate(texts)
        if 1 <= i < conclusion and METHOD.search(t) and len(t) > 1200
    ]
    method = method_hits[0] if method_hits else 1

    if not (0 < method < conclusion < n):
        raise RuntimeError(f"Bad page order: first=0 method={method} conclusion={conclusion} n={n}")
    return 0, method, conclusion


def main():
    DEST.mkdir(parents=True, exist_ok=True)
    for pdf_name, short in SPECS:
        doc = fitz.open(PAPERS / pdf_name)
        first, method, conclusion = find_pages(doc)
        for part, page_no in (("first", first), ("method", method), ("conclusion", conclusion)):
            pix = doc[page_no].get_pixmap(matrix=fitz.Matrix(1.5, 1.5), alpha=False)
            out = DEST / f"appendix_{short}_{part}.png"
            pix.save(out)
            print(f"SAVED={out.name} PAGE={page_no + 1} PAGES={len(doc)}")
        doc.close()


if __name__ == "__main__":
    main()
