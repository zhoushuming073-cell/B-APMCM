from pathlib import Path
import gzip
import hashlib

p = Path(__file__).resolve().parent / "results"
src, dst = p / "masks.npz.gz", p / "masks.npz"
expected = "ca6a96d2f7baf2fc7a0480af6cbce3c64f0094c756c49263bae7de57c81521c2"
data = gzip.decompress(src.read_bytes())
if hashlib.sha256(data).hexdigest() != expected:
    raise ValueError("Original mask SHA-256 mismatch")
if dst.exists():
    if hashlib.sha256(dst.read_bytes()).hexdigest() != expected:
        raise FileExistsError(f"Refusing to overwrite {dst}")
else:
    dst.write_bytes(data)
print(f"Verified original masks: {dst}")
