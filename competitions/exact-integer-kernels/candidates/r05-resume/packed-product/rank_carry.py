"""Choose exact tanh output-ordinal rows, with a small lossless carry digit."""
import argparse
import hashlib
import json
import os
import subprocess
import tempfile
from bisect import bisect_right
from collections import Counter
from pathlib import Path
from time import perf_counter

HERE = Path(__file__).resolve().parent
RT = HERE.parents[4] / ".runtime/eik-r01"
P50 = HERE.parents[1] / "r03-90m/analysis/public-champion-50.c"
LO,HI,Q = 0x40480000,0x40800000,1<<20
P50_SHA = "88617bb49e36a06cabd7d84ce6fe504ee337f8f41ad7c55bc72f696db94060c3"
EXACT_SHA = "3c18cfc155333a15fb5e3b8fffa041b793e5892f13f8b4b1c67d5424da0ca2df"
HEADER_SHA = "a87eb20f00a6261f17fdd575cb72bf5f19c78eca6515ac35e2c900a2269c56ca"


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def search(t, first, n):
    starts = [w-t[first] for w in t[first:first+n+1]]
    # The artificial domain endpoint may cut a plateau. Do not infer its
    # spacing from the clipped last gap when proposing the secant slope.
    last = n-1 if n>1 and first+n==len(t)-1 else n
    s = min(65535,(last*Q + starts[last]//2)//starts[last])
    if not 1 <= s <= 65535:
        return None
    # We may slide the product origin inside the first true output plateau.
    # The low word then deliberately wraps on the first few input words.
    miss = max(s*d-j*Q for j,d in enumerate(starts))
    slide = (miss+s-1)//s
    if not -Q < -s*slide <= 0 or not s*(starts[-1]-slide) <= n*Q < (1<<31):
        return None
    k = s.bit_length()-1
    quantum = 1<<k
    dg = []
    for j,start in enumerate(starts[:-1]):
        d = start-slide
        shortfall = j*Q-s*d
        z = (shortfall+quantum-1)>>k
        if not 0 <= shortfall < Q or z >= 16:
            return None
        # Independently validate transition's neighboring integer words
        # in product space, even when they land in two different quotients.
        a, b = (s*d-s) % Q, (s*d) % Q
        qa,qb = (s*d-s)//Q, (s*d)//Q
        assert qa == (j-1) and qb in ((j-1),j)
        assert ((Q-1-a)>>k) >= z
        if qb == j-1:
            assert ((Q-1-b)>>k) < z
        dg.append(z)
    # The final row-local rank never advances inside the current row.
    return s,k,slide,dg+[0]


def row_select(compare_dispatch):
    return ("    uint32_t g = (dispatch >> @INDEX_SHIFT@) +\n"
            "                 ((u & @INDEX_MASK@u) >= (dispatch & @INDEX_MASK@u));"
            if compare_dispatch else
            "    uint32_t g = (u + dispatch) >> @INDEX_SHIFT@;")


def expression(tmp,b,first_y,compare_dispatch):
    return (tmp.replace("@ROW_SELECT@",row_select(compare_dispatch))
            .replace("@INDEX_SHIFT@",str(b)).replace("@INDEX_MASK@",str((1<<b)-1))
            .replace("@OUTPUT_BASE@",f"0x{first_y:08x}"))


def build(t, first_y, compare_dispatch):
    n_out = len(t)-1
    table, digits, anchor = [(0,0)], [], []
    groups = Counter()
    slides = Counter()
    smin, smax = 1<<16, 0
    i = 0
    while i < n_out:
        for limit in (128,64,32,16,8,4,2,1):
            n=min(limit,n_out-i)
            spec=search(t,i,n)
            if spec is not None:
                break
        else:
            raise RuntimeError(f"rank {i} cannot be encoded")
        s,k,slide,d=spec
        assert slide < t[i+n]-t[i]
        slides[slide] += 1
        anchor.append(t[i]-LO)
        origin = anchor[-1]+slide
        assert 0 <= origin < 1<<23 and 0 <= i < 1<<16
        table.append(((k<<27)|origin,(i<<16)|s))
        digits.extend(d)
        groups[n]+=1
        smin, smax = min(smin,s),max(smax,s)
        i+=n
    assert len(digits)==n_out+len(anchor)
    pack = [sum(v<<(4*j) for j,v in enumerate(digits[i:i+8])) for i in range(0,len(digits),8)]

    for b in range(23,0,-1):
        span=1<<b
        disp=[]
        for w in range(0,HI-LO,span):
            g=bisect_right(anchor,w)-1
            h=min(w+span,HI-LO)
            last=bisect_right(anchor,h-1)-1
            if last>g+1:
                break
            if last==g:
                base,cut=g,0  # count translates the zero-based row
            else:
                base,cut=g+1,anchor[g+1]-w
            disp.append((base<<b)|cut)
        else:
            assert len(disp)==((HI-LO)+span-1)//span
            break
    else:
        raise RuntimeError("partition cannot be dispatched")

    for g,start in enumerate(anchor):
        # Verify selectors at both sides of every natural row boundary.
        for w in (start-1,start):
            if w<0:
                continue
            rec=disp[w>>b]
            assert (rec>>b)+((w&(span-1))>=(rec&(span-1))) == g+1-int(w<start)

    cuts=sum(bool(r&(span-1)) for r in disp)
    if not compare_dispatch:
        # For slot h, x=h*N+r, dispatch=(g0+1-h)*N-cut. Its
        # sole unsigned ADD catches the transition in the quotient.
        disp=[((((r>>b)+1-i)<<b) - (r&(span-1))) & 0xffffffff for i,r in enumerate(disp)]
        for g,start in enumerate(anchor):
            for w in (start-1,start):
                if 0 <= w < HI-LO:
                    assert ((w+disp[w>>b])&0xffffffff)>>b == g+1-int(w<start)

    def flat(name, data):
        return (f"static const uint32_t {name}[{len(data)}] = {{\n"
                + "\n".join("    "+",".join(f"0x{d:08x}u" for d in data[j:j+8])+","
                            for j in range(0,len(data),8)) + "\n};\n")

    arrays=(flat("rc_dispatch",disp)+flat("rc_digits",pack)
            +f"static const struct {{ uint32_t from, meta; }} rc_rows[{len(table)}] = {{\n"
            +"\n".join(f"    {{0x{a:08x}u,0x{b:08x}u}}," for a,b in table)+"\n};\n")
    tmp=(HERE/"rank-carry.in.c").read_text(encoding="ascii")
    out=HERE/("rank-carry-cmp.c" if compare_dispatch else "rank-carry.c")
    src=expression(tmp.replace("@TABLES@",arrays),b,first_y,compare_dispatch)
    out.write_bytes(src.encode("ascii"))
    sizes={"dispatch":4*len(disp),"rows":8*len(table),"digits":4*len(pack)}
    assert sum(sizes.values())<=64*1024
    return {
        "source":out.name,"sha256":sha(out),"source_bytes":out.stat().st_size,
        "domain_positive":[f"{LO:08x}",f"{HI-1:08x}"],"negative": "odd sign restoration",
        "output_first":first_y,"output_ranks":n_out,"miss_in_domain":False,
        "rows":len(anchor),"ranks_per_row_histogram":groups,
        "origin_slides_in_input_words":slides,"wrapped_words_positive":sum(k*v for k,v in slides.items()),
        "coarse_index_shift":b,"coarse_cells":len(disp),
        "coarse_cells_with_transition":cuts,
        "compare_dispatch":compare_dispatch,
        "digits_including_row_wraps":len(digits),"digit_max":max(digits),
        "s_minmax":[smin,smax],"table_bytes":sizes,
        "table_total":sum(sizes.values()),
    }


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--compare-dispatch",action="store_true")
    args=ap.parse_args()
    assert sha(P50)==P50_SHA and sha(RT/"template.c")==EXACT_SHA and sha(RT/"eik.h")==HEADER_SHA
    cc=os.environ.get("CC","gcc")
    flags=["-std=c11","-O2","-ffreestanding","-fno-builtin","-ftrapv"]
    hdr=RT/"eik.h"
    version=subprocess.check_output([cc,"--version"],text=True).splitlines()[0]
    scan_driver=HERE/"rank_carry_scan.c"
    verify_driver=HERE/"rank_carry_verify.c"
    with tempfile.TemporaryDirectory(dir=HERE,prefix="rank-work-") as name:
        tdir=Path(name)
        env=os.environ | {"TEMP":name,"TMP":name,"TMPDIR":name}

        def run(*args, capture=False, seconds=45):
            result=subprocess.run([str(a) for a in args],cwd=HERE,env=env,check=True,
                                  capture_output=capture,timeout=seconds)
            return result.stdout

        def build_obj(src, name, prefix=None, *more):
            ren=[f"-Deik_{x}={prefix}_{x}" for x in ("exp","tanh","sigmoid")] if prefix else []
            ob=tdir/name
            run(cc,*flags,"-include",hdr,*ren,*more,"-c",src,"-o",ob)
            return ob
        refa=build_obj(P50,"a.o","ref50a","-DEIK_SEL=0")
        scan=tdir/"rank-scan.exe"
        run(cc,*flags,scan_driver,refa,"-o",scan)
        raw=run(scan,capture=True)
        thresholds=[tuple(int(v,16) for v in line.split()) for line in raw.splitlines()]
        first=thresholds[0][1]
        assert thresholds[0][0]==LO and all(y==first+i for i,(w,y) in enumerate(thresholds))
        offsets=[w for w,y in thresholds]+[HI]
        assert all(a<b for a,b in zip(offsets,offsets[1:]))
        report=build(offsets,first,args.compare_dispatch)
        refb=build_obj(P50,"b.o","ref50b","-DEIK_SEL=1")
        ref=build_obj(RT/"template.c","exact.o","exact")
        probe=build_obj(HERE/report["source"],"probe.o",None,"-Wall","-Wextra","-Werror")
        verify=tdir/"rank-verify.exe"
        run(cc,*flags,"-Wall","-Wextra","-Werror",verify_driver,probe,refa,refb,ref,"-o",verify)
        start=perf_counter()
        checks=json.loads(run(verify,capture=True,seconds=120))
        checks["elapsed_exe_seconds"]=round(perf_counter()-start,3)
    assert checks["domain_words"]==2*(HI-LO) and checks["jumps"]==len(thresholds)-1
    report |= {
        "compiler":version,"flags":flags,"probe_verification":checks|{"differences":0},
        "references":{"exact_c":EXACT_SHA,"header":HEADER_SHA,"p50":P50_SHA},
        "drivers":{p.name:sha(p) for p in (scan_driver,verify_driver)},
        "thresholds_sha256_canonical_lf":hashlib.sha256(raw.replace(b"\r\n",b"\n")).hexdigest(),
        "scope":"natural complete interval; no official all-binary32 gate or score",
    }
    text=json.dumps(report,indent=2)+"\n"
    (HERE/report["source"]).with_suffix(".json").write_bytes(text.encode("ascii"))
    print(text,end="")


if __name__=="__main__":
    main()
