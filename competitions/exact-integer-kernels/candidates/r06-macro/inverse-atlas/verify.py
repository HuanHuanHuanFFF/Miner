"""Independent pinned exact-c comparison, and companion-target ELF replay."""
import argparse
from collections import Counter, defaultdict
import ctypes as C
import gzip
import hashlib
import importlib.util
import inspect
import json
import math
import os
from pathlib import Path
import struct
import subprocess
from tempfile import TemporaryDirectory
import time

from build_atlas import HERE, SIGN, XHI, XLO, tables, write_source
from census import f32, inverse_exact, word

ROOT = HERE.parents[4]
TRACK = HERE.parents[2]
RT = ROOT / ".runtime/eik-r01"
TRACE = HERE.parents[1] / "r05-resume/quotient-map/trace.py"
PINNED = {
    RT/"template.c": "3c18cfc155333a15fb5e3b8fffa041b793e5892f13f8b4b1c67d5424da0ca2df",
    RT/"eik.h": "a87eb20f00a6261f17fdd575cb72bf5f19c78eca6515ac35e2c900a2269c56ca",
    TRACE: "be1bf1d01bd7e237d477ed48516e8caa291603ba90c35a48792a13e781f71421",
}
FALLBACK = """\
uint32_t solve_atlas(uint32_t w, uint32_t is_t);
uint32_t atlas_exact_wrapper(uint32_t w, uint32_t is_t)
{
    uint32_t r = solve_atlas(w, is_t);
    if (r > 1u) return r;
    return is_t ? eik_tanh(w) : eik_sigmoid(w);
}
"""
ENDMISS = 0
AMBIGUOUS = 1
NAMES = ("sp", "sm", "tm")


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def native(build):
    env = os.environ | {k:str(build) for k in ("TMP","TEMP","TMPDIR")}
    cc = os.environ.get("CC","gcc")
    flags = [cc,"-std=c11","-O2","-pedantic-errors","-ftrapv","-static-libgcc","-ffreestanding","-fno-builtin",
             "-include",str(RT/"eik.h"),"-shared"]
    wrapper = build/"fallback.c"
    wrapper.write_text(FALLBACK, encoding="ascii")
    exe = build/"atlas.dll"
    subprocess.run([*flags,str(HERE/"atlas.c"),str(wrapper),str(RT/"template.c"),"-o",str(exe)],
                   cwd=HERE, env=env, check=True, timeout=40)
    lib = C.CDLL(str(exe))
    sigs = [("solve_atlas",2),("probe_cut",3),("atlas_exact_wrapper",2),("eik_tanh",1),("eik_sigmoid",1)]
    for n,l in sigs:
        fn = getattr(lib,n)
        fn.argtypes = (C.c_uint32,)*l
        fn.restype = C.c_uint32
    return lib


def raw_to_input(kind, x):
    if kind==1:
        return x|SIGN,0
    if kind==2:
        return x-(1<<23),1
    return x,0


def ref(lib, w, is_t):
    return lib.eik_tanh(w) if is_t else lib.eik_sigmoid(w)


def group(r):
    return "outside" if r==ENDMISS else ("exact_c_handoff" if r==AMBIGUOUS else "certified")


def events_from_census(lib, exact_cache):
    data = json.loads((HERE/"census-boundaries.json").read_text())
    comp = {}
    samples = defaultdict(Counter)
    witnesses = {}
    for nm,j,t in data:
        f = NAMES.index(nm)
        assert inverse_exact(nm,j)==t,(nm,hex(j),hex(t))
        for x in (t-1,t):
            w,f_t = raw_to_input(f,x)
            row=w,f_t
            if row not in exact_cache:
                exact_cache[row] = ref(lib,*row)
            z=exact_cache[row]
            # For sm, input magnitude increases as positive output decreases.
            side = (z<=j) if f==1 else (z>j)
            assert side == (x>=t), (f,hex(x),hex(j),hex(z),t)
            r = lib.probe_cut(x,j,f)
            if r != 3:  # some probes meet both sides of a physical bucket edge
                assert r == 2 or bool(r&1)==side,(f,hex(x),hex(j),r,side)
                typ = "cubic_handoff" if r==2 else ("cubic_certified" if r>=4 else "quadratic_certified")
                witnesses.setdefault((nm,typ), dict(y=hex(x),lower_output=hex(j),threshold=hex(t),mode=r,
                                                    actual_input=hex(w),exact_output=hex(z)))
                comp[x,j,f] = r
                samples[nm][typ] += 1
            else:
                samples[nm]["candidate_outside_bracket"] += 1
    return comp,dict(samples),witnesses


