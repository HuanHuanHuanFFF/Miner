"""Equivalent companion IR; specialize entry identities, share all read-only data."""

from design import FN


def make(tab, native_hi):
    out = []
    for name, vals in tab:
        ty = f"[{len(vals)} x i32]"
        words = ", ".join(f"i32 {x}" for x in vals)
        out.append(f'@{name} = internal unnamed_addr constant {ty} [{words}], section ".rodata.{name}", align 4\n')
    # RV's hardware MULHU is a deliberate optimistic lowering of identical
    # exact arithmetic. Thumb uses the C11 split product, never an ABI helper.
    high = """%aw = zext i32 %a to i64
  %bw = zext i32 %b to i64
  %w = mul i64 %aw, %bw
  %w1 = lshr i64 %w, 32
  %ret = trunc i64 %w1 to i32""" if native_hi else """%al = and i32 %a, 65535
  %ah = lshr i32 %a, 16
  %bl = and i32 %b, 65535
  %bh = lshr i32 %b, 16
  %w0 = mul i32 %al, %bl
  %w1 = lshr i32 %w0, 16
  %w2 = mul i32 %ah, %bl
  %t = add i32 %w1, %w2
  %tl = and i32 %t, 65535
  %th = lshr i32 %t, 16
  %w3 = mul i32 %al, %bh
  %c = add i32 %tl, %w3
  %ch = lshr i32 %c, 16
  %hh = mul i32 %ah, %bh
  %q = add i32 %hh, %th
  %ret = add i32 %q, %ch"""
    out.append(f"""
define internal i32 @hi(i32 %a, i32 %b) alwaysinline nounwind {{
  {high}
  ret i32 %ret
}}
define internal i32 @newton(i32 %d, i32 %r) alwaysinline nounwind {{
  %t0 = call i32 @hi(i32 %d, i32 %r)
  %t1 = sub i32 -2147483648, %t0
  %p = call i32 @hi(i32 %r, i32 %t1)
  %r1 = shl i32 %p, 2
  ret i32 %r1
}}
""")
    for f in FN:
        out.append(entry(f))
    return "".join(out)


