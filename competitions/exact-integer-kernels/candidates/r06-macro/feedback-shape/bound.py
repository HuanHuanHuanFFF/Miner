"""Coarse state revisits bound any additive feedback into the same carrier."""
from pathlib import Path
from hashlib import sha256
from fractions import Fraction as F
from importlib import util
from math import isqrt,prod
import os,sys,json
os.environ["OPENBLAS_NUM_THREADS"]=os.environ["OMP_NUM_THREADS"]="1"
HERE=Path(__file__).resolve().parent
PINS={"dispatch-residual/caps.json":"dc95fc43e366ab00bcaa00b4f19bd06d4657ece24f4adf7647b907489919bcb1",
      "joint-moment/joint.json":"f689bbdf5ee7cb572bdaedf4adcd118d5637776f6d6e64a2ae2219b4b865dc06",
      "terminal-shift/screen.py":"6854088c44e62acbce1b51f260fa6dc5eb6c6c73497521db8bae800f1a9739bd",
      "terminal-shift/price.py":"44613e48bf87bf439bffd167084e5f96dbbd6cae4e58d36011ef481c3d177b7f"}
Q=1<<128
N=1<<20
U=1<<32
E=61

def sha(b):
    return sha256(b).hexdigest()

def load(path):
    p=HERE.parent/path
    assert sha(p.read_bytes())==PINS[path]
    if p.suffix==".json":
        return json.loads(p.read_bytes())
    spec=util.spec_from_file_location(p.stem,p)
    m=util.module_from_spec(spec)
    sys.modules[p.stem]=m
    spec.loader.exec_module(m)
    return m

def pieces():
    raw=load("dispatch-residual/caps.json")
    for row in raw["rows"]:
        f=("exp","sigmoid","tanh").index(row["f"])
        sign=int(row["base"],16)>>31
        if f==2 and sign:
            continue
        base=int(row["base"],16)
        for w in range(base,base+8*N,N):
            parts=[]
            for p in row["parts"]:
                a=max(w,int(p["first"],16))
                b=min(w+N,int(p["last"],16)+1)
                if b>a:
                    x=p["rate_floor_q128"]
                    v=F(x*32,Q)
                    V=F((x+p["spread_upper_q128"])*32,Q)
                    K=F(p["k_floor_q128"]*32,Q)
                    assert 0<v<=V and K>0 and (b-a)*V+E<U//2
                    parts.append((b-a,v,V,K))
            assert sum(x[0] for x in parts)==N
            yield 2*f+sign,w%(1<<31),parts

def fixed(n,v,V,K,s):
    B=1<<s
    T=U//B
    if n<=T:
        return n
    alpha=F(n,B)
    # For each d, minimize base + C gamma + D / gamma.
    C=2/K+alpha
    def objective(d):
        base=1+3*d+alpha*(V+F(2*E,d))
        D=3*E+alpha*V*F(E,d)
        # Round square root up to 1 / 65536.
        z=4*C*D*(1<<32)
        return (base+F(1+isqrt(z.numerator//z.denominator),1<<16))//1
    last=min(n-1,(B-1+E)//v)
    keep=n
    for m in (1,2,4,8,16,32):
        if m*T>=keep:
            break
        # If H exceeds m*T+n/8 then an m-lag pair has d <=8*m*T.
        # Pigeonhole without the short lag is worthwhile for small s.
        for top,cut in ((last,m*T),(min(last,8*m*T),m*T+n//8)):
            if cut>=keep:
                continue
            cand=cut if top<m else max(cut,objective(m),objective(top))
            keep=min(keep,cand)
    return keep

def charge(price,caps):
    stats=price.run([[g,w,c,c] for g,w,c in caps])
    def score(cost,size):
        return prod(((b+cost*l+x)/a)**(power/6) for lane in stats["lanes"].values()
                    for a,b,l,x,power in zip(*lane["means"],lane["loss"][0],(.55,.30,.05)))*prod(
                    ((65536+s)/(65536+b))**.25 for s,b in zip(size,price.OLD))
    by=[sum(h for g,w,h in caps if g==j)*(1+(j==4)) for j in range(5)]
    costs={k:[score(i,size) for i in range(9)] for k,size in (
        ("8K",(8192,8192)),("front",(5508,5372)))}
    assert abs(costs["8K"][8]-stats["prices"]["guard/8K"][8])<1e-10
    return {"miss":sum(by),"by":by,"ratio":costs}

def main():
    load("terminal-shift/screen.py")
    price=load("terminal-shift/price.py")
    joint=load("joint-moment/joint.json")["cases"]
    result={}
    for g,w,parts in pieces():
        row=[sum(fixed(*p,s) for p in parts) for s in range(15,32)]
        idx=72*g+(w-122*(1<<23))//N
        m=joint["29"]["61"]["cap"][4*idx:4*idx+4]
        assert len(m)==4
        result[idx]=[g,w,row,(64-sum(m))<<14]
    rows=[result[j] for j in range(360)]
    out={"pins":PINS,"plan":sha((HERE/"PLAN.md").read_bytes()),
         "script":sha(Path(__file__).read_bytes()),"rows":rows}
    for name,opts in [
        ("large",[N-max(r) for g,w,r,l in rows]),
        ("hybrid",[min(l,N-max(r)) for g,w,r,l in rows]),
        ("15_16",[N-max(r[:2]) for g,w,r,l in rows])]:
        rec=charge(price,[(g,w,h) for (g,w,*_),h in zip(rows,opts)])
        out[name]=rec
        print(name,rec["miss"],rec["by"],[round(a,6) for a in rec["ratio"]["8K"]],flush=True)
    raw=(json.dumps(out,separators=(",",":"))+"\n").encode()
    f=HERE/"bound.json"
    if "--emit" in sys.argv:
        f.write_bytes(raw)
    else:
        assert raw==f.read_bytes()

if __name__=="__main__":
    main()
