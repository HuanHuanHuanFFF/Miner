"""Reconstruct the first exact-integer-kernels experiment from public entry #50."""

import argparse
import hashlib
from pathlib import Path


PARENT_SHA256 = "88617bb49e36a06cabd7d84ce6fe504ee337f8f41ad7c55bc72f696db94060c3"
ENTRY_POINT = b"uint32_t eik_exp(uint32_t w)\n{\n"
TINY_PATH = b"""    /* On |x| < 2^-24, only two rounded output words are possible. */
    if ((w & 0x7fffffffu) < 0x33800000u)
        return 0x3f800000u - (w > 0xb3000000u);
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("parent", type=Path, help="unmodified official download of #50")
    parser.add_argument("output", type=Path, help="path for the reconstructed entry.c")
    args = parser.parse_args()

    parent = args.parent.read_bytes()
    if hashlib.sha256(parent).hexdigest() != PARENT_SHA256:
        parser.error("parent SHA-256 does not match entry #50")
    if parent.count(ENTRY_POINT) != 1:
        parser.error("expected one exp entry point")

    candidate = parent.replace(ENTRY_POINT, ENTRY_POINT + TINY_PATH)
    with args.output.open("xb") as output:
        output.write(candidate)
    print(hashlib.sha256(candidate).hexdigest())


if __name__ == "__main__":
    main()
