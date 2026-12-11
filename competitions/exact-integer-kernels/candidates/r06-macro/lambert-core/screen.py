"""Lambert term vetoes and complete-entry budgets, before choosing any C."""
from fractions import Fraction as F
import json
import math

from common import HERE,t,SHA,hx,S,LO,HI,contains

POINTS = (F(1,64), F(1,4), F(1,2), F(1), F(2), F(3),
          F(4)-F(1,1<<22), F(8)-F(1,1<<21))


def exponent(y):
    e = y.numerator.bit_length()-y.denominator.bit_length()
    return e-(y<F(2)**e)


def rne(y):
    if not y:
        return 0
    e = exponent(y)
    assert -126<=e<=127
    return ((126+e)<<23)+round(y*F(2)**(23-e))


def poly_step(a,x,y):
    z=[a*v for v in x]+[0]
    for j,v in enumerate(y):
        z[j+1]+=v
    while len(z)>1 and z[-1]==0:
        z.pop()
    return z


def polynomials(n):
    # E_n = continuant with the first denominator 1 removed; D_n includes it.
    D,E = [[1],[1]],[[0],[1]]
    for j in range(2,n+1):
        D.append(poly_step(2*j-1,D[-1],D[-2]))
        E.append(poly_step(2*j-1,E[-1],E[-2]))
    return E,D


def ev(c,z):
    ans=0
    for v in reversed(c):
        ans=ans*z+v
    return ans


def observations(u,n):
    E,D=polynomials(n)
    a=[u*ev(x,u*u)/ev(y,u*u) for x,y in zip(E,D)]
    for j in range(1,n):
        delta = u**(2*j+1)/(ev(D[j],u*u)*ev(D[j+1],u*u))
        assert a[j+1]-a[j]==(-1)**j*delta
        if j>=2:
            assert min(a[j-1:j+1])<=min(a[j:j+2])<max(a[j:j+2])<=max(a[j-1:j+1])
    return a


def tanh_independent_series(x):
    # Positive power series; there is no exp/log in this audit either.
    terms=[F(1),x]
    sums=terms.copy()
    for k in range(1,52):
        for j in (0,1):
            n=2*k+j
            terms[j] *= x*x/(n*(n-1))
            sums[j] += terms[j]
    for j in (0,1):
        assert x*x<F(104+j)*(103+j)
    up=[sums[j]+terms[j]*x*x/(F((104+j)*(103+j))-x*x) for j in (0,1)]
    return (sums[1]/up[0],up[1]/sums[0])


def project_iv(a,b,dbl):
    a,b=min(F(1),a),min(F(1),b)
    if dbl:
        a,b=2*a/(1+a*a),2*b/(1+b*b)
    return ((a,b),((1+a)/2,(1+b)/2),((1-b)/2,(1-a)/2))


def term_evidence(z):
    truth = project_iv(*tanh_independent_series(z),False)
    hits=[rne(l) for l,h in truth]
    assert all(rne(h)==w for (l,h),w in zip(truth,hits))
    r={"z":str(z),"raw_tanh":hx(rne(z)),"raw_positive_sigmoid":hx(rne(2*z)),
       "certified_output_words_tanh_sigmoidpos_sigmoidneg":list(map(hx,hits))}
    for label,dbl in (("direct",0),("single_double",1)):
        u=z/(1+dbl)
        a=observations(u,20)
        out=[None]*3
        previous=[None]*3
        for j in range(2,len(a)):
            iv = project_iv(*sorted(a[j-1:j+1]),dbl)
            for k,(l,h) in enumerate(iv):
                l0,l1=rne(l),rne(h)
                # Both independent truth enclosure endpoints are inside the
                # Lambert enclosure, not merely at the same rounded rank.
                assert l <= truth[k][0] <= truth[k][1] <= h
                if out[k] is None and l0==l1:
                    assert hits[k]==l0 and previous[k] is not None
                    out[k]={"min_max_depth_of_adjacent_pair":j,
                            "one_term_less_rne_endpoints":previous[k],
                            "certified_word":hx(l0),"accepted_width":str(h-l)}
                elif out[k] is None:
                    previous[k]=[hx(l0),hx(l1)]
        assert all(out)
        r[label]=out
    return r


