"""Stronger finite consequence of actually sharing the two reads with a zero-byte guard.
Allows EXTRA arbitrary per-row phase before the guard; no changes to the frozen circuit.
"""
import _ctypes
import ctypes as ct
import gzip
import json
import os
from pathlib import Path
import struct
import subprocess as sp
from tempfile import TemporaryDirectory

from screen import (HERE, FN, LO, HI, R, S, N, M, FIX, hx, digest, dump, stamp)
from natural import PIN, FLOW, RT, adjacent, restore


def at(m, j):
    return m*N + ((j-m) & (N-1))


def lock(ys):
    triple = (0, 512, 960)
    tri, cap = {}, 0
    for x in range(N):
        a = ys[x*N:(x+1)*N]
        for y in range(x+64, N, 64):
            b = ys[y*N:(y+1)*N]
            d = y-x
            co = adjacent(a[:d], b[-d:]) + adjacent(a[d:], b[:-d])
            cap = max(cap, co)
            if x in triple and y in triple:
                tri[f"{x},{y}"] = co
    assert len(tri) == 3 and sum(tri.values()) < N
    missing = max(tri.values())
    # The three m colours cannot all differ. Two agree on D, and at least
    # N-missing j's have colour D. Per residue mod 64, at most one m has
    # another colour; otherwise two such m's would share >= N-2*missing hits.
    assert cap < N-2*missing
    assert N-missing-64 > N//2
    assert [a for a in range(256) if not (a*(a+1))%256] == [0, 255]
    failures = []
    for j in range(N):
        na = nb = 0
        for m in (*range(256), *range(512,768)):
            x, y = m, m+256
            r = ys[at(y,j)]-ys[at(x,j)]
            tr = r + ys[at(j,y)]-ys[at(j,x)]
            na += (r & 255) != 0
            nb += (tr & 255) != 0
        failures.append((na,nb))
    evidence = [{"a_mod_256": a, "min_disjoint_conflicts": min(col),
                 "argmin_j": col.index(min(col)), "max_disjoint_conflicts": max(col)}
                for a,col in zip((0,255), zip(*failures), strict=True)]
    assert min(min(p) for p in failures) > missing
    return {"m_pair_common_caps": tri, "max_common_in_mod64_group": cap,
            "exceptional_j_max_before_transpose": missing, "exceptional_m_max": 64,
            "min_diagonal_matches": N-missing-64, "all_columns": evidence,
            "disjoint_counts_sha256": digest(b"".join(struct.pack("<HH",*p) for p in failures)),
            "implication": "T[k] mod 256 must equal D or k+D everywhere, even with free row phase"}


def points():
    # Same j and parity; all m even. Compare exact increments by 256 in l.
    # Fixed before generating this sample; no search for midpoints or hard inputs.
    for f in FN:
        for s in (0, S):
            for base in range(LO+s, HI+s, R):
                for j0 in range(0, N, 256):
                    for parity in (0,1):
                        j = j0+parity
                        for m in range(0, N, 64):
                            t = at(m,j)
                            if t%N < N-256:
                                yield f, base, parity, m, j, t


def reference(tmp):
    assert all(digest((RT/path).read_bytes()) == val for path,val in PIN.items())
    gcc = os.getenv("CC","gcc")
    dll = tmp/("lock.dll" if os.name=="nt" else "lock.so")
    flags = ["-std=c11","-O2","-ffreestanding","-fno-builtin","-shared",
             "-fsanitize=undefined","-fsanitize-undefined-trap-on-error"]
    if os.name!="nt":
        flags.append("-fPIC")
    env = {**os.environ, **dict.fromkeys(("TMP", "TEMP", "TMPDIR"), str(tmp))}
    sp.run([gcc,*flags,"-include",str(RT/"eik.h"),str(RT/"template.c"),"-o",str(dll)],
           env=env, cwd=tmp, check=True, timeout=25)
    lib = ct.CDLL(str(dll))
    b = bytearray()
    try:
        funcs = {f:getattr(lib,"eik_"+f) for f in FN}
        for fn in funcs.values():
            fn.argtypes, fn.restype = [ct.c_uint32],ct.c_uint32
        for f,base,_,_,_,t in points():
            b.extend(struct.pack("<II",funcs[f](base+t),funcs[f](base+t+256)))
    finally:
        if os.name == "nt":
            _ctypes.FreeLibrary(lib._handle)
        else:
            _ctypes.dlclose(lib._handle)
    return b, {"gcc": sp.check_output([gcc,"--version"], env=env, cwd=tmp, text=True,
                                       timeout=10).splitlines()[0], "flags": flags, "pins": PIN}


def veto(b):
    first, rows = {}, {}
    for (f,base,parity,m,j,t),(a,c) in zip(points(),struct.iter_unpack("<II",b),strict=True):
        row = rows.setdefault((f,base), {"function": f, "base": hx(base), "witness": [None,None]})
        assert (m & 1) == 0 and t%2 == parity and j%2 == parity
        assert (j+256)%N == (m+t+256)%N
        dy = (c-a)%M
        record = [m,j,hx(base+t),hx(a),hx(c)]
        u, ref = first.setdefault((f,base,j), (dy,record))
        if u != dy and row["witness"][parity] is None:
            row["witness"][parity] = [ref,record]
    assert len(rows) == 432
    for r in rows.values():
        r["must_reject_all_words"] = all(r["witness"])
    return list(rows.values())


def main():
    start = stamp()
    assert digest((HERE/"FREEZE.md").read_bytes()) == FIX
    n = json.loads((HERE/"natural.json").read_bytes())
    assert digest(FLOW.read_bytes()) == n["delta_stream_sha256"]
    proof = lock(restore())
    print(proof)
    with TemporaryDirectory(dir=HERE) as tmp:
        b, source = reference(Path(tmp))
    path = HERE/"increments.u32le.gz"
    path.write_bytes(gzip.compress(b, mtime=0))
    rows = veto(b)
    vc = {f+("-" if s else "+"):sum(r["must_reject_all_words"] for r in rows
            if r["function"] == f and int(r["base"],16) & S == s) for f in FN for s in (0,S)}
    print(vc, sum(vc.values()), len(b)//4)
    print([r["function"]+"-"+r["base"] for r in rows if not r["must_reject_all_words"]])
    dump("lock.json", {"start":start, "finish":stamp(), "freeze_sha256":FIX,
         "script_sha256": digest(Path(__file__).read_bytes()), "source":source,
         "natural_sha256":digest((HERE/"natural.json").read_bytes()),
         "zero_byte_guard_lock":proof, "endpoint_calls":len(b)//4, "raw_sha256":digest(bytes(b)),
         "increment_gzip_sha256":digest(path.read_bytes()), "vetoed_rows_of_72":vc, "rows":rows})


if __name__=="__main__":
    main()
