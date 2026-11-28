from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
from zipfile import ZipFile

import pytest

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "build_submission_zip.py"
SPEC = spec_from_file_location("release_zip", SCRIPT)
release = module_from_spec(SPEC)
SPEC.loader.exec_module(release)


@pytest.mark.parametrize("path", ["../secret", "/etc/file", "C:/raw.xlsx",
                                  "Figures//chart.pdf", "notes/.env", "x/Data.zip",
                                  "interim/file.csv", "cached/model.npz"])
def test_reject_unsafe_or_excluded_paths(path):
    with pytest.raises(ValueError):
        release.check_path(path)


def test_reject_hash_drift():
    row = dict(path="README.md", bytes=4, sha256=release.sha256(b"good"))
    release.check_content(row, b"good")
    with pytest.raises(ValueError, match="hash or size mismatch"):
        release.check_content(row, b"evil")


def test_building_manifest_rejects_extra_member(tmp_path):
    payload = b"fixture\n"
    files = [dict(path=name, bytes=len(payload), sha256=release.sha256(payload))
             for name in sorted(release.REQUIRED)]
    allowlist = dict(schema=2, files=files)
    manifest = dict(source=dict(source_commit="a"*40, git_tree="a"*40), allowlist=allowlist,
                    allowlist_sha256=release.sha256(release.json_bytes(allowlist)))
    path = tmp_path / "candidate.zip"
    with ZipFile(path, "w") as archive:
        for entry in files:
            release.write_member(archive, release.ZIP_ROOT+entry["path"], payload)
        release.write_member(archive, release.INTERNAL, release.json_bytes(manifest))
    release.verify_zip(path)
    with ZipFile(path, "a") as archive:
        release.write_member(archive, release.ZIP_ROOT+"extra.txt", payload)
    with pytest.raises(ValueError, match="membership"):
        release.verify_zip(path)
