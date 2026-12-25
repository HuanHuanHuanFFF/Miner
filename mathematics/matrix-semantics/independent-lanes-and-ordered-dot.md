# Independent lane projections for exact tiled dot products

**独立 lane 投影与保持舍入顺序的分块点积**

**Status / 状态:** Historical formal proof and scoped partial results.

Parallelize independent output accumulators, not the floating-point order within one dot. A packed tile is correct when each valid lane projects to its original scalar input/address/order.

## Result and scope / 结论与适用域

For each valid output lane, prove packed B reads exactly the same original B element and every lane update equals one specified scalar step. Padded invalid lanes are irrelevant only when truly unobserved. An induction over k gives each lane’s original ordered dot, including initial +0 and fallback provenance. Vectorization across lanes can therefore preserve exact arithmetic while reassociating a single lane generally cannot.

The source register includes ten lanes, two-row tiles, four-row/two-column and four-row/ten-column layouts, exact small-shape dispatch and short unrolling. Each actual source was accepted independently; component equivalence is not a performance or composition guarantee. The 2×4 and 2×8 implementations were measured slower, despite SIMD evidence.

原始 row-major 结果、有效尾部和每条 chain 的原始字回退必须同时保留。

## Source-level evidence / 精确声明与验收记录

The following claim–evidence pairs are extracted from the original result register and retain its validation distinctions. IDs are historical cross-reference keys, not research chronology. K denotes [the frozen full source](../../archive/competition/competitions/floatlib/candidates/f01-d5-stream-pack/Kernel.lean) (SHA-256 `8eb63a2fea39f8c483eb16857cb1dcc35ac4a30168ab91046a48aa1cb561e045`).

### M11

打包后任意有效 lane 的 B 读取等于原 B 地址，尾块填充不影响有效 lane；十条累加链各自投影等于原序点积

**Evidence and limits / 证据与边界:** K：`Packed10.packB_lane`、`lane_update`、`dot10_lane`、`finish_dot10_lane_fold`. [Original row](https://github.com/HuanHuanHuanFFF/Miner/blob/85eb57dc0bcb220bcd552bf6da82f1d6cb703345/competitions/floatlib/research/RESULTS.md#L45).

### M14

两行四列／两行八列的低高投影、地址映射及各 lane 回退可分别连接原点积，不改变每条链的舍入顺序

**Evidence and limits / 证据与边界:** [2×4 源码](../../archive/competition/competitions/floatlib/candidates/f01-r4-tile2x4/Kernel.lean)、[2×8 源码](../../archive/competition/competitions/floatlib/candidates/f01-r4-tile2x8/Kernel.lean)，[完整验证与负结果](../../archive/competition/competitions/floatlib/research/astra-collab-20261022-r4/checkpoint-04-final.md). [Original row](https://github.com/HuanHuanHuanFFF/Miner/blob/85eb57dc0bcb220bcd552bf6da82f1d6cb703345/competitions/floatlib/research/RESULTS.md#L48).

### M23

按一般shape n≤4或p≤2选择直接有序点积，旁路全矩阵准备/打包；其余采用原逐行路径。两分支均对全部输入与维度满足同一bmmSpec

**Evidence and limits / 证据与边界:** [direct-small](../../archive/competition/competitions/floatlib/candidates/f01-d7-direct-small/Kernel.lean)，d9a80847；802发现、804冻结新seed新runner确认，806/807再次完整PASS. [Original row](https://github.com/HuanHuanHuanFFF/Miner/blob/85eb57dc0bcb220bcd552bf6da82f1d6cb703345/competitions/floatlib/research/RESULTS.md#L68).

### M24

M21实际终点实现与M23直接点积接口可精确组合；直接分支同样接受Inf，原生/软件顺序与NaN回退均由该组合源码的原obligation重新验收

**Evidence and limits / 证据与边界:** [direct-nonnan](../../archive/competition/competitions/floatlib/candidates/f01-d7-direct-nonnan/Kernel.lean)，60f74aa4；807发现、809冻结新seed新runner完整确认PASS；性能不由组件成绩相加. [Original row](https://github.com/HuanHuanHuanFFF/Miner/blob/85eb57dc0bcb220bcd552bf6da82f1d6cb703345/competitions/floatlib/research/RESULTS.md#L69).

### M26

n=0…4的固定有序乘加链逐项等于原Nat dotLoop，保留初始+0、每次舍入及NaN回放；n≥5直接回原循环

**Evidence and limits / 证据与边界:** [d70展开](../../archive/competition/competitions/floatlib/candidates/f01-d10-bmm-small-unroll/Kernel.lean)，39994942866完整PASS；该组BMM慢约0.7%，保留证明、停放运行替换. [Original row](https://github.com/HuanHuanHuanFFF/Miner/blob/85eb57dc0bcb220bcd552bf6da82f1d6cb703345/competitions/floatlib/research/RESULTS.md#L78).

### M32

四个独立行实例的p=2双列可组织为P12输入与八条独立点积链，各lane仍逐k先乘后加；跨batch地址及尾行按各自原字回放

**Evidence and limits / 证据与边界:** [Cross5c5e7071](../../archive/competition/competitions/floatlib/candidates/f01-r11-crossrow-p2-pack12-proof2/Kernel.lean)，40030638967、40037152933完整PASS；不是单条浮点归约重排. [Original row](https://github.com/HuanHuanHuanFFF/Miner/blob/85eb57dc0bcb220bcd552bf6da82f1d6cb703345/competitions/floatlib/research/RESULTS.md#L93).

### M33 (R11)

四行十列的40条独立链可逐行投影为原Packed10点积，块内row-major writer及旧尾部拼成原矩阵；每条链保留+0、k顺序和终点精确回退

**Evidence and limits / 证据与边界:** [actualWide28b81912](../../archive/competition/competitions/floatlib/candidates/f01-r11-wide4-inline-proof3/Kernel.lean)，40043628421 statement、40044330511完整PASS；该源使用原Array Float32四基址，不能据此认定F4面板版本已闭合. [Original row](https://github.com/HuanHuanHuanFFF/Miner/blob/85eb57dc0bcb220bcd552bf6da82f1d6cb703345/competitions/floatlib/research/RESULTS.md#L94).

## Evidence and further reading / 原始证据

- [competitions/floatlib/research/RESULTS.md](../../archive/competition/competitions/floatlib/research/RESULTS.md) · [original revision](https://github.com/HuanHuanHuanFFF/Miner/blob/85eb57dc0bcb220bcd552bf6da82f1d6cb703345/competitions/floatlib/research/RESULTS.md)

The archive reorganizes existing findings; it does not claim priority or certify a new build. Preserve the original assumptions and exact source revision when citing. See [rights and source scope](../../RIGHTS.md).
