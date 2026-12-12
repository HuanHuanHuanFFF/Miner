"""Charge the tied real anchor, no second table or numerical engine in this probe."""
import _ctypes
from collections import Counter
from contextlib import contextmanager
import ctypes as ct
from fractions import Fraction as F
from importlib import util
import json
import os
from pathlib import Path
import struct
import subprocess as sp
import sys
from tempfile import TemporaryDirectory
from det import HERE,ROOT,N,U,sha,save

S=U//2
M=1<<23
PINS={"packed-front/full.py":"22e184e73ca1822d0d77b3e9c883a9a203a40c19c4948250db868017b1b442c6",
      "packed-front/probe.py":"2beb1d18292928ef2b81b53fc9acebc008c270620ebfc7a36221625274174969",
      "packed-front/full.bin":"57edf0afc6d3d1f5dcdcbdbf68564fac5c022e85000711d1ff0ee9bc7e863500"}


def adapter():
    for n,v in PINS.items():
        assert sha(ROOT/n)==v
    sys.path.insert(0,str(ROOT/"packed-front"))
    try:
        spec=util.spec_from_file_location("transpose_all",ROOT/"packed-front/full.py")
        h=util.module_from_spec(spec)
        spec.loader.exec_module(h)
    finally:
        sys.path.pop(0)
    h.p.t.ref.HERE=HERE
    return h


def anchors(h,f):
    lo,hi=h.DOM[f]
    bank=[]
    quarter=0
    for i in range(16*(hi-lo)):
        w=lo*M+(i//2)*N+(i%2)*S
        a,b=h.rank(f,w),h.rank(f,w+N-1)
        l=-(-(max(a,b)+2-S+1)//32)
        r=(min(a,b)+S-2)//32
        c=(3 if i%2 and f==2 else 1)*(1<<30)+round(F(b-a,N))
        if l<=c<=r:
            quarter+=1
        else:
            c=(l+r)//2
        assert l<=c<=r and 0<=c<U
        bank.append(c)
    return bank,quarter


@contextmanager
def native(banks):
    kit=HERE.parents[4]/".runtime/eik-r01"
    assert sha(kit/"eik.h")=="a87eb20f00a6261f17fdd575cb72bf5f19c78eca6515ac35e2c900a2269c56ca"
    text=("static const uint32_t bank[1264]={"+",".join(str(u)+"u" for b in banks for u in b)+"};").encode()
    src=(HERE/"front.c").read_bytes().replace(b"/* TABLES */",text)
    args=["-std=c11","-O2","-ffreestanding","-fno-builtin","-fPIC","-shared",
          "-fsanitize=undefined","-fsanitize-undefined-trap-on-error","-static-libgcc"]
    with TemporaryDirectory(dir=HERE) as tmp:
        lib=Path(tmp)/("front.dll" if os.name=="nt" else "front.so")
        sp.run(["gcc",*args,"-include",str(kit/"eik.h"),"-x","c","-","-o",str(lib)],input=src,
               check=True,cwd=tmp,env=os.environ|dict.fromkeys(("TMP","TEMP","TMPDIR"),tmp),timeout=30)
        dll=ct.CDLL(str(lib))
        try:
            dll.anchored.argtypes=[ct.c_uint32]*3
            dll.anchored.restype=ct.c_uint32
            yield dll.anchored,{"flags":args,"source":hsh(src),"gcc":sp.check_output(["gcc","--version"]).decode().splitlines()[0]}
        finally:
            (_ctypes.FreeLibrary if os.name=="nt" else _ctypes.dlclose)(dll._handle)


def ir(h,f,bank):
    src=h.ir(f,bank).replace("i32 %w,i32 %p","i32 %w,i32 %g")
    begin=src.index("  %mask =")
    start=src.index("  %i =")
    end=src.index("  %j =")
    return (src[:begin]+src[start:end]+"  %prod = mul i32 %h,%w\n  %p = add i32 %prod,%g\n"
            +src[begin:start]+src[end:])


def hsh(b):
    from hashlib import sha256
    return sha256(b).hexdigest()


def emit(n,b):
    if "--emit" in sys.argv:
        (HERE/n).write_bytes(b)
    else:
        assert (HERE/n).read_bytes()==b
    return hsh(b)


def main():
    h=adapter()
    p=h.p
    dev=p.t.history()
    sim=h.decode()
    old=iter(struct.iter_unpack("<IIB",(ROOT/"packed-front/full.bin").read_bytes()))
    records={}
    trace=bytearray()
    banks,counts=zip(*(anchors(h,f) for f in range(3)))
    assert sum(map(len,banks))==1264
    sides=[]
    with native(banks) as (probe,cc),p.t.ref.oracle() as ref:
        for f,name in enumerate(p.FN):
            lane=[]
            table=banks[f]
            prior,_=h.anchors(f)
            lo=h.DOM[f][0]
            for w in sorted(dev[name]):
                kind,y,q=h.expected(f,w,table)
                prev_kind,prev_y,prev_q=h.expected(f,w,prior)
                assert (kind,y)==(prev_kind,prev_y)
                true=ref[f](w)
                assert true==dev[name][w][0] and (kind=="miss" or true==y)
                u=((w-lo*M)%U>>20)*h.K%U
                if u>>20<len(table):
                    a=table[u>>20]
                    injection=(q-w*a)%U
                    assert (prev_q-q)%U==32*(a-prior[u>>20])%U
                    assert kind in ("hit","miss")
                else:
                    injection=0
                    assert kind not in ("hit","miss")
                assert probe(w,injection,f)==y
                lane.append([w,injection,kind,y,prev_q])
            sides.append(len(lane))
            for t in p.ARCH:
                code=ir(h,f,table)
                obj,asm=p.t.tool.t.target_obj(sim,code,t)
                pc,maps,size,_=sim.image(obj,"front")
                assert size[".rodata"]==4*len(table)
                simcall=getattr(sim,p.t.tool.t.ARCH[t][3])
                hist={k:Counter() for k in ("tiny","upper","hit","miss","nan")}
                for w,g,kind,y,oldq in lane:
                    result,n=simcall(pc,maps,(w,g))
                    x,j,fee=next(old)
                    assert w==x and oldq==j and y==result,(hex(w),kind,hex(result),hex(y))
                    hist[kind][n]+=1
                    trace.extend(struct.pack("<IIIBB",w,g,result,n,fee))
                prefix=t+"-"+name
                meta={"paths":hist,"ir":hsh(code.encode()),"alloc":p.allocated(obj),
                      "elf":hsh(obj),"asm":emit(prefix+".s",asm.encode("ascii"))}
                records[prefix]=meta
                print(prefix,meta["alloc"],{k:list(v) for k,v in hist.items()})
    assert next(old,None) is None
    d={"driver":sha("front.py"),"probe":sha("front.c"),"plan":sha("TIED.md"),"pins":PINS,
       "environment":cc,"lengths":list(map(len,banks)),"quarter":counts,"words":sum(sides),
       "targets":records,"banks":banks,"columns":"<IIIBB w external_G result retired previous_fee",
       "trace":emit("trace.bin",bytes(trace))}
    save("front.json",d)


if __name__=="__main__":
    main()
