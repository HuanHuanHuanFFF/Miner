"""Native C11 probe and exact-c handoff, with complete coverage counts."""
from contextlib import contextmanager
import ctypes as ct
import gzip
import json
import os
from pathlib import Path
import platform
import subprocess as sp
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from synth import HERE, FN, N, S, make, digest, sha, save

KIT = HERE.parents[4]/".runtime/eik-r01"
REF = {"template.c":"3c18cfc155333a15fb5e3b8fffa041b793e5892f13f8b4b1c67d5424da0ca2df",
       "eik.h":"a87eb20f00a6261f17fdd575cb72bf5f19c78eca6515ac35e2c900a2269c56ca"}
DEV = HERE.parents[1]/"r05-resume/measurement/artifact-48755072668.zip"
ARCH = ("rv32im","thumbv6m")
PROBE = ("sig_probe","tan_probe")
FLAGS = ["-std=c11","-O2","-ffreestanding","-fno-builtin","-fPIC","-shared",
         "-fsanitize=undefined","-fsanitize-undefined-trap-on-error"]


def history():
    with ZipFile(DEV) as z:
        meta = json.loads(z.read("r05-public-portfolio.json"))
        raw = z.read("r05-public-portfolio.jsonl.gz")
    assert meta["source_sha256"]["50"]=="88617bb49e36a06cabd7d84ce6fe504ee337f8f41ad7c55bc72f696db94060c3"
    assert digest(raw)==meta["raw_sha256"]=="fb1f8c067fe333b8491d405648b77730a0cd67fd5aaa52cfb9fd280520654b3d"
    d = {(a,f):{} for a in ARCH for f in range(2)}
    for a,fn,w,y,c in map(json.loads,gzip.decompress(raw).splitlines()):
        if fn in FN:
            lane = d[a,FN.index(fn)]
            assert int(w,16) not in lane
            lane[int(w,16)] = int(y,16),c["50"]
    assert all(len(z)==6728 for z in d.values())
    return d,meta


@contextmanager
def native():
    import _ctypes
    assert all(sha(KIT/n)==v for n,v in REF.items())
    src = (HERE/"core.c").read_bytes().replace(b"/* TABLE */",(HERE/"bank.inc").read_bytes())
    src += b"\n"+(HERE/"driver.c").read_bytes()
    with TemporaryDirectory(dir=HERE) as tmp:
        p = Path(tmp)
        dll = p/("host.dll" if os.name=="nt" else "host.so")
        (p/"host.c").write_bytes(src)
        sp.run(["gcc",*FLAGS,"-include",str(KIT/"eik.h"),"host.c",str(KIT/"template.c"),
                "-o",str(dll)],cwd=p,check=True,timeout=45,
               env=os.environ|dict.fromkeys(("TMP","TEMP","TMPDIR"),tmp))
        lib = ct.CDLL(str(dll))
        try:
            u = ct.c_uint32
            for k in (*PROBE,"handoff","eik_sigmoid","eik_tanh","counts"):
                fn = getattr(lib,k)
                fn.argtypes = [u,u,ct.POINTER(u)] if k=="counts" else [u,u] if k=="handoff" else [u]
                fn.restype = None if k=="counts" else u
            yield lib,digest(src)
        finally:
            (_ctypes.FreeLibrary if os.name=="nt" else _ctypes.dlclose)(lib._handle)


def run():
    raw,inc,doc = make()
    assert raw==(HERE/"bank.bin").read_bytes() and inc==(HERE/"bank.inc").read_bytes()
    assert doc==json.loads((HERE/"design.json").read_bytes())
    d,meta = history()
    grid = {(f,w) for f in range(2) for w in d[ARCH[0],f]}
    calls = set(grid)
    counts = [[] for _ in range(4)]
    records = []
    with native() as (lib,tu):
        for p in doc["rows"]:
            g = p["chart"]
            for chart in ([2,3] if g==2 else [g]):
                w = int(p["w"],16)+(S if chart==3 else 0)
                cnt = ct.c_uint32()
                lib.counts(w,chart//2,ct.byref(cnt))
                assert (cnt.value>0)==(p["reason"]=="active")
                counts[chart].append(cnt.value)
                calls.update((chart//2,w+i) for i in (-1,0,1,128,4095,4096,N//2-1,N//2,N//2+1,N-2,N-1,N))
        for f,w in sorted(calls):
            ref = getattr(lib,"eik_"+FN[f])(w)
            if (f,w) in grid:
                assert all(ref==d[a,f][w][0] for a in ARCH)
            y = getattr(lib,PROBE[f])(w)
            assert y in (0,ref) and lib.handoff(w,f)==ref,(f,hex(w),hex(y),hex(ref))
            if (w>>23&255)!=127:
                assert not y
            records.append([f,w,(f,w) in grid,ref,y])
    assert counts[2]==counts[3]
    b = "".join(json.dumps(t,separators=(",",":"))+"\n" for t in records).encode()
    (HERE/"host.jsonl.gz").write_bytes(gzip.compress(b,mtime=0))
    return {"files":{n:sha(n) for n in ("core.c","driver.c","check.py","design.json")},
            "host_tu":tu,"reference":REF,"grid":meta["raw_sha256"],"source50":meta["source_sha256"]["50"],
            "compiler":sp.check_output(["gcc","--version"]).decode().splitlines()[0],"flags":FLAGS,
            "python":platform.python_version(),"cpu":os.environ.get("PROCESSOR_IDENTIFIER","UNKNOWN"),
            "order":"sigmoid+,sigmoid-,tanh+,tanh-","population_words":N*2048,
            "hit_counts":counts,"all_hits":[sum(a) for a in counts],
            "sampled_exact_words":len(records),"dev_count":len(grid),"wrong":0,
            "closed_handoffs":sum(not r[4] for r in records),"columns":"f w dev exact probe",
            "trace":sha("host.jsonl.gz"),"plain":digest(b)}


if __name__=="__main__":
    report = run()
    save("host.json",report)
    print(report["sampled_exact_words"],report["closed_handoffs"],report["all_hits"])
