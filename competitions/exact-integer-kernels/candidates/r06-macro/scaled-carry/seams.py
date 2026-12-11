"""Real end-to-end arithmetic for all aligned 4096-word cells with an output seam."""
from contextlib import contextmanager
import ctypes as ct
from fractions import Fraction as F
import gzip
import json
from math import factorial
import os
from pathlib import Path
import struct
import subprocess as sp
from tempfile import TemporaryDirectory
from time import monotonic

from grid import HERE, K, N, Q, helper, jobs, read_grid, save, sha, stride, dig


def derivs(g):
    a = ([0,1],[0,-1],[0,1,-1],[0,-1,1],[1,0,-1])[g]
    p = [0,1]
    for _ in range(5):
        yield p
        b = [0]*(len(p)+len(a)-2)
        for j,v in enumerate(p[1:],1):
            for k,r in enumerate(a):
                b[j+k-1] += j*v*r
        p = b


def params(g,e,w,b,cut,audit):
    l,h = audit.bounds((w & 0x7fffffff)+2048)
    project = (lambda z:z,lambda z:1/z,lambda z:z/(1+z),
               lambda z:1/(1+z),lambda z:(z*z-1)/(z*z+1))[g]
    vals = sorted(project(F(x,audit.ONE)) for x in (l,h))
    r = stride(g,e)
    c = []
    for k,p in enumerate(derivs(g)):
        scale = Q*F(2)**(23-b)*(F(2)**(e-11))**k/factorial(k)
        if k:
            scale /= 4096 << r
        v = [round(scale*sum(q*vals[i if q>0 else 1-i]**j for j,q in enumerate(p)))
             for i in (0,1)]
        assert v[0] == v[1]
        c.append(v[0])
    D = c[0]
    assert 0 < D < 1 << 58
    pairs = []
    for a in (0,1):
        z = D+(Q//2 << a)
        ceil = (z+Q-1)//Q
        pairs += [((126+b+a) << (23+a))+ceil, (-z)%Q]
    row = [*c[1:],cut,r,*pairs]
    struct.pack("<4i6I",*row)
    return D,row


def evaluate(w,b,D,row,k):
    c1,c2,c3,c4,cut,r,H0,L0,H1,L1 = row
    t = w%4096-2048
    a = int(w>=cut) ^ (w>>31)
    c = [c1,c2,c3,c4]
    v = c[k-1]
    for j in range(k-2,-1,-1):
        v = c[j] + (t*v>>12)
        assert -(1<<31) <= v < 1<<31
    y = ((126+b+a)<<23)+((D + (t<<r)*v + (Q//2<<a)) >> (32+a))
    raw = (t<<r)*v
    H,L = (H1,L1) if a else (H0,L0)
    z = H+(raw>>32)-(raw%Q < L)
    assert 0 < z < Q and y == z>>a
    return y


@contextmanager
def native(kit,source):
    import _ctypes
    with TemporaryDirectory(dir=HERE) as tmp:
        p = Path(tmp)
        dll = p/("seam.dll" if os.name == "nt" else "seam.so")
        (p/"kernel.c").write_bytes(source)
        sp.run(["gcc","-O2","-std=c11","-ffreestanding","-fno-builtin","-fsanitize=undefined",
                "-fsanitize-undefined-trap-on-error","-shared","-fPIC","-include",str(kit/"eik.h"),
                "kernel.c","-o",str(dll)],cwd=p,check=True,timeout=30,
               env=os.environ | dict.fromkeys(("TMP","TEMP","TMPDIR"),tmp))
        lib = ct.CDLL(str(dll))
        try:
            lib.seam.argtypes = [ct.c_uint32]*3
            lib.seam.restype = ct.c_uint32
            yield lib.seam
        finally:
            (_ctypes.FreeLibrary if os.name=="nt" else _ctypes.dlclose)(lib._handle)


def main():
    tic = monotonic()
    data = read_grid()
    audit = helper("astra-front/audit.py")
    model = helper("cold-engine/model.py")
    cells = []
    truths = []
    with model.oracle() as ref:
        for g,e,base in jobs():
            ranks = data[g,e]
            for k in range(0,len(ranks),8):
                low,high = sorted([ranks[k]>>23,ranks[k+7]>>23])
                if high == low:
                    continue
                assert high == low+1
                w = base+k//2*K
                ys = [ref[g//2](w+t) for t in range(4096)]
                assert ys[0] == ranks[k] and ys[-1] == ranks[k+7]
                cut = w+next(t for t,y in enumerate(ys) if y>>23 != ys[0]>>23)
                for t,y in enumerate(ys):
                    assert y>>23 == low+(((w+t)>=cut) ^ (w>>31))
                    audit.verify(("exp","sigmoid","tanh")[g//2],w+t,y)
                D,row = params(g,e,w,low-127,cut,audit)
                cells.append({"g":g,"e":e,"start":w,"b":low-127,"D":D,"row":row})
                truths.append(ys)
    bank = b"".join(struct.pack("<4i6I",*cell["row"]) for cell in cells)
    (HERE/"seams.bin").write_bytes(bank)
    table = "static const struct row rows[] = {\n"
    for cell in cells:
        a = cell["row"]
        table += "  {{%d,%d,%d,%d},%du,%du,{%du,%du,%du,%du}},\n" % tuple(a)
    kernel = (HERE/"seam.c").read_bytes().replace(b"/* TABLE */",(table+"};").encode())
    wrong = [0,0]
    raw = bytearray()
    with native(model.KIT,kernel) as probe:
        for i,(cell,ys) in enumerate(zip(cells,truths)):
            cell["errors"] = [0,0]
            cell["first_wrong_4"] = []
            for j,y in enumerate(ys):
                w = cell["start"]+j
                pair = [evaluate(w,cell["b"],cell["D"],cell["row"],k) for k in (1,4)]
                assert pair == [probe(w,i,k) for k in (1,4)]
                for k,v in enumerate(pair):
                    if v != y:
                        cell["errors"][k] += 1
                        wrong[k] += 1
                if pair[1] != y and not cell["first_wrong_4"]:
                    cell["first_wrong_4"] = [f"{u:08x}" for u in (w,pair[1],y)]
                raw += struct.pack("<III",y,*pair)
    (HERE/"seams.u32le.gz").write_bytes(gzip.compress(raw,mtime=0))
    out = {"plan":sha("SEAMS.md"),"driver":sha("seams.py"),"grid":sha("grid.json"),
           "kernel":sha("seam.c"),"compiled_source":dig(kernel),"table":sha("seams.bin"),
           "truth_degree1_degree4":dig(raw),"gzip":sha("seams.u32le.gz"),
           "rows":len(cells),"words":len(raw)//12,"count_wrong_depth_1_and_4":wrong,
           "rows_with_wrong_4":sum(bool(r["errors"][1]) for r in cells),
           "gcc":sp.check_output(["gcc","--version"]).decode().splitlines()[0],
           "exact_c":model.REF,"cells":cells,"seconds":round(monotonic()-tic,3)}
    save("seams.json",out)
    print(len(cells),out["words"],wrong,out["rows_with_wrong_4"],out["seconds"])


if __name__ == "__main__":
    main()
