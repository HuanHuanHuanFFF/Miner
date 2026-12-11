from hashlib import sha256
from pathlib import Path

root = Path(__file__).resolve().parent
manifest = root/"SHA256SUMS"
lines = manifest.read_text(encoding="ascii").splitlines()
for line in lines:
    digest,name = line.split("  ",1)
    assert Path(name).name==name and sha256((root/name).read_bytes()).hexdigest()==digest,name
print(len(lines),"OK",sha256(manifest.read_bytes()).hexdigest())
