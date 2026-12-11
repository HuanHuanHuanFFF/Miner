"""Read-only verification using the original 128 reference digests, not rounded samples."""
from collections import Counter
import gzip
import json
import struct
from full import DRIVER
from price import run as price
from trial import ir
from synth import HERE,MODES,ARCH,LO,S,sha,digest,build,parent,save


def check():
    def load(n):
        return json.loads((HERE/(n+".json")).read_bytes())
    d,h,t,f=map(load,("design","host","target","full"))
    tab,inc,proof=build()
    assert sha("synth.py")==d["driver"] and sha("PLAN.md")==d["plan"] and proof==d["rows"]
    assert sha("bank.bin")==d["table"]==digest(tab) and sha("bank.inc")==d["source"]==digest(inc)
    assert all(sha(n)==h[k] for n,k in (("trial.py","driver"),("test.c","test"),("core.c","kernel"),
                                         ("design.json","design")))
    src=(HERE/"core.c").read_bytes().replace(b"/* TABLE */",inc)+b"\n"+(HERE/"test.c").read_bytes()
    assert digest(src)==h["tu"] and digest(src+DRIVER)==f["compiled"]
    assert f["host"]==t["host"]==sha("host.json") and f["driver"]==sha("full.py")
    assert json.loads(json.dumps(price()))==load("price")
    assert len(f["groups"])==128 and f["hits_e0_e1"]==h["hits_e0_e1"]
    for i,(w,no,yes,truth) in enumerate(f["groups"]):
        count=2 if i<64 else 4
        first=2*i if i<64 else 4*i-128
        assert yes==sum(h["per_row"][first:first+count])
        assert no+yes==131072 and int(w,16)==LO+(i<<17) and len(bytes.fromhex(truth))==32
    cells=list(struct.iter_unpack("<II",tab))
    raw=gzip.decompress((HERE/"trace.jsonl.gz").read_bytes())
    host=gzip.decompress((HERE/"host.jsonl.gz").read_bytes())
    assert sha("host.jsonl.gz")==h["trace"] and digest(host)==h["plain"]
    rawrows=list(map(json.loads,raw.splitlines()))
    def calc(w):
        if not LO<=w<LO+16777216:
            return 0,0
        e=(w-LO)>>23
        i=((1<<23)+(w%8388608))<<e
        j,delta=divmod(i-8388608,65536)
        H,B=cells[j]
        a=H%65536
        a-=65536*(a>=32768)
        t=delta-32768
        m=a*t
        p=B+m+((B%256-m//65536)*t)//256
        assert 0<=p<1<<32
        value=H+p//16384 if p%16384>=2048 else 0
        return (0 if e else value),value
    for r,v in zip(rawrows,map(json.loads,host.splitlines()),strict=True):
        assert r[:5]==v and calc(r[0])==tuple(v[3:]) and all(x in (0,r[2]) for x in r[3:5])
    h0,isa,pins=parent().helper("fused-coordinate/target.py").binding()
    assert pins==t["bindings"]
    for j,a in enumerate(ARCH):
        sim=getattr(isa,h0.ARCH[a][3])
        for k,mode in enumerate(MODES):
            obj=t["objects"][mode+"-"+a]
            assert digest(ir(k,tab[:1024+2048*k]).encode())==obj["ir"]
            elf=(HERE/(mode+"-"+a+".elf")).read_bytes()
            pc,maps,_,_=isa.image(elf,"probe")
            calls=Counter()
            for row in rawrows:
                x,n=sim(pc,maps,(row[0],0))
                assert (x,n)==(row[3+k],row[5+2*j+k])
                w=row[0]
                group="outside" if not LO<=w<LO+(1<<(23+k)) else ("hit" if x else "decline")+str((w-LO)>>23)
                calls[group,n]+=1
            assert calls=={(g,int(n)):v for g,c in obj["paths"].items() for n,v in c.items()}
    return {"driver":sha("audit.py"),"pins":{n:sha(n+".json") for n in ("design","host","target","full","price")},
            "groups":len(f["groups"]),"accepted":sum(f["hits_e0_e1"]),"replays":4*len(rawrows),
            "blank":[j for j,c in enumerate(cells) if not any(c)]}


if __name__=="__main__":
    obj=check()
    save("audit.json",obj)
    print(obj)
