"""Shared C11 / companion IR generation. Probe hot value = relative magnitude."""
from pathlib import Path
from hashlib import sha256
from importlib import util
from zipfile import ZipFile
import json, gzip, sys

HERE = Path(__file__).resolve().parent
FN = ("exp","sigmoid","tanh")
ARCH = ("rv32im","thumbv6m")
VAR = ("work","small","large","constant","center")
S,U,M = 1<<31,1<<32,1<<23
PINS = {"modular-rank-lift/common.py":"532800042611877a4fa3935d750454b5170f639db124972e6a352ec8dab6fd7d",
        "shared-forward/forward.py":"c21cc5db28c9d9e816eaa796a68651fde808911ce29067876d1cb143e46351af",
        "../r05-resume/quotient-map/trace.py":"be1bf1d01bd7e237d477ed48516e8caa291603ba90c35a48792a13e781f71421",
        "cold-engine/model.py":"15ee6ab70406d9e7b57ea46f52aa3c7a019c4d5251fc85e6d9473343cdf22645",
        "astra-front/audit.py":"15d1f3f9ae1c987d602d2b617cc7e02619e81d78474d385220228fa9cd406779",
        "dispatch-residual/screen.py":"e1ee6b330e22769475d979b99e6956199c9f2b1a2a737d4618e4b0701c88418a",
        "dispatch-residual/price.py":"644e9a14d04ca06b351cd45a82e5144967685cc92394005220924cb95e68e972"}

def sha(data):
    return sha256(data).hexdigest()

def load(path):
    p=HERE.parent/path
    assert sha(p.read_bytes())==PINS[path]
    s=util.spec_from_file_location(p.stem,p)
    m=util.module_from_spec(s)
    sys.modules[p.stem]=m
    s.loader.exec_module(m)
    return m

for f,h in PINS.items():
    assert sha((HERE.parent/f).read_bytes())==h
tool=load("modular-rank-lift/common.py")
ref=load("cold-engine/model.py")
ref.HERE=HERE
audit=load("astra-front/audit.py")
load("dispatch-residual/screen.py")
weights=load("dispatch-residual/price.py")

def history():
    with ZipFile(weights.DEV) as z:
        p=json.loads(z.read("r05-public-portfolio.json"))
        raw=z.read("r05-public-portfolio.jsonl.gz")
    assert sha(raw)==p["raw_sha256"]==tool.t.HASH["history"]
    assert p["source_sha256"]["50"]==weights.BASE==tool.t.HASH["#50"]
    rows={f:{} for f in FN}
    for rec in gzip.decompress(raw).splitlines():
        t,f,w,y,counts=json.loads(rec)
        if t in ARCH:
            r=rows[f].setdefault(int(w,16),[int(y,16),None,None])
            assert r[0]==int(y,16)
            r[1+ARCH.index(t)]=counts["50"]
    for f in FN:
        assert len(rows[f])==6728
        for ti,t in enumerate(ARCH):
            prior=p["targets"][t]["lanes"][f]["per_source"]["50"]
            got=[sum(a[1+ti]*weights.weight(w,f)[g] for w,a in rows[f].items()) for g in range(3)]
            assert max(abs(x-y) for x,y in zip(prior,got))<1e-10
    return rows

def cut(e):
    return (127+e)<<24

def bands(f):
    return tuple(map(cut,{"exp":(-25,-16,7),"sigmoid":(-24,-11,7),"tanh":(-12,-12,4)}[f]))

def policy(f,v):
    a,b,c=bands(f)
    lo=[("tiny",0,a)]
    if b>a:
        lo.append(("linear",a,b))
    hi=[("high",c,U)]
    work=[("work",b,c)]
    if v=="small":
        order=lo+work+hi
    elif v=="large":
        order=hi+work+lo
    elif v=="constant":
        order=lo[:1]+work+hi+lo[1:]
    elif v=="center":
        order=[("work",cut(-5),cut(3)),("shoulder",b,c)]+lo+hi
    else:
        order=work+lo+hi
    # A test can omit sides already eliminated on the current path.
    live=set(range(256))
    tree=[]
    for tag,l,h in order:
        inside={i for i in live if l<=i<<24<h}
        assert inside
        ltest=l if min(live)<min(inside) else 0
        htest=h if max(live)>max(inside) else U
        tree.append((tag,ltest,htest,l))
        live-=inside
    assert not live and tree[-1][1:3]==(0,U)
    return tree

