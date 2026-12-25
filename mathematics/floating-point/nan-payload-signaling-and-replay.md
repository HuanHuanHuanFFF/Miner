# NaN payload selection, signaling priority and exact fallback replay

**NaN payload、signaling 优先级与精确重放**

**Status / 状态:** Historical formal proof and scoped partial results.

Quiet NaN can stop a particular multiply-then-add dot replay, but it need not absorb a raw input sum: a later signaling NaN can change the selected payload.

## Result and scope / 结论与适用域

For the inspected FloatLib word semantics, multiplication produces no signaling NaN. In a dot, every later term comes from multiplication, and the quiet-NaN replay result may absorb later terms while preserving its sign/payload. In a raw-word sum, later sNaNs can take priority instead. For a +0-seeded sum with at least one original sNaN, a mathematical reserve states the result is the quieted last original sNaN; the no-sNaN branch does not determine the result.

For n=1 dot, the exact product word is preserved except that raw −0 becomes +0 when added to seed +0. This is not a rule for arbitrary raw sNaN. One cannot recover sign/payload from canonical image equivalence. Save original raw words and the exact order, and use certified conditional replay instead of a general algebraic absorbing-law assumption.

已接受的完整版本、仅独立 proof audit 以及尚未集成的语义传输在下表严格区分。

## Source-level evidence / 精确声明与验收记录

The following claim–evidence pairs are extracted from the original result register and retain its validation distinctions. IDs are historical cross-reference keys, not research chronology. K denotes [the frozen full source](../../archive/competition/competitions/floatlib/candidates/f01-d5-stream-pack/Kernel.lean) (SHA-256 `8eb63a2fea39f8c483eb16857cb1dcc35ac4a30168ab91046a48aa1cb561e045`).

### M22

binary32乘法结果不会是signaling NaN；quiet NaN可吸收后续所有先乘后加项。因此实际Nat点积回放在quiet NaN时停止，仍逐位等于原fold，涵盖sign/payload及任意长度/地址默认值

