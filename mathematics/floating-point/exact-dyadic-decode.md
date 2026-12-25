# Exact dyadic decoding of binary32 normal words

**正规数二进制精确解码与机字往返**

**Status / 状态:** Historical formal proof and scoped partial results.

Normal binary32 magnitude equals (2^23+fraction) times a power of two. The wider mathematical decoding domain must not be confused with the narrower historically accepted implementation.

## Result and scope / 结论与适用域

For a normal binary32 word with sign s, exponent E and fraction f,

    x = (−1)^s (2^23 + f) 2^(E−150).

The exact integer significand fits 24 bits. E=1..23 may use a subnormal scale factor while the final product is normal. The mathematical identity therefore extends beyond the actual verified fast path (E=24..254); it does not imply that the original native cast is specified or that a larger guard has passed the same proof. Signed-zero needs its own branch, NaN payload preservation requires raw provenance, and the original fallback remains part of the total program.

实际证明以指定 Kernel、局部往返接线及回执为单位；更广域需要独立接线与验证。尤其不可由 Float32→Float→Float32 的 opaque 转换假定任意 raw word 可恢复。

## Source-level evidence / 精确声明与验收记录

The following claim–evidence pairs are extracted from the original result register and retain its validation distinctions. IDs are historical cross-reference keys, not research chronology. K denotes [the frozen full source](../../archive/competition/competitions/floatlib/candidates/f01-d5-stream-pack/Kernel.lean) (SHA-256 `8eb63a2fea39f8c483eb16857cb1dcc35ac4a30168ab91046a48aa1cb561e045`).

### M06

在上述 normal 域，整数尾数乘精确二次幂恢复原位型；零分支保留符号，域外回到原 `ofBits`，因此组合转换对全部 UInt32 相等

**Evidence and limits / 证据与边界:** K：`R2W01c.normal_eq`、`normal_bits`、`convert_eq`、`foldl_convert_eq`；R2-W01c 原稿经集成修复后进入此包. [Original row](https://github.com/HuanHuanHuanFFF/Miner/blob/85eb57dc0bcb220bcd552bf6da82f1d6cb703345/competitions/floatlib/research/RESULTS.md#L40).

### M15

Float32→Float→Float32 可用逐元素 raw-word 运行时比较建立本次存储读取等式，无须假设 opaque 转换的一般数值往返定理

**Evidence and limits / 证据与边界:** [checked FloatArray](../../archive/competition/competitions/floatlib/candidates/f01-d2-checked-floatarray/Kernel.lean)、[39663131701 验收索引](../../archive/competition/competitions/floatlib/candidates/f01-d2-checked-floatarray/manifest.json)。单遍 prepare 是另一个尚未完成验收的版本. [Original row](https://github.com/HuanHuanHuanFFF/Miner/blob/85eb57dc0bcb220bcd552bf6da82f1d6cb703345/competitions/floatlib/research/RESULTS.md#L49).

### T06

normal 精确值为 `(-1)^s (2^23+f)·2^(E−150)`；E=1..23 的因子虽为次正规数，乘积也可精确恢复 normal

**Evidence and limits / 证据与边界:** [R2-W03 报告](../../archive/competition/competitions/floatlib/research/materials/20261022/R2-W03/FloatLib-R2-W03/R2-W03-report.md)是更广数学推导；当前已验转换只对 24..254 走快路，其余回退；不能把扩大域当成已验优化. [Original row](https://github.com/HuanHuanHuanFFF/Miner/blob/85eb57dc0bcb220bcd552bf6da82f1d6cb703345/competitions/floatlib/research/RESULTS.md#L114).

### T07

单遍 checked prepare 的 `out.size=k`、已处理内容等价、终止长度与越界正零不变量可支持去除重复 encode

**Evidence and limits / 证据与边界:** [R2-W04](../../archive/competition/competitions/floatlib/research/materials/20261022/R2-W04/R2-W04/R2-W04.md)有完整证明尝试；原包 Lean 未运行，后续不能继承双遍父本通过状态. [Original row](https://github.com/HuanHuanHuanFFF/Miner/blob/85eb57dc0bcb220bcd552bf6da82f1d6cb703345/competitions/floatlib/research/RESULTS.md#L115).

### T21

原始binary32指数1..23的表乘法解码逐位精确；保留原零/次正规/非有限分支后wrapper对全部UInt32等于旧convert；固定table[118]常量可消除已查局部暖循环once/外部调用/spill

**Evidence and limits / 证据与边界:** MR14/W13/W13b数学、W14b/c原始代码及W13d同公共源严格前端参数编译/80公理回执已核；指数0排除、NaN不能raw roundtrip。新353d实际USize解码接线Lean/fullgate/C/收益均NOT_RUN；T06既有数学想法不重复当发现. [Original row](https://github.com/HuanHuanHuanFFF/Miner/blob/85eb57dc0bcb220bcd552bf6da82f1d6cb703345/competitions/floatlib/research/RESULTS.md#L134).

### UInt32精确数值往返

[0873268d探针](../../archive/competition/competitions/floatlib/candidates/f01-r17-dev-u32-roundtrip-repair2/Kernel.lean)，40296747927整模块重放与22根显式审计

**Evidence and limits / 证据与边界:** 只覆盖该源及其前提，不等于新的ADD入口或收益. [Original row](https://github.com/HuanHuanHuanFFF/Miner/blob/85eb57dc0bcb220bcd552bf6da82f1d6cb703345/competitions/floatlib/research/RESULTS.md#L15).

### UInt64精确往返与lowering

[9be1162e探针](../../archive/competition/competitions/floatlib/candidates/f01-r17-dev-u64-roundtrip-repair1/Kernel.lean)、[876864bd诊断](../../archive/competition/competitions/floatlib/candidates/f01-r17-dev-u64-lowering1/Kernel.lean)，同批28／3根审计

**Evidence and limits / 证据与边界:** 诊断caller的C／ASM不能替代实际MainFull成本. [Original row](https://github.com/HuanHuanHuanFFF/Miner/blob/85eb57dc0bcb220bcd552bf6da82f1d6cb703345/competitions/floatlib/research/RESULTS.md#L16).

## Evidence and further reading / 原始证据

- [competitions/floatlib/research/RESULTS.md](../../archive/competition/competitions/floatlib/research/RESULTS.md) · [original revision](https://github.com/HuanHuanHuanFFF/Miner/blob/85eb57dc0bcb220bcd552bf6da82f1d6cb703345/competitions/floatlib/research/RESULTS.md)
- [competitions/floatlib/research/materials/20261022/R2-W03/FloatLib-R2-W03/analysis/MATH_AUDIT.md](../../archive/competition/competitions/floatlib/research/materials/20261022/R2-W03/FloatLib-R2-W03/analysis/MATH_AUDIT.md) · [original revision](https://github.com/HuanHuanHuanFFF/Miner/blob/85eb57dc0bcb220bcd552bf6da82f1d6cb703345/competitions/floatlib/research/materials/20261022/R2-W03/FloatLib-R2-W03/analysis/MATH_AUDIT.md)

The archive reorganizes existing findings; it does not claim priority or certify a new build. Preserve the original assumptions and exact source revision when citing. See [rights and source scope](../../RIGHTS.md).
