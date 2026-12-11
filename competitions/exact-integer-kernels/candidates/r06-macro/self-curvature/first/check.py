"""C11 probe, closed exact-c fallback, and independent natural-row checks."""
from contextlib import contextmanager
import ctypes as ct
import gzip
import json
import os
from pathlib import Path
import platform
import struct
import subprocess as sp
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from synth import BASE, HERE, MASK, M, MODES, N, SIGN, make, digest, sha, save

KIT = HERE.parents[4]/".runtime/eik-r01"
REF = {"template.c":"3c18cfc155333a15fb5e3b8fffa041b793e5892f13f8b4b1c67d5424da0ca2df",
       "eik.h":"a87eb20f00a6261f17fdd575cb72bf5f19c78eca6515ac35e2c900a2269c56ca"}
DEV = HERE.parents[1]/"r05-resume/measurement/artifact-48755072668.zip"
ARCH = ("rv32im","thumbv6m")
FLAGS = ["-std=c11","-O2","-ffreestanding","-fno-builtin","-fPIC","-shared",
         "-fsanitize=undefined","-fsanitize-undefined-trap-on-error"]


def history():
    with ZipFile(DEV) as z:
        meta = json.loads(z.read("r05-public-portfolio.json"))
        raw = z.read("r05-public-portfolio.jsonl.gz")
    assert meta["source_sha256"]["50"] == "88617bb49e36a06cabd7d84ce6fe504ee337f8f41ad7c55bc72f696db94060c3"
    assert digest(raw) == meta["raw_sha256"] == "fb1f8c067fe333b8491d405648b77730a0cd67fd5aaa52cfb9fd280520654b3d"
    d = {a:{} for a in ARCH}
    for a,fn,w,y,c in map(json.loads,gzip.decompress(raw).splitlines()):
        if fn == "exp":
            assert int(w,16) not in d[a]
            d[a][int(w,16)] = int(y,16),c["50"]
    assert len(d[ARCH[0]]) == 6728 and d[ARCH[0]].keys() == d[ARCH[1]].keys()
    return d,meta


@contextmanager
def native():
    import _ctypes
    assert all(sha(KIT/n) == v for n,v in REF.items())
    code = (HERE/"core.c").read_bytes().replace(b"/* TABLE */",(HERE/"bank.inc").read_bytes())
    code += b"\n"+(HERE/"driver.c").read_bytes()
    with TemporaryDirectory(dir=HERE) as tmp:
        p = Path(tmp)
        dll = p/("host.dll" if os.name=="nt" else "host.so")
        (p/"host.c").write_bytes(code)
        sp.run(["gcc",*FLAGS,"-include",str(KIT/"eik.h"),"host.c",str(KIT/"template.c"),
                "-o",str(dll)],cwd=p,check=True,timeout=45,
               env=os.environ|dict.fromkeys(("TMP","TEMP","TMPDIR"),tmp))
        lib = ct.CDLL(str(dll))
        try:
            u = ct.c_uint32
            for k in (*MODES,"population","close_exp","eik_exp"):
                fn = getattr(lib,k)
                fn.argtypes = ([u,ct.POINTER(u)] if k=="population" else [u,u] if k=="close_exp" else [u])
                fn.restype = u
            yield lib,digest(code)
        finally:
            (_ctypes.FreeLibrary if os.name=="nt" else _ctypes.dlclose)(lib._handle)


def run():
    raw,source,doc = make()
    assert raw == (HERE/"bank.bin").read_bytes() and source == (HERE/"bank.inc").read_bytes()
    assert doc == json.loads((HERE/"design.json").read_bytes())
    d,meta = history()
    grid = set(d[ARCH[0]])
    calls = set(grid)
    calls.update((0x40000000,0x407fffff,0xc0000000,0xc07fffff))
    population = []
    records = []
    with native() as (lib,tu):
        for r in doc["rows"]:
            w = int(r["base"],16)
            count = ct.c_uint32()
            assert lib.population(w,ct.byref(count)) == 0
            assert (count.value == 0) == r["seam"]
            population.append(count.value)
            calls.update(w+i for i in (-1,0,1,127,128,N//2-1,N//2,N//2+1,N-2,N-1,N))
            # Select natural samples near both biased guard boundaries.
            H,C0,A = struct.unpack_from("<IIi",raw,r["index"]*12)
            if H:
                rank = {}
                for i in range(0,N,97):
                    t = i-N//2
                    phase = (C0+A*t+((((A>>7)*t)>>7)*t>>10))%131072
                    for b in (0,16384,131072):
                        k = b,phase>=b
                        rank[k] = min(rank.get(k,(131073,0)),(abs(phase-b),i))
                for _,i in rank.values():
                    calls.add(w+(N-1-i if w>=SIGN else i))
        for w in sorted(calls):
            ref = lib.eik_exp(w)
            if w in grid:
                assert all(ref==d[a][w][0] for a in ARCH)
            outputs = [getattr(lib,k)(w) for k in MODES]
            for dual,y in enumerate(outputs):
                assert y in (0,ref) and lib.close_exp(w,dual)==ref,(hex(w),dual,hex(y),hex(ref))
                if not (BASE<=w%SIGN<BASE+M and (dual or w<SIGN)):
                    assert y == 0
            records.append([w,w in grid,ref,*outputs])
    host = "".join(json.dumps(t,separators=(",",":"))+"\n" for t in records).encode()
    (HERE/"host.jsonl.gz").write_bytes(gzip.compress(host,mtime=0))
    return {"files":{k:sha(k) for k in ("core.c","driver.c","design.json","check.py")},
            "host_tu":tu,"reference":REF,"grid":meta["raw_sha256"],"source50":meta["source_sha256"]["50"],
            "compiler":sp.check_output(["gcc","--version"]).decode().splitlines()[0],"flags":FLAGS,
            "python":platform.python_version(),"cpu":os.environ.get("PROCESSOR_IDENTIFIER","UNKNOWN"),
            "population_words":N*len(population),"paired_hit_counts":population,
            "paired_all_hits_by_sign":[sum(population[:512]),sum(population[512:])],
            "sampled_exact_words":len(records),"dev_count":len(grid),"wrong":0,
            "closed_handoffs":[sum(not r[i] for r in records) for i in (3,4)],
            "columns":"w dev exact positive paired","trace":sha("host.jsonl.gz"),"plain":digest(host)}


if __name__ == "__main__":
    rec = run()
    save("host.json",rec)
    print(rec["sampled_exact_words"],rec["paired_all_hits_by_sign"],rec["closed_handoffs"])
