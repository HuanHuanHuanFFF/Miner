"""Independent endpoint arithmetic, reference, bounds and price checks."""
import ctypes
import datetime
from fractions import Fraction as R
from hashlib import sha256
import json
from math import ceil, floor, isqrt, prod
import os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
import cuts

HERE = Path(__file__).resolve().parent
KIT = HERE.parents[4]/".runtime/eik-r01"
N, N2, Q, L, M = 2**23, 2**32, 2**128, 2**320, 1024


def sha(p):
    return sha256(p.read_bytes()).hexdigest()


def now():
    return datetime.datetime.now().astimezone().isoformat(timespec="seconds")


def real(f, w):
    # x/512 <= 1/16; positive series through degree 72.
    # Remainder < 2 * 16^-73 / 73! < 2^-320.
    e = (w//N)%256-127
    a = (N+w%N) << (320+e-23-9+(f=="tanh"))
    assert 0 < a <= L//16
    l = h = u = v = L
    for i in range(1,73):
        u = (u*a)//(i*L)
        v = -((-v*a)//(i*L))
        l += u
        h += v
    h += 1
    for _ in range(9):
        l, h = l*l//L, -((-h*h)//L)
    def transform(E):
        if f == "tanh":
            return (E-1)/(E+1)
        if w >> 31:
            E = 1/E
        return E if f == "exp" else E/(1+E)
    return sorted(transform(R(z,L)) for z in (l,h))


def slopes(f, v):
    if f == "exp":
        return v,v
    if f == "sigmoid":
        a = v-v*v
        return a, a*abs(1-2*v)
    return 1-v*v, 2*v-2*v**3


def check_endpoints(r, p, ref):
    f = r["f"]
    b = p["out_exp"]
    interval = []
    for idx, field in enumerate(("first","last")):
        w = int(p[field],16)
        y = ref(w)
        assert y == int(p["rne"][idx], 16)
        assert (y>>31) == ((w>>31) if f=="tanh" else 0)
        for v in real(f,w):
            assert R(2)**b < v < R(2)**(b+1)
            rank = (126+b)*N+v*R(2)**(23-b)
            assert abs(rank-(y%2**31)) < R(1,2)
            interval.append(v)
    if f=="sigmoid":
        assert max(interval)<R(1,2) or min(interval)>R(1,2)
    e = int(p["first"],16)//N%256-127
    speed,curve = zip(*(slopes(f,x) for x in interval))
    assert floor(min(curve)*R(2)**(128+2*e-23-b)) == p["k_floor_q128"]
    lower = floor(min(speed)*R(2)**(128+e-b))
    assert lower == p["rate_floor_q128"]
    assert floor(max(speed)*R(2)**(128+e-b))+1-lower == p["spread_upper_q128"]


def verify_word(f,w,y):
    assert (w>>31 if f=="tanh" else 0) == y>>31
    for v in real(f,w):
        b = v.numerator.bit_length()-v.denominator.bit_length()
        b -= (v < R(2)**b)
        assert -126 <= b < 128
        assert abs((126+b)*N+v*R(2)**(23-b)-y%2**31) < R(1,2)


def reference(rows):
    head,src = KIT/"eik.h", KIT/"template.c"
    assert sha(head) == "a87eb20f00a6261f17fdd575cb72bf5f19c78eca6515ac35e2c900a2269c56ca"
    assert sha(src) == "3c18cfc155333a15fb5e3b8fffa041b793e5892f13f8b4b1c67d5424da0ca2df"
    gcc = os.environ.get("CC","gcc")
    flags = ["-std=c11","-O2","-ffreestanding","-fno-builtin","-Werror",
             "-fsanitize=undefined","-fsanitize-undefined-trap-on-error","-static-libgcc","-shared"]
    with TemporaryDirectory(dir=HERE,prefix="tmp-") as td:
        env = dict(os.environ, TEMP=td,TMP=td,TMPDIR=td)
        version = subprocess.check_output([gcc,"-dumpfullversion"],cwd=td,env=env,timeout=8).decode().strip()
        lib = Path(td)/("ref.dll" if os.name=="nt" else "ref.so")
        subprocess.run([gcc,*flags,"-include",str(head),str(src),"-o",str(lib)],
                       cwd=td,env=env,check=True,timeout=25)
        mod = ctypes.CDLL(str(lib))
        try:
            n = 0
            records = []
            for r in rows:
                ref = getattr(mod, "eik_"+r["f"])
                ref.argtypes = [ctypes.c_uint32]
                ref.restype = ctypes.c_uint32
                current = int(r["base"],16)
                for p in r["parts"]:
                    assert current == int(p["first"],16)
                    check_endpoints(r,p,ref)
                    n += 2
                    current += p["n"]
                    assert current-1 == int(p["last"],16)
                assert current == int(r["base"],16)+N
                y0,y1 = (int(r["parts"][i]["rne"][i],16) for i in (0,-1))
                if y0!=y1:
                    records.append(cuts.check(r["f"],current-N,(y0,y1),ref,verify_word))
            assert len(records)==54
            cuts.receipt(records)
        finally:
            if os.name=="nt":
                from _ctypes import FreeLibrary
                FreeLibrary(mod._handle)
    return {"endpoints": n, "gcc": version, "flags": flags, "template": sha(src), "header": sha(head)}


def sqrt_floor(v):
    return isqrt(floor(v))


def check_segment(p):
    n = p["n"]
    k,t,v = [R(p[key],Q) for key in ("k_floor_q128","spread_upper_q128","rate_floor_q128")]
    total_pairs = 0
    choose = lambda a: a*(a-1)//2
    for i in range((n-1).bit_length()):
        d = 2**i
        b = min(2*d,n)
        total_pairs += min(choose(n-d+1)-choose(n-b+1),16*(b-d)*(2+floor(4/(d*k))))
    assert total_pairs == p["pairs_ub"]
    r = 1+ceil(R(526*(n-1),N2))
    assert p["wrap_pieces"] == r
    def strips(g,m=M):
        return min(n,2*r*m + sqrt_floor(16*g*r*m/k))
    expected = {"one_gain": strips(1), "strips_only": strips(16),
                "pairs_only": min(n,M//2+isqrt(M*M//4+2*M*total_pairs))}
    assert expected == p["independent_caps"]
    g,m = p["short_required_g_if_1024"],p["short_required_slots_if_16_g"]
    assert strips(g)==n and (g==0 or strips(g-1)<n)
    assert strips(16,m)==n and strips(16,m-1)<n
    for s in range(32):
        w = 2**(32-s)
        u = n*t/w
        d = max(1, min(sqrt_floor(w/t),w//2))
        z = max(ceil(R(n,d)),ceil(d*u),1+sqrt_floor(64/(M*k)))
        assert z >= d*u and d*z >= n
        bound = M*(6+R(4*n,w)+u+z)+64/(z*k)
        assert p["rotation_by_s"][s] == min(n,1+floor(w/v),floor(bound))


def check_row(r):
    parts = r["parts"]
    for p in parts:
        check_segment(p)
    rate = R(min(p["rate_floor_q128"] for p in parts),Q)
    for method,count in r["caps"].items():
        if method in ("strips_only","pairs_only"):
            assert count == sum(p["independent_caps"][method] for p in parts)
        else:
            budgets = [len(parts)+floor(2**(32-i)/rate) for i in range(32)]
            seq = [0]*32
            for p in parts:
                u = p["independent_caps"]
                lim = {"short": u["strips_only"], "full_32": N, "one_gain": u["one_gain"]}[method]
                seq = [a+min(u["pairs_only"],lim,b) for a,b in zip(seq,p["rotation_by_s"],strict=True)]
            assert count == max(map(min,seq,budgets))


def main():
    start = now()
    data,ledger = [json.loads((HERE/f).read_bytes()) for f in ("caps.json","budget.json")]
    assert ledger["caps_sha256"] == sha(HERE/"caps.json")
    assert data["script_sha256"] == sha(HERE/"screen.py") and ledger["script_sha256"] == sha(HERE/"price.py")
    assert data["plan_sha256"] == sha(HERE/"PLAN.md")
    rows = data["rows"]
    assert len(rows)==54 and {(r["f"],int(r["base"],16)) for r in rows} == {
        (f,(x+s)*N) for f in ("exp","sigmoid","tanh") for x in range(122,131) for s in (0,256)}
    meta = reference(rows)
    for r in rows:
        check_row(r)
    sums = {}
    for key,head in data["summary"].items():
        for f in ("exp","sigmoid","tanh"):
            v = [N-r["caps"][key] for r in rows if r["f"]==f]
            assert head[f] == [len([a for a in v if a]),sum(v)]
        sums[key] = sum(a[1] for a in head.values())
    # Recombine group means using direct products rather than a log reduction.
    counter = 0
    for label, states in ledger["details"].items():
        assert len(states)==6
        cost = prod((b/a)**w for seq in states.values() for w,(a,b,_) in zip((.55,.30,.05),seq,strict=True))
        for name,size in ledger["total_bytes"].items():
            factor = prod((65536+a)/(65536+b) for a,b in zip(size,(18960,20500)))
            assert abs(cost**(1/6)*factor**.25-ledger["summary"][label][name])<1e-12
            counter += 1
    out = {"start": start, "finish": now(), "rows": len(rows), "smooth_parts": meta["endpoints"]//2,
           "reference": meta, "mandatory_misses": sums, "group_recombinations": counter,
           "sha256": {f:sha(HERE/f) for f in ("caps.json","budget.json","audit.py","cuts.json")}}
    (HERE/"audit.json").write_bytes((json.dumps(out,indent=2)+"\n").encode())
    print(out)


if __name__ == "__main__":
    main()
