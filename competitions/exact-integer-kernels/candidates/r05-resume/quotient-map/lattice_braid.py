"""Cross-five seed-free census: nonlinear coordinate yields address and lattice phase.

python -B lattice_braid.py                # whole binade census and two ISA traces
python -B lattice_braid.py --native-only  # no LLVM
python -B lattice_braid.py --keep-build   # retain raw ELF and IR as well

This is not an inverse-midpoint or exp feedback kernel. A low word evaluates
an integrated step slope. Its output-coordinate sum keeps input congruence in
its low eight bits. The downstream table/carry is given every advantage in
the census; none of those hypothetical hits is a full kernel return.
"""

import argparse
import ctypes as ct
import gzip
import json
import os
from pathlib import Path
import struct
import subprocess as sp
import sys
from tempfile import TemporaryDirectory

import numpy as np

from exp_leaf import Program, SYMBOLS, c_oracle
from quotient import (DLL, HEADER, HEADER_SHA, HERE, N, PARENT, PARENT_SHA, PTR,
                      TEMPLATE, TEMPLATE_SHA, gcc, ptr, sha)
from sig_rank import thumb_extend


NAMES = ("sig_pos", "sig_neg", "tanh_mag", "exp_pos", "exp_neg")
P = 8
RING = 2048
PHASEMASK = (1 << P)-1
MAX = (1 << 32)-1
U32 = 1 << 32
BASES = tuple(0xbf800000 if f in (1,4) else 0x3f800000 for f in range(5))
GRID = sorted({2048*i+j for i in range(4096) for j in (0, 2047, (977*i+503)&2047)})


def ramp(u):
    v = u >> 13
    return v*(u-((v+1)<<12))


def enc(u, v, a, terms):
    z = a*u
    for sign, s in terms:
        z = z+sign*((v>>s)<<P)
    return z


def fit(u, v, y):
    """Fixed 65-point finite calibration; independent of evaluation or confirm inputs."""
    trial = [()]
    for j in range(7,24):
        for s in (-1,1):
            trial.append(((s,j),))
            for k in range(j+1,24):
                for t in (-1,1):
                    trial.append(((s,j),(t,k)))
    du = np.diff(u)
    best = None
    fits = {}
    for terms in trial:
        part = enc(u,v,0,terms)
        slope = np.diff(y << P)-np.diff(part)
        middle = float(np.median(slope/du))
        nearest = int(round((middle-1)/2))*2+1
        for a in (nearest-4,nearest-2,nearest,nearest+2,nearest+4):
            if not 1<=a<=1023:
                continue
            z = part+a*u
            if z.min()<0 or z.max()>MAX or np.any(z[1:]<z[:-1]):
                continue
            e = y-(z>>P)
            cost = (int(np.abs(np.diff(e)).sum()),len(terms),int(e.max()-e.min()),a,terms)
            if best is None or cost<best:
                best = cost
            if not terms and ("control" not in fits or cost<fits["control"]):
                fits["control"] = cost
    assert best is not None and "control" in fits
    return best, fits["control"],len(trial)


def adjacent_bound(j, d):
    """Tight finite coverage for arbitrary bias[j]+bit(u), no charge for bit."""
    shift = int(d.min())
    pack = (j.astype(np.uint64)<<32)+(d-shift).astype(np.uint64)
    idx,num = np.unique(pack,return_counts=True)
    row = (idx>>32).astype(np.int64)
    join = (idx[1:]-idx[:-1]==1)&(row[1:]==row[:-1])
    totals = num.copy()
    totals[:-1] += num[1:]*join
    best = np.zeros(RING,np.int64)
    np.maximum.at(best,row,totals)
    occupancy = np.bincount(j,minlength=RING)
    no = np.flatnonzero(best<occupancy)
    witness = None
    if len(no):
        take = np.flatnonzero(j==no[0])
        local = d[take]
        lo,hi = int(take[local.argmin()]),int(take[local.argmax()])
        assert d[hi]-d[lo]>=2
        witness = [{"u":q,"d":int(d[q])} for q in (lo,hi)]
    return {"max_correct_words_free_bit":int(best.sum()),
            "used_addresses":int((occupancy>0).sum()),"complete_addresses":int(((best==occupancy)&(occupancy>0)).sum()),
            "largest_address":int(j.max()),"first_two_nonadjacent_residuals":witness}


def circular_bound(j,d):
    code = j.astype(np.int64)*RING+(d&(RING-1))
    hist = np.bincount(code,minlength=RING*RING).reshape(RING,RING)
    return int((hist+np.roll(hist,1,axis=1)).max(axis=1).sum())


