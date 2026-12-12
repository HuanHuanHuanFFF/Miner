"""Full C arithmetic sweep and separate exact-c natural/development tests."""
import _ctypes
import ctypes as ct
import gzip
import json
import os
from pathlib import Path
import platform
import struct
import subprocess as sp
from tempfile import TemporaryDirectory

from design import HERE,LO,HI,T,S,ARCH,PINS,adapters,sha,save,stamp


def run():
    start=stamp()
    design=json.loads((HERE/"design.json").read_bytes())
    assert all(sha(n)==v for n,v in design["files"].items())
    host,_=adapters()
    assert all(sha(host.KIT/n)==v for n,v in host.PINS.items())
    old,_,pins=host.history()
    cc="gcc"
    flags=["-std=c11","-O2","-ffreestanding","-fno-builtin","-fPIC","-shared",
           "-fsanitize=undefined","-fsanitize-undefined-trap-on-error"]
    code=(HERE/"core.c").read_bytes().replace(b"/* TABLE */",(HERE/"bank.inc").read_bytes())
    code+=b"\n"+(HERE/"driver.c").read_bytes()
    (HERE/"generated.c").write_bytes(code)
    records=[]
    with TemporaryDirectory(dir=HERE) as tmp:
        dll=Path(tmp)/("probe.dll" if os.name=="nt" else "probe.so")
        sp.run([cc,*flags,"-include",str(host.KIT/"eik.h"),str(host.KIT/"template.c"),
                str(HERE/"generated.c"),"-o",str(dll)],cwd=tmp,check=True,timeout=30,
               env=os.environ|dict.fromkeys(("TMP","TEMP","TMPDIR"),tmp))
        lib=ct.CDLL(str(dll))
        try:
            u=ct.c_uint32
            def bind(name,*types):
                fn=getattr(lib,name)
                fn.argtypes=list(types)
                fn.restype=u
                return fn
            stats=(u*(257*3))()
            bad=bind("population",ct.POINTER(u))(stats)
            assert not bad,hex(bad)
            rows=list(zip(*[iter(stats)]*3))
            assert all(sum(r)==1<<17 for r in rows)
            tangent,ref,closed=[bind(s,u) for s in ("tangent","eik_tanh","closed")]
            grid=set(old[ARCH[0],"tanh"])
            assert grid==set(old[ARCH[1],"tanh"])
            tests=set(grid)
            for p in design["rows"]:
                center=int(p["center"],16)
                offsets={-T-1,-T,-T+1,-1,0,1,T-1,T,*range(-T,T,8191)}
                if p["kind"]=="live":
                    # Probe natural samples close to each guard threshold.
                    best={}
                    for t in range(-T,T,181):
                        v=p["U"]+p["A"]*t
                        b=(v+(((v>>16)*t)>>7))%32768
                        for h in (0,512,32768):
                            k=h,b>=h
                            best[k]=min(best.get(k,(32769,0)),(abs(b-h),t))
                    offsets.update(v for _,v in best.values())
                for sg in (0,S):
                    tests.update(center+sg+i for i in offsets)
            for sg in (0,S):
                tests.update(HI+sg+i for i in (-T-1,-T,-T+1,-1,0,1))
            for w in sorted(tests):
                y=ref(w)
                z=tangent(w)
                assert (z<2 or z==y) and closed(w)==y,(hex(w),hex(y),hex(z))
                assert bool(z)==(LO-T<=w%S<HI-T)
                records.append((w,y,z))
        finally:
            (_ctypes.FreeLibrary if os.name=="nt" else _ctypes.dlclose)(lib._handle)
    (HERE/"host.u32le.gz").write_bytes(gzip.compress(b"".join(struct.pack("<3I",*r) for r in records),mtime=0))
    bins=[list(map(sum,zip(*rows[1+64*i:1+64*(i+1)]))) for i in range(4)]
    return {"start":start,"finish":stamp(),"files":{n:sha(n) for n in
            ("design.json","check.py","driver.c","generated.c","host.u32le.gz","bank.bin")},
            "dev":pins,"kit":host.PINS,"helpers":PINS,"cpu":os.environ.get("PROCESSOR_IDENTIFIER","UNKNOWN"),
            "python":platform.python_version(),"compiler":sp.check_output([cc,"--version"]).decode().splitlines()[0],
            "flags":flags,"host_columns":"w exact probe","count_columns":"outer miss hit per sign, from 0x3bfe0000",
            "population_crosscheck_words":2*257*(1<<17),"strata":rows,"binades":bins,
            "exact_sample_words":len(records),"closed_handoffs":sum(r[-1]<2 for r in records),"wrong":0}


if __name__=="__main__":
    out=run()
    save("host.json",out)
    print(out["start"],out["finish"],out["exact_sample_words"],out["strata"][0],out["binades"])
