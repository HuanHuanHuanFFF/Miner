"""Independent integer checks of the locked s=3 stage. Only oracle import is shared."""
import hashlib
from importlib import util
import json
import os
from pathlib import Path
import struct
import sys

os.environ["OPENBLAS_NUM_THREADS"] = os.environ["OMP_NUM_THREADS"] = "1"
import numpy as np

HERE = Path(__file__).resolve().parent
Q, H = 1 << 32, 1024


def first(r, q):
    # Invert the projective map by binary search, not by the analytic cell formula.
    a, b = 0, Q
    while a < b:
        p = (a+b)//2
        s = max(0, p.bit_length()-25)
        rank = ((150-q+s) << 23) + ((p+(1 << s)) >> (s+1))
        if rank >= r:
            b = p
        else:
            a = p+1
    return a


def blocked(ranks, q):
    # Return two raw offsets with disjoint inverse residues mod 2^(16-3).
    cells = [(first(r,q),first(r+1,q)) for r in ranks]
    residues = [set(range(l,h)) for l,h in cells]
    mods = [{i % 8192 for i in a} for a in residues]
    for i, s in enumerate(mods):
        for j in range(i):
            if s.isdisjoint(mods[j]):
                return [j, i, cells[j], cells[i]]
    raise ValueError("need a different proof")


def all_phases(ticks):
    # F differs from a permitted P by at most 256. Its chord deviates by <=256:
    # second derivative <=2^33 and step in x <=2^-11. A rounded knot costs <=128.
    # Hence two interpolation errors total at most 1280.
    left = np.arange(65536, dtype=np.int64)
    for h in range(16, 20):
        if h > 16:
            left = np.r_[left, left+(1 << (h-1))]
        mod = H << (h-3)
        # Compare every point with the last in the congruence class.
        def interp(offset):
            idx, f = np.divmod(left+offset, H)
            return ticks[idx]*(H-f)+ticks[idx+1]*f
        end = (1 << 20)-(1 << h)
        last = interp(end)
        for offset in range(0, end, 1 << h):
            d = np.remainder(last-interp(offset), mod)
            ok = np.minimum(d,mod-d) <= 1280*H
            left, last = left[ok], last[ok]
            if not left.size:
                return h
    return None


def main():
    rows = json.loads((HERE/"rows.json").read_bytes())
    raw = (HERE/"raw.u32le").read_bytes()
    assert rows["raw_sha256"] == hashlib.sha256(raw).hexdigest()
    path = HERE.parent/"cold-engine/model.py"
    assert hashlib.sha256(path.read_bytes()).hexdigest() == rows["pins"]["cold-engine/model.py"]
    spec = util.spec_from_file_location("ref", path)
    ref = util.module_from_spec(spec)
    spec.loader.exec_module(ref)
    ref.HERE = HERE
    digest = hashlib.sha256()
    levels, sample = [], None
    with ref.oracle() as fn:
        for n, row in enumerate(rows["rows"]):
            j,g = divmod(n,5)
            q = 24 if g == 0 else 32
            start = (0x3d000000 + (j << 20)) | (g % 2 << 31)
            assert int(row["base"],16) == start
            rs = [fn[g//2](start+i*H) for i in range(1025)]
            digest.update(struct.pack("<1025I", *rs))
            assert tuple(rs[::64]) == struct.unpack_from("<17I",raw,68*n)
            pair = blocked(rs[:1024:64],q)
            if start == 0xbf300000 and g == 1:
                sample = pair
            ticks = np.array([((r % 8388608)+8388608) << (q+(r >> 23)-150)
                              for r in rs],dtype=np.int64)
            levels.append(all_phases(ticks))
    out = {"s":3, "grid":len(levels)*1025, "exact_c_sha256":digest.hexdigest(),
           "raw_center_pair_veto":len(levels), "sample_bf300000_exp_minus":sample,
           "phase_ending_h":{str(i):levels.count(i) for i in (16,17,18,19,None)}}
    b = (json.dumps(out,indent=2)+"\n").encode()
    if "--emit" in sys.argv:
        (HERE/"audit.json").write_bytes(b)
    else:
        assert b == (HERE/"audit.json").read_bytes()
    print(b.decode())


if __name__ == "__main__":
    main()
