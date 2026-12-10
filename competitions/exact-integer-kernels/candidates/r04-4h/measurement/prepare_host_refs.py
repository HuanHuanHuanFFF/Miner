"""Provision only small, hash-pinned reference files for native diagnostics."""

import hashlib
from pathlib import Path
from urllib.request import urlopen


ROOT = Path(__file__).resolve().parents[5]
RUNTIME = ROOT / ".runtime/eik-r01"
PIN = "5a32428ad4aa23bce737d50a738ace24ddeeed2e"
KIT = f"https://raw.githubusercontent.com/conjectures-io/exact-integer-kernels-miner/{PIN}"
ASSETS = {
    "eik.h": ("harness/eik.h", "a87eb20f00a6261f17fdd575cb72bf5f19c78eca6515ac35e2c900a2269c56ca"),
    "template.c": ("template/entry.c", "3c18cfc155333a15fb5e3b8fffa041b793e5892f13f8b4b1c67d5424da0ca2df"),
}


def main():
    RUNTIME.mkdir(parents=True, exist_ok=True)
    for name, (key, sha) in ASSETS.items():
        dest = RUNTIME / name
        exists = dest.exists()
        if exists:
            data = dest.read_bytes()
        else:
            with urlopen(f"{KIT}/{key}", timeout=20) as response:
                data = response.read()
        actual = hashlib.sha256(data).hexdigest()
        if actual != sha:
            raise SystemExit(f"{dest}: expected SHA-256 {sha}, got {actual}; file not replaced")
        if not exists:
            with dest.open("xb") as f:
                f.write(data)
        print(f"{name}: {sha}  ({'local verified' if exists else 'download verified'})")


if __name__ == "__main__":
    main()
