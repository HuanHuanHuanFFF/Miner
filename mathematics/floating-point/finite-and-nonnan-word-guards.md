# Exact bit-field guards for finite and non-NaN binary32 values

**binary32 有限性、非 NaN 与原字守卫**

**Status / 状态:** Historical formal proof and scoped partial results.

Binary32 classification can be expressed by a single raw-word inspection. Finite guards and non-NaN guards are different, and only the former excludes infinity.

## Result and scope / 结论与适用域

For a binary32 word u, remove the sign via a = u & 0x7fffffff, and use exponent field E. E != 255 is equivalent to finiteness. When a is a 32-bit unsigned magnitude, the subtraction a−1 wraps at zero: the condition a−1 ≥ 0x0bffffff together with a < 0x7f800000 selects **both signed zeros or normal E=24..254**. It is not merely a lower bound in the naturals. Equality x==x in the inspected IEEE Float32 BEq detects non-NaN, not finiteness.

适用条件：区分 IEEE 浮点比较和表示相等，区分 UInt32 模运算和 Nat；一次 toBits 可以在已闭合的 M16 具体实现中同时判 finite 和构造返回值。保留域外回退。单独的非 NaN 探针或局部 machine code 不意味着整包性能改善。

## Source-level evidence / 精确声明与验收记录

The following claim–evidence pairs are extracted from the original result register and retain its validation distinctions. IDs are historical cross-reference keys, not research chronology. K denotes [the frozen full source](../../archive/competition/competitions/floatlib/candidates/f01-d5-stream-pack/Kernel.lean) (SHA-256 `8eb63a2fea39f8c483eb16857cb1dcc35ac4a30168ab91046a48aa1cb561e045`).

### M01

原始指数字段不是 255 ⇒ 转换后的原生值有限；有限性排除了非规范 NaN 往返问题

**Evidence and limits / 证据与边界:** K：`WordFinite.nativeFiniteOfExp`、`GuardBridge.finiteRoundtrip`. [Original row](https://github.com/HuanHuanHuanFFF/Miner/blob/85eb57dc0bcb220bcd552bf6da82f1d6cb703345/competitions/floatlib/research/RESULTS.md#L35).

### M05

令 `a=u & 0x7fffffff`，UInt32 回卷条件 `(a−1 ≥ 0x0bffffff) ∧ a<0x7f800000` 恰好接纳 ±0 或指数 24..254 的 normal

**Evidence and limits / 证据与边界:** K：`R2W01b.wrap_gate_iff`、`fastOK_iff`、`magnitude_zero_iff`. [Original row](https://github.com/HuanHuanHuanFFF/Miner/blob/85eb57dc0bcb220bcd552bf6da82f1d6cb703345/competitions/floatlib/research/RESULTS.md#L39).

### M16

对binary32闭宽指数，`v.isFinite = finiteBits(v.toBits)`；一次toBits可同时判断finite和构造返回字，等于原finish

**Evidence and limits / 证据与边界:** [bits-proof2](../../archive/competition/competitions/floatlib/candidates/f01-d6-bits-proof2/Kernel.lean)，fbf2d0c7；705/39789494626完整PASS。通用allOnes及早期policy/statement失败保留；同机BMM约慢0.6%，数学桥保留、运行候选停放. [Original row](https://github.com/HuanHuanHuanFFF/Miner/blob/85eb57dc0bcb220bcd552bf6da82f1d6cb703345/competitions/floatlib/research/RESULTS.md#L52).

### M17

单次UInt32回卷区间判断恰好识别指数24..254域，蕴含finite和旧fastOK，可把数值解码与finite守卫融合

**Evidence and limits / 证据与边界:** [normal-add-proof1](../../archive/competition/competitions/floatlib/candidates/f01-r6-normal-add-proof1/Kernel.lean)，8a0e40fb；706/39791810276完整PASS。旧版完整调用未建立稳定整包优势，新suite待验. [Original row](https://github.com/HuanHuanHuanFFF/Miner/blob/85eb57dc0bcb220bcd552bf6da82f1d6cb703345/competitions/floatlib/research/RESULTS.md#L53).

### T09

一次toBits判断finite并构造结果

**Evidence and limits / 证据与边界:** R5历史失败保持原版；R6闭宽修复已完整通过，现归入M16. [Original row](https://github.com/HuanHuanHuanFFF/Miner/blob/85eb57dc0bcb220bcd552bf6da82f1d6cb703345/competitions/floatlib/research/RESULTS.md#L117).

### T14

实际Float32 IEEE BEq中x==x恰好识别非NaN，含Inf/±0/次正规数

**Evidence and limits / 证据与边界:** MR04/W04；1f4实际整合尚未完整gate，叶函数codegen不代表整包收益. [Original row](https://github.com/HuanHuanHuanFFF/Miner/blob/85eb57dc0bcb220bcd552bf6da82f1d6cb703345/competitions/floatlib/research/RESULTS.md#L127).

## Evidence and further reading / 原始证据

- [competitions/floatlib/research/RESULTS.md](../../archive/competition/competitions/floatlib/research/RESULTS.md) · [original revision](https://github.com/HuanHuanHuanFFF/Miner/blob/85eb57dc0bcb220bcd552bf6da82f1d6cb703345/competitions/floatlib/research/RESULTS.md)

The archive reorganizes existing findings; it does not claim priority or certify a new build. Preserve the original assumptions and exact source revision when citing. See [rights and source scope](../../RIGHTS.md).
