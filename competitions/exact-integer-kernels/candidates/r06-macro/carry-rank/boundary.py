"""Independently check the numerical counterexample to removing the guard."""

from fractions import Fraction as F
import json

from synth import HERE, sha


def value(w):
    return ((1 << 23) + (w & ((1 << 23) - 1))) * F(2) ** ((w >> 23) - 150)


def main():
    host = (HERE / "host.json").read_bytes()
    witness = json.loads(host)["unguarded_witness"]
    w, a, b = (int(witness[key], 16) for key in ("input", "unguarded", "exact"))
    assert a + 1 == b and 0 < value(w) < 1
    x = value(w)
    t = total = F(1)
    for n in range(1, 25):
        t *= x / n
        total += t
    hi = total + t * x / 25 / (1 - x / 26)
    mid_lo = (value(b - 1) + value(b)) / 2
    mid_hi = (value(b) + value(b + 1)) / 2
    assert mid_lo < total < hi < mid_hi
    r = {"status": "PASS", "method": "24 rational Taylor terms beyond the constant, outward geometric tail",
         "host_sha256": sha(host), "counterexample": witness,
         "exact_middle_rank_interval_bound": [str(mid_lo), str(mid_hi)]}
    (HERE / "boundary.json").write_bytes((json.dumps(r, indent=2) + "\n").encode("ascii"))


if __name__ == "__main__":
    main()
