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


def require(ok, message):
    if not ok:
        raise ValueError(message)


def main():
    for name in REQUIRED:
        require((ROOT / name).exists(), f"Missing required path: {name}")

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
    require((ROOT.parent / "RELEASE_CHECKLIST.md").is_file(),
            "Submission release checklist is missing")

    print(f"Supporting-material structure passed; inspected {checked} packaged files.")
    print("Q3 integrated source and compact evidence are present (historical H0/H1 only).")
    print("This check does not rerun models or certify H1/H2 scientific release readiness.")
    print(f"See: {ROOT.parent / 'RELEASE_CHECKLIST.md'}")


if __name__ == "__main__":
    main()
