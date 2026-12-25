# Results by topic / 按主题检索

## Benchmarking

| Result | 中文 | Evidence scope |
| --- | --- | --- |
| [Compiler lowering and actual callsite scope before performance claims](../engineering/benchmarking/compile-real-caller-before-attribution.md) | 先查真实调用与编译 lowering，再判定优化机会 | Experimental result |
| [Path coverage, fixed candidates and independent confirmations](../engineering/benchmarking/coverage-and-frozen-confirmation.md) | 实际路径覆盖、冻结候选与独立确认 | Experimental result |
| [Actual CPU affinity versus outer driver telemetry](../engineering/benchmarking/isolating-runner-affinity.md) | CPU 绑核请求、驱动器与真实执行进程的遥测区分 | Counterexample |
| [Performance observation changes the measured workload](../engineering/benchmarking/measurement-observer-effect.md) | 性能观察器效应：插桩比例不等于可回收时间 | Counterexample |
| [Why scoring a mean coordinate is not averaging nonlinear scores](../engineering/benchmarking/nonlinear-score-aggregate.md) | 为什么非线性评分不能先平均坐标再评价 | Counterexample |
| [Paired ratio calibration and failure of cross-family coefficient transfer](../engineering/benchmarking/paired-ratio-domain-transfer.md) | 配对比值校准：跨算法族系数失效反例 | Counterexample |

## Certified Numerics

| Result | 中文 | Evidence scope |
| --- | --- | --- |
| [Count-binned absolute error improves a uniform power-of-two radius](../mathematics/certified-numerics/binade-binned-error-bound.md) | 按 binade 分组的绝对误差锐化及 2720 单位反例 | Mathematical derivation (not fully formalized) |
| [A positive finite-normal denominator bound for exact normalization](../mathematics/certified-numerics/normalization-positive-finite-denominator.md) | 精确 RMS / LayerNorm 的正规正分母界 | Mathematical derivation (not fully formalized) |
| [Exact quotient rounding cells at power-of-two boundaries](../mathematics/certified-numerics/rounding-cells-power-boundaries.md) | 二次幂目标的精确有理舍入 cell：half / quarter 守卫 | Counterexample |
| [Deterministic binary64 fold enclosure for exact binary32 products](../mathematics/certified-numerics/strict-dyadic-binary64-enclosure.md) | binary32 精确乘积的 binary64 有序累加误差界 | Mathematical derivation (not fully formalized) |

## Exact Integer Arithmetic

| Result | 中文 | Evidence scope |
| --- | --- | --- |
| [Rounding carry as exact exponent packing addition](../mathematics/exact-integer-arithmetic/normal-mul-exponent-carry.md) | 正规数乘法舍入进位可由指数打包加法表达 | Mathematical derivation (not fully formalized) |
| [Exact nonnegative-input dot product with one-sided unsigned offset](../mathematics/exact-integer-arithmetic/one-sided-offset-dot.md) | 非负输入点积的单边整数偏移与 unsigned64 乘积 | Mathematical derivation (not fully formalized) |
| [Sharp length limits for a two-register 32/32-bit split accumulator](../mathematics/exact-integer-arithmetic/overlap-32-accumulator.md) | 32/32 位分割两寄存器累加的精确长度上界 | Mathematical derivation (not fully formalized) |
| [Two signed 15-bit products from one low UInt64 multiplication](../mathematics/exact-integer-arithmetic/paired-15-bit-dot-low-multiply.md) | 一次 UInt64 低乘提取两项 15 位有符号点积 | Mathematical derivation (not fully formalized) |
| [Dyadic rescaling and terminal signed recovery for exact Winograd transforms](../mathematics/exact-integer-arithmetic/winograd-dyadic-rescaling-and-mod128.md) | Winograd 整数域四倍重标度与模 128 终点恢复 | Mathematical derivation (not fully formalized) |
| [Sharp signed-64 block length for split spatial Winograd products](../mathematics/exact-integer-arithmetic/winograd-signed-block-bound.md) | 空间 Winograd 25 位分割的 14 项锐界与 15 通道反例 | Counterexample |

## Floating-Point Arithmetic

| Result | 中文 | Evidence scope |
| --- | --- | --- |
| [Bounded integer products and exact binary32 rounding shortcuts](../mathematics/floating-point/bounded-product-rounding.md) | 24×24 位乘积边界与精确舍入捷径 | Historical formal proof and scoped partial results |
| [Exact dyadic decoding of binary32 normal words](../mathematics/floating-point/exact-dyadic-decode.md) | 正规数二进制精确解码与机字往返 | Historical formal proof and scoped partial results |
| [When exponent separation absorbs a smaller float addend](../mathematics/floating-point/exponent-gap-absorption.md) | 正规浮点加法指数差吸收条件 | Historical formal proof and scoped partial results |
| [Exact bit-field guards for finite and non-NaN binary32 values](../mathematics/floating-point/finite-and-nonnan-word-guards.md) | binary32 有限性、非 NaN 与原字守卫 | Historical formal proof and scoped partial results |
| [A two-state composition law for ordered nearest-even sums inside a binade](../mathematics/floating-point/fixed-binade-parity-composition.md) | 固定 binade 的 RN-even 两状态组合律与前缀证书 | Mathematical derivation (not fully formalized) |
| [NaN payload selection, signaling priority and exact fallback replay](../mathematics/floating-point/nan-payload-signaling-and-replay.md) | NaN payload、signaling 优先级与精确重放 | Historical formal proof and scoped partial results |
| [Native arithmetic with exact result guards and ordered fallback](../mathematics/floating-point/native-arithmetic-result-guards.md) | 原生加乘结果守卫与有序回退 | Historical formal proof and scoped partial results |

