"""No new midpoint leaf: test transport of rounding bits from a rounded word.

python -B phase_transport.py

Gives exact sigmoid(-x) for free, plus the output interval of each real
transform for free. Tests residue of x braided with this *output bitword*.
All comparisons across the full input binade are exact finite counts.
"""

import ctypes as ct
import json
from pathlib import Path
import subprocess as sp
import sys
from tempfile import TemporaryDirectory

import numpy as np

from exp_leaf import c_oracle
from quotient import (HERE, DLL, HEADER, HEADER_SHA, N, PARENT, PARENT_SHA, PTR,
                      TEMPLATE, TEMPLATE_SHA, gcc, ptr, sha)


S = 0x3f800000
M = 0xbf800000
MODS = ("latent_lo11","braid_lo11","braid_coarse11","mixed11","mixed19_free_decoder","exact_latent_only_free")
LANES = (("sigmoid+", 0,S,0),("tanh(x/2)",2,0x3f000000,0),("exp+",3,S,0),("exp-",4,M,0x7f800000))


def keys(x,z):
    # 11-bit schemes share the same density; 19-bit and exact-latent tests
    # are knowingly generous controls, not proposed arrays.
    a=z&2047
    h=(z >> 11) ^ z
    mixed=(h^(x*0x9e3779b1))&2047
    return {
        "latent_lo11":a,
        "braid_lo11":(x ^ a)&2047,
        "braid_coarse11":(h ^ (x>>12))&2047,
        "mixed11":mixed,
        "mixed19_free_decoder":(mixed<<8)|(x&255),
        "exact_latent_only_free":z,
    }


def tally(key, corrections, nbits, incl):
    if not incl.any():
        return {"ambiguous":0,"max_correct_among_ambiguous":0,
                "keys":0,"conflicting_keys":0,"first_conflict":None}
    data = (key[incl].astype(np.uint64)<<nbits)+corrections[incl].astype(np.uint64)
    code,n = np.unique(data,return_counts=True)
    kk=code>>nbits
    cuts=np.r_[0,np.flatnonzero(np.diff(kk))+1]
    nc=np.diff(np.r_[cuts,len(code)])
    bad=np.flatnonzero(nc>1)
    proof=None
    if len(bad):
        i=int(cuts[bad[0]])
        q=int(kk[i])
        proof=[]
        for t in code[i:i+2]:
            d=int(t)&((1<<nbits)-1)
            j=int(np.flatnonzero(incl & (key==q) & (corrections==d))[0])
            proof.append({"u":j,"key":q,"correction":d})
    return {"ambiguous":int(len(data)), "max_correct_among_ambiguous":int(np.maximum.reduceat(n,cuts).sum()),
            "keys":len(cuts), "conflicting_keys":len(bad), "first_conflict":proof}


