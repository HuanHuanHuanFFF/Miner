"""Compress Thumb exp's hot range metadata; preserve integer rounding state."""

import argparse
import hashlib
import json
from pathlib import Path
import re

HERE=Path(__file__).resolve().parent
BASE=HERE.parent/"whole-cfg/prune.c"
PIN="3eff49e9588d1e292c3d424865e9972bbeceb07a2300088da556fd4dee4a3d0b"


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def once(t,k,v):
    assert t.count(k)==1,k
    return t.replace(k,v)


def make(parent, expected=PIN):
    assert sha(parent)==expected
    src=parent.decode("ascii")
    start=src.index("struct t_xr{")
    end=src.index("inline static uint32_t t_exp_tail(",start)
    text=src[start:end]
    rx=(r"\{(\d+)u,\(const uint8_t \*\)&t_eps\[0\]\.t_aux,"
        r"(\d+)u,(\d+)u,(\d+)u,(\d+)u,0u,0u\}")
    rows=[tuple(map(int,m)) for m in re.findall(rx,text)]
    assert len(rows)==12 and text.count("{")==14
    report=[]
    for e,(c,m,k,bn,bp) in enumerate(rows):
        assert m==(-(512<<e)&0xffffffff) and k==1317922824
        assert bn%32==bp%32==9
        report.append({"row":e,"C":c,"original_times_word":m,"K":k,
                       "negative_bias":bn,"positive_bias":bp,
                       "constant_T_address":True,"rotate":9})
    new="struct r05_x2 {uint32_t c,b;};\n"
    for sign,pos in (("neg",3),("pos",4)):
        new+=f"static const struct r05_x2 r05_x_{sign}[12]={{\n"
        new+="".join(f"    {{{r[0]}u,{r[pos]}u}},\n" for r in rows)+"};\n"
    src=src[:start]+new+src[end:]
    old="static uint32_t t_eik_exp(uint32_t t_w)\n"
    src=once(src,old,(HERE/"kernels.c.inc").read_text(encoding="ascii")+"\n"+old)
    f=src.index(old)
    e=src.index("static const struct t_ep t_srow[56]",f)
    beg,leaf,end=src[:f],src[f:e],src[e:]
    for sign,label,prev in (("neg","t_xn","t_rp = &t_xrow[t_s];"),
                            ("pos","t_xp","t_rq = &t_xrow[t_s];")):
        at=leaf.index(prev)
        left=leaf.rfind("  if ((t_s < 12u)",0,at)
        right=leaf.index(label+":",at)
        assert left>=0
        # The original target label is reachable from the deep-range code,
        # but it must not be entered by fallthrough on an ordinary miss.
        leaf=(leaf[:left]+"  if (t_s < 12u) return r05_short_exp_"+sign+
              "(t_w,t_s);\n  if (0) { /* jump-only deep-range continuation */\n    "+leaf[right:])
        assert len(re.findall(r"\bgoto "+label+r";",leaf))==1
    old_vars=("t_rp","t_rq","new_var","new_var15")
    for v in old_vars:
        line=f"  const struct t_xr *{v};\n"
        leaf=once(leaf,line,"")
        assert not re.search(r"\b"+v+r"\b",leaf),v
    assert "t_xrow" not in leaf and "goto t_xa" not in leaf and "goto t_xd" not in leaf
    encoded=(beg+leaf+end).encode("ascii")
    return encoded,{"original_rows_bytes_per_32bit_target":384,
                    "two_short_tables_bytes":192,"invariants":report}


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("out",type=Path)
    ap.add_argument("receipt",type=Path)
    ap.add_argument("--base",type=Path)
    ap.add_argument("--base-sha256")
    args=ap.parse_args()
    assert (args.base is None)==(args.base_sha256 is None)
    actual_base,expected=(BASE,PIN) if args.base is None else (args.base,args.base_sha256)
    raw,info=make(actual_base.read_bytes(),expected)
    args.out.write_bytes(raw)
    info.update(base_sha256=expected,entry_sha256=sha(raw),source_bytes=len(raw),seed=None)
    assert len(raw)<=262144
    args.receipt.write_text(json.dumps(info,indent=2)+"\n",encoding="ascii",newline="\n")
    print(json.dumps({k:v for k,v in info.items() if k!="invariants"}))


if __name__=="__main__":
    main()
