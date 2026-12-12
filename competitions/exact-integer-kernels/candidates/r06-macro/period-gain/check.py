"""Same-word pricing plus a reference test of removing the low nibble without refitting."""
import _ctypes
import ctypes as ct
import gzip
import json
import math
import os
from pathlib import Path
import struct
import subprocess as sp
from tempfile import TemporaryDirectory
from run import HERE,LO,HI,prev,sha,dump,stamp

TEST=b"""
void classify(uint32_t *count) {
    for (uint32_t w=0xbf000000u;w<0xc1000000u;++w) {
        uint32_t a=span(w,0),b=ablated(w,0);
        if(a==b) continue;
        ++count[0];
        if (b==1) continue;
        ++count[1];
        uint32_t y=eik_exp(w);
        if(y!=b) {
            if(!count[2]) { count[3]=w;count[4]=y;count[5]=b; }
            ++count[2];
        }
    }
}
"""


def ablate(tmp):
    code=(HERE/"generated.c").read_bytes()
    function=(HERE/"core.c").read_bytes().split(b"uint32_t span(")[1]
    assert b"uint32_t nib=(~(x*3098164009u))>>28;" in function
    code+=b"\nuint32_t ablated("+function.replace(b"nib=(~(x*3098164009u))>>28;",b"nib=8;")+TEST
    env={**os.environ,**dict.fromkeys(("TMP","TEMP","TMPDIR"),str(tmp))}
    dll=tmp/("test.dll" if os.name=="nt" else "test.so")
    cc=os.getenv("CC","gcc")
    opts=json.loads((HERE/"host.json").read_bytes())["cc"]["flags"]
    kit=prev.src.host.KIT
    assert all(sha((kit/p).read_bytes())==h for p,h in prev.src.host.PINS.items())
    sp.run([cc,*opts,"-include",str(kit/"eik.h"),str(kit/"template.c"),"-x","c","-","-o",str(dll)],
           cwd=tmp,env=env,input=code,check=True,timeout=12)
    obj=ct.CDLL(str(dll))
    vals=(ct.c_uint32*6)()
    try:
        obj.classify.argtypes=[ct.POINTER(ct.c_uint32)]
        obj.classify.restype=None
        obj.classify(vals)
    finally:
        if os.name=="nt":_ctypes.FreeLibrary(obj._handle)
        else:_ctypes.dlclose(obj._handle)
    return {"c_sha256":sha(code),"words":HI-LO+1,"different":vals[0],"different_accepted":vals[1],
            "wrong_against_exact_c":vals[2],"first_bad_w_ref_candidate":[f"{x:08x}" for x in vals[3:]]}


def main():
    start=stamp()
    old,dev,pins=prev.src.host.history()
    src=(HERE/"host.json").read_bytes()
    doc=json.loads(src)
    target=json.loads((HERE/"target.json").read_bytes())
    trace=(HERE/"target.u32le.gz").read_bytes()
    assert target["host"]==sha(src) and target["trace"]==sha(trace)
    assert all(sha((HERE/p).read_bytes())==v for p,v in doc["files"].items())
    with TemporaryDirectory(dir=HERE) as tmp:
        ab=ablate(Path(tmp))
    words={w:(v,r,t) for w,y,v,r,t in struct.iter_unpack("<5I",gzip.decompress(trace))}
    sizes={t:sum(target["targets"][t]["sizes"].values()) for t in dev.TGT}
    results={}
    for mode in ("dev","volume"):
        time,free=1.,1.
        groups={}
        for i,t in enumerate(dev.TGT):
            ws=old[t,"exp"]
            costs=target["targets"][t]["histogram"]
            hits,miss=[max(map(int,costs[k])) for k in ("hit","miss")]
            used,inner={},{}
            n=0
            accepted=0.
            for w,(c,p) in ws.items():
                v,a,b=words[w]
                actual=(a,b)[i]
                if not v:
                    used[w]=c+actual
                    continue
                n+=1
                m=(doc["hits"][(w-LO)>>17]/131072 if mode=="volume" else int(v>1))
                accepted+=m
                used[w]=inner[w]=(hits*m+(miss+c)*(1-m) if mode=="volume" else actual+(c if v==1 else 0))
            assert n==256
            group=[]
            for g,power in enumerate(dev.W):
                ref=math.fsum(c*p[g] for w,(c,p) in ws.items())
                full=math.fsum(used[w]*p[g] for w,(c,p) in ws.items())
                local=math.fsum(inner.get(w,c)*p[g] for w,(c,p) in ws.items())
                time*=(full/ref)**(power/6)
                free*=(local/ref)**(power/6)
                group.append([ref,full,local])
            groups[t]={"groups":group,"accepted_mass":accepted/n,"old":sum(ws[w][0] for w in inner)/n,
                       "new":sum(inner.values())/n}
        results[mode]={"details":groups,"time":time,"no_extra_outside_or_size":free,
           "hypothetical_8KiB":time*math.prod(73728/(65536+dev.OLD[t]) for t in dev.TGT)**.25,
           "overlay":time*math.prod(1+sizes[t]/(65536+dev.OLD[t]) for t in dev.TGT)**.25}
    dump("price.json",{"start":start,"finish":stamp(),"driver":sha(Path(__file__).read_bytes()),
         "pins":pins,"target":sha((HERE/"target.json").read_bytes()),"probe":sizes,
         "overlay_bytes":{t:sizes[t]+dev.OLD[t] for t in dev.TGT},"result":results,"ablation":ab,
         "scope":"Dev old paired charges; volume = full 131072-word stratum hit rates, largest observed "
         "per-action cost and representative old cost. All outside and failures pay marker + old charge. "
         "Only exp changes. Hard and tail fixed."})
    print(start,stamp(),doc["edge_hits"],doc["edge_words"],ab)
    for k,r in results.items():
        print(k,[round(m["new"],4) for m in r["details"].values()],round(r["overlay"],6))


if __name__=="__main__":
    main()
