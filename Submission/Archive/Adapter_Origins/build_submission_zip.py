"""Create and independently verify the support-only competition ZIP.
No raw inputs, local scratch output, or manuscript/AI declaration are bundled.
Run from a clean Git checkout for an exact tracked snapshot.
"""
from __future__ import annotations
import argparse
import gzip
import hashlib
import io
import json
from pathlib import Path, PurePosixPath
import subprocess
import tempfile
import zipfile

ROOT = Path(__file__).resolve().parents[2]
MAX_SIZE_BYTES = 200_000_000
EXCLUDED_DIRS = {".git", ".venv", "venv", "__pycache__", ".pytest_cache",
                 ".mypy_cache", ".ruff_cache", "raw", "cache", "cache_h1"}
EXCLUDED_NAMES = {".ds_store", "data.zip", "process.csv", "package_manifest.json"}
EXCLUDED_SUFFIXES = {".xlsb", ".npz", ".pyc", ".whl"}
PHASE_B = "Source_Code/experiments/q2_q3_joint_reconstruction/phase_bc/results/"
MASK_SHA = "ca6a96d2f7baf2fc7a0480af6cbce3c64f0094c756c49263bae7de57c81521c2"
FEATURE_SHA = "f0a2fa81e6dc01bc9511da623913469b59df4f9d79ff1dec2a0ceb474b211a56"
LFS = b"version https://git-lfs.github.com/spec/v1"
MANIFEST = "Supporting_Materials/PACKAGE_MANIFEST.json"


def digest(data):
    return hashlib.sha256(data).hexdigest()


def should_skip(name):
    p = PurePosixPath(name)
    parts = [x.lower() for x in p.parts]
    return (("data" in parts[:-1] and not name.startswith("Source_Code/src/apmcm/data/"))
            or any(x in EXCLUDED_DIRS for x in parts[:-1])
            or p.name.lower() in EXCLUDED_NAMES
            or p.suffix.lower() in EXCLUDED_SUFFIXES)


def safe_name(name):
    p = PurePosixPath(name)
    if p.is_absolute() or ".." in p.parts or "\\" in name:
        raise ValueError(f"Unsafe archive path: {name}")


def inspect(name, data, depth=0):
    safe_name(name)
    if data.startswith(LFS):
        raise ValueError(f"Git LFS pointer: {name}")
    low = name.lower()
    if low.endswith(".npz.gz"):
        if name != PHASE_B + "masks.npz.gz" or digest(gzip.decompress(data)) != MASK_SHA:
            raise ValueError(f"Unexpected compressed array: {name}")
    elif low.endswith(".npy"):
        if name != PHASE_B + "features.npy" or digest(data) != FEATURE_SHA:
            raise ValueError(f"Unexpected feature array: {name}")
    elif low.endswith(".gz"):
        payload = gzip.decompress(data)
        if payload.startswith(LFS):
            raise ValueError(f"Compressed Git LFS pointer: {name}")
    if low.endswith(".zip"):
        if depth >= 4:
            raise ValueError(f"Excessive nested ZIP depth: {name}")
        with zipfile.ZipFile(io.BytesIO(data)) as nested:
            if nested.testzip() is not None:
                raise ValueError(f"Corrupt nested ZIP: {name}")
            names = nested.namelist()
            if len(names) != len(set(names)):
                raise ValueError(f"Duplicate nested ZIP members: {name}")
            for item in nested.infolist():
                safe_name(item.filename)
                if item.is_dir():
                    continue
                if should_skip(item.filename):
                    raise ValueError(f"Excluded data in nested ZIP: {name}!{item.filename}")
                inspect(item.filename, nested.read(item), depth + 1)


def source_files():
    try:
        subprocess.check_output(["git", "-C", str(ROOT), "rev-parse", "--is-inside-work-tree"],
                                stderr=subprocess.DEVNULL)
    except (subprocess.CalledProcessError, FileNotFoundError):
        return "standalone", sorted(p.relative_to(ROOT).as_posix() for p in ROOT.rglob("*")
                                    if p.is_file() and not should_skip(p.relative_to(ROOT).as_posix()))
    dirty = subprocess.check_output(["git", "-C", str(ROOT), "status", "--porcelain",
                                     "--untracked-files=no", "--", "."])
    if dirty:
        raise ValueError("Supporting_Materials tracked files are modified; commit or restore them first")
    head = subprocess.check_output(["git", "-C", str(ROOT), "rev-parse", "HEAD"], text=True).strip()
    names = subprocess.check_output(["git", "-C", str(ROOT), "ls-files", "-z", "--", "."])
    tracked = sorted(x.decode("utf-8") for x in names.split(b"\0") if x)
    excluded = [n for n in tracked if should_skip(n)]
    if excluded:
        raise ValueError(f"Prohibited tracked paths (remove or archive appropriately): {excluded}")
    return head, tracked


def verify_zip(path):
    with zipfile.ZipFile(path) as archive:
        if archive.testzip() is not None:
            raise ValueError("ZIP CRC verification failed")
        names = archive.namelist()
        if len(names) != len(set(names)):
            raise ValueError("Duplicate ZIP members")
        manifest = json.loads(archive.read(MANIFEST))
        entries = manifest["files"]
        if len(entries) != len({e["path"] for e in entries}):
            raise ValueError("Duplicate manifest entries")
        expected = {"Supporting_Materials/" + e["path"] for e in entries} | {MANIFEST}
        if set(names) != expected:
            raise ValueError("Archive members differ from manifest")
        for e in entries:
            name = e["path"]
            if should_skip(name):
                raise ValueError(f"Prohibited archive member: {name}")
            data = archive.read("Supporting_Materials/" + name)
            if len(data) != e["bytes"] or digest(data) != e["sha256"]:
                raise ValueError(f"Manifest mismatch: {name}")
            inspect(name, data)
    if path.stat().st_size > MAX_SIZE_BYTES:
        raise ValueError("ZIP exceeds 200 MB")
    return manifest


