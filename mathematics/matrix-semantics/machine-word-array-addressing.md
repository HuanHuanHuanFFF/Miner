# Machine-word indexing of natural-number matrix loops

**自然数矩阵循环的机字索引与不回卷地址证明**

**Status / 状态:** Historical formal proof and scoped partial results.

A bounded machine-word loop can refine an unbounded Nat specification when every address and arithmetic step is proved valid and a total fallback is kept.

## Result and scope / 结论与适用域

Use actual shape and tensor sizes to derive every row’s legal span and end address before replacing Nat indices with USize. Verify addition and multiplication do not wrap and that getters coincide at legal addresses. Flattening batch and row, or hoisting div/mod of a flat index, cannot silently remove the zero-size, n=0, tail or huge-Nat paths. For odd m, the nonexistent final second row starts exactly at A.size. A tile spanning another batch is safe only if independent unused lanes are truly unobserved and valid output/fallback mappings are kept.

这类证明适用于数组、张量、矩阵向量化的精确实现；长度等式本身不推出元素相等。

## Source-level evidence / 精确声明与验收记录

The following claim–evidence pairs are extracted from the original result register and retain its validation distinctions. IDs are historical cross-reference keys, not research chronology. K denotes [the frozen full source](../../archive/competition/competitions/floatlib/candidates/f01-d5-stream-pack/Kernel.lean) (SHA-256 `8eb63a2fea39f8c483eb16857cb1dcc35ac4a30168ab91046a48aa1cb561e045`).

### M09

机器字循环在不回卷与数组界条件下等于 Nat 循环；不满足准入时保留 Nat 路径，因此支持任意自然数维度

**Evidence and limits / 证据与边界:** K：`Packed10Index.stepNat`、`loop_eq`、`within_eq`、`runDot_eq`；sum 的 `NativeDecodeSumWord.run_eq`. [Original row](https://github.com/HuanHuanHuanFFF/Miner/blob/85eb57dc0bcb220bcd552bf6da82f1d6cb703345/competitions/floatlib/research/RESULTS.md#L43).

### M10

从矩阵 shape、合法 batch/row 与 `nativeA.size < USize.size` 可推出每行的长度、基址和末地址界；空输出、n=0 分支另处理

**Evidence and limits / 证据与边界:** [f01-d4-global8](../../archive/competition/competitions/floatlib/candidates/f01-d4-global8/Kernel.lean)，精确 SHA `f139bc8c…c6ef`；[501 完整结果](../../archive/competition/competitions/floatlib/candidates/f01-d4-global8/window2h-20261022/summary.json)。旧 manifest 的 NOT_RUN 不代表最后结果；当前 K 未采用这一整体守卫版本. [Original row](https://github.com/HuanHuanHuanFFF/Miner/blob/85eb57dc0bcb220bcd552bf6da82f1d6cb703345/competitions/floatlib/research/RESULTS.md#L44).

### M12

`q` 的商余数解码及 packB 的直接索引均有真实边界证明；可外提地址运算、去除重复运行时边界分支

**Evidence and limits / 证据与边界:** K：`Packed10.decode_bounds`、`packB_get`；不得把 Vector 长度等式直接当成元素等式. [Original row](https://github.com/HuanHuanHuanFFF/Miner/blob/85eb57dc0bcb220bcd552bf6da82f1d6cb703345/competitions/floatlib/research/RESULTS.md#L46).

### M28

实际矩阵坐标可构造两数组的strided地址界；机器加乘不回卷与uget=getD连接原Nat循环。入口一次检查可表示范围，超范围回41，因此不删巨大Nat域

**Evidence and limits / 证据与边界:** [f278长薄机器索引](../../archive/competition/competitions/floatlib/candidates/f01-r10-bmm-longthin-usize/Kernel.lean)，40000561390完整PASS；该组未见净收益，数学组件保留. [Original row](https://github.com/HuanHuanHuanFFF/Miner/blob/85eb57dc0bcb220bcd552bf6da82f1d6cb703345/competitions/floatlib/research/RESULTS.md#L80).

### T08

奇数 m 的最后 batch 第二行起点恰为 A.size；两行完整 span 准入必须拒绝该 tile。跨到下一 batch 的未观察 lane 仅在独立链、有效输出映射和独立回退条件下不污染有效值

**Evidence and limits / 证据与边界:** [R4-W01](../../archive/competition/competitions/floatlib/research/materials/20261022/R4-W01/FloatLib_R4-W01/FloatLib_R4-W01_Report_zh.md)的地址引理／17 个解析见证；网页辅助稿自身 NOT_RUN，与 M14 的实际候选验收分开. [Original row](https://github.com/HuanHuanHuanFFF/Miner/blob/85eb57dc0bcb220bcd552bf6da82f1d6cb703345/competitions/floatlib/research/RESULTS.md#L116).

## Evidence and further reading / 原始证据

- [competitions/floatlib/research/RESULTS.md](../../archive/competition/competitions/floatlib/research/RESULTS.md) · [original revision](https://github.com/HuanHuanHuanFFF/Miner/blob/85eb57dc0bcb220bcd552bf6da82f1d6cb703345/competitions/floatlib/research/RESULTS.md)

The archive reorganizes existing findings; it does not claim priority or certify a new build. Preserve the original assumptions and exact source revision when citing. See [rights and source scope](../../RIGHTS.md).
