"""Forward exact rank codebooks, with free per-row cyclic phase, sign and reversal."""

from contextlib import contextmanager
import ctypes as ct
import gzip
from hashlib import sha256
import json
import os
from pathlib import Path
import random
import struct
import subprocess
import tempfile
from time import monotonic

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
TEMPLATE = ROOT/".runtime/eik-r01/template.c"
HEADER = ROOT/".runtime/eik-r01/eik.h"
NATIVE = HERE/"oracle.c"
LANES = ("exp+","exp-","sigmoid+","sigmoid-","tanh_abs")
EXPONENTS = range(-5,3)
DESIGNS = ((512,64),(8192,4))  # Equal number of complete C evaluation pairs.
H = 1<<23
FLIP = bytes((-i)&255 for i in range(256))
WORD = ct.c_uint32


def sha(b):
    return sha256(b).hexdigest()


def save(name,x):
    (HERE/name).write_bytes((json.dumps(x,indent=2)+"\n").encode("ascii"))


def cuts(q):
    # Three disjoint seed windows. A valid shift places at most two of
    # them over the two unknown entries of the other circular sequence.
    m = len(q)//3
    return [(s,q[s:s+m]) for s in (0,m,2*m)]


def transformed(q):
    neg=q.translate(FLIP)
    return tuple((s,cuts(s)) for s in sorted({q,q[::-1],neg,neg[::-1]}))


def overlaps(a,b,s):
    n=len(a)
    W=n+2
    first=max(0,n-s)
    if b[:first]!=a[s:s+first]:
        return False
    wrap=W-s
    return wrap>=n or b[wrap:]==a[:n-wrap]


def possible(a, bts):
    for b,seeds in bts:
        if a==b:
            return True
        W=len(a)+2
        done=set()
        for u,sub in seeds:
            x=a.find(sub)
            while x!=-1:
                s=(x-u)&(W-1)
                if s not in done:
                    done.add(s)
                    if overlaps(a,b,s):
                        return True
                x=a.find(sub,x+1)
    return False


def brute(a,b):
    """Independent alignment test, no seed windows nor overlap slicing."""
    n=len(a)
    W=n+2
    for v in (b,b[::-1],b.translate(FLIP),b.translate(FLIP)[::-1]):
        for r in range(W):
            ok=True
            for t,x in enumerate(v):
                j=(t+r)%W
                if j<n and a[j]!=x:
                    ok=False
                    break
            if ok:
                return True
    return False


def synthetic_check():
    rand=random.Random(0xca77005)
    n=0
    for W in (8,16,32):
        for j in range(400):
            q=bytes(rand.randrange(5)-2&255 for _ in range(W))
            a=q[:W-2]
            if j%2:
                r=rand.randrange(W)
                b=(q[r:]+q[:r])[:W-2]
                if j&2:
                    b=b[::-1]
                if j&4:
                    b=b.translate(FLIP)
                assert brute(a,b)
            else:
                b=bytes(rand.randrange(5)-2&255 for _ in range(W-2))
            assert possible(a,transformed(b))==brute(a,b)
            n+=1
    return n


@contextmanager
def build():
    assert sha(TEMPLATE.read_bytes()) == "3c18cfc155333a15fb5e3b8fffa041b793e5892f13f8b4b1c67d5424da0ca2df"
    assert sha(HEADER.read_bytes()) == "a87eb20f00a6261f17fdd575cb72bf5f19c78eca6515ac35e2c900a2269c56ca"
    cc=os.environ.get("CC","gcc")
    flags=["-std=c11","-O2","-ffreestanding","-fno-builtin","-ftrivial-auto-var-init=zero",
           "-fsanitize=undefined","-fsanitize-undefined-trap-on-error","-static-libgcc","-shared"]
    with tempfile.TemporaryDirectory(prefix="eik-cyclic-",dir=ROOT/".runtime") as tmp:
        d=Path(tmp)
        p=d/("binary.dll" if os.name=="nt" else "binary.so")
        subprocess.run([cc,*flags,"-include",str(HEADER),str(TEMPLATE),str(NATIVE),"-o",str(p)],
                       cwd=d,check=True,timeout=40)
        library=ct.CDLL(str(p))
        lib=library.ranks
        lib.argtypes=[WORD,WORD,WORD,ct.POINTER(WORD)]
        lib.restype=None
        try:
            yield lib,{"compiler":subprocess.check_output([cc,"--version"],text=True).splitlines()[0],
                       "flags":flags,"template_sha256":sha(TEMPLATE.read_bytes()),
                       "header_sha256":sha(HEADER.read_bytes()),"glue_sha256":sha(NATIVE.read_bytes())}
        finally:
            if os.name=="nt":
                from _ctypes import FreeLibrary
                FreeLibrary(library._handle)


