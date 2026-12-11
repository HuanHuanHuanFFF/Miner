"""Real host C11 verification with the complete exact-c fallback attached."""

from contextlib import contextmanager
import ctypes as ct
import gzip
import json
import os
from pathlib import Path
import re
import struct
import subprocess
from tempfile import TemporaryDirectory
from time import monotonic
from zipfile import ZipFile

from design import HERE, HDR, HDR_HASH, REF, REF_HASH, FN, M, data, digest, generate, model, save

BASE_SHA = "88617bb49e36a06cabd7d84ce6fe504ee337f8f41ad7c55bc72f696db94060c3"
R05 = HERE.parents[1] / "r05-resume"
ARCHIVE = R05 / "measurement/artifact-48755072668.zip"
ARCHIVE_SHA = "23fca8599904704734047723a341e658d65b3854d9b1a923ad7e14457e43c1df"
BASE_BYTES = {"rv32im": 18960, "thumbv6m": 20500}  # fixed #50 statics, see target.py
CC = os.environ.get("CC", "gcc")
FLAGS = ["-std=c11","-O2","-ffreestanding","-fno-builtin","-ftrivial-auto-var-init=zero",
         "-fno-unwind-tables","-fno-asynchronous-unwind-tables"]
SAN = ["-fsanitize=undefined","-fsanitize-undefined-trap-on-error","-ftrapv"]
EDGE = [0, 0x80000000, 0x7f800000, 0xff800000, 0x7f800001, 0xffc12345,
        0x42b17217, 0x42b17218, 0xc2aeac50, 0xc2aeac51, 0xc2cff1b4, 0xc2cff1b5]


def archive():
    assert digest(ARCHIVE.read_bytes()) == ARCHIVE_SHA
    with ZipFile(ARCHIVE) as f:
        diag = json.loads(f.read("r05-public-portfolio.json"))
        raw = f.read("r05-public-portfolio.jsonl.gz")
        assert digest(raw) == diag["raw_sha256"]
        assert digest(f.read("former-50.c")) == diag["source_sha256"]["50"] == BASE_SHA
    rows = {}
    for r in gzip.decompress(raw).splitlines():
        isa, name, w, y, costs = json.loads(r)
        tab = rows.setdefault(isa,{}).setdefault(name,{})
        w=int(w,16)
        assert w not in tab
        tab[w] = (int(y,16), costs["50"])
    assert set(rows) == set(BASE_BYTES)
    for name in FN:
        assert len(rows["rv32im"][name]) == 6728
        assert rows["rv32im"][name].keys() == rows["thumbv6m"][name].keys()
    return rows, digest(raw), diag


def grid(f, tab, stride, arch):
    words = set(EDGE) | set(arch[f])
    for sign in (0,1<<31):
        for e in range(-2,3):
            b = sign | ((e +127) << 23)
            words.update(range(b,b+M,stride))
            words.update((b-1,b,b+1,b+M-1,b+M))
            sh = e+5+(f=="tanh")
            for cut in tab[0][1][1:24]:
                offset=(cut>>sh)-M
                for fo in range(offset-2,offset+3):
                    if 0<=fo<M: words.add(b+fo)
    return sorted(words)


def grid_hash(words):
    return digest(struct.pack(f"<{len(words)}I",*words))


HOST_C=b"""
uint32_t mb_probe(uint32_t, uint32_t);
uint32_t ref_sigmoid(uint32_t);
uint32_t ref_tanh(uint32_t);
uint32_t ref_exp(uint32_t);
uint32_t check_words(uint32_t fn, uint32_t n, const uint32_t *ws, uint32_t *count) {
    for (uint32_t i=0u; i<n; ++i) {
        uint32_t w=ws[i];
        uint32_t y=mb_probe(w,fn);
        uint32_t r=fn==0u?ref_sigmoid(w):fn==1u?ref_tanh(w):ref_exp(w);
        uint32_t z=fn==0u?eik_sigmoid(w):fn==1u?eik_tanh(w):eik_exp(w);
        if ((y && y!=r) || z!=r) return i+1u;
        count[0] += (y!=0u);
        count[1] += (y==0u);
    }
    return 0u;
}
"""


