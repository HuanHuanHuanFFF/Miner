"""Add witnesses to the frozen result, without modifying its observations."""
from fractions import Fraction as F
import json
from pathlib import Path

from model import HERE, P, SIGN, make_bank, oracle, project, raw48, resolve, sha


def proof():
    bank = make_bank()
    rows = []
    base = json.loads((HERE/"result.json").read_bytes())
    original = {a["w"] for a in base["q60_witnesses"]}
    assert len(original) == 19
    assert all(sha(HERE/n) == h for n,h in base["files"].items())
    with oracle() as ref:
        for sign, shift in ((SIGN, 24), (0, 23)):
            for n in range(1, 122, 2):
                k = n.bit_length()-1
                w = sign | ((127+k-shift) << 23) | ((n-(1<<k)) << (23-k))
                z = F(n, 1 << shift)
                assert F(raw48(1, w), 1 << 48) == z
                # Alternating bounds are strict for these tiny positive inputs.
                l = 1-z+z*z/2-z**3/6
                r = l+z**4/24
                a = int(P*l)
                assert a < P*l < P*r < a+1 and (2-z)/(2+z) < l
                f = lambda t, u=P: project(1, w, t, u)
                exact = ref[1](w)
                assert all(f(v.numerator, v.denominator) == exact for v in (l,r))
                stage, y, pack, b = resolve(1,w,bank)
                assert pack < (1<<32) and b-4 < P*l < P*r < b+27
                assert y == exact or (stage == "unresolved" and y is None)
                tight = f(a) != f(a+1)
                if tight:
                    assert a < P*(2-z)/(2+z) < a+1 and stage == "unresolved"
                rows.append({"word":f"{w:08x}", "exact":f"{exact:08x}", "n":n,
                             "shift":shift, "floor_q60":a, "tight_crosses":tight,
                             "stage":stage, "B":b, "raw_B_wrong":f(b) != exact})
    cross = {t["word"] for t in rows if t["tight_crosses"]}
    new = {t["word"]:t["exact"] for t in rows if t["word"] in cross-original}
    assert original <= cross and new == {"b5f80000":"3efffff1","35f00000":"3f000007"}
    # The last predecessor of 2^-9 has ULP 2^-33, and tanh(x)<x.
    edge = F(1,512)
    max_input = (2**24-1)*F(1,2**33)
    assert edge-max_input == F(1,2**33)
    return {"parents": {n: sha(HERE/n) for n in ("model.py","result.json","audit.json")},
            "driver_sha256":sha(Path(__file__)), "odd_inputs":len(rows), "tight":len(cross),
            "additional":new, "unresolved":sum(t["stage"] == "unresolved" for t in rows),
            "raw_B_wrong":sum(t["raw_B_wrong"] for t in rows),
            "tanh_ideal_Q32_forced_words":2*3*(1<<23),
            "tanh_max_input":str(max_input), "rows":rows}


if __name__ == "__main__":
    out = proof()
    (HERE/"extend.json").write_bytes((json.dumps(out,indent=2)+"\n").encode())
    print({k:v for k,v in out.items() if k != "rows"})
