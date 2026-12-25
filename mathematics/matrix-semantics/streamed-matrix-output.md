# Streaming matrix output with prefix correctness invariants

**连续矩阵输出：前缀不变量和展平等价**

**Status / 状态:** Historical formal proof and scoped partial results.

An output writer can be fused with matrix computation if its written prefix has both the expected size and original element sequence.

## Result and scope / 结论与适用域

For each appended group or row, maintain a prefix invariant: output.size equals the number of original elements emitted and every written entry equals the original flat sequence. Induct across complete groups and handle valid tail columns/rows independently. This proves equivalence of batch/row loops and original flat-q construction, not merely shape equality.

The concrete fused writers compute each group once and emit only valid entries without changing a dot’s order. Some serial stages or temporary objects remain: e.g. the p=2 Cross fused writer still has its W8 object. No extra allocation removal may be inferred just from the mathematical prefix proof. Recorded full gates can coexist with slower end-to-end runs.

## Source-level evidence / 精确声明与验收记录

The following claim–evidence pairs are extracted from the original result register and retain its validation distinctions. IDs are historical cross-reference keys, not research chronology. K denotes [the frozen full source](../../archive/competition/competitions/floatlib/candidates/f01-d5-stream-pack/Kernel.lean) (SHA-256 `8eb63a2fea39f8c483eb16857cb1dcc35ac4a30168ab91046a48aa1cb561e045`).

### M13

给定任意 tiles，按 batch/row 生成并展平的整个输出向量等于原 flat-q 构造；再把行号展平成 `b*m+i`，逐行计算与消费 tiles 仍等价

**Evidence and limits / 证据与边界:** K：`RowOutput.output_eq`、`core_eq`、`RowStream.core_eq`、最终 `bmm_spec`；包括零维及一般形状. [Original row](https://github.com/HuanHuanHuanFFF/Miner/blob/85eb57dc0bcb220bcd552bf6da82f1d6cb703345/competitions/floatlib/research/RESULTS.md#L47).

### M27

按行共享商余数与基地址后，Vector.flatMap的完整输出等于原平坦DirectSmall；包括空输出、n=0和任意Nat维度

**Evidence and limits / 证据与边界:** [a066按行寻址](../../archive/competition/competitions/floatlib/candidates/f01-d10-bmm-direct-rows/Kernel.lean)，39996680317、40003013355、40003240475三组完整PASS。矩阵快约7.4%/6.5%/10.8%，未据此更换保留版本. [Original row](https://github.com/HuanHuanHuanFFF/Miner/blob/85eb57dc0bcb220bcd552bf6da82f1d6cb703345/competitions/floatlib/research/RESULTS.md#L79).

### M30

数组前缀同时维持长度及所有已写元素等于原平坦输出；逐组只计算一次F10并emit有效尾列，可连续写出而不改变舍入及NaN回放

**Evidence and limits / 证据与边界:** [连续writer5b7d926c](../../archive/competition/competitions/floatlib/candidates/f01-d11-bmm-fused-output-proof3/Kernel.lean)，40027315361、40032766690完整PASS；精确回执见[R11实现交接](../../archive/competition/competitions/floatlib/candidates/f01-d7-research/round7h-20261023T193125Z/review-output-final-math-handoff.md). [Original row](https://github.com/HuanHuanHuanFFF/Miner/blob/85eb57dc0bcb220bcd552bf6da82f1d6cb703345/competitions/floatlib/research/RESULTS.md#L91).

### M34 (R11)

先按batch再按row遍历，与原flattened-row输出逐项相等，可用batch基址与行偏移替代逐行商余数；空维度与巨大Nat域仍由总定义覆盖

**Evidence and limits / 证据与边界:** [batch-row ad323bf0](../../archive/competition/competitions/floatlib/candidates/f01-d11-bmm-direct-batch-rows-proof2/Kernel.lean)，40042916169完整PASS；原1c54仅证明失败，不改写为已通过. [Original row](https://github.com/HuanHuanHuanFFF/Miner/blob/85eb57dc0bcb220bcd552bf6da82f1d6cb703345/competitions/floatlib/research/RESULTS.md#L95).

### M34 (R13)

对原 p=2 Cross 分支，每组原 `blockRows` 只算一次，八个原字按有效尾行直接推入最终数组；`Prefix` 证明长度和逐元素原序等价，不需要保存全部 W8 后二次遍历

**Evidence and limits / 证据与边界:** [3c5e 源码](../../archive/competition/competitions/floatlib/candidates/f01-r13-cross-fused-output/Kernel.lean)：`R13CrossFused.emitRow_prefix/emitBlock_prefix/output_prefix/core_eq_reference`。完整 gate PASS，但[发现组](../../archive/competition/competitions/floatlib/candidates/f01-d7-research/round3h-20261024T112622Z/result-1324007-f01-r13-cross-fused-output-vs-f01-d12-scalar-combined.json)整包/df5c=1.001426、BMM=1.008952，停放；W8 本身仍存在，不能宣称省去额外 W8 分配. [Original row](https://github.com/HuanHuanHuanFFF/Miner/blob/85eb57dc0bcb220bcd552bf6da82f1d6cb703345/competitions/floatlib/research/RESULTS.md#L163).

### M35

n=1 时，每行中、列循环外解码一次的 A 值可作为列回调的 unboxed Float32 参数；展开原 `dotLoop 1`，保留原 `+0 + fa*fb`、结果守卫和 raw replay。行等式可运输到原连续输出前缀及完整规格

**Evidence and limits / 证据与边界:** [8661 源码](../../archive/competition/competitions/floatlib/candidates/f01-r13-n1-prepared-row-output/Kernel.lean)：`R13N1Prepared.onePreparedDot_eq/row_eq/output_eq/output_prefix/core_eq_reference`。完整 gate PASS；[发现组](../../archive/competition/competitions/floatlib/candidates/f01-d7-research/round3h-20261024T112622Z/result-1324009-f01-r13-n1-prepared-row-output-vs-f01-d12-scalar-combined.json)整包=0.997634、BMM=0.993289，未达0.97门槛；statement-build 生成 C 的审查观察到实际共享参数，最终机器成本与该 C 构建的边界仍分开. [Original row](https://github.com/HuanHuanHuanFFF/Miner/blob/85eb57dc0bcb220bcd552bf6da82f1d6cb703345/competitions/floatlib/research/RESULTS.md#L164).

### 实际矩阵缓存与输出连接

[R23分源验收](../../archive/competition/competitions/floatlib/candidates/f01-d7-research/round40m-20261028T142626Z/development-matrix-proof-status.json)：producer5、机字输出→Nat3、条件Prefix3根分别重放及公理通过

**Evidence and limits / 证据与边界:** 无条件reader仍4处right-lane finish目标，完整新publicBMM未闭，不能把不同源片段通过视作组合已验. [Original row](https://github.com/HuanHuanHuanFFF/Miner/blob/85eb57dc0bcb220bcd552bf6da82f1d6cb703345/competitions/floatlib/research/RESULTS.md#L14).

## Evidence and further reading / 原始证据

- [competitions/floatlib/research/RESULTS.md](../../archive/competition/competitions/floatlib/research/RESULTS.md) · [original revision](https://github.com/HuanHuanHuanFFF/Miner/blob/85eb57dc0bcb220bcd552bf6da82f1d6cb703345/competitions/floatlib/research/RESULTS.md)

The archive reorganizes existing findings; it does not claim priority or certify a new build. Preserve the original assumptions and exact source revision when citing. See [rights and source scope](../../RIGHTS.md).
