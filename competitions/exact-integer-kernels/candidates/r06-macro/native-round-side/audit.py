"""Independent rational-series replay, including adaptive-odd equivalence."""
from collections import Counter
from fractions import Fraction as F
import gzip
import json
import math
import struct

from common import HERE, FWD, t, SHA, hx, M, SIGN, LO, HI, SPANS, SELECT
from proof import P2, unword, word, proj, values, exponent


def positive_exp(z):
    assert 0<z<=8
    p=s=F(1)
    for j in range(1,81):
        p*=z/j
        s+=p
    extra=p*z/81/(1-z/82)
    return s,s+extra


def truth(z):
    x,y=positive_exp(z)
    return (((x-1)/(x+1),(y-1)/(y+1)),(x/(1+x),y/(1+y)),(1/(1+y),1/(1+x)))


def witness(chart,z,anchor,sg,vec):
    p=truth(unword(int(z,16)))
    i=0 if chart=="T" else 2
    a=unword(int(anchor,16))
    lo,hi=p[i]
    assert word(lo)==word(hi)==int(anchor,16)
    assert (a<lo) if sg>0 else (a>hi)
    assert [hx(word(l)) for l,h in p]==vec==[hx(word(h)) for l,h in p]
    assert [hx(proj(chart,word(lo),n,sg)[0]) for n in SELECT]==vec


