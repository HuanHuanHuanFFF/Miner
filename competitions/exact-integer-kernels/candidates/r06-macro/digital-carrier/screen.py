"""Check if a per-row digital affine floor can rescue a common cyclic profile."""

from contextlib import contextmanager
import ctypes as ct
import gzip
import importlib.util
import json
import os
from pathlib import Path
import random
import struct
import subprocess
import tempfile
from time import monotonic

import numpy as np

HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location("cyclic",HERE.parent/"cyclic-rank/screen.py")
cyc=importlib.util.module_from_spec(spec)
spec.loader.exec_module(cyc)
W=1<<15
PER=2
WORD=ct.POINTER(ct.c_uint32)


def sha(p):
    return cyc.sha(p.read_bytes())


def save(name,x):
    (HERE/name).write_bytes((json.dumps(x,indent=2)+"\n").encode("ascii"))


@contextmanager
def build_matcher():
    cc=os.environ.get("CC","gcc")
    with tempfile.TemporaryDirectory(prefix="eik-digital-",dir=cyc.ROOT/".runtime") as d:
        p=Path(d)
        l=p/("scan.dll" if os.name=="nt" else "scan.so")
        subprocess.run([cc,"-std=c11","-O2","-Wall","-Wextra","-Werror","-fno-builtin",
                       "-fsanitize=undefined","-fsanitize-undefined-trap-on-error","-shared","-static-libgcc",
                       "-include",str(cyc.HEADER),str(HERE/"scan.c"),"-o",str(l)],cwd=p,check=True,timeout=30)
        mod=ct.CDLL(str(l))
        g=mod.found_alignment
        g.argtypes,g.restype=[WORD,WORD,WORD,ct.c_uint32],ct.c_uint32
        try:
            yield g
        finally:
            if os.name=="nt":
                from _ctypes import FreeLibrary
                FreeLibrary(mod._handle)


def p(y):
    return y.ctypes.data_as(WORD)


def check_python(a,b):
    """Vectorized overlap test constructed in parallel over all shifts."""
    w=len(a)
    a=a.astype(np.int64)
    shifts=np.arange(w,dtype=np.int64)
    lit=0
    for q in (b.astype(np.int64),b[::-1].astype(np.int64)):
        live_plus=np.ones(w,dtype=bool)
        live_minus=np.ones(w,dtype=bool)
        for i,j,n in ((np.zeros(w,dtype=np.int64),shifts,w-shifts),
                      (w-shifts,np.zeros(w,dtype=np.int64),shifts)):
            h=np.maximum(0,(n-1)//2)
            u=h//2
            combos=[(np.zeros(w,dtype=np.int64),h,h>0),
                    (np.zeros(w,dtype=np.int64),u,u>0),
                    (n-1-2*u,u,u>0),((n-1-2*u)//2,u,u>0)]
            for x,k,mask in combos:
                # Disabled positions carry arbitrary in-bounds addresses.
                x0=np.where(mask,i+x,0)
                y0=np.where(mask,j+x,0)
                k=np.where(mask,k,0)
                ax=a[x0]-2*a[x0+k]+a[x0+2*k]
                by=q[y0]-2*q[y0+k]+q[y0+2*k]
                live_plus&=np.abs(ax-by)<4
                live_minus&=np.abs(ax+by)<4
        lit+=int(live_plus.sum())+int(live_minus.sum())
    return lit


def tests(matcher):
    rnd=random.Random(0x350a1b)
    count=0
    for W0 in (16,32,64):
        for j in range(125):
            table=[rnd.randint(-900,900) for _ in range(W0)]
            rows=[]
            for i in range(2):
                put=table if j%2 or i==0 else [rnd.randint(-900,900) for _ in range(W0)]
                shift=rnd.randrange(W0)
                sign=rnd.choice((-1,1))
                flow=rnd.choice((-1,1))
                a,d=rnd.randrange(-300,300),rnd.randrange(4,32)
                phase=rnd.randrange(d)
                rows.append(np.array([10000+(a*t+phase)//d+sign*put[(shift+flow*t)%W0]
                                      for t in range(W0)],dtype=np.uint32))
            x,y=rows
            z=y[::-1].copy()
            fast=bool(matcher(p(x),p(y),p(z),W0))
            assert fast==bool(check_python(x,y))
            if j%2:
                assert fast  # This pair actually has a common digital floor + profile.
            count+=1
    return count


def main():
    start=monotonic()
    accepted=[]
    raw=bytearray()
    skipped=[]
    ops=0
    audits=0
    flat=0
    with cyc.build() as (ranks,info), build_matcher() as matcher:
        ntest=tests(matcher)
        y=np.empty(W,dtype="<u4")
        for f,e,w in cyc.words(W,PER):
            ranks(f,w,W,p(y))
            if int(y.min())==int(y.max()):
                flat+=1
                continue
            yr=y[::-1].copy()
            dst=p(y); inv=p(yr)
            accepted_by=None
            for i,(a,x) in enumerate(accepted):
                ops+=1
                ans=matcher(p(x),dst,inv,W)
                if (audits<35 or (i+13*f+7*e) % 29==0 and audits<85):
                    assert bool(ans)==bool(check_python(x,y))
                    audits+=1
                if ans:
                    accepted_by=[a[0],a[1],a[2],ans]
                    break
            if accepted_by is not None:
                skipped.append([f,e,f"{w:08x}",accepted_by])
                continue
            ref=[f,e,f"{w:08x}",cyc.sha(y.tobytes())]
            accepted.append((ref,y.copy()))
            raw.extend(struct.pack("<III",f,e+127,w))
            raw.extend(y.tobytes())
    z=gzip.compress(raw,mtime=0)
    (HERE/"witness-ranks.bin.gz").write_bytes(z)
    result={
        "scope":"necessary all-rotations tests for a real affine carrier plus one exact cyclic profile and a floor, or one affine floor plus the profile; optional sign/reverse; no scaling",
        "development_grid":"fixed natural tile centers in each lane and exponent, no comparison seed",
        "tile_words":W,"per_projection_natural_binade":PER,"lanes":cyc.LANES,
        "exact_c_calls":W*PER*len(cyc.LANES)*len(cyc.EXPONENTS),
        "native":info,"matcher_source_sha256":sha(HERE/"scan.c"),
        "pair_testing_calls":ops,"different_compiled_synthetic_cross_checks":ntest,
        "natural_pairs_crosschecked_by_independent_vectorized_solver":audits,
        "free_constant_rows":flat,"overlap_not_yet_excluded":len(skipped),
        "disjoint_profiles_lower_bound":len(accepted),
        "literal_dictionary_bytes_with_one_bit_per_slot":len(accepted)*W//8,
        "raw_sha256":cyc.sha(z),"raw_uncompressed_sha256":cyc.sha(raw),
        "raw_schema":"for each witness LE u32(lane,biased_exponent,positive_word0), then W LE u32 exact output words",
        "witnesses":[r for r,x in accepted],"not_excluded":[*skipped],
        "seconds":round(monotonic()-start,3),
    }
    save("screen.json",result)
    print({k:v for k,v in result.items() if k not in ("witnesses","not_excluded")})


if __name__=="__main__":
    main()