def verify_receipt(path, receipt):
    manifest = verify_zip(path)
    report = json.loads(receipt.read_text(encoding="utf-8"))
    expected = {
        "archive": path.name,
        "source_commit": manifest["source_commit"],
        "bytes": path.stat().st_size,
        "sha256": digest(path.read_bytes()),
        "source_files": len(manifest["files"]),
        "zip_members": len(manifest["files"]) + 1,
        "crc_and_manifest_verified": True,
        "nested_archives_checked": True,
        "scope": manifest["scope"],
    }
    for key, value in expected.items():
        if report.get(key) != value:
            raise ValueError(f"ZIP receipt mismatch: {key}")
    return manifest


def build(output, receipt):
    output = output.resolve()
    receipt = receipt.resolve()
    if output.is_relative_to(ROOT) or receipt.is_relative_to(ROOT):
        raise ValueError("Build ZIP and receipt outside Supporting_Materials")
    head, names = source_files()
    if not names or "README.md" not in names:
        raise ValueError("Missing package README")
    required = ["Mathematical_Models/Q2_3_Final_Delivery.md",
                "Mathematical_Models/Q2_3_V1_Historical_Note.md",
                "Mathematical_Models/H1_H2_Delivery_Validation.md",
                "Mathematical_Models/H1_H2_Delivery_Replay_and_Q2_3_V2.md",
                "Mathematical_Models/E2_E6_Reimplementation_and_Isolated_Validation.md",
                "Source_Code/experiments/delivery_validation_h1_h2/run_validation.py",
                "Source_Code/experiments/q2_regime_delay_v2/e2_reimplemented.py",
                "Source_Code/experiments/q2_regime_delay_v2/e6_reimplemented.py",
                "Results/E2_E6_Reimplementation/isolated_core_comparison.csv"]
    if not set(required) <= set(names):
        raise ValueError(f"Missing release evidence: {sorted(set(required)-set(names))}")
    output.parent.mkdir(parents=True, exist_ok=True)
    receipt.parent.mkdir(parents=True, exist_ok=True)
    entries = []
    committed = {}
    if head != "standalone":
        # Read Git blobs to avoid checkout-time line ending or export transformations.
        top = subprocess.check_output(
            ["git", "-C", str(ROOT), "rev-parse", "--show-toplevel"]
        ).decode("utf-8").strip()
        tree_path = ROOT.relative_to(Path(top)).as_posix()
        queries = "".join(f"{head}:{tree_path}/{name}\n" for name in names)
        response = subprocess.check_output(
            ["git", "-C", str(ROOT), "cat-file", "--batch"], input=queries.encode("utf-8")
        )
        with io.BytesIO(response) as blobs:
            for name in names:
                header = blobs.readline().split()
                if len(header) != 3 or header[1] != b"blob":
                    raise ValueError(f"Invalid Git blob: {name}")
                committed[name] = blobs.read(int(header[2]))
                if blobs.read(1) != b"\n":
                    raise ValueError(f"Incomplete Git blob: {name}")
    with tempfile.TemporaryDirectory(dir=output.parent) as tmp:
        candidate = Path(tmp) / output.name
        with zipfile.ZipFile(candidate, "w") as z:
            for name in names:
                safe_name(name)
                f = ROOT / name
                if f.is_symlink() or not f.is_file():
                    raise ValueError(f"Unexpected source file: {name}")
                data = committed[name] if head != "standalone" else f.read_bytes()
                inspect(name, data)
                entries.append(dict(path=name, bytes=len(data), sha256=digest(data)))
                member = zipfile.ZipInfo("Supporting_Materials/" + name)
                z.writestr(member, data, compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)
            manifest = dict(schema=1, source_commit=head, scope="supporting materials only",
                            files=entries, paper_and_ai_deferred=True,
                            note="H2 axes conditional; Q2.3 V2 only, V1 note; shared historical evidence retained; E2/E6 reimplemented")
            z.writestr(zipfile.ZipInfo(MANIFEST),
                       json.dumps(manifest, ensure_ascii=False, indent=2) + "\n",
                       compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)
        verify_zip(candidate)
        candidate.replace(output)
    report = dict(source_commit=head, archive=output.name, bytes=output.stat().st_size,
                  sha256=digest(output.read_bytes()), source_files=len(entries),
                  zip_members=len(entries)+1, crc_and_manifest_verified=True,
                  nested_archives_checked=True, scope="supporting materials only")
    receipt.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))
    print("Support-only packaging passed; no manuscript, AI declaration or signed commitment approval.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT.parent / "Bapmcm26314736fj.zip")
    parser.add_argument("--receipt", type=Path, help="Receipt to write, or to check with --verify-only")
    parser.add_argument("--verify-only", type=Path)
    args = parser.parse_args()
    if args.verify_only:
        if args.receipt:
            m = verify_receipt(args.verify_only, args.receipt)
            print(f"Receipt and SHA-256 verified: {args.receipt}")
        else:
            m = verify_zip(args.verify_only)
        print(f"Verified {len(m['files'])} files from {m['source_commit']}")
    else:
        build(args.output, args.receipt or ROOT.parent / "SUPPORT_PACKAGE_RECEIPT.json")