**Evidence and limits / 证据与边界:** [nan-replay-fullpath](../../archive/competition/competitions/floatlib/candidates/f01-r7-nan-replay-fullpath/Kernel.lean)，9a2a05cd；806/808原版public-v2完整PASS；不能套用于含后续原始sNaN的一般sum. [Original row](https://github.com/HuanHuanHuanFFF/Miner/blob/85eb57dc0bcb220bcd552bf6da82f1d6cb703345/competitions/floatlib/research/RESULTS.md#L67).

### M25

乘积不会是sNaN；仅将精确乘积原字−0改成+0即可恢复原+0种子加法。不能把此等式推广到任意原始sNaN。非NaN原生乘积导入与NaN原字回退可组成n=1内积

**Evidence and limits / 证据与边界:** [ff34单项内积](../../archive/competition/competitions/floatlib/candidates/f01-r10-bmm-singleton-native/Kernel.lean)，39994377803完整PASS；[复用已优化标量乘法995d](../../archive/competition/competitions/floatlib/candidates/f01-d10-bmm-singleton-tuned/Kernel.lean)，39998179051完整PASS。旧53d/47d原件不追认通过. [Original row](https://github.com/HuanHuanHuanFFF/Miner/blob/85eb57dc0bcb220bcd552bf6da82f1d6cb703345/competitions/floatlib/research/RESULTS.md#L77).

### T11

quiet NaN并非一般sum的吸收元；后续signaling NaN可优先替换它。dot各乘积已quiet时才有潜在后缀吸收

**Evidence and limits / 证据与边界:** [R6原文交接](../../archive/competition/competitions/floatlib/research/astra-collab-20261022-r6/checkpoint-09-web-complete.md)：四个原件包已校验。R6当时NaN decode、quiet幂等及mul无signaling桥未闭合；R7 M22已由真实完整gate闭合，R6原始记录仍保留. [Original row](https://github.com/HuanHuanHuanFFF/Miner/blob/85eb57dc0bcb220bcd552bf6da82f1d6cb703345/competitions/floatlib/research/RESULTS.md#L119).

### T12

已有quiet NaN的原始sum前缀之后，只需按原序扫描后续sNaN并取最后quieted word

**Evidence and limits / 证据与边界:** MR02/W02精确源编译及公理日志闭合；新Nat适配0fe仍NOT_RUN. [Original row](https://github.com/HuanHuanHuanFFF/Miner/blob/85eb57dc0bcb220bcd552bf6da82f1d6cb703345/competitions/floatlib/research/RESULTS.md#L125).

### T13

+0起点的一般sum只要含原始sNaN，完整结果等于最后原始sNaN quiet后的word

**Evidence and limits / 证据与边界:** MR03/W03；none分支只排除原始sNaN，不能由此决定求和值. [Original row](https://github.com/HuanHuanHuanFFF/Miner/blob/85eb57dc0bcb220bcd552bf6da82f1d6cb703345/competitions/floatlib/research/RESULTS.md#L126).

### T15

add/mul到native的全输入canonical同态及首次NaN事件的实际raw修复

**Evidence and limits / 证据与边界:** MR05/W05；不能由投影相等直接恢复原NaN符号/payload，a4映射探针NOT_RUN. [Original row](https://github.com/HuanHuanHuanFFF/Miner/blob/85eb57dc0bcb220bcd552bf6da82f1d6cb703345/competitions/floatlib/research/RESULTS.md#L128).

### T16

对任意正K，保存真实块起点与前态的失败块完整raw后缀重放满足原sumSpec

**Evidence and limits / 证据与边界:** MR07/W07源码/日志闭合；不是块和重关联，当前无运行候选或完整成本结果. [Original row](https://github.com/HuanHuanHuanFFF/Miner/blob/85eb57dc0bcb220bcd552bf6da82f1d6cb703345/competitions/floatlib/research/RESULTS.md#L129).

### T17

固定K=32的Array Float32 flat/Nat/USize wrappers，对相同任意UInt32 fallback等价

**Evidence and limits / 证据与边界:** MR08/W08b后续闭合原gap；仍缺与原raw sumSpec的组合桥，给定fallback值也未证明惰性冷路计算. [Original row](https://github.com/HuanHuanHuanFFF/Miner/blob/85eb57dc0bcb220bcd552bf6da82f1d6cb703345/competitions/floatlib/research/RESULTS.md#L130).

### T18

实际逐步mul结果永非sNaN，初项add(+0,product)等于仅把product的raw负零改成正零；其他符号/payload原样保留

**Evidence and limits / 证据与边界:** MR10/W10/W10b精确普通编译及218/26项原公理日志已核；完整原单位有policy/依赖体积问题，最小允许适配与n=1整合仍NOT_RUN，性能UNKNOWN. [Original row](https://github.com/HuanHuanHuanFFF/Miner/blob/85eb57dc0bcb220bcd552bf6da82f1d6cb703345/competitions/floatlib/research/RESULTS.md#L131).

### M33 (R12)

原字 NaN 选择保持 signaling 优先级、payload 和符号；冷分支复用既有选择证明，普通路径仍由认证的结果守卫连接规格。`nativeMul` 的数值 converter 由全输入 `convert_eq` 接回原转换

**Evidence and limits / 证据与边界:** df5c 的 `DWordNaN.selected_add/selected_mul`、`ScalarNaN.add_spec/mul_spec`、`nativeMul_spec`、`mul_spec`；[R12 证明归属与验收](../../archive/competition/competitions/floatlib/candidates/f01-d7-research/round6h-20261024T051445Z/astra-r12-conclusions.json)。复用资产不作为新发明. [Original row](https://github.com/HuanHuanHuanFFF/Miner/blob/85eb57dc0bcb220bcd552bf6da82f1d6cb703345/competitions/floatlib/research/RESULTS.md#L162).

## Evidence and further reading / 原始证据

- [competitions/floatlib/research/RESULTS.md](../../archive/competition/competitions/floatlib/research/RESULTS.md) · [original revision](https://github.com/HuanHuanHuanFFF/Miner/blob/85eb57dc0bcb220bcd552bf6da82f1d6cb703345/competitions/floatlib/research/RESULTS.md)
- [competitions/floatlib/candidates/f01-d7-research/math-reserve-index.md](../../archive/competition/competitions/floatlib/candidates/f01-d7-research/math-reserve-index.md) · [original revision](https://github.com/HuanHuanHuanFFF/Miner/blob/85eb57dc0bcb220bcd552bf6da82f1d6cb703345/competitions/floatlib/candidates/f01-d7-research/math-reserve-index.md)

The archive reorganizes existing findings; it does not claim priority or certify a new build. Preserve the original assumptions and exact source revision when citing. See [rights and source scope](../../RIGHTS.md).
