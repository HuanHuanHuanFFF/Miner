"""Companion IR with the exact unsigned high product lowered natively on RV."""

from synth import C, HI, LO


def emit(rows, mulhu):
    if mulhu:
        hp = f"""  %lx = zext i32 %x to i64
  %lx0 = mul i64 %lx, {C}
  %lx1 = lshr i64 %lx0, 32
  %carry = trunc i64 %lx1 to i32
"""
    else:
        hp = """  %a = and i32 %x, 65535
  %b = lshr i32 %x, 16
  %p0 = mul i32 %a, 30290
  %p1 = lshr i32 %p0, 16
  %p2 = mul i32 %b, 30290
  %t = add i32 %p1, %p2
  %tl = and i32 %t, 65535
  %th = lshr i32 %t, 16
  %pl = mul i32 %a, 29012
  %c = add i32 %tl, %pl
  %ch = lshr i32 %c, 16
  %ph = mul i32 %b, 29012
  %c1 = add i32 %ph, %ch
  %carry = add i32 %c1, %th
"""
    values = ",\n".join(f"[2 x i32] [i32 {a}, i32 {s}]" for a,s in rows)
    return f"""@rows = internal constant [256 x [2 x i32]] [ {values} ], section ".rodata", align 4
define dso_local i32 @carry_rank_exp(i32 %w) nounwind {{
entry:
  %mag = and i32 %w, 2147483647
  %span = sub i32 %mag, {LO}
  %good = icmp ult i32 %span, {HI-LO}
  br i1 %good, label %compute, label %miss
compute:
  %mb = and i32 %w, 8388607
  %mantissa = or i32 %mb, 8388608
  %ex = lshr i32 %mag, 23
  %sh = sub i32 %ex, 122
  %x = shl i32 %mantissa, %sh
{hp}  %l = add i32 %x, %carry
  %sgn = ashr i32 %w, 31
  %ls = xor i32 %l, %sgn
  %phase = add i32 %ls, %sgn
  %k0 = lshr i32 %phase, 20
  %k = and i32 %k0, 255
  %pa = getelementptr inbounds [256 x [2 x i32]], ptr @rows, i32 0, i32 %k, i32 0
  %ps = getelementptr inbounds i32, ptr %pa, i32 1
  %anchor = load i32, ptr %pa, align 4
  %slope = load i32, ptr %ps, align 4
  %u = and i32 %phase, 1048575
  %v = lshr i32 %u, 5
  %v2 = mul i32 %v, %v
  %sq = lshr i32 %v2, 14
  %sqv = mul i32 %sq, 45426
  %sqs = lshr i32 %sqv, 21
  %warp = add i32 %u, %sqs
  %lo = and i32 %warp, 1023
  %hi = lshr i32 %warp, 10
  %p0l = mul i32 %lo, %slope
  %p0h = lshr i32 %p0l, 10
  %p1h = mul i32 %hi, %slope
  %p = add i32 %p0h, %p1h
  %d = lshr i32 %p, 10
  %top = and i32 %phase, -268435456
  %r0 = add i32 %top, %anchor
  %r1 = add i32 %r0, %d
  %r = add i32 %r1, 16
  %low = and i32 %r, 31
  %safe = icmp ule i32 %low, 22
  br i1 %safe, label %ret, label %miss
ret:
  %ss = lshr i32 %w, 31
  %sgnbias = shl i32 %ss, 27
  %bias = sub i32 1065353216, %sgnbias
  %rank = lshr i32 %r, 5
  %y = add i32 %rank, %bias
  ret i32 %y
miss:
  ret i32 0
}}
"""
