"""Check the reorganized supporting-materials tree before ZIP creation."""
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


def require(ok, message):
    if not ok:
        raise ValueError(message)


def main():
    for name in REQUIRED:
        require((ROOT / name).exists(), f"Missing required path: {name}")

    forbidden_suffixes = {".xlsb", ".npz", ".pyc"}
    forbidden_names = {"data.zip"}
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
                    f"Official raw archive in package: {rel}")
            with path.open("rb") as handle:
                prefix = handle.read(64)
            require(not prefix.startswith(b"version https://git-lfs.github.com/spec/v1"),
                    f"Git LFS pointer in package: {rel}")
            checked += 1

    require((ROOT / "Source_Code/src/apmcm").is_dir(), "Python package source is missing")
    require((ROOT / "Source_Code/scripts/build_submission_zip.py").is_file(),
            "ZIP builder is missing")
    print(f"Supporting-material structure passed; inspected {checked} packaged files.")
    print("This is a packaging check only; it does not rerun or validate research models.")


if __name__ == "__main__":
    main()