def geometry():
    e,d = polynomials(9)
    de = ev(d[9],F(4))
    delta = F(2)**17/(de*ev(d[8],F(4)))
    rmax = F(193,200) # 0.965, leaves finite rational clearance
    assert 2*ev(e[9],F(4))/de+delta<rmax
    # For u<=2 the raw adjacent gap is increasing; gap/u is
    # non-decreasing. T_8(u) >= T_2(u) >= 3u/7.
    # Relative deficit derivative <= 2/(1-rmax)+1. D decreases.
    dec = (2/(1-rmax)+1)*delta
    ren = {"tanh_relative":F(7,6)*delta,
           "sigmoid_plus_absolute":delta,
           "sigmoid_minus_relative":dec/(1-dec)}
    assert all(x<F(1,1<<25) for x in ren.values())
    od = {}
    a,b = project_iv(*tanh_independent_series(F(1,64)),False)[0]
    assert exponent(a)==exponent(b)==-7
    for top in (4,8):
        lo,hi=project_iv(*tanh_independent_series(F(top)),False)[2]
        ee = exponent(lo)
        assert exponent(hi)==ee
        qk = max(26,26+7,25-ee)
        od[str(top)]={"lower_true_negative_sigmoid_exponent":ee,
                      "uniform_literal_deficit_odd_Q":qk,
                      "literal_unsigned_bits_near_lower_z":qk-1}
    # Change variable to V=(z/4)^2, so u^2=4V; same fixed scale
    # for both continuants. At V=1 the two real sums are < 1.
    sig = 4*d[9][0]
    coef={}
    for name,c in (("E",e[9]),("D",d[9])):
        v=[F(x*4**i,sig) for i,x in enumerate(c)]
        q=[round(S*x) for x in v]
        assert sum(q)<(S//2 if name=="E" else S)
        er=F(3*len(c)-2,2)+sum(j*a for j,a in enumerate(v))
        coef[name]={"real":list(map(str,v)),"Q32":q,"max_horner_error_ticks":str(er)}
    u=POINTS[-2]/2
    exact=u*ev(e[9],u*u)/ev(d[9],u*u)
    return {"raw_adjacent_width_half_z_at_2":str(delta),
            "strict_less_than_half_binade_ulp_width_on_exact_grid":{k:str(v) for k,v in ren.items()},
            "width_scope":"continuous [2^-6,4] exact adjacent pair width, not global midpoint agreement",
            "uniform_deficit_storage":od,
            "edge_exact_T9_reduced_N_D_bits":[exact.numerator.bit_length(),exact.denominator.bit_length()],
            "fixed_core_layout":{"max_degree":9,"input_V":"v^2, v=z/4, exact input Q32",
                    "E9_integer_continuant_coefficients":e[9],"D9_integer_continuant_coefficients":d[9],
                    "normalization":sig,"Q32_polynomials":coef,
                    "cost_gift":"just one convergent and no doubling, quotient, certification, output or fallback"}}


def history():
    m=t.HISTORY.with_suffix("").with_suffix(".json").read_bytes()
    meta=json.loads(m)
    assert meta["scope"]=="custom diagnostic only; no score corpus, hard or seed; optimistic score proxy hard 1, size 0"
    return t.history(), {"kit":meta["kit"],"archive_meta_sha256":SHA(m),"history":t.HASH["history"],
                         "public50_source":t.HASH["#50"],"seed":None,
                         "grid_repo_commit":"c7c132f4513e9b87575578536242d787c9d26813"}


def baseline():
    p=(HERE.parent/"footprint-budget/result.json").read_bytes()
    return json.loads(p)["base_total_linked_bytes"],SHA(p)


def size_factor(base,size):
    return math.prod((1+size[a]/65536)/(1+base[a]/65536) for a in base)**.25


def proxy(sums,c,dispatch):
    log=0.0
    for k,(old,mass,out,bmass) in sums.items():
        for w,a,b,d,e in zip((.55,.30,.05),old,mass,out,bmass):
            log+=w*math.log((c*b+d+dispatch*e)/a)
    return math.exp(log/6)


def budgets(old,base):
    r={}
    for desc,extended in (("z_below_4",False),("z_below_8",True)):
        sums={}
        for (a,f),d in old.items():
            oldsum,imass,osum,omass = [([0.]*3) for _ in range(4)]
            for w,(_,cost) in d.items():
                inside=contains(f,w,extended)
                for i,p in enumerate(t.weight(w)):
                    oldsum[i]+=p*cost
                    if inside:imass[i]+=p
                    else:osum[i]+=p*cost;omass[i]+=p
            sums[a+"/"+f]=(oldsum,imass,osum,omass)
        z={}
        for b,disp in ((0,0),(4096,0),(8192,0),(8192,2)):
            sf=size_factor(base,{a:b for a in base})
            l,h=0.,100.
            for j in range(45):
                q=(l+h)/2
                if sf*proxy(sums,q,disp)<=.90:l=q
                else:h=q
            z[f"{b}B_outside_extra_{disp}"]={"common_full_hit_budget":l,"full_replace_size_factor":sf,
                    "all_in_domain_instructions_30_proxy":sf*proxy(sums,30,disp)}
        r[desc]={"full_hit_uniform_trial":z,
                 "per_target_function_in_domain_mass_Typical_Wide_Uniform":{k:v[1] for k,v in sums.items()}}
    return r


def main():
    ts=t.stamp()
    cin=[term_evidence(z) for z in POINTS]
    geom=geometry()
    old,meta=history()
    base,bsha=baseline()
    sc=budgets(old,base)
    info={"start":ts,"end":t.stamp(),"case_population":"predeclared dyadic points only, no scorer or Hard",
          "sources_sha256":{f:SHA((HERE/f).read_bytes()) for f in ("common.py","screen.py")},
          "term_order":"tanh_mag, sigmoid+, sigmoid-; max depth counts the first odd denominator 1",
          "finite_convergence_receipts":cin,"core_geometry":geom,"fixed_budget":sc,
          "budget_scope":"exp/Hard/tail held; benefits in domain on every input, no fallback; "
                "new bytes mean full replacement, not additional bytes or official S",
          "footprint_budget_sha256":bsha,"base_linked_bytes":base,"developer_grid":meta}
    (HERE/"screen.json").write_bytes((json.dumps(info,indent=2)+"\n").encode("ascii"))
    for k,x in sc.items():
        print(k,{n:round(v["common_full_hit_budget"],3) for n,v in x["full_hit_uniform_trial"].items()})
    print("edge terms",[(n,[v["min_max_depth_of_adjacent_pair"] for v in q[n]]) for q in cin[-2:]
                       for n in ("direct","single_double")])
    print(geom)


if __name__=="__main__":
    main()
