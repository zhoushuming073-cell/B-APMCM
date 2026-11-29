"""Master reproducible figure & LaTeX table generator inside Submission/Manuscript_Source."""
from __future__ import annotations

from pathlib import Path
import sys
import pandas as pd

HERE = Path(__file__).resolve().parent
WORKSPACE = HERE.parent
SUBMISSION = WORKSPACE.parents[1]
Q3_FROZEN = SUBMISSION / "Supporting_Materials" / "Results" / "Delivery_Validation_H1_H2" / "Q3"
TABLES_DIR = WORKSPACE / "tables"

sys.path.insert(0, str(HERE))
import make_framework_and_q1_q2_figures as part1  # noqa: E402
import make_q3_figures as part2  # noqa: E402

HEATS = (
    "6B03205", "6B03206", "6B03270", "6B03271", "6C02057",
    "6C02058", "6C02059", "6C02060", "6C02107", "6C02108",
)
H2_SCENS = (
    "H2_random_711",
    "H2_random_740",
    "H2_random_763",
    "H2_shortcluster_740",
)


def build_appendix_fold_tables() -> None:
    """Export exact LaTeX fold-level tables for CO and CO2."""
    TABLES_DIR.mkdir(parents=True, exist_ok=True)
    f_h1 = pd.read_csv(Q3_FROZEN / "integrated_90_H1" / "fold_metrics.csv")
    h2_folds = {s: pd.read_csv(Q3_FROZEN / f"integrated_90_{s}" / "fold_metrics.csv") for s in H2_SCENS}

    co_lines = [
        r"\begin{tabular}{@{}lrrrrrrrrl@{}}\toprule",
        r"Heat & $n_h$ & $d_{\mathrm{CO}}$ & \multicolumn{2}{c}{Open-Loop (Fusion)} & \multicolumn{3}{c}{5 s Feedback (Fusion)} & 5 s Prior & H2 5 s $R^2$ Span \\",
        r"\cmidrule(lr){4-5}\cmidrule(lr){6-8}",
        r" & (pts) & (s) & $R^2$ & RMSE & $R^2$ & RMSE & MAE & $R^2$ & (Fusion, 4 axes) \\\midrule",
    ]
    for h in HEATS:
        m0 = f_h1[(f_h1.heat == h) & (f_h1.gas == "CO") & (f_h1.family == "fusion") & (f_h1.interval_s == 0.0)].iloc[0]
        m5 = f_h1[(f_h1.heat == h) & (f_h1.gas == "CO") & (f_h1.family == "fusion") & (f_h1.interval_s == 5.0)].iloc[0]
        mp5 = f_h1[(f_h1.heat == h) & (f_h1.gas == "CO") & (f_h1.family == "prior") & (f_h1.interval_s == 5.0)].iloc[0]
        h2_vals = [
            float(df[(df.heat == h) & (df.gas == "CO") & (df.family == "fusion") & (df.interval_s == 5.0)]["r2"].iloc[0])
            for df in h2_folds.values()
        ]
        h_lbl = f"{h}$^*$" if h == "6C02057" else h
        co_lines.append(
            f"{h_lbl} & {int(m5.n):,} & {int(m5.lead_s)} & {m0.r2:.4f} & {m0.rmse:.2f} & "
            f"{m5.r2:.4f} & {m5.rmse:.2f} & {m5.mae:.2f} & {mp5.r2:.4f} & [{min(h2_vals):.4f}, {max(h2_vals):.4f}] \\\\"
        )

    c0 = f_h1[(f_h1.gas == "CO") & (f_h1.family == "fusion") & (f_h1.interval_s == 0.0)]
    c5 = f_h1[(f_h1.gas == "CO") & (f_h1.family == "fusion") & (f_h1.interval_s == 5.0)]
    cp5 = f_h1[(f_h1.gas == "CO") & (f_h1.family == "prior") & (f_h1.interval_s == 5.0)]
    h2_mac_co = [
        float(df[(df.gas == "CO") & (df.family == "fusion") & (df.interval_s == 5.0)]["r2"].mean())
        for df in h2_folds.values()
    ]
    co_lines.extend([
        r"\midrule",
        f"\\textbf{{Macro mean}} & {int(c5.n.sum()):,} & 14 & \\textbf{{{c0.r2.mean():.4f}}} & {c0.rmse.mean():.2f} & "
        f"\\textbf{{{c5.r2.mean():.4f}}} & {c5.rmse.mean():.2f} & {c5.mae.mean():.2f} & \\textbf{{{cp5.r2.mean():.4f}}} & "
        f"[{min(h2_mac_co):.4f}, {max(h2_mac_co):.4f}] \\\\",
        r"\bottomrule\end{tabular}",
    ])
    (TABLES_DIR / "appendix_folds_co.tex").write_text("\n".join(co_lines) + "\n", encoding="ascii")

    co2_lines = [
        r"\begin{tabular}{@{}lrrrrrrrrl@{}}\toprule",
        r"Heat & $d_{\mathrm{CO_2}}$ & \multicolumn{2}{c}{Open-Loop $R^2$} & \multicolumn{2}{c}{5 s Fusion} & \multicolumn{2}{c}{5 s Initial Prior$^\dagger$} & H2 5 s $R^2$ Span \\",
        r"\cmidrule(lr){3-4}\cmidrule(lr){5-6}\cmidrule(lr){7-8}",
        r" & (s) & Fusion & Prior & $R^2$ & RMSE & $R^2$ & RMSE & (Initial Prior, 4 axes) \\\midrule",
    ]
    for h in HEATS:
        mf0 = f_h1[(f_h1.heat == h) & (f_h1.gas == "CO2") & (f_h1.family == "fusion") & (f_h1.interval_s == 0.0)].iloc[0]
        mp0 = f_h1[(f_h1.heat == h) & (f_h1.gas == "CO2") & (f_h1.family == "prior") & (f_h1.interval_s == 0.0)].iloc[0]
        mf5 = f_h1[(f_h1.heat == h) & (f_h1.gas == "CO2") & (f_h1.family == "fusion") & (f_h1.interval_s == 5.0)].iloc[0]
        mp5 = f_h1[(f_h1.heat == h) & (f_h1.gas == "CO2") & (f_h1.family == "prior") & (f_h1.interval_s == 5.0)].iloc[0]
        h2_vals = [
            float(df[(df.heat == h) & (df.gas == "CO2") & (df.family == "prior") & (df.interval_s == 5.0)]["r2"].iloc[0])
            for df in h2_folds.values()
        ]
        h_lbl = f"{h}$^*$" if h == "6C02057" else h
        co2_lines.append(
            f"{h_lbl} & {int(mp5.lead_s)} & {mf0.r2:.4f} & {mp0.r2:.4f} & "
            f"{mf5.r2:.4f} & {mf5.rmse:.2f} & \\textbf{{{mp5.r2:.4f}}} & {mp5.rmse:.2f} & [{min(h2_vals):.4f}, {max(h2_vals):.4f}] \\\\"
        )

    cf0 = f_h1[(f_h1.gas == "CO2") & (f_h1.family == "fusion") & (f_h1.interval_s == 0.0)]
    cp0 = f_h1[(f_h1.gas == "CO2") & (f_h1.family == "prior") & (f_h1.interval_s == 0.0)]
    cf5 = f_h1[(f_h1.gas == "CO2") & (f_h1.family == "fusion") & (f_h1.interval_s == 5.0)]
    cp5_c2 = f_h1[(f_h1.gas == "CO2") & (f_h1.family == "prior") & (f_h1.interval_s == 5.0)]
    h2_mac_co2 = [
        float(df[(df.gas == "CO2") & (df.family == "prior") & (df.interval_s == 5.0)]["r2"].mean())
        for df in h2_folds.values()
    ]
    co2_lines.extend([
        r"\midrule",
        f"\\textbf{{Macro mean}} & 13--14 & {cf0.r2.mean():.4f} & \\textbf{{{cp0.r2.mean():.4f}}} & "
        f"{cf5.r2.mean():.4f} & {cf5.rmse.mean():.2f} & \\textbf{{{cp5_c2.r2.mean():.4f}}} & {cp5_c2.rmse.mean():.2f} & "
        f"[{min(h2_mac_co2):.4f}, {max(h2_mac_co2):.4f}] \\\\",
        r"\bottomrule\end{tabular}",
    ])
    (TABLES_DIR / "appendix_folds_co2.tex").write_text("\n".join(co2_lines) + "\n", encoding="ascii")


