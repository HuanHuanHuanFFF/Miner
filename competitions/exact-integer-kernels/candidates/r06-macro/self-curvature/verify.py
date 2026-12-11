"""Verify all frozen files without regenerating any artifacts."""
from hashlib import sha256
from pathlib import Path

root = Path(__file__).resolve().parent
manifest = root/"SHA256SUMS"
records = manifest.read_text(encoding="ascii").splitlines()
for line in records:
    expected, name = line.split("  ",1)
    path = (root/name).resolve()
    assert root in path.parents and sha256(path.read_bytes()).hexdigest()==expected, name
print(len(records), "files OK", sha256(manifest.read_bytes()).hexdigest())