def handoff_mass():
    def mix(a,b):
        return sum(p*(math.erf(b/(s*math.sqrt(2)))-math.erf(a/(s*math.sqrt(2))))
                   for p,s in ((.8,3),(.2,1)))
    return {"typical_analytic_mixture":{"sig_both":mix(.25,8),"tanh_both":mix(.125,4)},
            "uniform_all_words": (XHI-XLO)/(1<<31),
            "wide_uniform_exponent_minus31_through7": 5/39,
            "hard": "unknown; no benchmark/confirm input used"}


def audit_envelope():
    """Check all padded bracket endpoint inverses, including binade seams."""
    brackets = tables()["bracket"][0]
    checked = []
    for k,nm in enumerate(NAMES):
        for b in range(8):
            i = (k*8+b)*2
            lo,hi = brackets[i:i+2]
            a,z = sorted(inverse_exact(nm,w) for w in (lo,hi-1))
            # Everything between the endpoint midpoints is monotone.
            ymin,ymax = map(float,f32([a-1,z]))
            assert max(.25,b)-1/1024 < ymin < ymax < (b+1)+1/1024
            # For every midpoint in this bracket, monotone logit gives
            # 0 < ln(n/d) < 8+1/1024 < 12*ln(2), so 0 <= exp_diff <= 12.
            assert 0 <= (151-(hi>>23)) <= (151-(lo>>23)) <= 36
            if (hi-1)>>23 == 126:
                m = 2*(((hi-1)&0x7fffff)|0x800000)+1
                assert (1<<13) <= (1<<25)-m < (1<<24)
            checked.append((nm,b,hex(lo),hex(hi),hex(a),hex(z)))
    for i in range(32):
        assert ((i*11)>>5)==i//3, i
    return checked


def masses_on_primary_grid(statuses):
    """No estimate depends on the census-selected threshold-adjacent cases."""
    def cum(x, s):
        return math.erf(x/(s*math.sqrt(2)))
    out = {}
    for k,nm in enumerate(NAMES):
        cnt = Counter()
        weighted = [0.,0.]
        already_bisected = k != 2  # sign-specific sigmoid, magnitude for tanh
        scale = .5 if k==2 else 1.
        stride = 1<<13
        for x in range(XLO,XHI,stride):
            states=[group(statuses[raw_to_input(k,x+i)]) for i in (0,4095,8191)]
            cnt.update(states)
            count=states.count("certified")
            a,b = f32([x,x+stride])*scale
            weight = sum(p*(cum(b,s)-cum(a,s)) for p,s in ((.8,3),(.2,1)))
            if already_bisected:
                weight *= .5
            weighted[0] += weight
            weighted[1] += weight*count/3
        out[nm] = dict(counts=cnt, typical_bracket_mass=weighted[0],
                       typical_certified_mass_grid_estimate=weighted[1])
    return out


def build_trace():
    sp = importlib.util.spec_from_file_location("prior_trace",TRACE)
    tr = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(tr)
    ex = inspect.getsource(tr.rv32)
    ex = ex.replace("def rv32(start, maps, word):","def rv32(start, maps, word, *args):")
    ex = ex.replace("    pc = start\n", "    r[11:11+len(args)] = args\n    pc = start\n")
    ex = ex.replace("range(1, 2001)","range(1, 25001)")
    ex = ex.replace("            w = mem.read((u + imm) & MASK, size)\n",
                    "            try: w = mem.read((u + imm) & MASK, size)\n"
                    "            except KeyError: raise ValueError((hex(pc),hex(i),hex(u),imm,[hex(q) for q in r]))\n")
    exec(ex,vars(tr))
    ex = inspect.getsource(tr.thumb)
    ex = ex.replace("def thumb(start, maps, word):","def thumb(start, maps, word, *args):")
    ex = ex.replace("    pc = start\n", "    r[1:1+len(args)] = args\n    pc = start\n")
    ex = ex.replace("range(1, 2001)","range(1, 25001)")
    ex = ex.replace("elif k == 11: r[rd] = add(a, b)","elif k == 11: add(a, b)")  # CMN
    m = "        elif h & 0xff00 == 0xb000:"
    assert ex.count(m)==1
    ex = ex.replace(m, """\
        elif h & 0xff00 == 0xb200:
            k = h >> 6 & 3
            bits = 8 if k & 1 else 16
            a = r[rs] & ((1 << bits)-1)
            r[rd] = signed(a,bits) & MASK if k < 2 else a
        elif h & 0xf000 == 0xc000:
            br, mask = h >> 8 & 7, h & 255
            ld = bool(h & 0x800)
            addr = r[br]
            for reg in range(8):
                if mask >> reg & 1:
                    if ld: r[reg] = mem.read(addr,4)
                    else: mem.write(addr,4,r[reg])
                    addr += 4
            if not ld or not (mask >> br & 1):
                r[br] = addr
""" + m)
    exec(ex,vars(tr))
    return tr


