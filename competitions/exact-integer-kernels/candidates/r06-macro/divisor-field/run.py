"""Internal field quotient: arithmetic-domain census and native natural-word replay."""
import _ctypes
import ctypes as ct
from collections import Counter
from datetime import datetime
from decimal import Decimal,localcontext
import gzip
from hashlib import sha256
import json
import os
from pathlib import Path
import struct
import subprocess as sp
import sys
from tempfile import TemporaryDirectory

sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent
RT=HERE.parents[4]/".runtime/eik-r01"
KIT={"template.c":"3c18cfc155333a15fb5e3b8fffa041b793e5892f13f8b4b1c67d5424da0ca2df",
     "eik.h":"a87eb20f00a6261f17fdd575cb72bf5f19c78eca6515ac35e2c900a2269c56ca"}
LO,HI,S,M=0x3d000000,0x41800000,1<<31,1<<23
D,C=363409,2977044472


def sha(b):
    return sha256(b).hexdigest()


def dump(n,d):
    (HERE/n).write_bytes((json.dumps(d,indent=2)+"\n").encode())


def time():
    return datetime.now().astimezone().isoformat(timespec="seconds")


def history():
    p=HERE.parent/"bitstream-engine"
    pins={"budget.py":"d8a1207bff986a337458e1c8b4e875bd3da15aa3a7620fffbc607d9e125e3fd6",
          "screen.py":"ff87b2de7a5bdb5b77b6e05574c145dbb32a260d8703eb6119ff78c79875cb81"}
    assert all(sha((p/n).read_bytes())==v for n,v in pins.items())
    sys.path.insert(0,str(p))
    import budget as dev
    sys.path.pop(0)
    old,trace=dev.history()
    return old,dev,{"loader":pins,"source":dev.REF,"archive":dev.ZIP_SHA,"trace":trace}


def anchors():
    with localcontext() as ctx:
        ctx.prec=84
        return [int((Decimal(2)**(Decimal(2*i+1)/1024)*S).to_integral_value())
                for i in range(512)]


def model(w,near,A):
    k=((w>>23)&255)-122
    if not 0<=k<=8:
        return 0
    x=((w%M)+M)<<k
    q=((x>>16)*47275)>>18 if near else x//D
    h=~q if w&S else q
    a=A[h&511]
    r0=(x<<13)-C*q-C//2
    assert abs(r0)<S
    r=(((-r0 if w&S else r0)+512)>>10)
    z=r+(((r>>5)**2+(1<<21))>>22)
    g=(a+1024)>>11
    d=(g*z+(1<<19))>>20
    p=(a+d+118)%(2*S)
    return 1 if p<0x80000080 or p%256>235 else ((126+(h>>9))<<23)+(p>>8)


