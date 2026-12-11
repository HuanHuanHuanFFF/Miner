"""A raw-word bank and an equivalent companion LLVM module."""

import json

from synth import FINE, HERE, sha, save

LO,SPAN = 0x3d000000, 0x04000000
PAD_MASK, PAD_MATCH = 0x001fe000, 0x00080000
FN=("exp","sigmoid","tanh")


def build_bank(s):
    r=s["designs"][str(FINE)]["rows"]
    ans=[None]*160
    for row in r:
        w=int(row["start"],16)-LO
        assert 0<=w<SPAN and w&PAD_MASK==PAD_MATCH and w&(FINE-1)==0
        lane=row["lane_index"]
        key=(lane<<5)|(w>>21)
        assert ans[key] is None
        a=(0,0,0,0,0)
        if row["status"]=="exact_and_one_correction":
            assert row["first_sufficient_condition_failure"] is None
            assert bool(row["subtract_ramp"])==(lane==0)
            a=(row["A"],row["B"],row["divisor_ramp_coefficient"],row["y0"],
               row["carrier"]*256+row["divisor_log2"])
        ans[key]=a
    assert all(a is not None for a in ans)
    return ans


def c_text(table):
    return """/* Test-only, exact fixed natural rows; 0 means decline. */
static const uint32_t bank[160][5] = {
""" + "".join("    { "+", ".join(f"{v}u" for v in a)+" },\n" for a in table)+"""};

static inline uint32_t quad_probe(uint32_t w, uint32_t f)
{
    uint32_t u=(w&0x7fffffffu)-0x3d000000u;
    if (u>=0x04000000u || (u&0x001fe000u)!=0x00080000u) return 0u;
    uint32_t sign=w>>31;
    uint32_t lane=f==2u?4u:2u*f+sign;
    const uint32_t *row=bank[(lane<<5)|(u>>21)];
    uint32_t cfg=row[4];
    if (!cfg) return 0u;
    uint32_t t=u&8191u, k=cfg&31u;
    uint32_t C=1u<<k;
    uint32_t N=row[0]+row[1]*t;
    uint32_t d=(row[2]*t)>>16;
    uint32_t q=N>>k, r=N&(C-1u), p=q*d;
    if (lane==0u)
        q+=(r+p>=C-d);
    else
        q-=(r<p);
    uint32_t z=(cfg>>8)*t+q;
    if (f==2u) return (row[3]+z)|(w&0x80000000u);
    uint32_t mask=0u-sign;
    return row[3]+((z^mask)+sign);
}

uint32_t qc_exp(uint32_t w) { return quad_probe(w,0u); }
uint32_t qc_sigmoid(uint32_t w) { return quad_probe(w,1u); }
uint32_t qc_tanh(uint32_t w) { return quad_probe(w,2u); }
"""


def ir_text(table):
    t="@bank = internal constant [160 x [5 x i32]] [" + ",\n".join(
        "[5 x i32] ["+", ".join(f"i32 {x}" for x in r)+"]" for r in table
    ) + '], section ".rodata", align 4\n'
    for f,name in enumerate(FN):
        t+=f"""define dso_local i32 @qc_{name}(i32 %w) nounwind {{
entry:
  %mag = and i32 %w, 2147483647
  %u = sub i32 %mag, {LO}
  %pad = and i32 %u, {PAD_MASK}
  %part = icmp eq i32 %pad, {PAD_MATCH}
  %bound = icmp ult i32 %u, {SPAN}
  %safe = and i1 %part, %bound
  br i1 %safe, label %select, label %decline
select:
  %sign = lshr i32 %w, 31
  %row_num = lshr i32 %u, 21
  %sign32 = shl i32 %sign, 5
  %laneoff = add i32 %row_num, {f<<6}
  %row = add i32 %laneoff, {"0" if f==2 else "%sign32"}
  %baseptr = getelementptr inbounds [160 x [5 x i32]], ptr @bank, i32 0, i32 %row, i32 0
  %p4 = getelementptr inbounds i32, ptr %baseptr, i32 4
  %cfg = load i32, ptr %p4, align 4
  %used = icmp ne i32 %cfg, 0
  br i1 %used, label %work, label %decline
work:
  %p1 = getelementptr inbounds i32, ptr %baseptr, i32 1
  %p2 = getelementptr inbounds i32, ptr %baseptr, i32 2
  %p3 = getelementptr inbounds i32, ptr %baseptr, i32 3
  %a = load i32, ptr %baseptr, align 4
  %b = load i32, ptr %p1, align 4
  %g = load i32, ptr %p2, align 4
  %y = load i32, ptr %p3, align 4
  %t = and i32 %u, 8191
  %k = and i32 %cfg, 31
  %c = shl i32 1, %k
  %cm1 = add i32 %c, -1
  %lt = mul i32 %b, %t
  %N = add i32 %a, %lt
  %d0 = mul i32 %g, %t
  %d = lshr i32 %d0, 16
  %q = lshr i32 %N, %k
  %r = and i32 %N, %cm1
  %p = mul i32 %q, %d
"""
        if f==0:
            t+="""  %negative = icmp ne i32 %sign, 0
  br i1 %negative, label %plus_divisor, label %minus_divisor
minus_divisor:
  %res = add i32 %r, %p
  %den = sub i32 %c, %d
  %next = icmp uge i32 %res, %den
  %next32 = zext i1 %next to i32
  br label %answer
plus_divisor:
  %prev = icmp ult i32 %r, %p
  %prev32 = sext i1 %prev to i32
  br label %answer
answer:
  %e = phi i32 [ %prev32, %plus_divisor ], [ %next32, %minus_divisor ]
"""
        else:
            t+="""  %prev = icmp ult i32 %r, %p
  %e = sext i1 %prev to i32
"""
        t+="""  %m = lshr i32 %cfg, 8
  %bt = mul i32 %m, %t
  %o = add i32 %q, %e
  %z = add i32 %bt, %o
"""
        if f==2:
            t+="""  %a0 = add i32 %y, %z
  %s = and i32 %w, -2147483648
  %ans = or i32 %a0, %s
"""
        else:
            t+="""  %s = ashr i32 %w, 31
  %sz = xor i32 %z, %s
  %ord = add i32 %sz, %sign
  %ans = add i32 %y, %ord
"""
        t+="""  ret i32 %ans
decline:
  ret i32 0
}
"""
    return t


def main():
    b=(HERE/"synth.json").read_bytes()
    source=json.loads(b)
    table=build_bank(source)
    c,ir = c_text(table).encode("ascii"),ir_text(table).encode("ascii")
    (HERE/"probe.c").write_bytes(c)
    (HERE/"probe.ll").write_bytes(ir)
    save("emit.json",{"synth_sha256":sha(b),"probe_sha256":sha(c),"ir_sha256":sha(ir),
          "table_bytes":160*5*4,"active_rows":sum(bool(r[-1]) for r in table)})


if __name__=="__main__":
    main()
