"""Dense cells tie the last slope to the mixed rank difference."""
from functools import lru_cache
from hashlib import sha256
from math import lcm
from pathlib import Path
from time import monotonic
import json

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent/"dispatch-residual"
Q,N,U = 1<<32,1<<23,1<<128
DX,DY = 32768,128
PINS = {"caps.json":"dc95fc43e366ab00bcaa00b4f19bd06d4657ece24f4adf7647b907489919bcb1",
        "price.py":"644e9a14d04ca06b351cd45a82e5144967685cc92394005220924cb95e68e972",
        "audit.json":"603750352f5218cf955b973f6820753b85aaff37fb0a50d06c6bc8531c4a1f09"}


def sha(p):
    return sha256((HERE/p).read_bytes()).hexdigest()


def save(n,d):
    (HERE/n).write_bytes((json.dumps(d,indent=2)+"\n").encode())


def rows():
    assert all(sha(ROOT/n)==h for n,h in PINS.items())
    return json.loads((ROOT/"caps.json").read_bytes())["rows"]


@lru_cache(None)
def max_edges(x,y):
    # If two rows and two columns cannot be simultaneously dense, then
    # distinct rows cannot contain the same pair of dense columns.
    def by(n,m):
        return min((m*(m-1)+n*j*(j+1))//(2*j) for j in range(1,m+1))
    return min(x*y,by(x,y),by(y,x))


def groups(n,g):
    a,b = divmod(n,g)
    return [(a,g-b),(a+1,b)] if b else [(a,g)]


@lru_cache(None)
def dense_cap(n,u,v):
    return sum(ix*iy*max_edges(nx,ny) for nx,ix in groups(n,u)
               for ny,iy in groups(256,v))


def estimate(n,k,K,s,h):
    """For each spacing u choose the first v sufficient for all larger rectangles."""
    D = 127//(h-1)
    R = lcm(*range(1,D+1))
    L,W = 1<<s,1<<(32-s)
    assert 0<k<=K and D in (1,2,3)
    if n<2 or (2*U+127*(2*U+127*K))*D >= W*U:
        return 0,None
    # Work in units U=2^128. The extremal accepted pair has distance >= h-1;
    # any remaining error in a slope is at most 2/(h-1)+127*K/U.
    delta = (2*U+h-2)//(h-1)+127*K
    radius = U+min(64,128-h)*delta
    if h>=65:
        radius = U+(127**2*K+7)//8
    def product(x,y):
        return L*(K*x+2*delta)*(K*y+2*delta)
    xmax,ymax = DX*(n-1),DY*255
    cap = K*xmax*ymax*U+product(xmax,ymax)+4*radius*U
    if R*R*cap >= W*U*U:
        return 0,None
    best,proof = 0,None
    for u in range(1,n):
        x = DX*u
        # (kxy-4 radius) U > L (Kx+2 delta)(Ky+2 delta)
        a = k*x*U-L*(K*x+2*delta)*K
        if a<=0:
            continue
        v = 1+(4*radius*U+2*L*(K*x+2*delta)*delta)//(DY*a)
        if v>=256:
            continue
        assert (k*x*v*DY-4*radius)*U > product(x,v*DY)
        sparse = n*256-dense_cap(n,u,v)
        lost = sparse*(129-h)
        if lost>best:
            best,proof = lost,[h,u,v,sparse]
    return best,proof


def compute(row,s):
    e = ((int(row["base"],16)>>23)&255)-127
    W = 1<<(32-s)
    K = U >> (22-2*e-(row["f"]=="tanh"))
    head,parts = row["parts"],[]
    for p in head:
        first = (int(p["first"],16)%N+DX-1)//DX
        stop = (int(p["last"],16)%N+1)//DX
        k,n = p["k_floor_q128"],max(0,stop-first)
        reach = min(p["n"],1+W*U//p["rate_floor_q128"])
        best,witness = 0,None
        if reach>0:
            for h in (65,44,33):
                loss,why = estimate(n,k,K,s,h)
                if loss>best:
                    best,witness = loss,why
        cap = min(p["n"]-best,reach)
        parts.append([cap,first,n,witness])
    total = min(sum(t[0] for t in parts),len(parts)+W*U//min(p["rate_floor_q128"] for p in head))
    return [total,parts]


def run():
    start = monotonic()
    out = []
    for r in rows():
        prices = [compute(r,s) for s in range(32)]
        best = max(v[0] for v in prices)
        out.append({"function":r["f"],"base":r["base"],"cap":best,
                    "best_relaxed_shift":next(s for s,v in enumerate(prices) if v[0]==best),
                    "prices":prices})
    loss = {f:sum(N-v["cap"] for v in out if v["function"]==f) for f in ("exp","sigmoid","tanh")}
    return {"driver":sha("screen.py"),"plan":sha("PLAN.md"),"parents":PINS,
            "degree_thresholds":[65,44,33],"number_of_dense_tests":len(out)*32,
            "by_fn":loss,"misses":sum(loss.values()),"rows":out,"seconds":round(monotonic()-start,3)}


if __name__=="__main__":
    d = run()
    save("screen.json",d)
    print(d["by_fn"],d["misses"],d["seconds"])