def words(width, per):
    # Complete raw tiles, independent of any measured output label.
    # Alternate lane and binade at each stratum for a reproducible greedy set.
    nr=H//width
    for i in range(per):
        offset=((2*i+1)*nr//(2*per))*width
        for e in EXPONENTS:
            for f in range(len(LANES)):
                yield f, e, ((e+127)<<23)+offset


def dd_from_ranks(y):
    dd=np.diff(y.astype(np.int64),n=2)
    assert dd.min()>=-127 and dd.max()<=127
    return dd.astype(np.int8).tobytes()


def check_rows(lib,width,per,log):
    sts={}
    y=np.empty(width,dtype="<u4")
    out_ptr=y.ctypes.data_as(ct.POINTER(WORD))
    witnesses=[]
    tri=0
    seen=0
    considered=0
    positive=0
    counts_hint=0
    observed_sha=sha256()
    for f,e,w in words(width,per):
        seen+=1
        lib(f,w,width,out_ptr)
        yp=y.tobytes()
        observed_sha.update(struct.pack("<II",f,w))
        observed_sha.update(yp)
        q=dd_from_ranks(y)
        if len(set(q))==1 and q[0]==0:
            # Gift affine-only blocks for free, no codebook reserved.
            tri+=1
            continue
        n=q.count(0)
        bts=transformed(q)
        fit=False
        for z in range(max(0,n-2),min(width-2,n+2)+1):
            for a,other in sts.get(z,()):
                considered+=1
                ok=possible(a,bts)
                if counts_hint<18:
                    assert ok==brute(a,q)
                    counts_hint+=1
                if ok:
                    fit=True
                    break
            if fit:
                break
        positive+=fit
        if fit:
            continue
        meta=[width,f,e,f"{w:08x}",sha(yp),sha(q),n]
        witnesses.append(meta)
        sts.setdefault(n,[]).append((q,meta))
        log.extend(struct.pack("<IIII",width,f,e+127,w))
        log.extend(yp)
    assert seen==per*len(EXPONENTS)*len(LANES)
    assert seen==len(witnesses)+tri+positive
    return {"scope":"pairwise incompatible witnessed rows; not a maximum clique or all-row quantifier",
            "tile_words":width,"natural_grid_rows":seen,"exact_c_calls":seen*width,
            "rank_row_stream_sha256":observed_sha.hexdigest(),"full_affine_rows_given_for_free":tri,
            "passed_necessary_overlap_not_a_solution":positive,"checked_nontrivial_pairs":considered,
            "nontrivial_pairs_bruteforce_crosschecked":counts_hint,
            "disjoint_class_witness_count":len(witnesses),
            "literal_dictionary_bytes_min_if_one_bit_per_slot":len(witnesses)*(width//8),
            "literal_dictionary_bytes_min_if_one_byte_per_slot":len(witnesses)*width,
            "witnesses":witnesses}


def main():
    start=monotonic()
    n=synthetic_check()
    entries=[]
    record=bytearray()
    with build() as (oracle,command):
        for w,p in DESIGNS:
            entry=check_rows(oracle,w,p,record)
            entries.append(entry)
            print({k:v for k,v in entry.items() if k!="witnesses"},flush=True)
    raw=gzip.compress(record,mtime=0)
    (HERE/"incompatible-ranks.bin.gz").write_bytes(raw)
    r={"scope":"integer affine carrier + arbitrary phase/reversal/sign of one shared literal periodic raw-rank correction",
       "allowances":"all per-row integer carrier parameters, dictionary selection and shifts free; no implied bound on generative or compressed codebooks",
       "verification":command,"lanes":LANES,"exponents":list(EXPONENTS),
       "rows":[{"width":w,"per_projection_natural_binade":p} for w,p in DESIGNS],
       "record_format":"LE u32(width, lane, biased_input_exponent, positive_start) followed by width LE u32 outputs as read from fixed exact-c",
       "raw_file_sha256":sha(raw),"raw_uncompressed_sha256":sha(record),
       "synthetic_matcher_bruteforce_comparisons":n,
       "all_exact_c_calls":sum(e["exact_c_calls"] for e in entries),"results":entries,
       "seconds":round(monotonic()-start,3)}
    save("screen.json",r)


if __name__=="__main__":
    main()
