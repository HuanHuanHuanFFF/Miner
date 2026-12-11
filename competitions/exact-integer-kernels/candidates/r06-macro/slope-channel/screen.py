"""Count distinct slope words that can serve as nonlinear addresses."""
from hashlib import sha256
import gzip
import json
from math import lcm, gcd, isqrt
from pathlib import Path
from time import monotonic

HERE = Path(__file__).resolve().parent
PARENT = HERE.parent/"dispatch-residual"
N,U,Q,DX,DY = 1<<23,1<<128,1<<32,32768,128
PINS = {"caps.json":"dc95fc43e366ab00bcaa00b4f19bd06d4657ece24f4adf7647b907489919bcb1",
        "price.py":"644e9a14d04ca06b351cd45a82e5144967685cc92394005220924cb95e68e972",
        "audit.json":"603750352f5218cf955b973f6820753b85aaff37fb0a50d06c6bc8531c4a1f09"}
LEVELS = (20,23,27,33,37,41,44,49,53,57,61,65,72,80,88,96,104,112,120,128)


def sha(n):
    return sha256((HERE/n).read_bytes()).hexdigest()


def save(n,d):
    (HERE/n).write_bytes((json.dumps(d,indent=2)+"\n").encode())


def source():
    assert all(sha(PARENT/n)==v for n,v in PINS.items())
    return json.loads((PARENT/"caps.json").read_bytes())["rows"]


def pair_limit(n,k,K,s,h):
    D = 127//(h-1)
    L,W = 1<<s,Q>>s
    if n<2 or D*(2*U+127*(2*U+127*K)) >= W*U:
        return None
    den = lcm(*range(1,D+1))
    phases = sum(gcd(i,d)==1 for d in range(1,D+1) for i in range(d))
    # Long secants of all dense cells with this high index fit into the
    # derivative interval over DX words, enlarged by 2/(h-1) on each side.
    length = L*(K*(DX-1)*(h-1)+4*U)//(U*(h-1))
    labels = min(256,phases*(1+length))
    if labels==256:
        return None
    spread = (2*U+h-2)//(h-1)+127*K
    radius = U+(127**2*K+7)//8+max(0,65-h)*spread
    # For rows a distance x apart and all common columns using one B:
    # mixed ranks from the first such column increase (in abs. value) with
    # j by >= k*x*DY/U, staying within 4*radius/U of multiples of W/den.
    edges = 0
    for i in range(1,n):
        x = i*DX*DY
        zero = 1+(4*radius)//(k*x)
        if zero*labels>=256:
            bound=256
        else:
            others = ((255*K*x+4*radius)*den)//(W*U)
            per = zero+others*(1+8*radius//(k*x))
            bound=min(256,labels*per)
        edges += bound*(n-i)
    # Split a total of g cells as uniformly as possible over 256 columns.
    z = max(1,(isqrt(1+8*edges//256)+1)//2)
    assert 256*z*(z-1)//2<=edges<256*z*(z+1)//2
    cells = (edges+256*z*(z+1)//2)//z
    holes = n*256-cells
    if holes<=0:
        return None
    return [h,holes,labels,edges]


def run():
    start=monotonic()
    rows=[]
    proofs=[]
    for ix,r in enumerate(source()):
        e = ((int(r["base"],16)>>23)&255)-127
        a = int(r["f"]=="tanh")
        parts = r["parts"]
        caps=[]
        for s in range(32):
            W = Q>>s
            max_hits = 0
            for j,p in enumerate(parts):
                first=(int(p["first"],16)%N+DX-1)//DX
                end=(int(p["last"],16)%N+1)//DX
                n = end-first
                k = p["k_floor_q128"]
                speed = p["rate_floor_q128"]
                vmax = speed+1+p["spread_upper_q128"]
                sh = 23-e-a
                K = min(U>>(22-2*e-a),(vmax+(1<<sh)-1)>>sh)
                assert 0<k<=K
                reach = min(p["n"],1+W*U//speed)
                old = loss = 0
                layers=[]
                for h in LEVELS:
                    b = pair_limit(n,k,K,s,h)
                    if b and b[1]>old:
                        loss += (b[1]-old)*(129-h)
                        old = b[1]
                        layers.append(b)
                if p["n"]-loss<reach:
                    proofs.append([ix,s,j,p["n"]-loss,layers])
                max_hits += min(p["n"]-loss,reach)
            caps.append(min(max_hits,len(parts)+W*U//min(p["rate_floor_q128"] for p in parts)))
        rows.append({"f":r["f"],"base":r["base"],"caps":caps,"hit":max(caps)})
    breakdown = {f:sum(N-v["hit"] for v in rows if v["f"]==f) for f in ("exp","sigmoid","tanh")}
    raw = "".join(json.dumps(w,separators=(",",":"))+"\n" for w in proofs).encode()
    (HERE/"proofs.jsonl.gz").write_bytes(gzip.compress(raw,mtime=0))
    return {"driver":sha("screen.py"),"parents":PINS,"plan":sha("PLAN.md"),"levels":LEVELS,
            "proofs":sha("proofs.jsonl.gz"),"unpacked":sha256(raw).hexdigest(),
            "used":len(proofs),"thresholds":sum(len(v[-1]) for v in proofs),
            "by_function":breakdown,"misses":sum(breakdown.values()),
            "seconds":round(monotonic()-start,3),"rows":rows}


if __name__=="__main__":
    obj=run()
    save("screen.json",obj)
    print(obj["by_function"],obj["misses"],obj["thresholds"],obj["seconds"])
