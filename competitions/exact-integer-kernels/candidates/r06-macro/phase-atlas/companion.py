"""Same two operations sequences in target IR; RV control allowed MULHU."""

from make import HI, LO


def emit(words, rv):
    block = {
        "atlas": f"""  %u = and i32 %d, 16383
  %k0 = lshr i32 %d, 14
  %k = and i32 %k0, 511
  %p = getelementptr inbounds [512 x i32], ptr @table, i32 0, i32 %k
  %a = load i32, ptr %p, align 4
  %v0 = mul i32 %u, 184
  %v1 = mul i32 %u, 43579
  %f0 = lshr i32 %v1, 16
  %p0 = add i32 %a, %v0
  %p1 = add i32 %p0, %f0
  %s = sub i32 7, %e
  %z = lshr i32 %p1, %s""",
        "product": """  %m0 = and i32 %d, 8388607
  %m = or i32 %m0, 8388608
  %x = shl i32 %m, %e
"""+ ("""  %w0 = zext i32 %x to i64
  %w1 = mul i64 %w0, 1901360722
  %w2 = lshr i64 %w1, 32
  %hi = trunc i64 %w2 to i32
""" if rv else """  %a = and i32 %x, 65535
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
  %h0 = add i32 %ph, %ch
  %hi = add i32 %h0, %th
""")+ "  %z = add i32 %x, %hi",
    }
    s = "@table = internal constant [512 x i32] ["+", ".join(f"i32 {x}" for x in words) +'], section ".rodata", align 4\n'
    for fn, body in block.items():
        s += f"""
define dso_local i32 @{fn}_phase(i32 %w) nounwind {{
entry:
  %abs = and i32 %w, 2147483647
  %d = sub i32 %abs, {LO}
  %ok = icmp ult i32 %d, {HI-LO}
  br i1 %ok, label %work, label %miss
work:
  %e = lshr i32 %d, 23
{body}
  %neg = icmp slt i32 %w, 0
  %v = sub i32 -3, %z
  %out = select i1 %neg, i32 %v, i32 %z
  ret i32 %out
miss:
  ret i32 0
}}
"""
    return s
