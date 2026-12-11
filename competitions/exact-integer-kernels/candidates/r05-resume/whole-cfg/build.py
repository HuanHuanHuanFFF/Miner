"""Produce the whole-CFG #50 derivative from a byte-pinned public source.

All transformations are checked edits in real functions, not new entry
predicates. --prune-only is the attribution control, not an alternate ABI.
"""
import argparse
import hashlib
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
PARENT = HERE.parents[1] / "r03-90m/analysis/public-champion-50.c"
PIN = "88617bb49e36a06cabd7d84ce6fe504ee337f8f41ad7c55bc72f696db94060c3"
MASK = (1 << 32) - 1

R_EXP = "inline static uint32_t eik_exp_r(uint32_t w)"
R_SIG = "inline static uint32_t eik_sigmoid_r(uint32_t w)"
R_TANH = "inline static uint32_t eik_tanh_r(uint32_t w)"
T_EXP = "static uint32_t t_eik_exp(uint32_t t_w)"
T_TANH = "static uint32_t t_eik_tanh(uint32_t t_w)"
T_SIG = "static uint32_t t_eik_sigmoid(uint32_t t_w)"
T_RES = "static uint32_t t_exp_res(uint32_t t_raw, uint32_t t_R, uint32_t t_Z)"


def sha(data):
    return hashlib.sha256(data).hexdigest()


def at(s, token):
    assert s.count(token) == 1, token
    return s.index(token)


def replace(s, old, new, count=1):
    assert s.count(old) == count, (old, s.count(old), count)
    return s.replace(old,new)


def brace_end(s, start):
    assert s[start] == "{"
    depth = 0
    for i in range(start,len(s)):
        depth+=(s[i]=="{")-(s[i]=="}")
        if not depth:
            return i+1
    raise ValueError("unbalanced braces")


def function(s, sig):
    start=at(s,sig+"\n{")
    return start,brace_end(s,start+len(sig)+1)


def edit(s, sig, func):
    a,b=function(s,sig)
    return s[:a]+func(s[a:b])+s[b:]


def erase_if(s, marker, new=""):
    i=at(s,marker)
    start=s.rfind("\n",0,i)+1
    b=s.index("{",i+len(marker))
    end=brace_end(s,b)
    assert s[end] == "\n"
    return s[:start]+new+s[end+1:]


def numbers(s):
    return [int(x.rstrip("uU"),0) for x in
            re.findall(r"-?(?:0x[0-9a-fA-F]+|\d+)[uU]?",s)]