def worker(build):
    assert sha(PARENT)==PARENT_SHA
    read=c_oracle(build,PARENT,"trans_ref")
    z=np.empty(N,np.uint32)
    read(1,M,N,ptr(z))
    np.subtract(np.uint32(S),z,out=z)
    # Verify latent and both neighbors are normal, with the audited exponents.
    assert int(z.min())-1>=0x3d800000 and int(z.max())+1<0x3e800000+0x800000
    assert int(z.min())-1>= (123<<23) and int(z.max())+1< (126<<23)
    # c_oracle's class 1 uses the constant 0x3f800000 to reverse the rank.
    library=build/("transport"+DLL)
    gcc(build,"-ftrapv",HERE/"phase_transport_host.c","-o",library)
    calc=ct.CDLL(str(library)).transport
    calc.argtypes,calc.restype=[ct.c_uint32,ct.c_uint32,PTR,PTR,PTR],None
    x=np.arange(N,dtype=np.uint32)
    ks=keys(x,z)
    assert tuple(ks)==MODS
    lo,hi,ref=(np.empty(N,np.uint32) for _ in range(3))
    active=np.zeros(N,np.bool_)
    bundle=np.zeros(N,np.uint32)
    result={"scope":"latent rounded sigmoid(-x) GIVEN; 1<=x<2; compare open RNE observation cell",
             "phase_transfers":"sigmoid(+x), tanh(x/2), exp(+x), exp(-x); exact-input coupling",
             "n_each":N,"seed":None,"no_target_implementation":True,
             "parent_sha256":PARENT_SHA,"latent_sha256_le":sha(z.astype("<u4").tobytes()),"cases":{}}
    w=set()
    for i,(lane,k,base,reverse) in enumerate(LANES):
        calc(i,N,ptr(z),ptr(lo),ptr(hi))
        read(k,base,N,ptr(ref))
        if reverse:
            np.subtract(np.uint32(reverse),ref,out=ref)
        assert ((lo<=ref)&(ref<=hi)).all(), lane
        d=ref-lo
        mask=lo!=hi
        wgap=hi-lo
        assert wgap.max()<=15
        entry={"unique_from_rounded_latent_only":int(N-mask.sum()),
               "conditional_unresolved":int(mask.sum()),
               "possible_word_count_histogram":list(map(int,np.bincount(wgap+1))),
               "actual_ref_sha256_le":sha(ref.astype("<u4").tobytes()),"key_counts":{}}
        for n,kk in ks.items():
            r=tally(kk,d,4,mask)
            for point in r["first_conflict"] or ():
                j=point["u"]
                point.update({"latent":f"0x{z[j]:08x}","input_pos":f"0x{S+j:08x}",
                              "ref":f"0x{ref[j]:08x}","lo":f"0x{lo[j]:08x}","hi":f"0x{hi[j]:08x}"})
                w.add(j)
            entry["key_counts"][n]=r
        bundle |= d<<(4*i)
        active |= mask
        result["cases"][lane]=entry
        print(lane, "ambiguous",entry["conditional_unresolved"],"best among them for mixed11",
              entry["key_counts"]["mixed11"]["max_correct_among_ambiguous"],file=sys.stderr,flush=True)
    result["literal_joint_4offset_transport"]={
        "n_at_least_one_ambiguous":int(active.sum()),
        "note":"decoder returns the four offsets literally (0 included when a lane is unambiguous); does not bound a decoder that masks inactive lanes",
        "key_counts":{n:tally(kk,bundle,16,active) for n,kk in ks.items()}}
    # No-loss tag on this binade. A latent plateau is a contiguous interval
    # (the exact rounded mapping is monotone); both visits differ in parity.
    assert (z[1:]<=z[:-1]).all() and int(z.max()) < (1<<31)
    same=z[1:]==z[:-1]
    assert not (same[1:]&same[:-1]).any()
    collisions=same & (bundle[1:]!=bundle[:-1])
    first=int(np.flatnonzero(collisions)[0])
    w.update((first,first+1))
    tag=(z<<1)|(x&1)
    assert np.all(tag[1:]!=tag[:-1])
    result["lossless_full_tag"]={
        "formula":"(exact sigmoid(-x) bitword << 1) | (input_word & 1)",
        "distinct_tags":N,"latent_two_word_plateaus":int(same.sum()),
        "latent_two_word_plateaus_with_distinct_target_tuple":int(collisions.sum()),
        "first_lost_without_input_bit":[{"u":i,"latent":f"0x{z[i]:08x}","target_correction_tuple":int(bundle[i])}
                                         for i in (first,first+1)],
        "note":"injective only in measured domain; no efficient decoder or way of generating latent assumed",
    }
    for case in result["literal_joint_4offset_transport"]["key_counts"].values():
        w.update(t["u"] for t in (case["first_conflict"] or ()))
    # All key witnesses plus fixed geometric checkpoints are independently audited.
    w.update((N-1)*j//128 for j in range(129))
    assert sha(TEMPLATE)==TEMPLATE_SHA and sha(HEADER)==HEADER_SHA
    audit=c_oracle(build,TEMPLATE,"trans_exact",exact=True)
    a,b=ct.c_uint32(),ct.c_uint32()
    for k,base in [(1,M),*((k,base) for _,k,base,_ in LANES)]:
        for j in sorted(w):
            read(k,base+j,1,ct.byref(a))
            audit(k,base+j,1,ct.byref(b))
            assert a.value==b.value,(k,base,j)
    result["independent_exact_c"]={"word_lane_pairs":5*len(w),"disagreement":0,"sha256":TEMPLATE_SHA}
    (HERE/"phase-transport-receipt.json").write_text(json.dumps(result,indent=2)+"\n",encoding="ascii")


if __name__=="__main__":
    if len(sys.argv)==2:
        b=Path(sys.argv[1]).resolve()
        assert b.parent==HERE
        worker(b)
    else:
        assert len(sys.argv)==1
        with TemporaryDirectory(dir=HERE,prefix="phase-transport-") as b:
            sp.run([sys.executable,"-B",__file__,b],check=True)
