"""Check the 128-bit reference against the previous Q79 stream, and reproduce the sign fault safely."""
from collections import Counter
import gzip
import json
import struct

from synth import HERE,S,M,T,FN,ARCH,BASE,sha,digest,save,base
from machine import ir
from price import run as costs


def run():
    load=lambda n:json.loads((HERE/(n+".json")).read_bytes())
    d,first,h,t,p=map(load,("design","first","host","target","price"))
    assert sha("synth.py")==d["driver"] and sha("PLAN.md")==d["plan"]
    assert all(sha(n)==v for n,v in h["pins"].items()) and json.loads(json.dumps(costs()))==p
    assert sha("bank.inc")==d["inc"] and sha("bank.bin")==first["table"]==d["data"]
    bank=(HERE/"bank.bin").read_bytes()
    cells=list(struct.iter_unpack("<IIIi",bank))
    core=(HERE/"core.c").read_bytes().replace(b"    uint32_t axis=f==2u ? w&0x7fffffffu : w;\n","".encode())
    assert digest(core.replace(b"r->A*axis",b"r->A*w"))==first["original_core"]
    signed=lambda x:(x+S)%(2*S)-S
    def compute(f,w,old=False):
        if not BASE<=w%S<BASE+3*M:
            return 0
        g=min(4,f*2+(w>=S))
        a,b,anchor,c=cells[192*g+(w%S-BASE)//(2*T)]
        u=signed(a*(w%S if g==4 and not old else w)+b)
        x=w%(2*T)-T
        v0=u//8192*x
        if old:
            return u,v0
        assert -S<=v0<S
        n=(c+((c+32768)%65536-32768)*x)//65536
        p=u+(v0//32768)*n//1024
        assert -S<=p<S
        return 0 if p%2048<256 else (anchor+p//2048)+(w//S*S if f==2 else 0)
    w=int(first["word"],16)
    assert compute(2,w,True)==(first["raw_u"],first["illegal_mathematical_product"])
    assert compute(2,w%S,True)==(first["magnitude_u"],first["legal_product"])
    assert compute(2,w)==S+compute(2,w%S)
    prior=HERE.parent/"octave-step/host.json"
    assert sha(prior)==h["previous"]
    old=json.loads(prior.read_bytes())["groups"]
    assert len(h["by_layer"])==192
    for i,v in enumerate(h["by_layer"]):
        assert v["start"]==BASE+i*2*T
        for j in (0,1):
            if i>=128:
                assert v["hashes"][j]==old[i-128+320*j][-1]
        assert v["h"][4]==v["h"][5]
    assert list(map(sum,zip(*(v["h"] for v in h["by_layer"]))))==h["hits"]
    data=gzip.decompress((HERE/"host.jsonl.gz").read_bytes())
    trace=gzip.decompress((HERE/"trace.jsonl.gz").read_bytes())
    assert digest(data)==h["plain"] and digest(trace)==t["plain"]
    rows=list(map(json.loads,trace.splitlines()))
    for r,y in zip(rows,map(json.loads,data.splitlines()),strict=True):
        assert r[:5]==y and compute(*r[:2])==r[4] and r[4] in (0,r[3])
    regression=next(r for r in rows if r[0]==2 and r[1]==w)
    assert regression[4]==regression[3]
    assert digest(ir(bank).encode())==t["ir"]
    model,isa,pins=base().helper("fused-coordinate/target.py").binding()
    assert pins==t["pins"]
    for j,a in enumerate(ARCH):
        elf=(HERE/(a+".elf")).read_bytes()
        sim=getattr(isa,model.ARCH[a][3])
        entries=[isa.image(elf,n+"_p")[:2] for n in FN]
        for r in rows:
            v,n=sim(*entries[r[0]],(r[1],0))
            assert (v,n)==(r[4],r[5+j])
    return {"script":sha("audit.py"),"sources":{n:sha(n+".json") for n in ("first","design","host","target","price")},
            "tally":Counter(r["kind"] for r in d["rows"]),"regression":regression,
            "matched":128,"calls":len(rows)*2,"verified_hits":sum(h["hits"])}


if __name__=="__main__":
    r=run()
    save("audit.json",r)
    print(r["tally"],r["regression"],r["calls"],r["verified_hits"])
