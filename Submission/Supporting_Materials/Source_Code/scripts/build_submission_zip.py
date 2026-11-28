"""Build the competition supporting-materials ZIP, excluding local raw inputs."""
from __future__ import annotations

import argparse
import hashlib
from pathlib import Path
import zipfile

ROOT = Path(__file__).resolve().parents[2]
EXCLUDED_DIRS = {
    ".git", ".venv", "venv", "__pycache__", ".pytest_cache",
    ".mypy_cache", ".ruff_cache",
}
EXCLUDED_SUFFIXES = {".xlsb", ".npz", ".pyc"}
EXCLUDED_NAMES = {".ds_store", "data.zip"}


def should_skip(path: Path) -> bool:
    rel = path.relative_to(ROOT)
    if rel.parts and rel.parts[0].lower() == "data":
        return True
    if any(part.lower() in EXCLUDED_DIRS for part in rel.parts):
        return True
    if path.name.lower() in EXCLUDED_NAMES:
        return True
    if path.suffix.lower() in EXCLUDED_SUFFIXES:
        return True
    return False


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def build(output: Path) -> None:
    output.parent.mkdir(parents=True, exist_ok=True)
    if output.exists():
        output.unlink()

    files = sorted(
        path for path in ROOT.rglob("*")
        if path.is_file() and not should_skip(path)
    )
    with zipfile.ZipFile(output, "w", compression=zipfile.ZIP_DEFLATED,
                         compresslevel=9) as archive:
        for path in files:
            rel = path.relative_to(ROOT).as_posix()
            arcname = f"Supporting_Materials/{rel}"
            archive.write(path, arcname)

    with zipfile.ZipFile(output) as archive:
        names = archive.namelist()
        forbidden = [
            name for name in names
            if name.lower().endswith((".xlsb", ".npz", ".pyc"))
            or name.lower().endswith("/data.zip")
            or "/data/raw/" in name.lower()
            or "/data/interim/extracted/" in name.lower()
        ]
        if forbidden:
            raise ValueError(f"Prohibited archive members: {forbidden[:10]}")
        if not any(name.endswith("README.md") for name in names):
            raise ValueError("README.md is missing from the archive")

    print(f"Created: {output}")
    print(f"Files: {len(files):,} | Size: {output.stat().st_size:,} bytes")
    print(f"SHA-256: {sha256(output)}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--output", type=Path,
        default=ROOT.parent / "Bapmcm26314736fj.zip",
    )
    args = parser.parse_args()
    build(args.output.resolve())