@contextmanager
def build(probe, closed, size=False):
    assert digest(HDR.read_bytes())==HDR_HASH and digest(REF.read_bytes())==REF_HASH
    with TemporaryDirectory(prefix="host-",dir=HERE) as t:
        p=Path(t)
        (p/"probe.c").write_bytes(probe)
        (p/"entry.c").write_bytes(closed)
        (p/"verify.c").write_bytes(HOST_C)
        env=dict(os.environ, TEMP=t, TMP=t, TMPDIR=t)
        def cc(args):
            subprocess.run([CC,*FLAGS,"-include",str(HDR),*map(str,args)],cwd=p,env=env,check=True,timeout=30)
        fsize={}
        if size:
            for k,s in (("with_fixed_exact_c",p/"entry.c"),("fixed_exact_c_alone",REF),("finite_probe",p/"probe.c")):
                o=p/f"{k}.o"
                cc(["-c",s,"-o",o])
                sec={}
                desc=subprocess.check_output(["objdump","-h",str(o)],cwd=p,env=env,text=True)
                for m in re.finditer(r"^\s*\d+\s+(\.\S+)\s+([a-f0-9]+)\s",desc,re.M):
                    name=m[1]
                    if name.startswith((".text",".rdata",".rodata")): sec[name]=int(m[2],16)
                assert sec and ".text" in sec
                fsize[k]={"sections":sec,"code_and_readonly_bytes":sum(sec.values())}
        aliases=[f"-Deik_{f}=ref_{f}" for f in FN]
        cc([*SAN,*aliases,"-c",REF,"-o",p/"ref.o"])
        dll=p/("check.dll" if os.name=="nt" else "check.so")
        cc([*SAN,"-shared","-static-libgcc",p/"probe.c",p/"entry.c",p/"verify.c",p/"ref.o","-o",dll])
        lib=ct.CDLL(str(dll))
        for f in FN:
            for prefix in ("eik_","ref_"):
                calc=getattr(lib,prefix+f)
                calc.argtypes=[ct.c_uint32]; calc.restype=ct.c_uint32
        lib.mb_probe.argtypes=[ct.c_uint32,ct.c_uint32]; lib.mb_probe.restype=ct.c_uint32
        lib.check_words.argtypes=[ct.c_uint32,ct.c_uint32,ct.POINTER(ct.c_uint32),ct.POINTER(ct.c_uint32)]
        lib.check_words.restype=ct.c_uint32
        try:
            yield lib,fsize
        finally:
            if os.name=="nt":
                from _ctypes import FreeLibrary
                FreeLibrary(lib._handle)


def main():
    t0=monotonic()
    p,s=generate()
    assert p==(HERE/"probe.c").read_bytes() and s==(HERE/"entry.c").read_bytes()
    rows,ah,_=archive()
    tab=data()
    results={}
    with build(p,s,True) as (lib,size):
        for i,f in enumerate(FN):
            g=grid(f,tab,257,rows["rv32im"])
            stats=(ct.c_uint32*2)()
            err=lib.check_words(i,len(g),(ct.c_uint32*len(g))(*g),stats)
            assert not err,(f,hex(g[err-1]))
            probe_grid=grid(f,tab,65521,rows["rv32im"])
            for w in probe_grid:
                assert lib.mb_probe(w,i)==model(w,i,tab)[0],(f,hex(w))
            results[f]={
                "words":len(g),"grid_le_u32_sha256":grid_hash(g),
                "accepted":stats[0],"called_actual_exact_c_fallback":stats[1],"mismatches":0,
                "model_grid_le_u32_sha256":grid_hash(probe_grid),
            }
    report={
        "scope":"real GCC C11 entry.c with unmodified exact-c fallback; developer grid not full gate",
        "compiler":subprocess.check_output([CC,"--version"],text=True).splitlines()[0],
        "host_native_compile_flags_no_sanitizer_for_size":FLAGS,"host_UB_trap_flags":SAN,
        "probe_sha256":digest(p),"closed_entry_sha256":digest(s),"harness_sha256":digest(HOST_C),
        "ref_sha256":REF_HASH,"archive_raw_sha256":ah,
        "host_native_object_footprint_NOT_target":size,
        "whole_fixed_target_code_and_table_bytes":"UNKNOWN",
        "whole_8KiB_target_goal_established":False,
        "scope_per_function":results,"seconds":round(monotonic()-t0,3),
    }
    save(HERE/"host.json",report)
    print(json.dumps(report,indent=2))


if __name__=="__main__":
    main()
