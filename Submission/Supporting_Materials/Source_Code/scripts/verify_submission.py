"""Check the selected support tree, standalone manifest and current evidence links."""

from pathlib import Path
import json
import re
from urllib.parse import unquote

from build_submission_zip import ALLOWLIST, ROOT, check_content, load_entries, require

LOCAL_LINK = re.compile(r"!?\[[^\]\n]*\]\((?:<([^>\n]+)>|([^ )\n]+))(?: [^\n)]*)?\)")
TEXT_SUFFIXES = {".md", ".txt", ".csv", ".json", ".py", ".yaml", ".toml", ".bib", ".sha256", ".svg", ".tex"}
RUNTIME = (
    "Source_Code/scripts/build_h1_h2_remaining_figures.py",
    "Source_Code/experiments/delivery_validation_h1_h2/prepare_h2.py",
    "Source_Code/experiments/delivery_validation_h1_h2/validate_q2_core.py",
    "Source_Code/experiments/delivery_validation_h1_h2/run_validation.py",
)


def check_links(root, paths):
    failures = []
    allowed_files = {p.resolve() for p in paths}
    allowed_dirs = {parent for p in allowed_files for parent in p.parents if parent.is_relative_to(root)}
    for path in paths:
        if path.suffix != ".md":
            continue
        for match in LOCAL_LINK.finditer(path.read_text(encoding="utf-8-sig")):
            name = unquote((match[1] or match[2]).split("#",1)[0])
            if not name or ":" in name:
                continue
            target = (path.parent/name).resolve()
            if target not in allowed_files and target not in allowed_dirs:
                failures.append(f"{path.relative_to(root)} -> {name}")
    require(not failures,"Invalid local links:\n"+"\n".join(failures))


def main():
    local = ROOT/ALLOWLIST
    if local.is_file():
        allowlist = json.loads(local.read_bytes())
    else:
        allowlist = json.loads((ROOT/"PACKAGE_MANIFEST.json").read_bytes())["allowlist"]
    entries = load_entries(allowlist)
    paths = []
    for row in entries:
        path = ROOT/row["path"]
        require(path.is_file() and not path.is_symlink() and path.resolve().is_relative_to(ROOT),
                f"Missing or nonportable file: {row['path']}")
        data = path.read_bytes()
        # A Windows Git checkout may apply autocrlf. Extracted ZIPs always use committed bytes.
        if local.is_file() and (path.suffix in TEXT_SUFFIXES or path.name == ".gitignore"):
            data = data if len(data)==row["bytes"] else data.replace(b"\r\n",b"\n")
        check_content(row,data)
        paths.append(path)
    check_links(ROOT,paths)
    for name in RUNTIME:
        contents = (ROOT/name).read_text(encoding="utf8")
        require(not re.search(r"(/mnt/data/|/home/|[A-Z]:[\\/])",contents),
                f"Machine-specific path in runnable entry: {name}")
    print(f"Verified {len(paths)} allowlisted files and internal Markdown links")


if __name__ == "__main__":
    main()