def population():
    counts=Counter()
    mx={"fixed":0,"near":0}
    switches=set()
    seams=set()
    prior=-1
    for k in range(9):
        base=LO+k*M
        step=1<<k
        for top in range(128<<k,256<<k):
            x=top<<16
            y=x+65536-step
            q0,q1=x//D,y//D
            a=(top*47274)>>18
            b=(top*47275)>>18
            assert a<=q0<=q1<=a+1 and q1-q0<=1
            w0=base+(x>>k)-M
            if b!=prior:
                switches.add(w0)
                if prior>>9!=b>>9:
                    seams.add(w0)
                prior=b
            for q in range(q0,q1+1):
                l=max(x,-(-(q*D)//step)*step)
                r=min(y,((q+1)*D-1)//step*step)
                assert x<=l<=r<=y
                n=(r-l)//step+1
                if q!=q0 or q*D==x or q*D<=x<q*D+step:
                    w=base+(l>>k)-M
                    switches.add(w)
                    if q%512==0:
                        seams.add(w)
                for t,f in ((q,"fixed"),(b,"near")):
                    mx[f]=max(mx[f],*(abs((v<<13)-C*t-C//2) for v in (l,r)))
                counts["total"]+=n
                counts["one_correct"]+=n*(q!=a)
                counts[f"near_minus_q_{b-q}"]+=n
                counts["different_octave"]+=n*((b>>9)!=(q>>9))
                counts["different_slot"]+=n*(b!=q)
    assert counts["total"]==9*M and max(mx.values())<S
    return {"positive_magnitudes":dict(counts),"largest_absolute_r0":mx,
            "high16_cells":65408,"switches":len(switches),"octave_switches":len(seams)},switches,seams


def bind(fn):
    fn.argtypes,fn.restype=[ct.c_uint32],ct.c_uint32
    return fn


def native(tmp,source,words,A,devset):
    for f,v in KIT.items():
        assert sha((RT/f).read_bytes())==v
    cc=os.getenv("CC","gcc")
    flags=["-std=c11","-O2","-ffreestanding","-fno-builtin","-shared",
           "-fsanitize=undefined","-fsanitize-undefined-trap-on-error"]
    if os.name!="nt":
        flags.append("-fPIC")
    env={**os.environ,**dict.fromkeys(("TEMP","TMP","TMPDIR"),str(tmp))}
    lib=tmp/("host.dll" if os.name=="nt" else "host.so")
    sp.run([cc,*flags,"-include",str(RT/"eik.h"),str(RT/"template.c"),"-x","c","-","-o",str(lib)],
           input=source,env=env,cwd=tmp,check=True,timeout=22)
    mod=ct.CDLL(str(lib))
    counts=Counter()
    examples={}
    rows=[]
    try:
        ref,direct,fixed,near,closed=[bind(getattr(mod,k)) for k in
                                      ("eik_exp","direct","fixed","nearby","closed")]
        for w in sorted(words):
            y=ref(w)
            a,b,c=direct(w),fixed(w),near(w)
            assert a==b==model(w,False,A) and c==model(w,True,A)
            assert (b<2 or b==y) and (c<2 or c==y)
            assert closed(w)==y
            counts["exp_words"]+=1
            counts["exact_accept"]+=b>=2
            counts["near_accept"]+=c>=2
            counts["actual_near_fallback"]+=c<2
            counts["dev"]+=w in devset
            if c:
                k=((w>>23)&255)-122
                x=((w%M)+M)<<k
                q=x//D
                p=((x>>16)*47275)>>18
                tag="octave" if q>>9!=p>>9 else "slot" if q!=p else "same"
                counts[tag]+=1
                counts[tag+"_near_accept"]+=c>=2
                branch=tag+("_near" if c>=2 else "_miss")+("_fixed" if b>=2 else "_reject")
                examples.setdefault(branch,[f"{w:08x}",q,p,f"{y:08x}"])
            rows.append([w,y,b,c])
    finally:
        if os.name=="nt":
            _ctypes.FreeLibrary(mod._handle)
        else:
            _ctypes.dlclose(mod._handle)
    return rows,dict(counts),examples,{"cc":sp.check_output([cc,"--version"],cwd=tmp,
                    env=env,text=True,timeout=8).splitlines()[0],"flags":flags}


def main():
    start=time()
    old,_,pins=history()
    base=set(old["rv32im","exp"])
    pop,sw,octaves=population()
    words=set(base)
    target=set(base)
    for sign in (0,S):
        words.update(range(0x3f800000+sign,0x3f810000+sign))
        words.update(s+sign+i for s in sw for i in (-1,0,1))
        target.update(s+sign+i for s in octaves|{HI} for i in range(-5,6))
    words|=target
    A=anchors()
    source=("static const uint32_t anchor[512]={"+",".join(map(str,A))+"};\n").encode()
    source+=(HERE/"probe.c").read_bytes()
    source+=b"\nuint32_t closed(uint32_t w){uint32_t y=nearby(w);return y<2u?eik_exp(w):y;}\n"
    (HERE/"host.c").write_bytes(source)
    with TemporaryDirectory(dir=HERE) as tmp:
        rows,cnt,examples,cc=native(Path(tmp),source,words,A,base)
    data=b"".join(struct.pack("<IIII",*row) for row in rows)
    flow=HERE/"host.u32le.gz"
    flow.write_bytes(gzip.compress(data,mtime=0))
    body=b"".join(struct.pack("<IIII",*row) for row in rows if row[0] in target)
    subset=HERE/"target-words.u32le.gz"
    subset.write_bytes(gzip.compress(body,mtime=0))
    receipt={"start":start,"finish":time(),"driver_sha256":sha(Path(__file__).read_bytes()),
        "kit":KIT,"development":pins,**cc,"files":{p:sha((HERE/p).read_bytes()) for p in
         ("PLAN.md","probe.c","host.c",flow.name,subset.name)},"columns":"w y exact_probe near_probe",
        "population":pop,"counts":cnt,"examples":examples,"target_words":len(body)//16}
    print(receipt)
    dump("host.json",receipt)


if __name__=="__main__":
    main()