def entry(f):
    steps = []
    prev = "0"
    for k in (16,8,4,2,1):
        steps.append(f"""  %i{k} = add i32 {prev}, {k}
  %cp{k} = getelementptr inbounds [32 x i32], ptr @mb_cut, i32 0, i32 %i{k}
  %cl{k} = load i32, ptr %cp{k}, align 4
  %cmp{k} = icmp ugt i32 %x, %cl{k}
  %n{k} = select i1 %cmp{k}, i32 %i{k}, i32 {prev}
""")
        prev = f"%n{k}"
    if f=="exp":
        projection = """  %u = select i1 %neg, i32 %q, i32 %p
  %d = select i1 %neg, i32 %p, i32 %q
  %kn = sub i32 127, %n1
  %kp = add i32 127, %n1
  %k = select i1 %neg, i32 %kn, i32 %kp
"""
    else:
        projection = """  %s = lshr i32 %q, %n1
  %d = add i32 %p, %s
"""
        projection += ("""  %u = sub i32 %p, %s
  %k = add i32 127, 0
""" if f=="tanh" else """  %u = select i1 %neg, i32 %q, i32 %p
  %kn = sub i32 127, %n1
  %k = select i1 %neg, i32 %kn, i32 127
""")
    err = 40 if f=="tanh" else 24
    sign = "  %sg = and i32 %w, -2147483648\n  %rv = or i32 %word, %sg\n" if f=="tanh" else ""
    return f"""
define dso_local i32 @mb_{f}(i32 %w) nounwind {{
entry:
  %exh = lshr i32 %w, 23
  %ex = and i32 %exh, 255
  %e = sub i32 %ex, 125
  %ok = icmp ult i32 %e, 5
  br i1 %ok, label %reduce, label %fallback
reduce:
  %m0 = and i32 %w, 8388607
  %m = or i32 %m0, 8388608
  %shift = add i32 %e, {3+(f=="tanh")}
  %x = shl i32 %m, %shift
{"".join(steps)}  %lp = getelementptr inbounds [24 x i32], ptr @mb_log, i32 0, i32 %n1
  %l = load i32, ptr %lp, align 4
  %x3 = shl i32 %x, 3
  %r = sub i32 %x3, %l
  %rn = icmp slt i32 %r, 0
  %rneg = sub i32 0, %r
  %a = select i1 %rn, i32 %rneg, i32 %r
  %v0 = call i32 @hi(i32 %a, i32 %a)
  %v = shl i32 %v0, 1
  %qh = lshr i32 %v, 9
  %ql = and i32 %v, 511
  %qh2 = mul i32 %qh, 45
  %ql2 = mul i32 %ql, 45
  %ql3 = lshr i32 %ql2, 9
  %quad = add i32 %qh2, %ql3
  %lh = lshr i32 %a, 8
  %ll = and i32 %a, 255
  %lh2 = mul i32 %lh, 105
  %ll2 = mul i32 %ll, 105
  %ll3 = lshr i32 %ll2, 8
  %lin = add i32 %lh2, %ll3
  %c0 = call i32 @hi(i32 %v, i32 %v)
  %c1 = lshr i32 %c0, 10
  %c2 = add i32 %c1, %quad
  %c = add i32 %c2, 1761607680
  %o0 = call i32 @hi(i32 %v, i32 %a)
  %o1 = mul i32 %o0, 5
  %o2 = lshr i32 %o1, 8
  %o3 = add i32 %lin, %o2
  %on = sub i32 0, %o3
  %o = select i1 %rn, i32 %on, i32 %o3
  %p = add i32 %c, %o
  %q = sub i32 %c, %o
  %neg = icmp slt i32 %w, 0
{projection}  br label %test
test:
  %ul = phi i32 [%u, %reduce], [%un, %doubling]
  %kl = phi i32 [%k, %reduce], [%kd, %doubling]
  %lt = icmp ult i32 %ul, %d
  br i1 %lt, label %doubling, label %normalized
doubling:
  %h = icmp slt i32 %ul, 0
  %un = shl i32 %ul, 1
  %kd = sub i32 %kl, 1
  br i1 %h, label %normalized, label %test
normalized:
  %unorm = phi i32 [%ul, %test], [%un, %doubling]
  %eb = phi i32 [%kl, %test], [%kd, %doubling]
  %rem = sub i32 %unorm, %d
  %small = icmp uge i32 %d, 2147483648
  %d2 = shl i32 %d, 1
  %r2 = shl i32 %rem, 1
  %nd = select i1 %small, i32 %d, i32 %d2
  %nr = select i1 %small, i32 %rem, i32 %r2
  %idx0 = lshr i32 %nd, 23
  %idx = sub i32 %idx0, 256
  %dp = getelementptr inbounds [256 x i32], ptr @mb_recip, i32 0, i32 %idx
  %t0 = load i32, ptr %dp, align 4
  %t1 = call i32 @newton(i32 %nd, i32 %t0)
  %t2 = call i32 @newton(i32 %nd, i32 %t1)
  %yk = call i32 @hi(i32 %nr, i32 %t2)
  %y = add i32 %yk, 1073741824
  %lb = icmp ult i32 %y, {1073741824+err}
  %ub = icmp uge i32 %y, {2147483648-err}
  %seam = or i1 %lb, %ub
  br i1 %seam, label %fallback, label %round
round:
  %zy = add i32 %y, 64
  %ry = sub i32 %zy, {err}
  %rph = and i32 %ry, 127
  %amb = icmp ugt i32 %rph, {128-2*err}
  br i1 %amb, label %fallback, label %success
success:
  %em = sub i32 %eb, 1
  %ebase = shl i32 %em, 23
  %fraction = lshr i32 %zy, 7
  %word = add i32 %ebase, %fraction
{sign}  ret i32 %{"rv" if f=="tanh" else "word"}
fallback:
  ret i32 %w
}}
"""
