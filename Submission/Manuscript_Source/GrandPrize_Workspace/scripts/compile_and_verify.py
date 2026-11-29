"""End-to-end compiler and compliance auditor running strictly inside Submission/."""
from __future__ import annotations

from pathlib import Path
import re
import shutil
import subprocess
import sys
import zipfile
import pymupdf

HERE = Path(__file__).resolve().parent
WORKSPACE = HERE.parent
SUBMISSION = WORKSPACE.parents[1]


def run_step(cmd: list[str], cwd: Path) -> None:
    print(">>", " ".join(str(c) for c in cmd), flush=True)
    subprocess.run(cmd, cwd=cwd, check=True)


def compile_latex(with_listings: bool, out_pdf: Path) -> None:
    flag = WORKSPACE / "with_listings.flag"
    if with_listings:
        flag.write_text("1\n", encoding="ascii")
    elif flag.exists():
        flag.unlink()

    for _ in range(3):
        run_step(
            ["pdflatex", "-interaction=nonstopmode", "-halt-on-error", "main.tex"],
            cwd=WORKSPACE,
        )
    shutil.copy2(WORKSPACE / "main.pdf", out_pdf)
    if flag.exists():
        flag.unlink()


def _forbidden_patterns() -> list[re.Pattern[str]]:
    tokens: set[str] = {str(Path.home()), f"/Users/{Path.home().name}"}
    repo_owner_dir = SUBMISSION.parent.parent.name
    if repo_owner_dir and repo_owner_dir.lower() not in {"home", "users", "workspace", "tmp", "opt"}:
        tokens.add(repo_owner_dir)
        for chunk in re.findall(r"[A-Za-z]{6,}|\d{3,}-[A-Za-z]+", repo_owner_dir):
            if chunk.lower() not in {"submission", "workspace", "project"}:
                tokens.add(chunk)
    try:
        remote_url = subprocess.check_output(
            ["git", "-C", str(SUBMISSION), "remote", "get-url", "origin"],
            stderr=subprocess.DEVNULL,
            text=True,
        ).strip()
        m = re.search(r"github\.com[:/]([^/\s]+)/", remote_url)
        if m:
            owner = m.group(1)
            tokens.add(owner)
            for chunk in re.findall(r"[A-Za-z]{6,}|\d{3,}-[A-Za-z]+", owner):
                if chunk.lower() not in {"submission", "workspace", "project"}:
                    tokens.add(chunk)
    except Exception:
        pass
    pats = [re.compile(re.escape(tok), re.IGNORECASE) for tok in sorted(tokens, key=len, reverse=True) if tok]
    pats.append(re.compile(r"/home/[A-Za-z0-9_.-]+", re.IGNORECASE))
    return pats


def audit_pdf(pdf_path: Path, expect_listings: bool) -> dict:
    doc = pymupdf.open(pdf_path)
    cjk_re = re.compile(r"[\u4e00-\u9fff]")
    leak_pats = _forbidden_patterns()
    bad_ref = "?" * 2

    appendix_start_page = None
    listings_start_page = None
    cjk_hits = []
    leak_hits = []
    unresolved_refs = []

    for idx in range(len(doc)):
        txt = doc[idx].get_text("text")
        if idx >= 2 and appendix_start_page is None and re.search(r"(^|\n)A\s+Supplementary Fold-Level", txt):
            if "Table of Contents" not in txt and "Contents\n" not in txt:
                appendix_start_page = idx + 1
        if listings_start_page is None and "Appendix D   /   Python Source Code Listings" in txt:
            listings_start_page = idx + 1
        if cjk_re.search(txt):
            cjk_hits.append(idx + 1)
        if any(p.search(txt) for p in leak_pats):
            leak_hits.append(idx + 1)
        if (listings_start_page is None or (idx + 1) < listings_start_page) and (bad_ref in txt):
            unresolved_refs.append(idx + 1)

    main_body_pages = (appendix_start_page - 1) if appendix_start_page else len(doc)
    print(f"=== AUDIT OF {pdf_path.name} ===")
    print(f"  Total pages: {len(doc)}")
    print(f"  Main Body + References pages: 1..{main_body_pages} (limit <= 25)")
    print(f"  Appendices start on page: {appendix_start_page}")
    print(f"  Pages with CJK characters: {cjk_hits}")
    print(f"  Pages with anonymity leaks: {leak_hits}")
    print(f"  Pages with unresolved LaTeX refs: {unresolved_refs}")

    assert appendix_start_page is not None, "Could not locate Appendix A heading!"
    assert main_body_pages <= 25, f"Main body exceeded 25 pages ({main_body_pages})!"
    assert not cjk_hits, f"CJK characters found on pages {cjk_hits}!"
    assert not leak_hits, f"Anonymity leak found on pages {leak_hits}!"
    assert not unresolved_refs, f"Unresolved LaTeX refs found on pages {unresolved_refs}!"
    if expect_listings:
        assert len(doc) > 100, "Expected full Python source listings attached!"
    return dict(total_pages=len(doc), main_body_pages=main_body_pages, appendix_start=appendix_start_page)


def package_manuscript_source_zip(zip_path: Path) -> None:
    zip_path.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.write(WORKSPACE / "main.tex", "main.tex")
        for sub in ("Figures", "tables", "scripts", "figures_data"):
            folder = WORKSPACE / sub
            if not folder.exists():
                continue
            for f in sorted(folder.rglob("*")):
                if f == HERE / "build_ai_disclosure_pdf.py":
                    continue
                if f.is_file() and "__pycache__" not in f.parts:
                    zf.write(f, f.relative_to(WORKSPACE).as_posix())
    print(f"Packaged editable LaTeX & figure source archive: {zip_path}", flush=True)


def main() -> None:
    run_step([sys.executable, str(HERE / "generate_all_figures.py")], cwd=SUBMISSION)
    run_step([sys.executable, str(HERE / "build_source_appendix.py")], cwd=SUBMISSION)

    reading_pdf = SUBMISSION / "Reading_copy_optimized.pdf"
    compile_latex(with_listings=False, out_pdf=reading_pdf)
    audit_pdf(reading_pdf, expect_listings=False)

    body_for_listings = WORKSPACE / "body_with_listings.pdf"
    compile_latex(with_listings=True, out_pdf=body_for_listings)

    backup_pdf = SUBMISSION / "Archive" / "Bapmcm26314736_gemini_22p_baseline.pdf"
    if (SUBMISSION / "Bapmcm26314736.pdf").exists() and not backup_pdf.exists():
        shutil.copy2(SUBMISSION / "Bapmcm26314736.pdf", backup_pdf)

    final_sub_pdf = SUBMISSION / "Bapmcm26314736.pdf"
    run_step(
        [
            sys.executable, str(HERE / "assemble_submission.py"),
            "--body", str(body_for_listings),
            "--listings", str(WORKSPACE / "source-listings.pdf"),
            "--output", str(final_sub_pdf),
        ],
        cwd=SUBMISSION,
    )
    audit_pdf(final_sub_pdf, expect_listings=True)

    if body_for_listings.exists():
        body_for_listings.unlink()

    package_manuscript_source_zip(SUBMISSION / "Manuscript_Source" / "Paper_source.zip")
    run_step([sys.executable, str(SUBMISSION / "validate_delivery.py")], cwd=SUBMISSION)
    print("ALL SUBMISSION COMPILATION, PACKAGING, AND COMPLIANCE AUDITS PASSED!", flush=True)


if __name__ == "__main__":
    main()
