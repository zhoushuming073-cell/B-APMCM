"""Typeset anonymized Python source listings for Appendix D inside Submission."""
from __future__ import annotations

from pathlib import Path
import re
import subprocess
import textwrap
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.colors import HexColor

HERE = Path(__file__).resolve().parent
WORKSPACE = HERE.parent
SUBMISSION = WORKSPACE.parents[1]
TABLES_DIR = WORKSPACE / "tables"


def _dynamic_redactions() -> list[tuple[str, str]]:
    pairs: list[tuple[str, str]] = [(str(Path.home()), "[workspace]")]
    owner_dir = SUBMISSION.parent.parent.name
    if owner_dir and owner_dir.lower() not in {"home", "users", "workspace", "tmp", "opt"}:
        pairs.append((owner_dir, "[repository-owner]"))
    try:
        remote_url = subprocess.check_output(
            ["git", "-C", str(SUBMISSION), "remote", "get-url", "origin"],
            stderr=subprocess.DEVNULL,
            text=True,
        ).strip()
        m = re.search(r"github\.com[:/]([^/\s]+)/", remote_url)
        if m:
            pairs.append((m.group(1), "[repository-owner]"))
    except Exception:
        pass
    return pairs


REDACTIONS = _dynamic_redactions()


def sanitize_line(line: str) -> str:
    s = re.sub(r"(github\.com/)[^/\s]+(/B-APMCM)", r"\1[repository-owner]\2", line)
    s = re.sub(r"/home/[A-Za-z0-9_.-]+", "[workspace]", s)
    for target, repl in REDACTIONS:
        if target:
            s = s.replace(target, repl)
    return s.expandtabs(4).encode("ascii", "backslashreplace").decode("ascii")


def main() -> None:
    TABLES_DIR.mkdir(parents=True, exist_ok=True)
    support_code = SUBMISSION / "Supporting_Materials" / "Source_Code"
    ext_code = SUBMISSION / "Optimization_Deliverables" / "scripts"

    files = []
    for base, prefix in [
        (support_code, "Source_Code"),
        (ext_code, "Supplementary_Experiments"),
        (HERE, "Manuscript_Figure_And_Build_Scripts"),
    ]:
        for f in sorted(base.rglob("*.py")):
            if "__pycache__" in f.parts or f == HERE / "build_ai_disclosure_pdf.py":
                continue
            rel = f"{prefix}/{f.relative_to(base).as_posix()}"
            files.append((rel, f))

    out_pdf = WORKSPACE / "source-listings.pdf"
    pdf = canvas.Canvas(str(out_pdf), pagesize=A4, pageCompression=1)
    pdf.setTitle("2026 APMCM Problem B - Appendix D Python Source Listings")
    pdf.setAuthor("")
    pdf.setSubject("2026 APMCM Problem B")

    index: dict[str, int] = {}
    for rel_name, fpath in files:
        lines = fpath.read_text(encoding="utf-8-sig").splitlines()
        if not lines:
            continue
        row = 75
        for lineno, raw_line in enumerate(lines, 1):
            escaped = sanitize_line(raw_line)
            chunks = textwrap.wrap(
                escaped, 105,
                replace_whitespace=False, drop_whitespace=False, break_on_hyphens=False,
            ) or [""]
            for j, chunk in enumerate(chunks):
                if row >= 74:
                    if pdf.getPageNumber() > 1 or index:
                        pdf.showPage()
                    index.setdefault(rel_name, pdf.getPageNumber())
                    pdf.setFont("Helvetica-Bold", 9)
                    pdf.setFillColor(HexColor("#0B3C5D"))
                    pdf.drawString(53, 772, "Appendix D   /   Python Source Code Listings")
                    pdf.setFillColor(HexColor("#102A43"))
                    pdf.setFont("Helvetica", 7.5)
                    pdf.drawString(53, 757, rel_name)
                    pdf.setFont("Courier", 7.2)
                    row = 0
                prefix_str = f"{lineno:4d}  " if j == 0 else "   >  "
                pdf.drawString(48, 741 - 9.1 * row, prefix_str + chunk)
                row += 1
    pdf.save()

    key_targets = [
        ("src/apmcm/q1/reconstruct.py", "Q1 multiscale screen, bilateral gate, and surface"),
        ("validate_q2_core.py", "Q2 integral B-spline, PCHIP, and oxygen-dose stages"),
        ("q2_regime_delay_v2/final_check/run.py", "Q2.3 V2 long-window lag, null, and SNR recovery"),
        ("delivery_validation_h1_h2/model_core_h2.py", "Q3 cross-heat functional prior and ridge core"),
        ("delivery_validation_h1_h2/run_validation.py", "H1/H2 deterministic replay and prefix verifier"),
        ("run_q1_q2_supplemental_diagnostics.py", "Q1 peak control, Q2 local flow, and heat bootstrap"),
        ("run_q3_lead_feedback_grid.py", "Q3 2D forecast lead x feedback interval grid"),
        ("compute_q3_residual_tables.py", "Q3 stage, quartile, transition, and clock residuals"),
        ("make_framework_and_q1_q2_figures.py", "Figures 1--8 and A1 vector plot generator"),
        ("make_q3_figures.py", "Figures 9--15 Q3 LOHO, parity, and 2D sensitivity"),
    ]
    tex_rows = [
        r"\begin{tabular}{@{}llp{0.46\linewidth}r@{}}\toprule",
        r"Module & File & Role in Pipeline & Listing Offset \\\midrule",
    ]
    for suffix, desc in key_targets:
        for rel_name, pg in index.items():
            if rel_name.endswith(suffix):
                mod_grp = rel_name.split("/")[0].replace("_", r"\_")
                short_f = rel_name.split("/")[-1].replace("_", r"\_")
                tex_rows.append(f"\\texttt{{{mod_grp}}} & \\texttt{{{short_f}}} & {desc} & +{pg} \\\\")
                break
    tex_rows.append(r"\bottomrule\end{tabular}")
    (TABLES_DIR / "listing_index.tex").write_text("\n".join(tex_rows) + "\n", encoding="ascii")
    print(f"Generated source-listings.pdf with {len(index)} Python files ({pdf.getPageNumber()} pages).", flush=True)


if __name__ == "__main__":
    main()
