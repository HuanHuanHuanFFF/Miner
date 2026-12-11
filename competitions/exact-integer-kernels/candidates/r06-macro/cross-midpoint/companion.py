"""Hand-mapped companion IR; no numeric producer, helpers are inlined."""

from design import FN


def make():
    out=["""
define internal i32 @commit(i32 %c, i32 %z, i32 %d, i32 %b) alwaysinline nounwind {
  %mask = ashr i32 %z, 31
  %ax = xor i32 %z, %mask
  %abs = sub i32 %ax, %mask
  %h = lshr i32 %d, 1
  %j = sub i32 %abs, %h
  %r = add i32 %j, %b
  %two = shl i32 %b, 1
  %amb = icmp ule i32 %r, %two
  br i1 %amb, label %no, label %yes
yes:
  %top = lshr i32 %r, 31
  %step = xor i32 %top, 1
  %dx = xor i32 %step, %mask
  %delta = sub i32 %dx, %mask
  %v = add i32 %c, %delta
  ret i32 %v
no:
  ret i32 0
}
define dso_local i32 @cm_cell(i32 %c, i32 %phase, i32 %d) nounwind {
  %lo = and i32 %c, 255
  %p = mul i32 %lo, %d
  %z = sub i32 %phase, %p
  %d1 = add i32 %d, -1
  %h = lshr i32 %d1, 1
  %z0 = add i32 %z, %h
  %lim = shl i32 %h, 1
  %ok = icmp ule i32 %z0, %lim
  %ans = select i1 %ok, i32 %c, i32 0
  ret i32 %ans
}
"""]
    common="""
  %m15 = lshr i32 %c, 23
  %bex = and i32 %m15, 255
  %s = sub i32 150, %bex
  %sd = icmp ult i32 %n, 32
  %ds = lshr i32 %m, %n
  %dd = select i1 %sd, i32 %ds, i32 0
  %d = add i32 %dd, 1073741824
  %prod = mul i32 %k, %d
  %t1 = sub i32 %s, %n
  %t = and i32 %t1, 31
  %p = shl i32 %m, %t
"""
    for f in FN:
        out.append(f"""
define dso_local i32 @cm_{f}(i32 %w, i32 %c, i32 %m, i32 %n) nounwind {{
entry:
  %frac = and i32 %c, 8388607
  %a = icmp eq i32 %frac, 0
  br i1 %a, label %no, label %calc
calc:
  %k = or i32 %frac, 8388608
""")
        if f=="sigmoid":
            out.append(common + """
  %neg = icmp slt i32 %w, 0
  %np = select i1 %neg, i32 %p, i32 0
  %z = sub i32 %np, %prod
  %r = call i32 @commit(i32 %c, i32 %z, i32 %d, i32 33554432)
  ret i32 %r
""")
        elif f=="tanh":
            out.append(common+"""
  %above = icmp uge i32 %s, %n
  %dt1 = sub i32 %n, %s
  %dt = and i32 %dt1, 31
  %p2 = lshr i32 %m, %dt
  %a0 = select i1 %above, i32 %p, i32 %p2
  %a1 = sub i32 0, %a0
  %z = sub i32 %a1, %prod
  %r = call i32 @commit(i32 %c, i32 %z, i32 %d, i32 167772162)
  ret i32 %r
""")
        else:
            out.append("""
  %neg = icmp slt i32 %w, 0
  br i1 %neg, label %minus, label %plus
minus:
  %m23 = shl i32 %m, 23
  %c30 = shl i32 %c, 30
  %zn = sub i32 %m23, %c30
  %yn = call i32 @commit(i32 %c, i32 %zn, i32 1073741824, i32 16777216)
  ret i32 %yn
plus:
  %p = mul i32 %k, %m
  %zp = sub i32 0, %p
  %yp = call i32 @commit(i32 %c, i32 %zp, i32 %m, i32 16777216)
  ret i32 %yp
""")
        out.append("no:\n  ret i32 0\n}\n")
    return "".join(out)
