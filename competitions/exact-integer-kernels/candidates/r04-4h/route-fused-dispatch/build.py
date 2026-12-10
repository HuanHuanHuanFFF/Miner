"""Move already-exact small returns before overlapping parent dispatch tests."""

import argparse
import hashlib
from pathlib import Path


PARENT_SHA = "88617bb49e36a06cabd7d84ce6fe504ee337f8f41ad7c55bc72f696db94060c3"


def once(text, old, new):
    assert text.count(old) == 1, old
    return text.replace(old, new)


def body(text, start, after, f):
    lo = text.index(start)
    hi = text.index(after, lo)
    return text[:lo] + f(text[lo:hi]) + text[hi:]


def rv_tanh(text):
    small = "    if (t < 0x73713000u)\n    {\n      return w;\n    }\n"
    text = once(text, small, "")
    marker = "  uint32_t t = w << 1;\n"
    early = small[2:].replace("\n    ", "\n  ")
    return once(text, marker, marker + early)


def thumb_tanh(text):
    text = once(text, "  t_es = ((int32_t) t_t) >> 24;\n",
                "  if (t_t < 0x73000000u) return t_w;\n"
                "  t_es = ((int32_t) t_t) >> 24;\n")
    text = once(text, "  new_var21 = new_var18 < 115;\n", "")
    text = once(text, "  int new_var21;\n", "")
    text = once(text, "    goto t_l145631;\n", "    goto t_low;\n")
    return once(text, "  t_l145631:\n  if (new_var18 < 115)\n  {\n    return t_w;\n  }\n\n"
                "  goto t_low;\n", "")


def thumb_sigmoid(text):
    lo = text.index("  if (t_es < 116)\n")
    hi = text.index("  if (t_es < 122)\n", lo)
    old = text[lo:hi]
    assert "0x3f000000u" in old and "t_w & 0x7fffffu" in old
    text = once(text, old, "")
    # Absolute exponent bits are unsigned here; values at other exponents
    # follow exactly the original dispatch, including special float words.
    new = old.replace("if (t_es < 116)", "if (t_t < 0x74000000u)")
    marker = "  int32_t t_es = ((int32_t) t_t) >> 24;\n"
    return once(text, marker, marker + new)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("parent", type=Path)
    p.add_argument("out", type=Path)
    args = p.parse_args()
    raw = args.parent.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == PARENT_SHA
    text = raw.decode("ascii").replace("\r\n", "\n")
    text = body(text, "inline static uint32_t eik_tanh_r(", "inline static uint32_t eik_sigmoid_r(", rv_tanh)
    text = body(text, "static uint32_t t_eik_tanh(", "struct t_cbank{", thumb_tanh)
    text = body(text, "static uint32_t t_eik_sigmoid(", "uint32_t eik_sigmoid(", thumb_sigmoid)
    out = text.encode("ascii")
    args.out.write_bytes(out)
    print(f"SHA-256 {hashlib.sha256(out).hexdigest()}")


if __name__ == "__main__":
    main()
