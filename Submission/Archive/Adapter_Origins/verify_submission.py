"""Check the supporting-materials tree before ZIP creation.

This is a packaging/structure check, not a scientific release approval.
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
REQUIRED = [
    "README.md", "Mathematical_Models", "Source_Code", "Processed_Data",
    "Results", "Figures", "configs", "pyproject.toml", "requirements.lock.txt",
]
PACKAGED_ROOTS = [
    "Mathematical_Models", "Source_Code", "Processed_Data",
    "Results", "Figures", "configs",
]
Q3_REQUIRED = [
    "Source_Code/experiments/q3_integrated_validation/README.md",
    "Source_Code/experiments/q3_integrated_validation/ARCHIVE_NOTE.md",
    "Source_Code/experiments/q3_integrated_validation/extract.py",
    "Source_Code/experiments/q3_integrated_validation/prepare.py",
    "Source_Code/experiments/q3_integrated_validation/prepare_h1.py",
    "Source_Code/experiments/q3_integrated_validation/prepare_raw_baseline.py",
    "Source_Code/experiments/q3_integrated_validation/run.py",
    "Source_Code/experiments/q3_integrated_validation/model_core.py",
    "Source_Code/experiments/q3_integrated_validation/verify.py",
    "Mathematical_Models/Q3_Integrated_Validation.md",
    "Results/Q3/integrated_validation/summary_all.csv",
    "Results/Q3/integrated_validation/independent_qa.csv",
    "Results/Q3/integrated_validation/fusion_5s_all_folds.csv",
]


Q2_V2_REQUIRED = [
    "Mathematical_Models/Q2_3_Final_Delivery.md",
    "Mathematical_Models/Q2_3_V1_Historical_Note.md",
    "Mathematical_Models/Q2_3_V2_FINAL_VERIFICATION_AND_FREEZE.md",
    "Mathematical_Models/H1_H2_Delivery_Replay_and_Q2_3_V2.md",
    "Mathematical_Models/E2_E6_Reimplementation_and_Isolated_Validation.md",
    "Source_Code/experiments/q2_regime_delay_v2/e1.py",
    "Source_Code/experiments/q2_regime_delay_v2/e345.py",
    "Source_Code/experiments/q2_regime_delay_v2/final_check/run.py",
    "Source_Code/experiments/q2_regime_delay_v2/final_check/stage.py",
    "Source_Code/experiments/q2_regime_delay_v2/h2_sensitivity.py",
    "Source_Code/experiments/q2_regime_delay_v2/e2_reimplemented.py",
    "Source_Code/experiments/q2_regime_delay_v2/e6_reimplemented.py",
    "Figures/Q2_3_V2/lag_identification_v2.pdf",
    "Results/Delivery_Validation_H1_H2_Replay/Q2_3_V2/final_check/summary.csv",
    "Results/Delivery_Validation_H1_H2_Replay/Q2_3_V2/final_check/simulation_summary.csv",
    "Results/Delivery_Validation_H1_H2_Replay/Q2_3_V2/final_check/stage_summary.csv",
    "Results/Delivery_Validation_H1_H2_Replay/Q2_3_V2/h1_h2/protocol.json",
    "Results/Delivery_Validation_H1_H2_Replay/Q2_3_V2/h1_h2/common650.csv",
    "Results/Delivery_Validation_H1_H2_Replay/Q2_3_V2/h1_h2/direct_stage.csv",
    "Results/Delivery_Validation_H1_H2_Replay/Q2_3_V2/h1_h2/long_window.csv",
    "Results/E2_E6_Reimplementation/E2/historical_event_comparison.csv",
    "Results/E2_E6_Reimplementation/E6/historical_comparison.csv"
]
V1_STANDALONE_DIRS = [
    "Results/Q2/delay_identification",
    "Results/Q2/prewhitened_delay",
    "Results/Q2/first_round_audit",
    "Results/Q2/lag_hypothesis_robustness",
    "Results/Q2/lag_round2_2026-11-28",
    "Results/Q2/stage_matched_lag_2026-11-28",
    "Results/Q2/round4_identifiability_2026-11-28",
    "Results/Q2/q2_3_final_validation_2026-11-28",
    "Source_Code/experiments/q2_delay_identification",
    "Source_Code/experiments/q2_prewhitened_delay",
    "Source_Code/experiments/q2_lag_robustness",
    "Source_Code/experiments/q2_lag_round2",
    "Source_Code/experiments/q2_stage_matched_lag",
    "Source_Code/experiments/q2_final_validation",
    "Figures/Q2_Historical/delay_identification",
    "Figures/paper/lag_identification.pdf"
]


def require(ok, message):
    if not ok:
        raise ValueError(message)


def main():
    for name in REQUIRED:
        require((ROOT / name).exists(), f"Missing required path: {name}")

    for name in Q2_V2_REQUIRED:
        require((ROOT / name).is_file(), f"Missing Q2.3 V2 delivery material: {name}")
    for name in V1_STANDALONE_DIRS:
        require(not (ROOT / name).exists(), f"Standalone V1 asset restored: {name}")

    for name in Q3_REQUIRED:
        require((ROOT / name).is_file(), f"Missing Q3 integrated material: {name}")

    forbidden_suffixes = {".xlsb", ".npz", ".pyc"}
    forbidden_names = {"data.zip", "process.csv"}
    checked = 0
    for folder in PACKAGED_ROOTS:
        base = ROOT / folder
        for path in base.rglob("*"):
            if not path.is_file():
                continue
            rel = path.relative_to(ROOT).as_posix()
            require(path.suffix.lower() not in forbidden_suffixes,
                    f"Prohibited raw/cache file in package: {rel}")
            require(path.name.lower() not in forbidden_names,
                    f"Prohibited raw-equivalent or archive file in package: {rel}")
            with path.open("rb") as handle:
                prefix = handle.read(64)
            require(not prefix.startswith(b"version https://git-lfs.github.com/spec/v1"),
                    f"Git LFS pointer in package: {rel}")
            checked += 1

    require((ROOT / "Source_Code/src/apmcm").is_dir(), "Python package source is missing")
    require((ROOT / "Source_Code/scripts/build_submission_zip.py").is_file(),
            "ZIP builder is missing")
    if not (ROOT.parent / "RELEASE_CHECKLIST.md").is_file():
        print("Standalone package: external competition release checklist is not bundled.")

    for name in ["Source_Code/experiments/delivery_validation_h1_h2/run_validation.py",
                 "Mathematical_Models/H1_H2_Delivery_Replay_and_Q2_3_V2.md",
                 "Mathematical_Models/E2_E6_Reimplementation_and_Isolated_Validation.md",
                 "Results/E2_E6_Reimplementation/isolated_core_comparison.csv",
                 "Figures/appendix/H1_H2_update_2026-11-29/q1_anomaly_saturation_summary.pdf",
                 "Figures/appendix/H1_H2_update_2026-11-29/q2_1_raw_reconstruction_all_heats.pdf"]:
        require((ROOT / name).is_file(), f"Missing current H1/H2 evidence: {name}")
    print(f"Supporting-material structure passed; inspected {checked} packaged files.")
    print("Historical H0/H1 source and current H1/H2 replay evidence are present.")
    print("This check does not rerun models or certify H1/H2 scientific release readiness.")
    print(f"See: {ROOT.parent / 'RELEASE_CHECKLIST.md'}")


if __name__ == "__main__":
    main()
