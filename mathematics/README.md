# Mathematics / 数学

Each result states its assumptions, evidence, and limits.

## Certified Numerics

| Result | 中文 | Evidence scope |
| --- | --- | --- |
| [Count-binned absolute error improves a uniform power-of-two radius](certified-numerics/binade-binned-error-bound.md) | 按 binade 分组的绝对误差锐化及 2720 单位反例 | Mathematical derivation (not fully formalized) |
| [A positive finite-normal denominator bound for exact normalization](certified-numerics/normalization-positive-finite-denominator.md) | 精确 RMS / LayerNorm 的正规正分母界 | Mathematical derivation (not fully formalized) |
| [Exact quotient rounding cells at power-of-two boundaries](certified-numerics/rounding-cells-power-boundaries.md) | 二次幂目标的精确有理舍入 cell：half / quarter 守卫 | Counterexample |
| [Deterministic binary64 fold enclosure for exact binary32 products](certified-numerics/strict-dyadic-binary64-enclosure.md) | binary32 精确乘积的 binary64 有序累加误差界 | Mathematical derivation (not fully formalized) |

## Exact Integer Arithmetic

| Result | 中文 | Evidence scope |
| --- | --- | --- |
| [Rounding carry as exact exponent packing addition](exact-integer-arithmetic/normal-mul-exponent-carry.md) | 正规数乘法舍入进位可由指数打包加法表达 | Mathematical derivation (not fully formalized) |
| [Exact nonnegative-input dot product with one-sided unsigned offset](exact-integer-arithmetic/one-sided-offset-dot.md) | 非负输入点积的单边整数偏移与 unsigned64 乘积 | Mathematical derivation (not fully formalized) |
| [Sharp length limits for a two-register 32/32-bit split accumulator](exact-integer-arithmetic/overlap-32-accumulator.md) | 32/32 位分割两寄存器累加的精确长度上界 | Mathematical derivation (not fully formalized) |
| [Two signed 15-bit products from one low UInt64 multiplication](exact-integer-arithmetic/paired-15-bit-dot-low-multiply.md) | 一次 UInt64 低乘提取两项 15 位有符号点积 | Mathematical derivation (not fully formalized) |
| [Dyadic rescaling and terminal signed recovery for exact Winograd transforms](exact-integer-arithmetic/winograd-dyadic-rescaling-and-mod128.md) | Winograd 整数域四倍重标度与模 128 终点恢复 | Mathematical derivation (not fully formalized) |
| [Sharp signed-64 block length for split spatial Winograd products](exact-integer-arithmetic/winograd-signed-block-bound.md) | 空间 Winograd 25 位分割的 14 项锐界与 15 通道反例 | Counterexample |

## Floating-Point Arithmetic

| Result | 中文 | Evidence scope |
| --- | --- | --- |
| [Bounded integer products and exact binary32 rounding shortcuts](floating-point/bounded-product-rounding.md) | 24×24 位乘积边界与精确舍入捷径 | Historical formal proof and scoped partial results |
| [Exact dyadic decoding of binary32 normal words](floating-point/exact-dyadic-decode.md) | 正规数二进制精确解码与机字往返 | Historical formal proof and scoped partial results |
| [When exponent separation absorbs a smaller float addend](floating-point/exponent-gap-absorption.md) | 正规浮点加法指数差吸收条件 | Historical formal proof and scoped partial results |
| [Exact bit-field guards for finite and non-NaN binary32 values](floating-point/finite-and-nonnan-word-guards.md) | binary32 有限性、非 NaN 与原字守卫 | Historical formal proof and scoped partial results |
| [A two-state composition law for ordered nearest-even sums inside a binade](floating-point/fixed-binade-parity-composition.md) | 固定 binade 的 RN-even 两状态组合律与前缀证书 | Mathematical derivation (not fully formalized) |
| [NaN payload selection, signaling priority and exact fallback replay](floating-point/nan-payload-signaling-and-replay.md) | NaN payload、signaling 优先级与精确重放 | Historical formal proof and scoped partial results |
| [Native arithmetic with exact result guards and ordered fallback](floating-point/native-arithmetic-result-guards.md) | 原生加乘结果守卫与有序回退 | Historical formal proof and scoped partial results |

## Lossless Compression

| Result | 中文 | Evidence scope |
| --- | --- | --- |
| [Recovering a dynamic-programming match owner from a covering record](lossless-compression/dp-owner-recovery.md) | 动态规划长度赢家的来源恢复条件 | Mathematical derivation (not fully formalized) |
| [An inherited LZ77 match is a length–distance pair, not two independent values](lossless-compression/lz77-overlap-invariant.md) | LZ77 继承重叠匹配的长度距离不变量及反例 | Counterexample |

## Matrix Semantics

| Result | 中文 | Evidence scope |
| --- | --- | --- |
| [Independent lane projections for exact tiled dot products](matrix-semantics/independent-lanes-and-ordered-dot.md) | 独立 lane 投影与保持舍入顺序的分块点积 | Historical formal proof and scoped partial results |
| [Machine-word indexing of natural-number matrix loops](matrix-semantics/machine-word-array-addressing.md) | 自然数矩阵循环的机字索引与不回卷地址证明 | Historical formal proof and scoped partial results |
| [Singleton dot products, row reuse and guarded input preparation](matrix-semantics/singleton-reuse-and-preparation.md) | 单项点积与行级共享准备 | Historical formal proof and scoped partial results |
| [Streaming matrix output with prefix correctness invariants](matrix-semantics/streamed-matrix-output.md) | 连续矩阵输出：前缀不变量和展平等价 | Historical formal proof and scoped partial results |
| [An exact zero certificate for tiny binary32 matrix products](matrix-semantics/underflow-zero-certificate.md) | 极小 binary32 矩阵乘积的下溢零证书 | Historical formal proof and scoped partial results |

## Multiobjective Optimization

| Result | 中文 | Evidence scope |
| --- | --- | --- |
| [A faster point can lose reward in a moving-neighbor Pareto score](multiobjective/nonmonotone-pareto-reward.md) | 移动邻居的非单调分数：更快或更小不保证奖励增加 | Counterexample |

[Search and cite](../catalog/README.md) · [Original archive](../archive/README.md)
