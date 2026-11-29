"""Generate transparent, competition-compliant AI工具使用详情.pdf (Details of AI Tool Use)."""
from __future__ import annotations

from pathlib import Path
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.lib.colors import HexColor
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle

HERE = Path(__file__).resolve().parent
REPO = HERE.parent.parent


def build_pdf(out_path: Path) -> None:
    import pymupdf
    out_path.parent.mkdir(parents=True, exist_ok=True)
    doc = SimpleDocTemplate(
        str(out_path), pagesize=A4,
        leftMargin=19 * mm, rightMargin=19 * mm,
        topMargin=12.5 * mm, bottomMargin=12.5 * mm,
        title="Details of AI Tool Use - Team apmcm26314736",
        author="",
    )
    styles = getSampleStyleSheet()
    h1 = ParagraphStyle("H1", parent=styles["Heading1"], fontName="Helvetica-Bold", fontSize=14.0, leading=17, textColor=HexColor("#0B3C5D"), spaceAfter=4)
    h2 = ParagraphStyle("H2", parent=styles["Heading2"], fontName="Helvetica-Bold", fontSize=10.0, leading=12.2, textColor=HexColor("#102A43"), spaceBefore=5.5, spaceAfter=2)
    body = ParagraphStyle("Body", parent=styles["Normal"], fontName="Helvetica", fontSize=8.5, leading=11.4, textColor=HexColor("#1A202C"), spaceAfter=2.5)
    small = ParagraphStyle("Small", parent=body, fontSize=8.0, leading=10.8, textColor=HexColor("#4A5568"))

    story = [
        Paragraph("Details of AI Tool Use (2026 APMCM Problem B — Team apmcm26314736)", h1),
        Paragraph(
            "Prepared in strict compliance with the 2026 APMCM Organizing Committee AI-Tool Use Specification "
            "(Notice 50212, 4 November 2026). All AI tools are explicitly cited in the manuscript References "
            "([11], [12]) and disclosed in Appendix C, and AI-assisted exposition is marked in the manuscript.",
            small,
        ),
        Spacer(1, 3),
        Paragraph("1. Tools, Models, Developers, and Dates of Use", h2),
    ]

    th_s = ParagraphStyle("TH", parent=body, fontName="Helvetica-Bold", fontSize=7.8, leading=10.0, textColor=HexColor("#FFFFFF"), spaceAfter=0)
    td_s = ParagraphStyle("TD", parent=body, fontName="Helvetica", fontSize=7.8, leading=10.2, textColor=HexColor("#1A202C"), spaceAfter=0)
    raw_rows = [
        ["Ref", "Tool &amp; Version / Model", "Developer", "Dates of Use", "Primary Scope"],
        ["[11]", "OpenAI Codex (GPT-5 / Codex CLI)", "OpenAI", "2026-11-26 to 2026-11-29", "Codebase scaffolding, exploratory Q1--Q3 runners, H1/H2 replay harness, initial draft; 2026-11-29: Submission curation, support-ZIP assembly and hash receipts, English manuscript rewrite, review of the merged draft"],
        ["[12]", "Google Antigravity Agent (Gemini)", "Google DeepMind", "2026-11-28 to 2026-11-29", "Supplemental statistical diagnostics, 42-cell 2D sensitivity grid, raw-feature comparator, vector figures, LaTeX optimization &amp; QA audit; pre-merge corrections (Q1 benchmark separation, Fig. 15 protocol alignment, listing anonymization, support-ZIP rebuild)"],
    ]
    tbl_data = [
        [Paragraph(c, th_s if r_i == 0 else td_s) for c in row]
        for r_i, row in enumerate(raw_rows)
    ]
    tbl = Table(tbl_data, colWidths=[11 * mm, 41 * mm, 27 * mm, 29 * mm, 64 * mm])
    tbl.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), HexColor("#0B3C5D")),
        ("GRID", (0, 0), (-1, -1), 0.4, HexColor("#CBD5E0")),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("BACKGROUND", (0, 1), (-1, -1), HexColor("#F7FAFC")),
        ("PADDING", (0, 0), (-1, -1), 3.8),
    ]))
    story.append(tbl)

    sections = [
        ("2. Key Interactions and Prompts Across Research Stages",
         "<b>Stage A — Data Audit, Clock Hypotheses, and Core Modeling ([11]):</b> Prompts requested auditing the ten corrected XLSB workbooks, diagnosing the fifth-heat (6C02057) sampling anomaly, implementing multiscale spectral screening and bilateral shoulder repair (Q1), nonnegative integral cubic B-spline oxygen reconstruction (Q2a), equal-oxygen-dose stage analysis (Q2b), V2 rolling-detrended cross-correlation with circular-shift null and semi-synthetic recovery controls (Q2c), and causal cross-heat functional-prior + equal-heat ridge forecasting under H1 and four conditional H2 time axes (Q3).<br/>"
         "<b>Stage A2 — 2026-11-29 Submission Curation and Review ([11]):</b> Prompts requested curating the Submission tree, whitelisting and hash-verifying the support ZIP, rewriting the English manuscript with H1/H2 evidence, and reviewing the merged draft.<br/>"
         "<b>Stage B — Grand-Prize Optimization, Supplemental Experiments, and Rigor Audit ([12]):</b> Prompts requested acting as competition judge, applied mathematician, scientific visualization designer, and LaTeX editor to: (i) replay exact outer-LOHO point-by-point trajectories across all 10 heats without altering frozen models; (ii) add the unified-H1 unrepaired raw-feature baseline, 42-cell 2D forecast-lead (5-60 s) x feedback-interval (Off-60 s) sensitivity grid, stage/transition residual diagnostics, Q1 untouched-negative peak-preservation benchmarks, Q2 local counter stall comparisons, and 10,000-replicate heat-level bootstrap CIs; (iii) verify all mathematical formulas against Python code; and (iv) verify every bibliographic citation and DOI."),
        ("3. Verification, Corrections, and Human Scientific Governance",
         "Every numerical value, curve, scatter point, and statistical metric in the paper was generated by deterministic execution of Python scripts on the official dataset (SHA-256 cb662ce5...a727) and cross-checked against archived CSV ledgers:<br/>"
         "- <b>Zero-leakage replay verification:</b> Re-executing verify_runs.py across all five clock scenarios (1,400 fold metric rows, 1,742,412 pointwise predictions, and 300 truncated-prefix re-runs) confirmed 0 clock violations, 0 target mismatches, 0.0 feedback replay discrepancy, and <= 3.6e-14 maximum floating-point difference.<br/>"
         "- <b>Correction of bibliographic and mathematical issues:</b> During audit, an erroneous citation/DOI in an earlier draft's Reference [2] was identified and replaced with the verified publication (X. Wu et al., Ironmaking &amp; Steelmaking, 2026, doi:10.1177/03019233251382772). Imprecise terminology ('hard-clipping lower bound' for max(template, 65535), 'mass conservation' for numerical integral consistency, 'reduced probe wear', and 'preregistered') was corrected throughout.<br/>"
         "- <b>Honest reporting of negative and counter-intuitive results:</b> All ten heats—including hardest heat 6C02057—are displayed in full without time-shifting; the non-monotone empirical flow-lag curve is retained alongside a mathematical non-identifiability proof; and the finding that the simpler Initial Spectrum Prior (0.9313) outperforms Full Fusion (0.9115) on CO2 across all five clocks is prominently reported."),
        ("4. Anonymity and Originality Statement",
         "No fabricated data, synthetic forecast curves, or unverified citations appear in the submission. All team/repository identifiers were scrubbed from the manuscript and Appendix D source listings to preserve strict double-blind grading compliance."),
    ]
    for title, content in sections:
        story.append(Paragraph(title, h2))
        story.append(Paragraph(content, body))

    doc.build(story)
    with pymupdf.open(out_path) as check_doc:
        assert len(check_doc) == 1, f"Expected 1-page AI disclosure PDF, got {len(check_doc)} pages!"
    print(f"Generated compliant 1-page AI disclosure PDF at {out_path}", flush=True)


def main() -> None:
    workspace = HERE.parent
    submission = workspace.parents[1]
    build_pdf(submission / "AI工具使用详情.pdf")
    build_pdf(workspace / "Details_of_AI_Tool_Use.pdf")


if __name__ == "__main__":
    main()
