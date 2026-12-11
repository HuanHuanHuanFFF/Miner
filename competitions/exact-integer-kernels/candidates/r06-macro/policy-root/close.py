"""Freeze a legal three-entry TU and certify a distribution-adversarial budget."""
import ctypes as ct,_ctypes
from fractions import Fraction as F
from math import prod
import os,subprocess,tempfile
import tree as q
from run import save,partitions
SCALE=1<<64
SELECT=("work","work","small")

def source():
    src=(q.ref.KIT/"template.c").read_bytes()
    assert q.sha(src)==q.ref.REF["template.c"]
    head=[]
    for f,v in zip(q.FN,SELECT):
        text,_,name=q.emit(f,v,closed=True)
        head += [f"static uint32_t slow_{f}(uint32_t w);\n",
                 text.replace("eik_"+f,"slow_"+f).replace(name,"eik_"+f)]
    front="\n".join(head).encode()
    rest=src[src.index(b"/* ---- fallback:"):]
    save("front.c",front)
    return front+rest

def compiled(tu):
    data=q.history()
    out={}
    with tempfile.TemporaryDirectory(dir=q.HERE) as d:
        work=q.Path(d)
        (work/"entry.c").write_bytes(tu)
        name=work/"candidate.dll"
        subprocess.run(["gcc","-O2","-std=c11","-ffreestanding","-fno-builtin","-fPIC",
            "-fsanitize=undefined","-fsanitize-undefined-trap-on-error","-shared",
            "-include",str(q.ref.KIT/"eik.h"),"entry.c","-o",str(name)],cwd=d,
            env=os.environ|dict.fromkeys(("TMP","TEMP","TMPDIR"),d),timeout=25,check=True)
        c=ct.CDLL(str(name))
        try:
            with q.ref.oracle() as refs:
                for f,v,r in zip(q.FN,SELECT,refs):
                    fn=getattr(c,"eik_"+f)
                    fn.argtypes=[ct.c_uint32]
                    fn.restype=ct.c_uint32
                    words=set(data[f])
                    for a,b,_ in partitions(f):
                        words.update((a,b))
                    for s in (0,q.S):
                        words.update((s,s+1,s+0x7f800001,s+0x7fc00013,s+0x7fffffff))
                        for x in (*q.bands(f),0xff000000):
                            words.update(s+(x>>1)+j for j in (-1,0,1))
                    hits=0
                    stream=bytearray()
                    for w in sorted(words):
                        y=fn(w)
                        assert y==r(w)
                        stream.extend(w.to_bytes(4,"little")+y.to_bytes(4,"little"))
                        hits+=q.classify(w,f,v)[0]!="work"
                    out[f]={"checked":len(words),"direct":hits,
                            "real_slow":len(words)-hits,"sha":q.sha(stream)}
        finally:
            _ctypes.FreeLibrary(c._handle)
    return out

def upper():
    """No #50 per-word fallback price assumption. A cap F is a cap including all handoff costs."""
    d=q.json.loads((q.HERE/"price.json").read_bytes())
    assert d["replay"]==q.sha((q.HERE/"result.json").read_bytes()) and d["scale"]==SCALE
    assert d["cases"]["all/8192/1_32"][0]["tree"]==list(SELECT)
    raw=q.history()
    masses={}
    for f,v in zip(q.FN,SELECT):
        pos,neg=[0]*3,[0]*3
        for w in raw[f]:
            if q.classify(w,f,v)[0]!="work":
                continue
            target=neg if w>=q.S else pos
            for k,p in enumerate(q.weights.weight(w,f)):
                target[k]+=round(p*SCALE)
        masses[f]=pos,neg
    sizes=[8192+sum(d["cells"][f+"/"+v+"/"+arch][0] for f,v in zip(q.FN,SELECT)) for arch in q.ARCH]
    def ratio(extra,neg=None):
        value=F(1)
        for t,arch in enumerate(q.ARCH):
            value*=F(65536+sizes[t],65536+d["prior"][t])**30
            for f,v in zip(q.FN,SELECT):
                for i,(old,prefix,live,*_) in enumerate(d["cells"][f+"/"+v+"/"+arch][1]):
                    assert sum(a[i] for a in masses[f])==live
                    if f=="exp" and neg is not None:
                        service=masses[f][0][i]*(22+5*t)+masses[f][1][i]*(neg+6*t)
                    else:
                        service=live*(17+6*t)
                    value*=F(prefix+service+extra*live,old)**(11,6,1)[i]
        return value
    ceiling=F(9,10)**120
    steps=10**6
    lo,hi=0,4*steps
    while hi-lo>1:
        m=(lo+hi)//2
        if ratio(F(m,steps))<=ceiling:
            lo=m
        else:
            hi=m
    assert ratio(F(lo,steps))<=ceiling<ratio(F(hi,steps))
    best=max(i for i in range(32) if ratio(F(1),i)<=ceiling)
    def view(x):
        return {"ratio":float(x)**(1/120),"pass":x<=ceiling}
    return {"trees":SELECT,"sizes":sizes,"body":[17,23],
            "extra_microticks":[lo,hi],
            "examples":{str(x):view(ratio(x)) for x in (F(0),F(1),F(3,2),F(2))},
            "per_call_extra_to_ppm":{str(fee):lo//fee for fee in (32,48,64,100,100000,200000)},
            "exp_pos_22_27_neg_n_plus6":{"n":best,"last_pass":view(ratio(F(1),best)),
                                          "first_fail":view(ratio(F(1),best+1))}}

def main():
    tu=source()
    bounds=upper()
    print(bounds,flush=True)
    if "--source" in q.sys.argv:
        (q.HERE/"entry.c").write_bytes(tu)
        return
    result={"script":q.sha(q.Path(__file__).read_bytes()),"tu_sha":q.sha(tu),"bytes":len(tu),
            "closed":compiled(tu),"price":q.sha((q.HERE/"price.json").read_bytes()),
            "sufficient":bounds}
    print(result["closed"])
    save("close.json",(q.json.dumps(result,indent=2)+"\n").encode())

if __name__=="__main__":
    main()
