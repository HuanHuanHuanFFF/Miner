"""UBSan C11, fixed-template closed handoffs and natural stratum counts."""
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

from design import HERE,BASE,M,N,T,FN,TARGET,host,sha,save,stamp


def run():
    start=stamp()
    design=json.loads((HERE/"design.json").read_bytes())
    assert all(sha(n)==v for n,v in design["files"].items())
    assert all(sha(host.KIT/n)==v for n,v in host.PINS.items())
    old,_,pins=host.history()
    cc="gcc"
    flags=["-std=c11","-O2","-ffreestanding","-fno-builtin","-fPIC","-shared",
           "-fsanitize=undefined","-fsanitize-undefined-trap-on-error"]
    code=(HERE/"core.c").read_bytes().replace(b"/* TABLE */",(HERE/"bank.inc").read_bytes())
    code+=b"\n"+(HERE/"driver.c").read_bytes()
    (HERE/"generated.c").write_bytes(code)
    trace=[]
    counts=[]
    with TemporaryDirectory(dir=HERE) as tmp:
        dll=Path(tmp)/("host.dll" if os.name=="nt" else "host.so")
        sp.run([cc,*flags,"-include",str(host.KIT/"eik.h"),str(host.KIT/"template.c"),
                str(HERE/"generated.c"),"-o",str(dll)],cwd=tmp,check=True,timeout=30,
               env=os.environ|dict.fromkeys(("TMP","TEMP","TMPDIR"),tmp))
        lib=ct.CDLL(str(dll))
        try:
            u=ct.c_uint32
            def func(name,*types):
                fn=getattr(lib,name)
                fn.argtypes=list(types)
                fn.restype=u
                return fn
            stats=(u*(64*3*3))()
            fail=func("population",ct.POINTER(u))(stats)
            assert not fail,hex(fail)
            ps=list(zip(*[iter(stats)]*3))
            assert all(sum(r)==1<<17 for r in ps)
            closed=func("handoff",u,u)
            for f,name in enumerate(FN):
                ref=func("eik_"+name,u)
                probe=func(TARGET[f],u)
                pop=ps[64*f:64*(f+1)]
                total=list(map(sum,zip(*pop)))
                assert total[0]==N
                counts.append({"fn":name,"population":pop,"total":total})
                words=set(old["rv32im",name])
                for j in range(1,256):
                    mid=BASE+j*N
                    words.update(mid+k for k in (-T-1,-T,-T+1,-8192,-1,0,1,8192,T-2,T-1,T))
                words.update(BASE+k for k in (-1,0,1,M-1,M,M+1))
                for w in sorted(words):
                    y=ref(w)
                    z=probe(w)
                    assert (z<2 or z==y) and closed(w,f)==y,(f,hex(w),hex(y),hex(z))
                    assert bool(z)==(BASE+T<=w<BASE+M-T)
                    trace.append((f,w,y,z))
        finally:
            (_ctypes.FreeLibrary if os.name=="nt" else _ctypes.dlclose)(lib._handle)
    raw=b"".join(struct.pack("<4I",*r) for r in trace)
    (HERE/"host.u32le.gz").write_bytes(gzip.compress(raw,mtime=0))
    return {"start":start,"finish":stamp(),"files":{n:sha(n) for n in
            ("design.json","check.py","driver.c","generated.c","host.u32le.gz","bank.bin")},
            "dev":pins,"kit":host.PINS,"cpu":os.environ.get("PROCESSOR_IDENTIFIER","UNKNOWN"),
            "python":platform.python_version(),"compiler":sp.check_output([cc,"--version"]).decode().splitlines()[0],
            "flags":flags,"host_columns":"fn word template probe","count_columns":"outside miss hit",
            "population_crosscheck_words":3*M,"counts":counts,"exact_sample_words":len(trace),
            "closed_handoffs":sum(r[-1]<2 for r in trace),"wrong":0}


if __name__=="__main__":
    d=run()
    save("host.json",d)
    print(d["start"],d["finish"],d["exact_sample_words"],[v["total"] for v in d["counts"]])
