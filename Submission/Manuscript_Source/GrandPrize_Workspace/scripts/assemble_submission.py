"""Assemble competition-ready Bapmcm26314736.pdf from Reading_copy_optimized.pdf + source-listings.pdf."""
from __future__ import annotations

import argparse
from pathlib import Path
import pymupdf

HERE = Path(__file__).resolve().parent
PAPER_DIR = HERE.parent


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--body", type=Path, default=PAPER_DIR / "Reading_copy_optimized.pdf")
    parser.add_argument("--listings", type=Path, default=PAPER_DIR / "source-listings.pdf")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()

    with pymupdf.open(args.body) as paper, pymupdf.open(args.listings) as code:
        start = len(paper)
        toc = paper.get_toc()
        paper.insert_pdf(code)
        for i in range(start, len(paper)):
            page = paper[i]
            page.insert_text((71, 46), "Team # apmcm26314736", fontname="tiro", fontsize=10)
            label = f"Page {i + 1}"
            right = page.rect.width - 71
            w_lbl = pymupdf.get_text_length(label, fontname="tiro", fontsize=10)
            page.insert_text((right - w_lbl, 46), label, fontname="tiro", fontsize=10)
            page.draw_line((71, 51), (right, 51), width=0.35)
        toc.append([1, "Appendix D: Complete Python Source Listings", start + 1])
        paper.set_toc(toc)
        paper.set_metadata({
            "title": "Forecasting Delayed Converter Flue-Gas Channels from Flame Spectra and Oxygen Records under an Uncertain Clock",
            "author": "",
            "subject": "2026 APMCM Problem B - Team apmcm26314736",
            "creator": "LaTeX",
            "producer": "PyMuPDF",
        })
        args.output.parent.mkdir(parents=True, exist_ok=True)
        paper.save(args.output, garbage=4, deflate=True)
        print(f"Assembled {args.output}: {start} body/appendix pages + {len(code)} source pages = {len(paper)} total pages.")


if __name__ == "__main__":
    main()