## Formal verification

| Result | 中文 | Evidence scope |
| --- | --- | --- |
| [Proof interface scope: totality, legal output and semantic equivalence](../engineering/formal-verification/totality-is-not-optimality.md) | 证明接口边界：总性、合法性不等于语义等价或最优性 | Counterexample |
| [Removing unreachable proof dependencies without changing executable bytes](../engineering/formal-verification/verification-cost-and-dead-proof-dependencies.md) | 不改变 Rust 字节的不可达证明依赖精简 | Experimental result |

## Lossless Compression

| Result | 中文 | Evidence scope |
| --- | --- | --- |
| [Recovering a dynamic-programming match owner from a covering record](../mathematics/lossless-compression/dp-owner-recovery.md) | 动态规划长度赢家的来源恢复条件 | Mathematical derivation (not fully formalized) |
| [An inherited LZ77 match is a length–distance pair, not two independent values](../mathematics/lossless-compression/lz77-overlap-invariant.md) | LZ77 继承重叠匹配的长度距离不变量及反例 | Counterexample |

## Lossless Compression Engineering

| Result | 中文 | Evidence scope |
| --- | --- | --- |
| [Token count is not encoded size or total encoder time](../engineering/compression/encoded-size-and-token-count.md) | 更少 token 不等于更少字节或更少编码时间 | Counterexample |
| [LZ77 hash-chain depth, table size and skip trade-offs](../engineering/compression/hash-chain-search-tradeoffs.md) | LZ77 哈希链深度、扩表与跳步的质量/时间交换 | Experimental result |
| [Match-cache and range-minimum layouts: count reductions without speedups](../engineering/compression/memory-layout-and-range-cache.md) | 匹配缓存、范围最小值与布局优化的真实成本 | Negative experimental result |
| [Price-aware LZ77 parsing: dynamic programming versus complete encoded cost](../engineering/compression/price-aware-parser-planning.md) | LZ77 价感知规划：局部价格与实际编码成本 | Negative experimental result |
| [Candidate production versus selection and output visibility in compression](../engineering/compression/producer-selector-visibility.md) | 压缩候选生成与选择：生产门槛、可见性和输出 | Negative experimental result |
| [Byte-preserving match-finder pipeline with independent proof and timing](../engineering/compression/proof-preserving-pipeline.md) | 压缩匹配 pipeline：同字节输出、精确证明与独立计时 | Experimental result |

## Matrix Semantics

| Result | 中文 | Evidence scope |
| --- | --- | --- |
| [Independent lane projections for exact tiled dot products](../mathematics/matrix-semantics/independent-lanes-and-ordered-dot.md) | 独立 lane 投影与保持舍入顺序的分块点积 | Historical formal proof and scoped partial results |
| [Machine-word indexing of natural-number matrix loops](../mathematics/matrix-semantics/machine-word-array-addressing.md) | 自然数矩阵循环的机字索引与不回卷地址证明 | Historical formal proof and scoped partial results |
| [Singleton dot products, row reuse and guarded input preparation](../mathematics/matrix-semantics/singleton-reuse-and-preparation.md) | 单项点积与行级共享准备 | Historical formal proof and scoped partial results |
| [Streaming matrix output with prefix correctness invariants](../mathematics/matrix-semantics/streamed-matrix-output.md) | 连续矩阵输出：前缀不变量和展平等价 | Historical formal proof and scoped partial results |
| [An exact zero certificate for tiny binary32 matrix products](../mathematics/matrix-semantics/underflow-zero-certificate.md) | 极小 binary32 矩阵乘积的下溢零证书 | Historical formal proof and scoped partial results |

## Multiobjective Optimization

| Result | 中文 | Evidence scope |
| --- | --- | --- |
| [A faster point can lose reward in a moving-neighbor Pareto score](../mathematics/multiobjective/nonmonotone-pareto-reward.md) | 移动邻居的非单调分数：更快或更小不保证奖励增加 | Counterexample |

## Research Methods

| Result | 中文 | Evidence scope |
| --- | --- | --- |
| [Evidence-driven research: minimal discriminators and negative results](../engineering/research-methods/evidence-driven-search.md) | 证据驱动的研究：最小判别实验与可复用负结果 | Experimental result |
| [Pinning exact artifacts and layered verification boundaries](../engineering/research-methods/pinned-artifacts-and-verification-boundaries.md) | 绑定精确制品：提取、证明、计时与可复核性 | Experimental result |

## Verified Numeric Kernels

| Result | 中文 | Evidence scope |
| --- | --- | --- |
| [Native FP64 exact-dot prototypes: model-level cost and shape heterogeneity](../engineering/numeric-kernels/exact-model-native-dot-cost.md) | FP64 原生精确点积原型的完整模型成本与形状差异 | Experimental result |
| [Verified floating-point helpers versus whole-kernel performance](../engineering/numeric-kernels/float32-helper-vs-whole-program.md) | 逐位正确的 Float32 组件不等于整包提速 | Negative experimental result |
| [Exact normalization guards and integration cost](../engineering/numeric-kernels/normalization-guard-proof-and-cost.md) | 归一化 guard26 的精确义务与完整成本 | Experimental result |
| [Shared sparse-input support: exact work count and amortization](../engineering/numeric-kernels/sparse-support-shared-gather.md) | 共享稀疏输入支撑：gather 节省与摊销判据 | Mathematical derivation (not fully formalized) |

