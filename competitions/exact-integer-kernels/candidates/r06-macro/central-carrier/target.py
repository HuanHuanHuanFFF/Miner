"""Local arithmetic IR plus frozen two-target replay driver."""
from importlib import util
import struct
from design import HERE,sha,save


def ir(raw):
    data=", ".join(f"i32 {v}" for v, in struct.iter_unpack("<I",raw))
    return f"""@bank = internal constant [2048 x i32] [{data}], align 4
define dso_local i32 @tangent(i32 %w) nounwind {{
entry:
  %z = sub i32 %w, {0x007fe000}
  %x = shl i32 %z, 1
  %head = lshr i32 %x, 25
  %ok = icmp eq i32 %head, 63
  br i1 %ok, label %work, label %outer
work:
  %j = lshr i32 %z, 14
  %idx = and i32 %j, 1023
  %off = shl i32 %idx, 1
  %r = getelementptr inbounds i32, ptr @bank, i32 %off
  %r1 = getelementptr inbounds i32, ptr %r, i32 1
  %C = load i32, ptr %r, align 4
  %U = load i32, ptr %r1, align 4
  %tail = shl i32 %w, 18
  %t = ashr i32 %tail, 18
  %a = lshr i32 %C, 23
  %m = mul nsw i32 %a, %t
  %u = add nsw i32 %U, %m
  %v = ashr i32 %u, 13
  %n = mul nsw i32 %v, %t
  %corr = ashr i32 %n, 10
  %delta = sub nsw i32 %u, %corr
  %high = shl i32 %C, 9
  %p = add i32 %high, %delta
  %guard = and i32 %p, 480
  %yes = icmp ne i32 %guard, 0
  br i1 %yes, label %hit, label %reject
hit:
  %base = and i32 %z, {0xff000000}
  %man = lshr i32 %p, 9
  %y = or i32 %man, %base
  ret i32 %y
reject:
  ret i32 1
outer:
  ret i32 0
}}
"""


if __name__=="__main__":
    driver=HERE.parent/"telescoping-activation/target.py"
    pin="17524ee26bff0b0fb2d80391d3e3bba3d79b4109fbe3ad7cdda1682c83e2ac1b"
    assert sha(driver)==pin
    spec=util.spec_from_file_location("paired_replay",driver)
    adapter=util.module_from_spec(spec)
    spec.loader.exec_module(adapter)
    assert adapter.HERE==HERE
    adapter.ir=ir
    save("target.json",adapter.run()|{"replay":pin})