def build_main_q3_table() -> None:
    """Export Table 7 (table_q3_unified_models.tex) directly from verified H1 & H2 CSVs."""
    TABLES_DIR.mkdir(parents=True, exist_ok=True)
    uni, h2_df = part2.get_unified_summary()

    def fmt_row(lbl: str, fam: str, step: float, fb_str: str, bold_co: bool = False, bold_co2: bool = False) -> str:
        rc = uni[(uni.gas == "CO") & (uni.family == fam) & (uni.interval_s == step)].iloc[0]
        r2 = uni[(uni.gas == "CO2") & (uni.family == fam) & (uni.interval_s == step)].iloc[0]
        hc = h2_df[(h2_df.gas == "CO") & (h2_df.family == fam) & (h2_df.interval_s == step)]
        h2c = f"[{hc.macro_r2.min():.3f}, {hc.macro_r2.max():.3f}]" if len(hc) else "-- (H1 baseline)"
        hk = h2_df[(h2_df.gas == "CO2") & (h2_df.family == fam) & (h2_df.interval_s == step)]
        h2k = f"[{hk.macro_r2.min():.3f}, {hk.macro_r2.max():.3f}]" if len(hk) else "-- (H1 baseline)"
        co_s = f"\\textbf{{{rc.macro_r2:.4f}}}" if bold_co else f"{rc.macro_r2:.4f}"
        c2_s = f"\\textbf{{{r2.macro_r2:.4f}}}" if bold_co2 else f"{r2.macro_r2:.4f}"
        return (
            f"{lbl} & {fb_str} & {co_s} & {rc.macro_rmse:.2f} & {h2c} & "
            f"{c2_s} & {r2.macro_rmse:.2f} & {h2k} \\\\"
        )

    lines = [
        r"\begin{table}[!htbp]",
        r"\centering",
        r"\caption{Unified Question~3 outer-LOHO comparison ($N=12{,}449$ raw targets/gas on H1; matched training-fold leads $13$--$14\,\mathrm{s}$). Open-Loop and Sparse-Feedback protocols are separated strictly by information availability.}",
        r"\label{tab:q3_models}",
        r"\scriptsize",
        r"\renewcommand{\arraystretch}{1.05}",
        r"\resizebox{\linewidth}{!}{%",
        r"\begin{tabular}{@{}llrrlrrl@{}}\toprule",
        r" & & \multicolumn{3}{c}{\textbf{$\CO$ (10 Held-Out Heats)}} & \multicolumn{3}{c}{\textbf{$\CD$ (10 Held-Out Heats)}} \\",
        r"\cmidrule(lr){3-5}\cmidrule(l){6-8}",
        r"Model Family / Information Set & Feedback & H1 $\Rsq$ & RMSE & H2 $\Rsq$ $[\min,\max]$ & H1 $\Rsq$ & RMSE & H2 $\Rsq$ $[\min,\max]$ \\\midrule",
        fmt_row("Ongoing spectra only", "spectral", 0.0, "Off"),
        fmt_row("Process (oxygen) only", "process", 0.0, "Off"),
        fmt_row("Unrepaired raw-feature fusion", "raw_fusion_baseline", 0.0, "Off"),
        fmt_row("Initial spectrum prior", "prior", 0.0, "Off", bold_co2=True),
        fmt_row("Full ridge fusion", "fusion", 0.0, "Off", bold_co=True),
        fmt_row("Nested Inner-CV Selector", "inner_cv_selected", 0.0, "Off", bold_co=True),
        r"\midrule",
        fmt_row("Persistence (last reading)", "persistence", 5.0, r"$5\,\mathrm{s}$ ($10\%$)"),
        fmt_row("Ongoing spectra + FB", "spectral", 5.0, r"$5\,\mathrm{s}$ ($10\%$)"),
        fmt_row("Process (oxygen) + FB", "process", 5.0, r"$5\,\mathrm{s}$ ($10\%$)"),
        fmt_row("Unrepaired raw fusion + FB", "raw_fusion_baseline", 5.0, r"$5\,\mathrm{s}$ ($10\%$)"),
        fmt_row("Full ridge fusion + FB", "fusion", 5.0, r"$5\,\mathrm{s}$ ($10\%$)", bold_co=True),
        fmt_row("Initial spectrum prior + FB", "prior", 5.0, r"$5\,\mathrm{s}$ ($10\%$)", bold_co2=True),
        fmt_row("Nested Inner-CV Selector + FB", "inner_cv_selected", 5.0, r"$5\,\mathrm{s}$ ($10\%$)", bold_co=True, bold_co2=True),
        r"\midrule",
        fmt_row("Persistence (last reading)", "persistence", 15.0, r"$15\,\mathrm{s}$ ($3.3\%$)"),
        fmt_row("Process (oxygen) + FB", "process", 15.0, r"$15\,\mathrm{s}$ ($3.3\%$)"),
        fmt_row("Full ridge fusion + FB", "fusion", 15.0, r"$15\,\mathrm{s}$ ($3.3\%$)"),
        fmt_row("Initial spectrum prior + FB", "prior", 15.0, r"$15\,\mathrm{s}$ ($3.3\%$)", bold_co2=True),
        fmt_row("Nested Inner-CV Selector + FB", "inner_cv_selected", 15.0, r"$15\,\mathrm{s}$ ($3.3\%$)", bold_co=True, bold_co2=True),
        r"\bottomrule",
        r"\end{tabular}%",
        r"}",
        r"\end{table}",
    ]
    (TABLES_DIR / "table_q3_unified_models.tex").write_text("\n".join(lines) + "\n", encoding="ascii")


def main() -> None:
    part1.main()
    part2.main()
    build_main_q3_table()
    build_appendix_fold_tables()
    print("ALL FIGURES AND TABLES GENERATED SUCCESSFULLY.", flush=True)


if __name__ == "__main__":
    main()
