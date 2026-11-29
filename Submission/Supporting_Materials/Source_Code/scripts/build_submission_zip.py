"""Build the review ZIP from explicit, hashed paths in a committed support tree."""

import argparse
from datetime import datetime, timezone
import hashlib
import io
import json
import os
from pathlib import Path, PurePosixPath
import platform
import re
import shutil
import stat
import subprocess
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parents[2]
ZIP_ROOT = "Supporting_Materials/"
GIT_ROOT = "Submission/" + ZIP_ROOT
INTERNAL = ZIP_ROOT + "PACKAGE_MANIFEST.json"
ALLOWLIST = "release_manifest.json"
LIMIT = 200_000_000
FORBIDDEN_SUFFIXES = {".xls", ".xlsx", ".xlsb", ".npz", ".npy", ".pyc", ".zip", ".gz", ".whl", ".log", ".pem", ".key"}
FORBIDDEN_PARTS = {".git", ".venv", "__pycache__", "venv", "raw", "cache", "interim", "research_archive"}
REQUIRED = {
    "README.md", "DATA_ACCESS.md", "REPRODUCIBILITY.md", "FINAL_RESULTS_REGISTER.csv",
    "Mathematical_Models/FINAL_MODEL_REGISTER.md", "Mathematical_Models/SYMBOLS_AND_UNITS.md",
    "Figures/FIGURE_MANIFEST.csv", "Source_Code/scripts/build_h1_h2_remaining_figures.py",
    "Source_Code/scripts/verify_submission.py", "pyproject.toml", "requirements.lock.txt",
}
SCOPE = "Supporting materials candidate; paper approval is separate"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def check_path(name):
    p = PurePosixPath(name)
    require(name and name == p.as_posix() and name != "." and not p.is_absolute()
            and not any(part in {".", ".."} for part in p.parts)
            and not any(c in name for c in ("\n", "\r", "\0", "\\", ":")),
            f"Unsafe package path: {name!r}")
    require(not ({part.casefold() for part in p.parts} & FORBIDDEN_PARTS)
            and p.suffix.casefold() not in FORBIDDEN_SUFFIXES
            and p.name.casefold() not in {".env", "data.zip", "process.csv", "package_manifest.json", ALLOWLIST}
            and ".env." not in p.name.casefold(),
            f"Excluded package path: {name}")


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def check_content(entry, data):
    name = entry["path"]
    require(not data.startswith(b"version https://git-lfs.github.com/spec/v1"),
            f"LFS pointer: {name}")
    require((len(data), sha256(data)) == (entry["bytes"], entry["sha256"]),
            f"Allowlist hash or size mismatch: {name}")


def load_entries(allowlist):
    require(allowlist.get("schema") == 2, "Unsupported allowlist schema")
    entries = allowlist["files"]
    paths = [row["path"] for row in entries]
    require(paths == sorted(paths) and len({p.casefold() for p in paths}) == len(paths),
            "Allowlist must have sorted and case-unique paths")
    require(REQUIRED <= set(paths), f"Missing required paths: {sorted(REQUIRED - set(paths))}")
    for row in entries:
        check_path(row["path"])
        require(isinstance(row["bytes"], int) and row["bytes"] >= 0
                and re.fullmatch(r"[a-f0-9]{64}", row["sha256"]),
                f"Invalid manifest metadata: {row['path']}")
    return entries


def git(root, *args, input_bytes=None):
    return subprocess.check_output(["git", "-C", str(root), *args], input=input_bytes)


def committed_files(root, head, names):
    queries = "".join(f"{head}:{GIT_ROOT}{name}\n" for name in names).encode()
    with io.BytesIO(git(root, "cat-file", "--batch", input_bytes=queries)) as stream:
        for name in names:
            header = stream.readline().split()
            require(len(header) == 3 and header[1] == b"blob", f"Missing committed file: {name}")
            data = stream.read(int(header[2]))
            require(stream.read(1) == b"\n", f"Malformed Git response: {name}")
            yield data


def verify_zip(path, *, allowlist_path=None):
    require(path.stat().st_size <= LIMIT, "ZIP exceeds packaging limit")
    with ZipFile(path) as archive:
        members = archive.infolist()
        names = [i.filename for i in members]
        require(len(set(names)) == len(names) and INTERNAL in names, "Missing manifest or duplicate ZIP paths")
        require(all(not i.is_dir() and stat.S_IFMT(i.external_attr >> 16) == stat.S_IFREG
                    for i in members), "Unexpected directory or non-regular ZIP member")
        manifest = json.loads(archive.read(INTERNAL))
        allowlist = manifest["allowlist"]
        source = manifest["source"]
        require(all(re.fullmatch(r"[a-f0-9]{40}", source[k]) for k in ("source_commit", "git_tree")),
                "Invalid source Git fingerprint")
        entries = load_entries(allowlist)
        expected = [ZIP_ROOT + e["path"] for e in entries] + [INTERNAL]
        require(names == expected, "ZIP membership or order differs from allowlist")
        require(archive.testzip() is None, "ZIP CRC verification failed")
        allowlist_sha = sha256(json_bytes(allowlist))
        require(manifest["allowlist_sha256"] == allowlist_sha, "Incorrect allowlist digest")
        if allowlist_path is not None:
            official = json.loads(allowlist_path.read_bytes())
            require(allowlist == official, "ZIP differs from external allowlist")
        with TemporaryDirectory(prefix="apmcm-unzip-") as tmp:
            for entry in entries:
                member = ZIP_ROOT + entry["path"]
                target = Path(tmp) / entry["path"]
                target.parent.mkdir(parents=True, exist_ok=True)
                with archive.open(member) as src, target.open("wb") as dest:
                    shutil.copyfileobj(src, dest)
                check_content(entry, target.read_bytes())
        return manifest


