"""Hand-mapped companion IR for instruction measurement, not a C frontend."""


def make_square(rows):
    rt = "{i32,i32,i32}"
    dims = f"[{len(rows)} x {rt}]"
    parts = ",\n".join(f"{rt} {{{', '.join(f'i32 {x}' for x in row)}}}" for row in rows)
    return f"""@sq_rows = internal unnamed_addr constant {dims} [
{parts}
], section ".rodata.sq_rows", align 4
define dso_local i32 @entry(i32 %w) nounwind {{
in:
  %j = sub i32 %w, 3212836864
  %inside = icmp ult i32 %j, 8388608
  br i1 %inside, label %do, label %no
do:
  %i = lshr i32 %j, 11
  %rp = getelementptr inbounds {dims}, ptr @sq_rows, i32 0, i32 %i, i32 0
  %bp = getelementptr inbounds {dims}, ptr @sq_rows, i32 0, i32 %i, i32 1
  %cp = getelementptr inbounds {dims}, ptr @sq_rows, i32 0, i32 %i, i32 2
  %rank = load i32, ptr %rp, align 4
  %b = load i32, ptr %bp, align 4
  %phase = load i32, ptr %cp, align 4
  %jn = xor i32 %j, -1
  %r = and i32 %jn, 2047
  %t = add i32 %r, %b
  %s = mul i32 %t, %t
  %z = add i32 %s, %phase
  %off = sub i32 %z, 524288
  %m = and i32 %off, 2097151
  %okp = icmp ult i32 %m, 1048576
  %okr = icmp ne i32 %rank, 0
  %ok = and i1 %okp, %okr
  br i1 %ok, label %yes, label %no
yes:
  %u = lshr i32 %z, 21
  %br = add i32 %rank, %r
  %y = add i32 %br, %u
  ret i32 %y
no:
  ret i32 %w
}}
"""


def make_digit(ds):
    declaration = ""
    for name, v in zip(("cuts", "mod31", "log_digit"), ds):
        data = ", ".join(f"i32 {a}" for a in v)
        declaration += (f"@{name} = internal unnamed_addr constant [{len(v)} x i32] "
                        f"[{data}], section \".rodata.{name}\", align 4\n")
    return declaration + """
define dso_local i32 @entry(i32 %w) nounwind {
in:
  %eh = lshr i32 %w, 23
  %eb = and i32 %eh, 255
  %e = sub i32 %eb, 124
  %inside = icmp ult i32 %e, 6
  br i1 %inside, label %prepare, label %no
prepare:
  %f = and i32 %w, 8388607
  %m = or i32 %f, 8388608
  %sh = add i32 %e, 3
  %x = shl i32 %m, %sh
  %cut8 = load i32, ptr getelementptr ([16 x i32], ptr @cuts, i32 0, i32 8), align 4
  %b8 = icmp ugt i32 %x, %cut8
  %n8 = select i1 %b8, i32 8, i32 0
  %a4 = add i32 %n8, 4
  %p4 = getelementptr inbounds [16 x i32], ptr @cuts, i32 0, i32 %a4
  %cut4 = load i32, ptr %p4, align 4
  %b4 = icmp ugt i32 %x, %cut4
  %n4 = select i1 %b4, i32 %a4, i32 %n8
  %a2 = add i32 %n4, 2
  %p2 = getelementptr inbounds [16 x i32], ptr @cuts, i32 0, i32 %a2
  %cut2 = load i32, ptr %p2, align 4
  %b2 = icmp ugt i32 %x, %cut2
  %n2 = select i1 %b2, i32 %a2, i32 %n4
  %a1 = add i32 %n2, 1
  %p1 = getelementptr inbounds [16 x i32], ptr @cuts, i32 0, i32 %a1
  %cut1 = load i32, ptr %p1, align 4
  %b1 = icmp ugt i32 %x, %cut1
  %n = select i1 %b1, i32 %a1, i32 %n2
  %xx = shl i32 %x, 2
  %neg = icmp slt i32 %w, 0
  br i1 %neg, label %minus, label %plus
minus:
  %np = add i32 %n, 1
  %nm = getelementptr inbounds [13 x i32], ptr @mod31, i32 0, i32 %np
  %mn = load i32, ptr %nm, align 4
  %zn = sub i32 %mn, %xx
  %kn = sub i32 126, %n
  br label %start
plus:
  %pp = getelementptr inbounds [13 x i32], ptr @mod31, i32 0, i32 %n
  %mp = load i32, ptr %pp, align 4
  %zp0 = sub i32 %xx, %mp
  %nz = icmp ne i32 %n, 0
  %inc = zext i1 %nz to i32
  %zp = sub i32 %zp0, %inc
  %kp = add i32 %n, 127
  br label %start
start:
  %z0 = phi i32 [ %zn, %minus ], [ %zp, %plus ]
  %k = phi i32 [ %kn, %minus ], [ %kp, %plus ]
  br label %loop
loop:
  %idx = phi i32 [0, %start], [%i, %end]
  %z = phi i32 [%z0, %start], [%z1, %end]
  %y = phi i32 [-2147483648, %start], [%y1, %end]
  %lp = getelementptr inbounds [31 x i32], ptr @log_digit, i32 0, i32 %idx
  %c = load i32, ptr %lp, align 4
  %i = add i32 %idx, 1
  %take = icmp uge i32 %z, %c
  br i1 %take, label %step, label %end
step:
  %zt = sub i32 %z, %c
  %yt0 = lshr i32 %y, %i
  %yt = add i32 %y, %yt0
  br label %end
end:
  %z1 = phi i32 [%zt, %step], [%z, %loop]
  %y1 = phi i32 [%yt, %step], [%y, %loop]
  %done = icmp eq i32 %i, 31
  br i1 %done, label %candidate, label %loop
candidate:
  %a = add i32 %y1, 128
  %f1 = and i32 %a, 255
  %safe = icmp ult i32 %f1, 130
  br i1 %safe, label %yes, label %no
yes:
  %q0 = lshr i32 %y1, 8
  %h0 = lshr i32 %y1, 7
  %h1 = and i32 %h0, 1
  %q = add i32 %q0, %h1
  %b0 = sub i32 %k, 1
  %b = shl i32 %b0, 23
  %v = add i32 %b, %q
  ret i32 %v
no:
  ret i32 %w
}
"""
