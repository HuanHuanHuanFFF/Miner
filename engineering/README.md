# Engineering / 工程

Each result states its assumptions, evidence, and limits.

## Benchmarking

| Result | 中文 | Evidence scope |
| --- | --- | --- |
| [Compiler lowering and actual callsite scope before performance claims](benchmarking/compile-real-caller-before-attribution.md) | 先查真实调用与编译 lowering，再判定优化机会 | Experimental result |
| [Path coverage, fixed candidates and independent confirmations](benchmarking/coverage-and-frozen-confirmation.md) | 实际路径覆盖、冻结候选与独立确认 | Experimental result |
| [Actual CPU affinity versus outer driver telemetry](benchmarking/isolating-runner-affinity.md) | CPU 绑核请求、驱动器与真实执行进程的遥测区分 | Counterexample |
| [Performance observation changes the measured workload](benchmarking/measurement-observer-effect.md) | 性能观察器效应：插桩比例不等于可回收时间 | Counterexample |
| [Why scoring a mean coordinate is not averaging nonlinear scores](benchmarking/nonlinear-score-aggregate.md) | 为什么非线性评分不能先平均坐标再评价 | Counterexample |
| [Paired ratio calibration and failure of cross-family coefficient transfer](benchmarking/paired-ratio-domain-transfer.md) | 配对比值校准：跨算法族系数失效反例 | Counterexample |

## Formal verification

| Result | 中文 | Evidence scope |
| --- | --- | --- |
| [Proof interface scope: totality, legal output and semantic equivalence](formal-verification/totality-is-not-optimality.md) | 证明接口边界：总性、合法性不等于语义等价或最优性 | Counterexample |
| [Removing unreachable proof dependencies without changing executable bytes](formal-verification/verification-cost-and-dead-proof-dependencies.md) | 不改变 Rust 字节的不可达证明依赖精简 | Experimental result |

## Lossless Compression Engineering

| Result | 中文 | Evidence scope |
| --- | --- | --- |
| [Token count is not encoded size or total encoder time](compression/encoded-size-and-token-count.md) | 更少 token 不等于更少字节或更少编码时间 | Counterexample |
| [LZ77 hash-chain depth, table size and skip trade-offs](compression/hash-chain-search-tradeoffs.md) | LZ77 哈希链深度、扩表与跳步的质量/时间交换 | Experimental result |
| [Match-cache and range-minimum layouts: count reductions without speedups](compression/memory-layout-and-range-cache.md) | 匹配缓存、范围最小值与布局优化的真实成本 | Negative experimental result |
| [Price-aware LZ77 parsing: dynamic programming versus complete encoded cost](compression/price-aware-parser-planning.md) | LZ77 价感知规划：局部价格与实际编码成本 | Negative experimental result |
| [Candidate production versus selection and output visibility in compression](compression/producer-selector-visibility.md) | 压缩候选生成与选择：生产门槛、可见性和输出 | Negative experimental result |
| [Byte-preserving match-finder pipeline with independent proof and timing](compression/proof-preserving-pipeline.md) | 压缩匹配 pipeline：同字节输出、精确证明与独立计时 | Experimental result |

## Research Methods

| Result | 中文 | Evidence scope |
| --- | --- | --- |
| [Evidence-driven research: minimal discriminators and negative results](research-methods/evidence-driven-search.md) | 证据驱动的研究：最小判别实验与可复用负结果 | Experimental result |
| [Pinning exact artifacts and layered verification boundaries](research-methods/pinned-artifacts-and-verification-boundaries.md) | 绑定精确制品：提取、证明、计时与可复核性 | Experimental result |

## Verified Numeric Kernels

| Result | 中文 | Evidence scope |
| --- | --- | --- |
| [Native FP64 exact-dot prototypes: model-level cost and shape heterogeneity](numeric-kernels/exact-model-native-dot-cost.md) | FP64 原生精确点积原型的完整模型成本与形状差异 | Experimental result |
| [Verified floating-point helpers versus whole-kernel performance](numeric-kernels/float32-helper-vs-whole-program.md) | 逐位正确的 Float32 组件不等于整包提速 | Negative experimental result |
| [Exact normalization guards and integration cost](numeric-kernels/normalization-guard-proof-and-cost.md) | 归一化 guard26 的精确义务与完整成本 | Experimental result |
| [Shared sparse-input support: exact work count and amortization](numeric-kernels/sparse-support-shared-gather.md) | 共享稀疏输入支撑：gather 节省与摊销判据 | Mathematical derivation (not fully formalized) |

[Search and cite](../catalog/README.md) · [Original archive](../archive/README.md)
