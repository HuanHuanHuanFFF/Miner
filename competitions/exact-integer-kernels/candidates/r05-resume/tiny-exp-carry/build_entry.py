"""Integrate tiny-exp carry inside both #50 selectors, never before Typical."""

import argparse
import json
from pathlib import Path

from generate import N, LO, HI, SHIFT, make_rows
from host import PARENT, HASHES, sha


def replace(text, old, new):
    assert text.count(old)==1, old
    return text.replace(old,new)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("out",type=Path)
    p.add_argument("receipt",type=Path)
    args=p.parse_args()
    assert sha(PARENT)==HASHES[PARENT]
    parent=PARENT.read_text(encoding="ascii")
    base,rows,transitions=make_rows()
    sizes=(len(rows),SHIFT)
    block = (f"static const uint32_t r05_tiny_exp_row[{sizes[0]}]={{\n"
             +"".join(",".join(f"0x{x:08x}u" for x in rows[i:i+10])+",\n"
                     for i in range(0,len(rows),10))
             +f"""}};\n
static inline uint32_t r05_tiny_exp_rank(uint32_t u)
{{
    return 0x{base:08x}u + ((u + r05_tiny_exp_row[u >> {SHIFT}]) >> {SHIFT});
}}

static inline uint32_t r05_tiny_exp_pos(uint32_t w)
{{
    return r05_tiny_exp_rank(w - 0x{LO-N:08x}u);
}}

static inline uint32_t r05_tiny_exp_neg(uint32_t w)
{{
    return r05_tiny_exp_rank(0x{(HI-1)|0x80000000:08x}u - w);
}}

""")
    old="inline static uint32_t eik_exp_r(uint32_t w)\n"
    parent=replace(parent,old,block+old)
    parent=replace(parent,"""        if (w <= 0xB3C00000u)
        {
          if (w > 0xB3000000u)
          {
            return 0x3F7FFFFFu;
          }
          goto one_;
        }
        uint32_t nu""","""        if (w < 0xB6800000u)
        {
          if (w <= 0xB3000000u) goto one_;
          return r05_tiny_exp_neg(w);
        }
        uint32_t nu""")
    parent=replace(parent,"""      if (us < 14u)
      {
        uint32_t nu = up ^ 31u;""","""      if (w < 0x36800000u) return r05_tiny_exp_pos(w);
      if (us < 14u)
      {
        uint32_t nu = up ^ 31u;""")
    # Use raw-word membership at the target's secondary labels: a proof
    # about t_r from the normal entry doesn't automatically cover its gotos.
    parent=replace(parent,"""    new_var20 = ((t_w + (t_r << 23)) << 7) >> t_r;
    if (t_r > 6u)""","""    if (t_w - 0xb3000000u < 0x03800000u) return r05_tiny_exp_neg(t_w);
    new_var20 = ((t_w + (t_r << 23)) << 7) >> t_r;
    if (t_r > 6u)""")
    parent=replace(parent,"""      if (t_r > 6u)
      {
        uint32_t t_X = (0xFF800000u""","""      if (t_r > 6u)
      {
        if (t_w - 0x33000000u < 0x03800000u) return r05_tiny_exp_pos(t_w);
        uint32_t t_X = (0xFF800000u""")
    raw=parent.encode("ascii")
    assert len(raw)<=262144 and len(transitions)>0
    args.out.write_bytes(raw)
    d={"entry_sha256":sha(args.out),"parent_sha256":HASHES[PARENT],
       "bytes":len(raw),"table_bytes":4*len(rows),
       "changes":"local replacements within exp near-zero branches only; no new entry layers"}
    args.receipt.write_text(json.dumps(d,indent=2)+"\n",encoding="ascii",newline="\n")
    print(json.dumps(d))


if __name__=="__main__":
    main()