def facts(src):
    sq={i*i%8 for i in range(8)}
    roots=[]
    r=0
    for b in range(1,33):
        rr=[v for v in (r,r+(1<<(b-1))) if (v*(2*v+1)-37)%(1<<b)==0]
        assert len(rr)==1
        r=rr[0]
        roots.append(r)
    assert not (0 <= r < 1<<31)
    assert all(i%8 not in sq for i in (5,13,21,29,53,61,77))

    hi=numbers(re.search(r"\bex8_r = \{\{(.*?)\},",src,re.S)[1])
    assert len(hi)==256 and all(i>=1<<31 for i in hi)
    ext=numbers(re.search(r"\bext_r = \{\{(.*?)\}\};",src,re.S)[1])
    assert len(ext)==835
    idx=set()
    for l,h,sh,bias in ((0xbe800001,0xbf800000,19,-0x17d0),
                        (0xbf800001,0xc0800000,17,-0x5fc0+32)):
        idx.update(33+4*(j+bias) for j in range(l>>sh,(h>>sh)+1))
    assert min(idx)>=0 and max(idx)+1<len(ext)
    kink=[i for i in sorted(idx) if ext[i+1]>=1<<31]
    assert kink and all((ext[i]>>16)&255 for i in kink)
    tanh_rows=[numbers(r) for r in re.findall(r"\{([^{}]+)\}",
        re.search(r"\btld_r\[156\] = \{(.*?)\n\};",src,re.S)[1])]
    assert len(tanh_rows)==156 and all(len(a)==4 for a in tanh_rows)
    nodiv=[]
    for i,(c0,c1,c2,c3) in enumerate(tanh_rows):
        if c1==0:
            # abs(mulhsx(c3,t)) <= abs(c3); each signed high multiply
            # subsequently halves the maximum absolute value, rounding up.
            b=(((abs(c2)+abs(c3)+1)//2)+1)//2
            assert b<c0 and c0+b<=MASK
            nodiv.append({"row":i,"base":c0,"abs_delta_bound":b})
    assert len(nodiv)==3
    return {"square_mod_8":sorted(sq),"odd_product_37_k_lifts":roots,
            "ex8_hi_count":len(hi),"ex8_hi_min":min(hi),
            "r_exp_kink_candidate_rows":len(idx),"r_exp_signed_F1_rows":kink,
            "r_tanh_zero_c1_rows":nodiv}


def prune(source):
    # Unsigned squares cannot be 5 modulo 8. The local u32 predicates have
    # no side effect, and all inputs, including NaNs, obey this residue proof.
    s=edit(source,T_RES,lambda f:erase_if(f,"if ((t_R * t_R) == 13u)"))
    s=edit(s,T_TANH,lambda f:erase_if(f,"if ((t_w * t_w) == 5u)"))
    s=edit(s,T_SIG,lambda f:erase_if(f,"if ((t_w * t_w) == 5u)"))

    def thumb_exp(f):
        a=f[at(f,"    if (t_Zc == 137u)\n"):at(f,"    if (t_Zc == 137u)\n")+45]
        assert a.startswith("    if (t_Zc == 137u)\n    {")
        # t_M == t_w, first assignment t_r = t_M. Every synthetic transfer
        # either tests a square or the dead w*(w>>1)==37 odd product.
        p=at(f,"    if (t_Zc == 137u)\n")
        b=brace_end(f,f.index("{",p))
        block=f[p:b]
        assert all(st in block for st in (
            "(t_r = t_M)", "(t_w * t_r) == 29u",
            "(t_w * t_w) == 53u", "(t_w * (t_M >> 1)) == 37u",
            "61u == (t_w * t_M)", "(t_w * t_M) == 77u",
            "new_var4 = 21u", "(t_w * t_M) == new_var4",
            "return (!((t_w << 9) != 0u)) ? (0u) : (new_var12 | 0x00400000u);"))
        assert f.index("  t_M = t_w;")<p
        f=f[:p]+"""    if (t_Zc == 137u)
    {
      return ((t_w << 9) == 0u) ? 0u : (t_w | 0x00400000u);
    }"""+f[b:]
        f=erase_if(f,"if (13u == (t_w * t_w))")
        assert "goto t_l342193;" not in f
        f=f[:at(f,"  t_l342193:\n")]+"}"
        return replace(f,"  t_top:\n","")
    s=edit(s,T_EXP,thumb_exp)

    s=edit(s,R_TANH,lambda f:erase_if(f,"if (V == 0u)"))
    s=edit(s,R_SIG,lambda f:erase_if(f,"if (((int32_t) T) >= 0)"))

    def rv_exp(f):
        # The only offset-base ingress to nmain_ has B==0, disproved by
        # the checked ext_r index intervals. The table pointer is then
        # &ex8_r on every execution of this block, so (signed)T is negative.
        f=erase_if(f,"if (B == 0u)")
        assert "goto nmain_;" not in f
        f=erase_if(f,"if (T == 0u)")
        f=replace(f,"      nmain_:\n","")
        old="      return (uint32_t) ((((uint64_t) cV) << 32) / ((((uint64_t) (T >> 31)) << 32) | (V < 16u)));"
        return replace(f,old,"      return cV - ((V < 16u) && (cV != 0u));")
    return edit(s,R_EXP,rv_exp)


def insert_before(s,sig,helper):
    a,_=function(s,sig)
    return s[:a]+helper+"\n"+s[a:]


def outline(s):
    # Incorporate the final add/sub into a shared four-register return
    # continuation, so branch callers don't carry a base across the call.
    cold_mt="""static uint32_t cfg_t_finish(uint32_t w, uint32_t V, uint32_t base, uint32_t mode)
{
    const struct t_mk *row = &t_rows;
    uint32_t shift;
    if (mode == 0u)
    {
        row = &t_rowt;
        shift = ((w << 1) >> 24) - 118u;
    }
    else if (mode == 1u)
        shift = (w >> 23) - 119u;
    else
        shift = 137u + (uint32_t)(((int32_t)w) >> 23);
    uint32_t delta = t_mt(row, V, w << 9, shift);
    return mode == 2u ? base - delta : base + delta;
}
"""
    a=at(s,"inline static uint32_t t_tr(uint32_t t_w, uint32_t t_V)\n")
    b=at(s,T_RES+"\n{")
    assert a<b and s[a:b].count("return t_mt(")==3
    s=s[:a]+cold_mt+s[b:]
    pairs=(
      ("(t_w - ((((t_w << 8) - t_Y) - 8u) >> 8)) + t_tr(t_w, (t_Y >> 4) | 0x18000008u)",
       "cfg_t_finish(t_w, (t_Y >> 4) | 0x18000008u, t_w - ((((t_w << 8) - t_Y) - 8u) >> 8), 0u)"),
      ("((((new_var7 - 6u) << new_var6) + (t_z >> 5)) - (-1u)) + t_tr(t_w, (t_z >> 4) + 0x6000001u)",
       "cfg_t_finish(t_w, (t_z >> 4) + 0x6000001u, (((new_var7 - 6u) << new_var6) + (t_z >> 5)) + 1u, 0u)"),
      ("t_hi + t_tr(t_w, (t_z >> 4) + 0xA000002u)",
       "cfg_t_finish(t_w, (t_z >> 4) + 0xA000002u, t_hi, 0u)"),
      ("t_hi + t_tr(t_w, t_V)", "cfg_t_finish(t_w, t_V, t_hi, 0u)"),
      ("((t_V >> 5) + 0x3E800001u) + t_sr(t_w, t_V)",
       "cfg_t_finish(t_w, t_V, (t_V >> 5) + 0x3E800001u, 1u)"),
      ("t_hi + t_sr(t_w, 0xFFF9E70u + (t_yy >> 6))",
       "cfg_t_finish(t_w, 0xFFF9E70u + (t_yy >> 6), t_hi, 1u)"),
      ("(0x3E7FFFFFu - (((t_Y << 1) + 129u) >> t_t)) - t_nr(t_w, 0x18000004u + (((t_Y << 1) + 129u) >> 5))",
       "cfg_t_finish(t_w, 0x18000004u + (((t_Y << 1) + 129u) >> 5), 0x3E7FFFFFu - (((t_Y << 1) + 129u) >> t_t), 2u)"),
      ("(new_var20 + 1u) + (~t_nr(t_w, 0x10FB5F98u - ((uint32_t) (((int32_t) t_yy) >> 6))))",
       "cfg_t_finish(t_w, 0x10FB5F98u - ((uint32_t) (((int32_t) t_yy) >> 6)), new_var20, 2u)"),
      ("t_hi - t_nr(t_w, t_V)", "cfg_t_finish(t_w, t_V, t_hi, 2u)"),
    )
    for i,(before,after) in enumerate(pairs):
        s=replace(s,before,after,2 if i in (4,8) else 1)
    assert not re.search(r"\bt_[tns]r\(",s)

    # Both wrappers already terminated the caller; keep their 3 words.
    # A shared function, not a new entry branch, determines the old shift.
    a=at(s,"inline static uint32_t t_pd_dec(")
    e=at(s,"static uint32_t cfg_t_finish(")
    s=s[:a]+"""static uint32_t cfg_t_pd(uint32_t w, uint32_t D, uint32_t base, uint32_t at_word)
{
    uint32_t e2 = 30u & ~((at_word ? w : base) >> 22);
    uint32_t D3 = 3u * D;
    return base + t_pd2(w, D3, (D3 * 0xA000u) << e2, e2);
}
"""+s[e:]
    s=replace(s,"t_pd_dec(t_w, (t_z << 2) - 2u, t_w - t_z)",
                "cfg_t_pd(t_w, (t_z << 2) - 2u, t_w - t_z, 0u)")
    s=replace(s,"t_pd_de2(t_w, ((4u * t_m) + 1u) - (2u * t_mu), new_var - 1u)",
                "cfg_t_pd(t_w, ((4u * t_m) + 1u) - (2u * t_mu), new_var - 1u, 1u)")

    # The actual late negative sigmoid region has single live-in t_w
    # after the proved-absent cross entries have gone.
    a,b=function(s,T_SIG)
    f=s[a:b]
    p=at(f,"  t_l724981:\n  {")
    st=p+len("  t_l724981:\n  ")
    e=brace_end(f,st)
    t=f[st:e]
    assert f.count("goto t_l724981;")==2
    assert not re.findall(r"\bgoto\s+\w+\s*;",t)
    decl="""    const struct t_dk1 *t_d1;
    const struct t_dk2 *t_d2;
    uint32_t t_ds, t_di, t_da, t_dg, t_dx, t_dk, t_k9;
    const uint8_t *t_dt, *new_var16;
"""
    helper="static uint32_t cfg_t_sig_deep(uint32_t t_w)\n{\n"+decl+t[2:]
    f=f[:p]+"  t_l724981:\n  return cfg_t_sig_deep(t_w);"+f[e:]
    s=s[:a]+helper+"\n"+f+s[b:]

    # RV tanh correction receives the origin word and provisional value,
    # not the cold row addresses, shift, or RNE intermediates.
    a,b=function(s,R_TANH)
    f=s[a:b]
    p=at(f,"  cellx_:\n")
    e=at(f,"  tws_:\n")
    ret=f[p+len("  cellx_:\n"):e]
    assert f.count("goto cellx_;")==1
    old="    a2 = w - (V >> 7);\n    k_ = V;\n    a1 = (a2 << 8) + 0x80000080u;\n    goto cellx_;"
    f=replace(f[:p]+f[e:],old,"    return cfg_r_tanh_hi(w, V);")
    helper="""static uint32_t cfg_r_tanh_hi(uint32_t w, uint32_t k_)
{
  uint32_t t = w << 1;
  uint32_t th_ = w << 14;
  uint32_t a2 = w - (k_ >> 7);
  uint32_t a1 = (a2 << 8) + 0x80000080u;
  uint32_t c0v_, e_;
  int32_t dx_;
"""+ret+"}\n"
    s=s[:a]+helper+f+s[b:]

    # RV exp slow small-exponent polynomial: four u32 words, no table
    # pointers. Original gate and exact calculations remain in order.
    a,b=function(s,R_EXP)
    f=s[a:b]
    p=at(f,"  s119x_:\n  {")
    x=p+len("  s119x_:\n  ")
    e=brace_end(f,x)
    assert f.count("goto s119x_;")==4
    h="static uint32_t cfg_r_exp_small(uint32_t cM, uint32_t cS, uint32_t cA, uint32_t ct)\n"+f[x:e]+"\n"
    f=f[:p]+"  s119x_:\n  return cfg_r_exp_small(cM, cS, cA, ct);"+f[e:]
    s=s[:a]+h+f+s[b:]

    # Preserve both ingress routes to the RV sigmoid's exact exponential
    # residual, but move shared cold arithmetic out of the public CFG.
    # After the sign-bit table lemma, pt_ has only the original ex8 base.
    a,b=function(s,R_SIG)
    f=s[a:b]
    t=at(f,"  tier_:\n  {")
    tc=at(f,"  core_:\n  {")
    fx=tc+len("  core_:\n  ")
    fe=brace_end(f,fx)
    cb=f[fx:fe]
    core="""static uint32_t cfg_r_sig_excore(uint32_t a1, uint32_t a2, uint32_t kn_,
                                 uint32_t u_, uint32_t T_)
{
    uint32_t a3;
    const uint8_t *pt_ = (const uint8_t *) &ex8_r;
    const uint8_t *cL_ = pt_ + (kn_ & 0x1FEu);
"""+cb[2:]+"\n"
    tier="""static uint32_t cfg_r_sig_tier(uint32_t w, uint32_t a1, uint32_t a2)
{
    const uint8_t *pt_ = (const uint8_t *) &ex8_r;
    uint32_t e = w >> 23;
    uint32_t f = w << 9;
    uint32_t kn = ((uint32_t) (((int32_t) (0xD1D57000u + ((uint32_t) mulhsu_r((int32_t) 0xD1D57000u, f)))) >> ((19u - e) & 31u))) | 1u;
    const uint8_t *cl = pt_ + (kn & 0x1FEu);
    uint32_t T = *((const uint32_t *) (cl + (kn & 0x1FEu)));
    uint32_t u = (kn * rd_r(pt_ + 1540)) + (f << ((e + 9u) & 31u));
    return cfg_r_sig_excore(a1, a2, kn, u, T);
}
"""
    old_tier=f[t:tc]
    assert "kn_ = kn;" in old_tier and "u_ = (kn * rd_r(pt_ + 1540))" in old_tier
    f=f[:t]+"  tier_:\n  return cfg_r_sig_tier(w, a1, a2);"+f[fe:]
    p=at(f,"  deep_:\n  {")
    old_start=p+len("  deep_:\n  ")
    old_end=brace_end(f,old_start)
    dep=f[old_start:old_end]
    dep=replace(dep,"goto half_;","return 0x3F000000u;")
    dep=replace(dep,"goto nan_;","return w | 0x00400000u;")
    q=at(dep,"    pt_ = (const uint8_t *) (&ex8_r);\n")
    r=at(dep,"    goto core_;\n")
    dep=dep[:q]+"    return cfg_r_sig_excore(a1, a2, k, u, T);\n"+dep[r+len("    goto core_;\n"):]
    assert set(re.findall(r"\bgoto (\w+);",dep))=={"dn_","dtier_"}
    deep="static uint32_t cfg_r_sig_deep(uint32_t w)\n{\n    uint32_t a1, a2;\n"+dep[2:]+"\n"
    f=f[:p]+"  deep_:\n  return cfg_r_sig_deep(w);"+f[old_end:]
    s=s[:a]+core+tier+deep+f+s[b:]
    return s


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--prune-only",action="store_true")
    args=ap.parse_args()
    data=PARENT.read_bytes()
    assert sha(data)==PIN
    src=data.decode("ascii").replace("\r\n","\n")
    proof=facts(src)
    dst=prune(src)
    if not args.prune_only:
        dst=outline(dst)
    assert dst[:58]==src[:58]  # preserve the existing default selector
    raw=dst.encode("ascii")
    assert len(raw)<262144
    (HERE/("prune.c" if args.prune_only else "entry.c")).write_bytes(raw)
    rec={"parent_sha256":PIN,"entry_sha256":sha(raw),"bytes":len(raw),
         "variant":"prune-only" if args.prune_only else "whole-cfg",
         "facts":proof,
         "new_platform_probes":False,"entry_tests_reordered":False}
    txt=json.dumps(rec,indent=2)+"\n"
    (HERE/("prune-build.json" if args.prune_only else "build.json")).write_bytes(txt.encode("ascii"))
    print({k:v for k,v in rec.items() if k!="facts"})


if __name__=="__main__":
    main()