def phase_bound(j,p,d):
    """Even give all high output bits free and ANY decoder on (address,phase)."""
    encoded = (((j.astype(np.uint32)<<P)+p.astype(np.uint32))<<11)+(d&(RING-1)).astype(np.uint32)
    labels,counts = np.unique(encoded,return_counts=True)
    keys = labels>>11
    cuts = np.r_[0,np.flatnonzero(keys[1:]!=keys[:-1])+1]
    groups = np.diff(np.r_[cuts,len(keys)])
    noc = np.flatnonzero(groups>1)
    witness = None
    if len(noc):
        row = cuts[noc[0]]
        a,b = (int(k) for k in labels[row:row+2])
        witness = [int(np.flatnonzero(encoded==c)[0]) for c in (a,b)]
    return {"max_correct_low11_words_arbitrary_decoder":int(np.maximum.reduceat(counts,cuts).sum()),
            "distinct_address_phase_keys":len(cuts),
            "conflicting_address_phase_keys":len(noc),"first_collision_offsets":witness}


def word_scan(u, z, y, addr_shift):
    # This removes one binade-wide constant Y(0); no per-bucket origin.
    b = z>>P
    phase = z&PHASEMASK
    base = b>>addr_shift
    fold = base ^ (phase>>5)  # cheap nonlinear braid; same key width, noncontiguous groups
    d = y-b
    report = {name:{"full_word":adjacent_bound(j,d),
                    "free_high_bits_max_correct_low11_free_bit":circular_bound(j,d)}
              for name,j in (("ordinal",base),("braid",fold))}
    # Joint-key decoder bound need only be measured once: knowing phase makes
    # the braid a permutation of the ordinal key, not an extra bit.
    phase_report = phase_bound(base,phase,d)
    witness = phase_report["first_collision_offsets"]
    if witness:
        a,c = witness
        assert base[a]==base[c] and phase[a]==phase[c] and fold[a]==fold[c] and (d[a]-d[c])%RING!=0
        phase_report["first_collision"] = [{"u":i,"addr":int(base[i]),"phase":int(phase[i]),"d_low11":int(d[i]%RING)}
                                           for i in (a,c)]
    report["joint_key"] = phase_report
    assert np.array_equal((z&PHASEMASK), (u*int((z[1]-z[0])&PHASEMASK))&PHASEMASK)
    return report


class BraidProgram(Program):
    def xorr(self,name,a,b):
        self.let(name,"and",a,b)
        self.ops[-1]=(name,"xor",a,b)
        return name

    def c(self):
        sym = {**SYMBOLS,"xor":"^"}

        def expr(v):
            return f"{v}u" if isinstance(v,int) else v

        out=[f"uint32_t {self.name}(uint32_t x)","{"]
        for name,op,a,b in self.ops:
            if op=="guard":
                out.append(f"    if ({a}) return {expr(b)};")
            else:
                out.append(f"    uint32_t {name} = {expr(a)} {sym[op]} {expr(b)};")
        return "\n".join(out+[f"    return {self.out};","}",""])


def program(lane,base,a,terms,h,pack):
    p=BraidProgram(lane+("_braid" if pack else "_carrier"))
    f=p.let
    f("u","sub","x",base)
    p.guard(f("outside","ugt","u",N-1),MAX)
    coord=f("lin","mul","u",a)
    if terms:
        f("v","lshr","u",13)
        f("v1","add","v",1)
        f("off","shl","v1",12)
        f("inner","sub","u","off")
        f("ramp","mul","inner","v")
        for i,(sign,k) in enumerate(terms):
            f(f"t{i}","lshr","ramp",k)
            f(f"p{i}","shl",f"t{i}",P)
            coord=f(f"z{i}","add" if sign>0 else "sub",coord,f"p{i}")
    if pack:
        f("address","lshr",coord,P+h)
        f("phase","and",coord,PHASEMASK)
        f("skew","lshr","phase",5)
        p.xorr("braid","address","skew")
        f("upper","shl","braid",P)
        coord=f("key","add","upper","phase")
    p.out=coord
    return p


