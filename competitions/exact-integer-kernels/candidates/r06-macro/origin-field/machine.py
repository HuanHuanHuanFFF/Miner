"""Replace only the input IR in the pinned paired ELF interpreter driver."""
import struct
from design import HERE,PRE,PROBE,sha,save
import machine as adapter


def ir(bank):
    data=", ".join(f"i32 {v}" for v, in struct.iter_unpack("<I",bank))
    code=f"@table = internal constant [1152 x i32] [{data}], align 4\n"
    for f,name in enumerate(PROBE):
        idx=("""%bits = lshr i32 %w, 16
  %j = and i32 %bits, 127
  %idx = add i32 %j, 256""" if f else """%bits = shl i32 %w, 8
  %mix = xor i32 %bits, %w
  %idx = lshr i32 %mix, 24""")
        end=("""%sign = and i32 %w, 2147483648
  %y = or i32 %sign, %val
  ret i32 %y""" if f else "ret i32 %val")
        code+=f"""define dso_local i32 @{name}(i32 %w) nounwind {{
entry:
  %abs2 = shl i32 %w, 1
  %e = lshr i32 %abs2, 24
  %ok = icmp eq i32 %e, 127
  br i1 %ok, label %work, label %fail
work:
  {idx}
  %off = mul i32 %idx, 3
  %r = getelementptr inbounds i32, ptr @table, i32 %off
  %r1 = getelementptr inbounds i32, ptr %r, i32 1
  %r2 = getelementptr inbounds i32, ptr %r, i32 2
  %H = load i32, ptr %r, align 4
  %U = load i32, ptr %r1, align 4
  %AC = load i32, ptr %r2, align 4
  %i = and i32 %w, 65535
  %t = sub nsw i32 %i, 32768
  %C = ashr i32 %AC, 16
  %low = trunc i32 %AC to i16
  %A = sext i16 %low to i32
  %ct = mul nsw i32 %C, %t
  %v = add nsw i32 %U, %ct
  %high = ashr i32 %v, 16
  %fix = mul nsw i32 %high, %t
  %corr = ashr i32 %fix, 8
  %at = mul nsw i32 %A, %t
  %base = add nsw i32 %U, %at
  %p = add nsw i32 %base, %corr
  %guard = and i32 %p, 14336
  %accept = icmp ne i32 %guard, 0
  br i1 %accept, label %hit, label %fail
hit:
  %delta = ashr i32 %p, 14
  %val = add i32 %H, %delta
  {end}
fail:
  ret i32 0
}}
"""
    return code


if __name__=="__main__":
    assert adapter.HERE==PRE
    adapter.HERE,adapter.ir,adapter.sha=HERE,ir,sha
    save("target.json",adapter.run())