def stat(a):
    return dict(n=len(a), min=min(a), mean=sum(a)/len(a), max=max(a))


def targets(comp, full):
    import llvmlite.binding as llvm
    tr = build_trace()
    llvm.initialize_all_targets()
    llvm.initialize_all_asmprinters()
    result = {}
    for abi,triple,cpu,feat,run in (
        ("rv32im","riscv32-unknown-elf","generic-rv32","+m,-c",tr.rv32),
        ("m0plus","thumbv6m-none-eabi","cortex-m0plus","",tr.thumb),
    ):
        tm = llvm.Target.from_triple(triple).create_target_machine(
            cpu=cpu,features=feat,opt=2,reloc="static",codemodel="small")
        m = llvm.parse_assembly((HERE/"atlas.ll").read_text(encoding="ascii"))
        m.triple,m.data_layout=triple,str(tm.target_data)
        m.verify()
        pb=llvm.create_pass_builder(tm,llvm.create_pipeline_tuning_options(speed_level=2))
        pb.getModulePassManager().run(m,pb)
        o=tm.emit_object(m)
        assembly = HERE/f"atlas-{abi}.s"
        # Retain code, not textual duplicates of the static tables.
        text = tm.emit_assembly(m)
        assembly.write_text(text.split(".Llogs:",1)[0],encoding="ascii",newline="\n")
        cs = defaultdict(list)
        fs = defaultdict(list)
        comp_cases = []
        fcases = []
        s,mem,z,reloc = tr.image(o,entry_symbol="probe_cut")
        for args,exp in comp.items():
            try:
                r, retired = run(s,mem,*args)
            except Exception as err:
                raise RuntimeError((abi,"compare",*map(hex,args),hex(exp),
                                    [(hex(b),len(v)) for b,v in mem.items()])) from err
            assert r==exp, (abi,args,r,exp)
            cs["outside" if r==3 else ("cubic_handoff" if r==2 else
               ("cubic_certified" if r>=4 else "quadratic_certified"))].append(retired)
            comp_cases.append(struct.pack("<5I",*args,r,retired))
        s,mem,zz,_ = tr.image(o,entry_symbol="solve_atlas")
        assert zz==z
        for args, exp in full.items():
            try:
                r,retired=run(s,mem,*args)
            except Exception as err:
                raise RuntimeError((abi,"solve",*map(hex,args),hex(exp),
                                    [(hex(b),len(v)) for b,v in mem.items()])) from err
            assert r==exp,(abi,args,r,exp)
            fs[group(r)].append(retired)
            fcases.append(struct.pack("<4I",*args,r,retired))
        raw = b"".join(comp_cases+fcases)
        packed=HERE/f"trace-{abi}.bin.gz"
        packed.write_bytes(gzip.compress(raw,mtime=0))
        result[abi] = dict(
            code_and_tables=sum(z.values()), sections=z, relocs=reloc, elf_sha256=hashlib.sha256(o).hexdigest(),
            asm_sha256=sha(assembly),
            compare={k:stat(v) for k,v in cs.items()}, solve={k:stat(v) for k,v in fs.items()},
            raw_trace=dict(compressed=packed.name, counts=[len(comp_cases),len(fcases)],
              formats=["u32 raw,j,kind,status,retired","u32 input,selector,status_or_word,retired"],
              sha256=hashlib.sha256(raw).hexdigest(), compressed_sha256=sha(packed)))
    return {"llvm_version":list(llvm.llvm_version_info),
            "scope":"companion LLVM IR on dev grid; exact-c terminal cost is not measured in these objects",
            "targets":result}


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--native-only",action="store_true")
    a=ap.parse_args()
    start=time.monotonic()
    for p,v in PINNED.items():
        assert sha(p)==v,(p,sha(p))
    nbytes=write_source()
    envelope=audit_envelope()
    outside=[(x,i) for x in (0,1,SIGN,0x3e7fffff,0x41000000,0x3dffffff,0x40800000,
              0xbe7fffff,0xc1000000,0x407fffff,0x7f800000,0xff800000,0x7f800001,0xffffffff)
              for i in (0,1)]
    native_grid = set(outside)
    target_full = set(outside)
    boundaries = {}
    with TemporaryDirectory(dir=HERE,prefix="verify-") as b:
        lib=native(Path(b))
        ef={}
        comp,nper,witnesses=events_from_census(lib,ef)
        # Deterministic geometric input grid independent of evaluated inputs.
        for k in range(3):
            for x in range(XLO,XHI,1<<13):
                for i in (0,4095,8191):
                    row=raw_to_input(k,x+i)
                    native_grid.add(row)
                    if k==2: native_grid.add((row[0]|SIGN,1))
            for x in range(XLO,XHI,1<<19):
                for i in (0,262143,524287):
                    row=raw_to_input(k,x+i)
                    target_full.add(row)
                    if k==2: target_full.add((row[0]|SIGN,1))
            for x in range(XLO+(1<<23),XHI,1<<23):
                native_grid.update(raw_to_input(k,x+i) for i in range(-4,5))
        for k,w in witnesses.items():
            row=raw_to_input(NAMES.index(k[0]),int(w["y"],16))
            target_full.add(row)
        for row in ef:
            native_grid.add(row)
        outcomes={}
        nc=Counter()
        statuses={}
        for row in sorted(native_grid|target_full):
            r=lib.solve_atlas(*row)
            if row not in ef:
                ef[row]=ref(lib,*row)
            v=ef[row]
            kind=group(r)
            statuses[row]=r
            nc[kind]+=1
            native_result=r if r>1 else lib.atlas_exact_wrapper(*row)
            assert native_result==v,(row,r,v,native_result)
            if row in target_full or (kind=="exact_c_handoff" and kind not in boundaries):
                outcomes[row]=r
            if kind=="exact_c_handoff":
                boundaries.setdefault(kind,[*map(hex,row),hex(v)])
        cs={}
        # Trace all selected chart events at input T-1 and T, plus deliberately
        # distant and out-of-range pairs. The event sample is not a hit-rate grid.
        cs.update(comp)
        for k in range(3):
            for x in (XLO-1,XHI,0x7fc00100):
                cs[x,0x3f000000,k]=lib.probe_cut(x,0x3f000000,k)
            for x in range(XLO,XHI,1<<21):
                for n in (0.05,0.95):
                    y=float(f32(x)) // 1 + n
                    p=1/(1+math.exp(y))
                    val=(1-p,p,1-2*p)[k]
                    j=word(val)
                    a0=lib.probe_cut(x,j,k)
                    cs[x,j,k]=a0
        out=dict(status="PASS",pins={p.name:v for p,v in PINNED.items()}, atlas_c_sha256=sha(HERE/"atlas.c"),
                 atlas_ir_sha256=sha(HERE/"atlas.ll"), census_sha256=sha(HERE/"census-receipt.json"),
                 boundary_source_sha256=sha(HERE/"census-boundaries.json"),
                 table_bytes=nbytes, tested_input_words=len(ef),native_outcomes=nc,
                 boundary_comparisons=nper, domain_mass=handoff_mass(),
                 primary_grid=masses_on_primary_grid(statuses), bracket_envelope_witnesses=envelope,
                 witnesses={f"{k[0]}/{k[1]}":v for k,v in witnesses.items()},first=boundaries)
        # Release the DLL before removing its temporary directory on Windows.
        if os.name=="nt":
            import _ctypes
            _ctypes.FreeLibrary(lib._handle)
        del lib
    if not a.native_only:
        out["target_layouts"]=targets(dict(sorted(cs.items())),dict(sorted(outcomes.items())))
    out["wall_seconds"]=time.monotonic()-start
    name="verify-native.json" if a.native_only else "verify-receipt.json"
    text=json.dumps(out,indent=2)+"\n"
    (HERE/name).write_text(text,encoding="ascii")
    print(text,end="")


if __name__=="__main__":
    main()