def classify(w,f,v):
    x=(w<<1)%U
    for tag,l,h,origin in policy(f,v):
        if l<=x<h:
            return tag,x-origin
    raise AssertionError

def leaf(f,tag,l,closed):
    if tag in ("work","shoulder"):
        if closed:
            return f"return eik_{f}(w);", ""
        mask=0 if tag=="work" else S
        return f"return (x-{l}u)|{mask}u;",f"%{tag}z = sub i32 %x, {l}\n  %{tag}y = or i32 %{tag}z, {mask}\n  ret i32 %{tag}y"
    if tag=="tiny":
        z={"exp":0x3f800000,"sigmoid":0x3f000000,"tanh":None}[f]
        return (f"return {z}u;",f"ret i32 {z}") if z else ("return w;","ret i32 %w")
    if tag=="high":
        limit = 0x7f800000 if f=="exp" else 0x3f800000
        out = f"(w&2147483648u)|{limit}u" if f=="tanh" else f"w>>31 ? 0u : {limit}u"
        code = (f"%sign = and i32 %w, -2147483648\n  %limit = or i32 %sign, {limit}"
                if f=="tanh" else f"%negative = icmp slt i32 %w, 0\n  %limit = select i1 %negative, i32 0, i32 {limit}")
        return (f"return x>4278190080u ? (w|4194304u) : ({out});",
            f"{code}\n  %nan = icmp ugt i32 %x, -16777216\n  %quiet = or i32 %w, 4194304\n  %last = select i1 %nan, i32 %quiet, i32 %limit\n  ret i32 %last")
    assert tag=="linear"
    c="""uint32_t s=(uint32_t)((int32_t)w>>31), e=x>>24;
    uint32_t m=(w&8388607u)|8388608u;"""
    ir="""%s = ashr i32 %w, 31
  %e = lshr i32 %x, 24
  %u = and i32 %w, 8388607
  %m = or i32 %u, 8388608"""
    if f=="exp":
        base=0x3f800000
        c+="""
    uint32_t k=127u-e+s, b=(m^s)-s;
    uint32_t a=2u*(uint32_t)((int32_t)b>>k)+1u;
    uint32_t t=b+((a*a)>>(26u-s-k));"""
        ir+="""
  %q = sub i32 127, %e
  %k = add i32 %q, %s
  %z = xor i32 %m, %s
  %b = sub i32 %z, %s
  %j = ashr i32 %b, %k
  %aa = shl i32 %j, 1
  %a = or i32 %aa, 1
  %sq = mul i32 %a, %a
  %ns = sub i32 26, %s
  %p = sub i32 %ns, %k
  %corr = lshr i32 %sq, %p
  %t = add i32 %b, %corr"""
    else:
        base=0x3f000000
        c+="""
    uint32_t k=128u-e+s, t=(m-1u)^s;"""
        ir+="""
  %q = sub i32 128, %e
  %k = add i32 %q, %s
  %m1 = sub i32 %m, 1
  %t = xor i32 %m1, %s"""
    c+=f"\n    return {base}u+(uint32_t)((((int32_t)t>>(k-1u))+1)>>1);"
    ir+=f"""
  %km = add i32 %k, -1
  %i = ashr i32 %t, %km
  %j1 = add i32 %i, 1
  %d = ashr i32 %j1, 1
  %out = add i32 %d, {base}
  ret i32 %out"""
    return c,ir

def emit(f,v,closed=False):
    name=("close_" if closed else "probe_")+f+"_"+v
    cs=[f"uint32_t {name}(uint32_t w) {{","  uint32_t x=w<<1;"]
    ir=[f"define dso_local i32 @{name}(i32 %w) nounwind {{","entry:","  %x = shl i32 %w, 1"]
    for i,(tag,l,h,x) in enumerate(policy(f,v)):
        c,y=leaf(f,tag,x,closed)
        if h-l==U:
            cs+=["  {",f"    {c}","  }"]
            ir.append("  "+y)
        else:
            cs += [f"  if(x-{l}u<{h-l}u) {{",f"    {c}","  }"]
            ir += [f"  %v{i} = sub i32 %x, {l}",f"  %t{i} = icmp ult i32 %v{i}, {h-l}",
                f"  br i1 %t{i}, label %{tag}, label %skip{i}",f"{tag}:","  "+y,f"skip{i}:"]
    return "\n".join(cs+["}",""]),"\n".join(ir+["}",""]),name

def compiled_c():
    return "\n".join(emit(f,v,closed)[0] for closed in (False,True) for f in FN for v in VAR).encode()