def build_trace(arch,llvm,p,build):
    name,triple,cpu,features,run=arch
    tm=llvm.Target.from_triple(triple).create_target_machine(
        cpu=cpu,features=features,opt=2,reloc="static",codemodel="small")
    m=llvm.parse_assembly(p.ir())
    m.triple,m.data_layout=triple,str(tm.target_data)
    m.verify()
    pb=llvm.create_pass_builder(tm,llvm.create_pipeline_tuning_options(speed_level=2))
    pb.getModulePassManager().run(m,pb)
    obj,asm=tm.emit_object(m),tm.emit_assembly(m)
    (build/f"{p.name}-{name}.s").write_text(asm,encoding="ascii")
    (build/f"{p.name}-{name}.o").write_bytes(obj)
    return obj,run


def worker(args,build):
    assert sha(PARENT)==PARENT_SHA
    read=c_oracle(build,PARENT,"braid_ref")
    if not args.skip_exact:
        assert sha(TEMPLATE)==TEMPLATE_SHA and sha(HEADER)==HEADER_SHA
        exact=c_oracle(build,TEMPLATE,"braid_exact",exact=True)
    u=np.arange(N,dtype=np.int64)
    v=ramp(u)
    assert v.min()==0 and v.max()<U32
    cal=(np.arange(65)*(N-1))//64
    analyses={}
    recipes=[]
    yraw=np.empty(N,np.uint32)
    patch=bytearray()
    for i,(lane,base) in enumerate(zip(NAMES,BASES,strict=True)):
        read(i,base,N,ptr(yraw))
        assert (yraw[1:]>=yraw[:-1]).all()
        y=yraw.astype(np.int64)-int(yraw[0])
        best,ctrl,tries=fit(u[cal],v[cal],y[cal])
        objects={}
        for mode,case in (("nonlinear",best),("affine_control",ctrl)):
            tv,k,span,a,terms=case
            zz=enc(u,v,a,terms)
            assert zz.min()>=0 and zz.max()<=MAX
            assert np.array_equal(zz&PHASEMASK,(a*u)&PHASEMASK)
            h=max(3,(int(zz.max())>>P).bit_length()-11) # at most 11 address bits
            metrics=word_scan(u,zz,y,h)
            objects[mode]={"a":a,"terms":terms,"tv_on_calibration":tv,"calibration_span":span,
                           "adr_shift_after_q8":h,"in_range_carrier_max":int(zz.max()),
                           "max_addresses_cap":RING,"scan":metrics}
        lane_res={"raw_ascending_ranks_sha256_le":sha(yraw.astype("<u4").tobytes()),
                  "rank_ascending_bias":int(yraw[0]),"cell_shape_candidates":tries,**objects}
        fitparams=objects["nonlinear"]
        a,terms,h=(fitparams[k] for k in ("a","terms","adr_shift_after_q8"))
        extra=set(cal.tolist())
        for case in objects.values():
            extra.update(case["scan"]["joint_key"]["first_collision_offsets"] or ())
            for m in ("ordinal","braid"):
                extra.update(r["u"] for r in (case["scan"][m]["full_word"]["first_two_nonadjacent_residuals"] or []))
        if not args.skip_exact:
            rv=ct.c_uint32()
            for j in sorted(extra):
                exact(i,base+j,1,ct.byref(rv))
                assert rv.value==int(yraw[j]),(lane,j)
            lane_res["exact_c_points"]=len(extra)
        analyses[lane]=lane_res
        print(lane, a,terms,"non-linear braid:",
              fitparams["scan"]["braid"]["full_word"]["max_correct_words_free_bit"],
              fitparams["scan"]["joint_key"]["max_correct_low11_words_arbitrary_decoder"],
              file=sys.stderr,flush=True)
        # Record compact settings; recompute arrays later (not 5x host RAM).
        recipes.append((a,terms,h,sorted(extra)))
    cfuncs=[program(lane,base,a,terms,h,pack)
            for lane,base,(a,terms,h,_) in zip(NAMES,BASES,recipes,strict=True) for pack in (False,True)]
    candidate=build/"lattice-braid-probe.c"
    candidate.write_text("/* Diagnostic: carrier or packed address/phase, NOT a full function. */\n"+
                         "\n".join(p.c() for p in cfuncs),encoding="ascii",newline="\n")
    driver=build/"bulk.c"
    driver.write_text("\n".join(f"uint32_t {p.name}(uint32_t);" for p in cfuncs)+
        "\nvoid bulk(uint32_t f,uint32_t x,uint32_t n,uint32_t *out){\n"
        "  uint32_t (*const cases[])(uint32_t) = {"+",".join(p.name for p in cfuncs)+"};\n"
        "  for(uint32_t i=0;i<n;++i) out[i]=cases[f](x+i);\n}\n",encoding="ascii")
    dll=build/("braid"+DLL)
    gcc(build,"-ffreestanding","-fno-builtin","-ftrapv","-include","stdint.h",candidate,driver,"-o",dll)
    lib=ct.CDLL(str(dll))
    bulk=lib.bulk
    bulk.argtypes,bulk.restype=[ct.c_uint32,ct.c_uint32,ct.c_uint32,PTR],None
    result={"scope":"five monotone rank projections of the entire [1,2) magnitude binade",
            "runtime_weighted_score":None,"n_each":N,"table_contents":None,"seed":None,
            "calibration":"65 equally spaced input word offsets floor(i*(2^23-1)/64)",
            "cases":analyses,"c_probe_sha256":sha(candidate),"targets":{},
            "native_probe_all_words_mismatch":0,"oracle_sha256":PARENT_SHA,
            "gcc":sp.check_output([os.environ.get("CC","gcc"),"--version"],text=True).splitlines()[0],
            "trace_source":"same coordinate op list emitted as C11 and LLVM IR; trace actual ELF machine words (not official)",
            "report_formats":"uniform full-binade census; trace grid from public engineering subdivision not score inputs"}
    if not args.native_only:
        from trace import aggregate,image,llvm,rv32
        llvm.initialize_all_targets()
        llvm.initialize_all_asmprinters()
        result["llvm"]=llvm.llvm_version_info
        archs=(("rv32im","riscv32-unknown-elf","generic-rv32","+m,-c",rv32),
               ("thumbv6m","thumbv6m-none-eabi","cortex-m0plus","",thumb_extend()))
    for i,(lane,base,(a,terms,h,extra)) in enumerate(zip(NAMES,BASES,recipes,strict=True)):
        z=enc(u,v,a,terms)
        phase=z&PHASEMASK
        code=((((z>>(P+h))^(phase>>5))<<P)+phase)
        for mode,ref,name in ((0,z,"carrier"),(1,code,"braid")):
            index=2*i+mode
            bulk(index,base,N,ptr(yraw))
            assert np.array_equal(yraw,ref)
            if args.native_only:
                continue
            p=cfuncs[index]
            chosen=GRID+sorted(set(extra)-set(GRID))
            away=(0, base-1, base+N, base^0x80000000, MAX)
            result["targets"][p.name]={}
            for arch in archs:
                obj,run=build_trace(arch,llvm,p,build)
                ent,maps,sz,rel=image(obj,p.name)
                ins,misses=[],[]
                for j in chosen:
                    out,c=run(ent,maps,base+j)
                    assert out==int(ref[j])
                    ins.append((base+j,out,c))
                for x in away:
                    out,c=run(ent,maps,x)
                    assert out==MAX
                    misses.append((x,out,c))
                raw=b"".join(struct.pack("<III",*t) for t in ins+misses)
                result["targets"][p.name][arch[0]]={"sections":sz,"elf_sha256":sha(obj),
                    "in_domain":aggregate(ins[:len(GRID)]),"outside_dispatch":aggregate(misses),
                    "extra_directed_words":len(chosen)-len(GRID),"target_mismatches_vs_c":0,
                    "raw_offset":len(patch),"raw_size":len(raw),"trace_sha256":sha(raw)}
                patch.extend(raw)
    if not args.native_only:
        gz=gzip.compress(patch,mtime=0)
        (HERE/"lattice-braid-traces.bin.gz").write_bytes(gz)
        result["archive"]={"file":"lattice-braid-traces.bin.gz","gzip_sha256":sha(gz),"raw_sha256":sha(patch),
                           "format":"<III input, carrier_or_packed_key/status, retired>"}
    (HERE/"lattice-braid-probe.c").write_bytes(candidate.read_bytes())
    (HERE/"lattice-braid-receipt.json").write_text(json.dumps(result,indent=2)+"\n",encoding="ascii")


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--keep-build",action="store_true")
    p.add_argument("--native-only",action="store_true")
    p.add_argument("--skip-exact",action="store_true")
    p.add_argument("--worker",type=Path,help=argparse.SUPPRESS)
    args=p.parse_args()
    if args.worker:
        assert args.worker.resolve().parent==HERE
        worker(args,args.worker)
    elif args.keep_build:
        dest=HERE/"lattice-braid-build"
        dest.mkdir()
        sp.run([sys.executable,"-B",__file__,*sys.argv[1:],"--worker",str(dest)],check=True)
    else:
        with TemporaryDirectory(dir=HERE,prefix="lattice-braid-") as d:
            sp.run([sys.executable,"-B",__file__,*sys.argv[1:],"--worker",d],check=True)