def adaptive():
    counts=Counter()
    powers=0
    for ch,bmax in (("T",0x3f000000),("D",0x3e800000)):
        numbers={0,1,2,3,0x7fffff}
        for w in range(1,bmax//M+1):
            numbers.update(x for x in (w*M-1,w*M,w*M+1) if 0<=x<=bmax)
        for a in sorted(numbers):
            if a%M==0 and a and a>M:
                # True binade below powers uses only half the step above.
                assert unword(a+1)-unword(a)==2*(unword(a)-unword(a-1))
                powers+=1
            for d in (-1,1):
                if not 0<=a+d<=bmax:continue
                x=unword(a)
                dist=abs(unword(a+d)-x)
                real=x+d*dist/8
                assert word(real)==a and (real>x)==(d>0)
                spec=P2(max(exponent(real),-126)-23)
                assert spec==dist
                defect=(1-real)/2 if ch=="T" else real
                quantum=spec/(8 if ch=="T" else 4)
                saved=F(math.floor(defect/quantum)|1)*quantum
                center=x+d*dist/4
                q=(1-center)/2 if ch=="T" else center
                assert saved==q
                y0=values(ch,real)
                y1=(1-2*saved,1-saved,saved)
                assert list(map(word,y0))==list(map(word,y1))
                counts[ch]+=1
    return dict(counts),powers


def gz(fn,rec):
    z=(HERE/fn).read_bytes()
    assert SHA(z)==rec["gzip_sha256"]
    b=gzip.decompress(z)
    assert SHA(b)==rec["raw_sha256"]
    return b


def summarize_blocks(c):
    data=gz("full-spans-T-plus-minus.u32le.gz",c["raw_natural_triples"])
    k=0
    for ch,base,n in SPANS:
        s=c["complete_natural_tiles"][ch]
        assert (s["base_zword"],s["n"])==(hx(base),n)
        raw=data[k:k+n*12];k+=12*n
        assert SHA(raw)==s["raw_T_plus_minus_le_sha256"] and len(raw)==12*n
        rows=list(struct.iter_unpack("<3I",raw))
        i=0 if ch=="T" else 2
        repeats=sum(a[i]==b[i] for a,b in zip(rows,rows[1:]))
        assert repeats==s["equal_anchor_adjacent_pairs"]
        for n0,f in enumerate(SELECT):
            changes=sum(a[i]==b[i] and a[n0]!=b[n0] for a,b in zip(rows,rows[1:]))
            p=s["projection_counts"][f]
            assert changes==p.get("adjacent_equal_anchor_different_projection",0)
        for hit in s["first_collision_by_projected_fn"].values():
            vv=hit["packets"]
            assert vv[0]["anchor_direction"]==-vv[1]["anchor_direction"]
            for v in vv:
                j=int(v["z"],16)-base
                assert 0<=j<n and list(map(hx,rows[j]))==v["T_plus_minus"]
                witness(ch,v["z"],hit["anchor"],v["anchor_direction"],v["T_plus_minus"])
    assert k==len(data)==12*c["raw_natural_triples"]["rows"]
    return k//12


def replay_development(stats,cut):
    grid=t.HISTORY.read_bytes()
    meta=t.HISTORY.with_suffix("").with_suffix(".json").read_bytes()
    size=(HERE.parent/"footprint-budget/result.json").read_bytes()
    assert SHA(grid)==stats["grid_sha256"]==t.HASH["history"]
    assert SHA(meta)==stats["meta_sha256"] and json.loads(meta)["kit"]==stats["fixed_kit"]
    assert SHA(size)==stats["size_model_sha256"]
    old=t.history()
    trace=gz("direction-dev.jsonl.gz",stats["trace"])
    hist={n:Counter() for n in ("tanh","sigmoid+","sigmoid-")}
    sums={n:[[],[],[]] for n in hist}
    seen=set()
    for l in trace.splitlines():
        fn,inp,f,z,chart,a,need,g,y=json.loads(l)
        w=int(inp,16)
        zz=(w&(SIGN-1))+(M if fn=="tanh" else 0)
        e=fn if fn=="tanh" else fn+("-" if w&SIGN else "+")
        assert f=={"tanh":"tanh","sigmoid+":"plus","sigmoid-":"minus"}[e]
        assert LO<=zz<HI and z==hx(zz) and (fn,w) not in seen
        seen.add((fn,w))
        for ar in t.ARCH:
            want=old[ar,fn][w][0]
            assert hx(want&(SIGN-1) if fn=="tanh" else want)==y
        assert chart==("T" if zz<cut else "D")
        gy,k=proj(chart,int(a,16),f)
        assert hx(gy)==g and k==need
        if k:
            assert int(y,16) in [proj(chart,int(a,16),f,d)[0] for d in (-1,1)]
        else:
            assert g==y
        hist[e]["words"]+=1
        hist[e]["asks"]+=need
        hist[e]["bad_ordinary"]+=g!=y
        for i,p in enumerate(t.weight(w)):
            sums[e][i].append((p,p*need,p*(g!=y)))
    eligible={(f,w) for (ar,f),ws in old.items() if ar=="rv32im" for w in ws
              if LO<=(w&(SIGN-1))+(M if f=="tanh" else 0)<HI}
    assert seen==eligible and len(seen)==stats["trace"]["rows"]==stats["exact_c_and_history_common_word_checks"]
    for f,v in stats["requests_by_lane"].items():
        assert hist[f]==Counter(v["unweighted"])
        for i,terms in enumerate(sums[f]):
            mass,ask,chg=map(math.fsum,zip(*terms))
            for got,label in ((mass,"group_mass_of_domain"),(ask/mass,"within_domain_fraction_asking"),
                              (chg/mass,"within_domain_fraction_wrong_without_side")):
                assert abs(got-v[label][i])<1e-12
    return len(seen)


def main():
    st=t.stamp()
    proof=(HERE/"proof.json").read_bytes()
    p=json.loads(proof)
    ref=(HERE/"census.json").read_bytes()
    c=json.loads(ref)
    assert SHA(proof)==c["proof_sha256"]
    for f,h in (c["sources_sha256"]|p["source_sha256"]).items():
        assert SHA((HERE/f).read_bytes())==h
    assert SHA(FWD.read_bytes())==c["helper_sha256"]
    for f,h in (("template.c",c["fixed_exact_c"]),("eik.h",c["fixed_eik_h"])):
        assert SHA((t.RUNTIME/f).read_bytes())==h
    cut=int(p["cut_z_raw_first_D"],16)
    assert positive_exp(unword(cut-1))[1]<3<positive_exp(unword(cut))[0]
    m,powers=adaptive()
    n=summarize_blocks(c)
    stats=c["development_side_profile"]
    ndev=replay_development(stats,cut)
    for w,u in stats["z_ge_2_unique_anchor_wrong_naive_witness"].items():
        seq=[hx(word(l)) for l,h in truth(unword(int(u["z"],16)))]
        f={"tanh":"tanh","sigmoid+":"plus"}[w]
        assert u["actual"]==seq[SELECT.index(f)]!=u["ordinary"]
        assert int(u["z"],16)>=0x40000000
        g,ask=proj("D",int(u["anchor"],16),f)
        assert ask and hx(g)==u["ordinary"]
        witness("D",u["z"],u["anchor"],u["side"],seq)
    z=c["boundaries"]["chart_tag_collision"]
    for ch in ("T","D"):
        a=z[ch+"_chart"]
        assert (int(a["z"],16)<cut)==(ch=="T")
        witness(ch,a["z"],z["identical_anchor"],z["identical_side"],a["out"])
    assert z["T_chart"]["out"]!=z["D_chart"]["out"]
    r={"start":st,"end":t.stamp(),"driver_sha256":SHA((HERE/"audit.py").read_bytes()),
       "proof_sha256":SHA(proof),"census_sha256":SHA(ref),"natural_output_triplets_replayed":n,
       "development_words_and_weighted_request_counts_replayed":ndev,
       "rational_exp_witness_pairs":len(c["first_collision_by_graph"]),"correct_chart_cut":hx(cut),
       "native_quarter_cell_vs_adaptive_odd_audit":m,"asymmetric_power_of_two_cells_checked":powers,
       "d_chart_normal_cell_z_preimage_width_upper_in_units_2p_neg23":str(F(4,3)/(1-P2(-24))),
       "globally_above_z2_normal_D_single_anchor_has_at_most_one_raw_input":True}
    assert F(r["d_chart_normal_cell_z_preimage_width_upper_in_units_2p_neg23"])<2
    (HERE/"audit.json").write_bytes((json.dumps(r,indent=2)+"\n").encode("ascii"))
    print(json.dumps(r,indent=2))


if __name__=="__main__":
    main()
