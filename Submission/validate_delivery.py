"""Exercise the release structure, compact results and optional ZIP receipt."""
import argparse
from pathlib import Path
import subprocess
import sys
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parent
CODE = ROOT/"Supporting_Materials/Source_Code/scripts"


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--zip",type=Path)
    p.add_argument("--ready",action="store_true",help="Require an approved human release state")
    a = p.parse_args()
    for name in (".", "Supporting_Materials", "Archive"):
        if not (ROOT/name/"README.md").is_file():
            raise ValueError(f"Missing layer index: {name}")
    for script in ("verify_submission.py","audit_results.py"):
        subprocess.run([sys.executable,"-B",str(CODE/script)],check=True)
    if a.zip:
        receipt_dir = ROOT if a.zip.resolve().parent == ROOT / "Final_Release" else a.zip.parent
        subprocess.run([sys.executable,"-B",str(CODE/"build_submission_zip.py"),
                        "--verify-only",str(a.zip),"--receipt",str(receipt_dir/"SUPPORT_PACKAGE_RECEIPT.json"),
                        "--allowlist",str(ROOT/"Supporting_Materials/release_manifest.json")],check=True)
        disclosure = ROOT / "Final_Release" / "AI工具使用详情.pdf"
        with ZipFile(a.zip) as archive:
            member = f"Supporting_Materials/{disclosure.name}"
            disclosure_names = {disclosure.name, "Details_of_AI_Tool_Use.pdf"}
            matches = [name for name in archive.namelist() if name.rsplit("/", 1)[-1] in disclosure_names]
            if matches != [member]:
                raise ValueError("The ZIP must contain exactly the official AI disclosure")
            packaged = archive.read(member)
        if packaged != disclosure.read_bytes():
            raise ValueError("Packaged AI disclosure differs from the Final_Release PDF")
    state = (ROOT/"RELEASE_STATUS.txt").read_text(encoding="utf8").strip()
    allowed = {"READY_FOR_HUMAN_FINAL_APPROVAL","BLOCKED_PENDING_HUMAN_INPUT",
               "BLOCKED_TECHNICAL_QA","BLOCKED_SCIENTIFIC_REVIEW"}
    if state not in allowed:
        raise ValueError(f"Unknown release state: {state}")
    print(f"Candidate technical checks passed. Competition status: {state}")
    if a.ready:
        prefix = "Bapmcm26314736"
        paper = ROOT/(prefix+".pdf")
        commitment = any((ROOT/(prefix+"cns."+ext)).is_file() for ext in ("pdf","jpg"))
        approved = state == "READY_FOR_HUMAN_FINAL_APPROVAL"
        if not (approved and paper.is_file() and commitment and a.zip):
            print("Competition release gate is blocked.", file=sys.stderr)
            sys.exit(2)


if __name__ == "__main__":
    main()
