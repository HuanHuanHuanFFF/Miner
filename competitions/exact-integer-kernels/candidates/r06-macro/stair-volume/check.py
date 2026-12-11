"""Reprice the local RV win against the entire binade, distinguishing both miss reasons."""
from collections import Counter
import gzip
from hashlib import sha256
from importlib import util
import json
from math import fsum,prod
from pathlib import Path
import struct

import numpy as np

HERE=Path(__file__).resolve().parent
RAW=HERE.parent/"raw-stair"
OLD=(18960,20500)
BASE=0xbf800000
N=1<<17


def sha(p):
    return sha256(p.read_bytes()).hexdigest()


def verify():
    manifest=RAW/"SHA256SUMS"
    assert sha(manifest)=="a176b009228a02d2db28853730ddd2768c9bcb8055d38a82a37cbdb36950ace0"
    for v in manifest.read_text().splitlines():
        z,n=v.split(maxsplit=1)
        assert sha(RAW/n)==z
    path=HERE.parent/"payload-base/synth.py"
    assert sha(path)=="24f59e1fd35aa11e711ad0276d369a7016e02eab4bb66a7c60ad1bdfa6e23d0c"
    spec=util.spec_from_file_location("base",path)
    h=util.module_from_spec(spec)
    spec.loader.exec_module(h)
    hist,src=h.helper("fused-coordinate/test.py").dev()
    m=h.helper("central-budget/screen.py")
    radius=json.loads((RAW/"radius.json").read_bytes())
    records=list(struct.iter_unpack("<9I",gzip.decompress((RAW/"radius.u32le.gz").read_bytes())))
    assert len(records)==len({r[1] for r in records})==radius["sigmoid_grid"]
    cells=list(struct.iter_unpack("<iI",(RAW/"bank.bin").read_bytes()))
    words=np.arange(65536,dtype=np.int64)
    volumes=[]
    sample={}
    for i in range(128):
        j=387+i
        a,b=cells[j]
        c,_=cells[j+1]
        if b:
            # Independent integer integral of the two adjacent derivatives.
            slope=a+(c-a)*words//131072
            p=(b-8+slope*words//65536)%(1<<32)
            accepted=p%256>=16
            values=np.where(accepted,0x3dc00000+p//256,1)
            good=int(accepted.sum())
            volumes.append([good,len(words)-good,0])
        else:
            values=np.ones_like(words)
            volumes.append([0,0,len(words)])
        for r in records:
            if (r[1]-BASE)>>16!=i:
                continue
            _,w,truth,paired,alone,_,rv,_,m0=r
            assert paired==alone==int(values[w%65536]) and alone in (1,truth)
            label=0 if alone!=1 else 1 if b else 2
            sample[w]=(label,rv,m0)
    assert sum(z[0] for z in volumes)==radius["full_hits"][3]
    rates={}
    for a,arch in enumerate(("rv32im","thumbv6m")):
        old=hist[arch,1]
        def path(j):
            fees={v[1+a] for v in sample.values() if v[0]==j}
            assert len(fees)==1
            return fees.pop()
        hit,rej,blank=map(path,range(3))
        data=sorted(w for w in old if BASE<=w<BASE+64*N)
        assert len(data)==64
        sums=Counter()
        for i,w in enumerate(data):
            assert (w-BASE)//N==i
            n=old[w][1]
            passed,lost,dropped=map(sum,zip(*volumes[2*i:2*i+2]))
            fees=[(hit,passed),(rej+n,lost),(blank+n,dropped)]
            assert passed+lost+dropped==N
            def integral(reverse):
                z=0.
                x=1+i/64
                for price,count in sorted(fees,reverse=reverse):
                    y=x+count/8388608
                    z+=m.density("sigmoid",1,x,y)*price
                    x=y
                assert x==1+(i+1)/64
                return z
            mass=m.density("sigmoid",1,1+i/64,1+(i+1)/64)
            sums.update(old=n,paired=sample[w][1+a]+n*(sample[w][0]!=0),words=N,
                        counted=sum(f*c for f,c in fees),mass=mass,base_typical=n*mass,
                        typical_low=integral(False),typical_high=integral(True))
        assert radius["cases"][arch+"-negative"]["fees"]["-"]["new_total"]==sums["paired"]
        rates[arch]={"path":[hit,rej,blank],"grid":[sums["old"]/64,sums["paired"]/64],
                     "uniform":sums["counted"]/sums["words"],
                     "typical":[sums[k]/sums["mass"] for k in ("base_typical","typical_low","typical_high")]}
    return {"driver":sha(Path(__file__)),"parent":sha(manifest),"history":src["raw_sha256"],
            "order":"hit guard seam","volumes":volumes,"population":list(map(sum,zip(*volumes))),
            "calls":len(sample),"prices":rates}


if __name__=="__main__":
    doc=verify()
    print(doc["population"],doc["prices"])
    (HERE/"audit.json").write_bytes((json.dumps(doc,indent=2)+"\n").encode())