def json_bytes(data):
    return (json.dumps(data, ensure_ascii=False, sort_keys=True, indent=2) + "\n").encode("utf-8")
def fingerprint(path, manifest):
    source = manifest["source"]
    entries = manifest["allowlist"]["files"]
    script = next(row for row in entries if row["path"] == "Source_Code/scripts/build_submission_zip.py")
    return dict(repository=source["repository"], source_commit=source["source_commit"],
                git_tree=source["git_tree"], manifest_sha256=manifest["allowlist_sha256"],
                archive=path.name, sha256=sha256(path.read_bytes()), bytes=path.stat().st_size,
                source_files=len(entries), zip_members=len(entries)+1,
                uncompressed_payload_bytes=sum(row["bytes"] for row in entries),
                scope=SCOPE, raw_data_included=False,
                crc_verified=True, extracted_hashes_verified=True, builder_sha256=script["sha256"])


def verify_receipt(path, receipt, *, allowlist_path=None):
    manifest = verify_zip(path, allowlist_path=allowlist_path)
    report = json.loads(receipt.read_bytes())
    for key, value in fingerprint(path, manifest).items():
        require(report.get(key) == value, f"ZIP receipt mismatch: {key}")
    return manifest


def write_member(archive, name, data):
    member = ZipInfo(name, date_time=(1980, 1, 1, 0, 0, 0))
    member.create_system = 3
    member.external_attr = 0o100644 << 16
    archive.writestr(member, data, compress_type=ZIP_DEFLATED, compresslevel=9)


def build(output, receipt, qa=None):
    output, receipt = output.resolve(), receipt.resolve()
    require(output != receipt and not output.is_relative_to(ROOT)
            and not receipt.is_relative_to(ROOT), "Write ZIP and receipt outside Supporting_Materials")
    repo = Path(git(ROOT, "rev-parse", "--show-toplevel").decode().strip())
    require(repo / "Submission" / "Supporting_Materials" == ROOT, "Build only from the source Git checkout")
    require(not git(repo, "status", "--porcelain", "--untracked-files=no", "--", GIT_ROOT),
            "Commit all support tree edits before building")
    commit = git(repo, "rev-parse", "HEAD").decode().strip()
    tree = git(repo, "rev-parse", "HEAD^{tree}").decode().strip()
    branch = git(repo, "branch", "--show-current").decode().strip() or "(detached)"
    source = dict(repository=git(repo,"remote","get-url","origin").decode().strip(),
                  source_commit=commit, git_tree=tree)
    tracked = git(repo, "ls-files", "--stage", "-z", "--", GIT_ROOT)
    modes = {r.split(b"\t",1)[1].decode().removeprefix(GIT_ROOT): r.split(b" ",1)[0]
             for r in tracked.split(b"\0") if r}
    raw_allowlist, = committed_files(repo, commit, [ALLOWLIST])
    allowlist = json.loads(raw_allowlist)
    entries = load_entries(allowlist)
    names = [row["path"] for row in entries]
    for name in names:
        path = ROOT / name
        require(modes.get(name) in (b"100644", b"100755") and path.is_file()
                and path.resolve().is_relative_to(ROOT) and not path.is_symlink(),
                f"Expected regular tracked file: {name}")
    manifest = dict(source=source, allowlist=allowlist, allowlist_sha256=sha256(json_bytes(allowlist)))
    output.parent.mkdir(parents=True, exist_ok=True)
    receipt.parent.mkdir(parents=True, exist_ok=True)
    checks = json.loads(qa.read_bytes()) if qa else {"status":"not supplied"}
    with TemporaryDirectory(dir=output.parent) as tmp:
        candidate = Path(tmp) / output.name
        with ZipFile(candidate, "w") as archive:
            for row, data in zip(entries, committed_files(repo, commit, names), strict=True):
                check_content(row, data)
                write_member(archive, ZIP_ROOT + row["path"], data)
            write_member(archive, INTERNAL, json_bytes(manifest))
        verify_zip(candidate, allowlist_path=ROOT/ALLOWLIST)
        report = fingerprint(candidate, manifest)
        report.update(branch=branch, python=platform.python_version(),
                      build_time_utc=datetime.now(timezone.utc).isoformat(timespec="seconds"),
                      qa=checks, excluded_support_files=len(set(modes)-set(names)-{ALLOWLIST}),
                  excluded_reasons=["Historical archive and research workspace are outside the whitelist",
                                        "Original observations, local caches and the signed control sheet are excluded"])
        os.replace(candidate, output)
    receipt.write_bytes(json_bytes(report))
    verify_receipt(output, receipt, allowlist_path=ROOT/ALLOWLIST)
    print(f"Verified {report['source_files']} files; ZIP SHA-256 {report['sha256']}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    default = ROOT.parent
    parser.add_argument("--output", type=Path, default=default/"Bapmcm26314736fj.zip")
    parser.add_argument("--receipt", type=Path)
    parser.add_argument("--verify-only", type=Path)
    parser.add_argument("--allowlist", type=Path, help="Compare package to a separate committed allowlist")
    parser.add_argument("--qa", type=Path, help="JSON evidence from checks executed before building")
    args = parser.parse_args()
    if args.verify_only:
        if args.receipt:
            manifest = verify_receipt(args.verify_only, args.receipt, allowlist_path=args.allowlist)
        else:
            manifest = verify_zip(args.verify_only, allowlist_path=args.allowlist)
        print(f"Verified {len(manifest['allowlist']['files'])} files from {manifest['source']['source_commit']}")
    else:
        build(args.output, args.receipt or args.output.with_name("SUPPORT_PACKAGE_RECEIPT.json"), args.qa)


if __name__ == "__main__":
    main()
