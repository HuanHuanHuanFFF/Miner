from hashlib import sha256
from pathlib import Path

root=Path(__file__).resolve().parent
manifest=root/"SHA256SUMS"
lines=manifest.read_text(encoding="ascii").splitlines()
for line in lines:
    digest,name=line.split("  ",1)
    path=(root/name).resolve()
    assert root in path.parents and sha256(path.read_bytes()).hexdigest()==digest,name
print(len(lines),"OK",sha256(manifest.read_bytes()).hexdigest())
