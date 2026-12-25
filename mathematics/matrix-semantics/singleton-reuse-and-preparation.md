# Singleton dot products, row reuse and guarded input preparation

**单项点积与行级共享准备**

**Status / 状态:** Historical formal proof and scoped partial results.

The prepared row optimization keeps the exact +0 + product semantics and transports cached input values with getter equality, but cost depends on actual shape coverage.

## Result and scope / 结论与适用域

At n=1 reuse decoded A across columns only after proving stored getters equal original A. Preserve signed zero normalization and NaN replay, not merely ordinary real multiplication. Row callbacks can accept an unboxed Float32 value, but C code inspection is not a measured full cost. A B cache may not be exercised on m=1 case sets. The R13 variant’s actual domain n=1,p>2 is not the p=2 Cross domain.

已完整验的证明与实际成本负例均保留；是否启用只由真实路径和完整分母判断。

## Source-level evidence / 精确声明与验收记录

The following claim–evidence pairs are extracted from the original result register and retain its validation distinctions. IDs are historical cross-reference keys, not research chronology. K denotes [the frozen full source](../../archive/competition/competitions/floatlib/candidates/f01-d5-stream-pack/Kernel.lean) (SHA-256 `8eb63a2fea39f8c483eb16857cb1dcc35ac4a30168ab91046a48aa1cb561e045`).

### M25

乘积不会是sNaN；仅将精确乘积原字−0改成+0即可恢复原+0种子加法。不能把此等式推广到任意原始sNaN。非NaN原生乘积导入与NaN原字回退可组成n=1内积

**Evidence and limits / 证据与边界:** [ff34单项内积](../../archive/competition/competitions/floatlib/candidates/f01-r10-bmm-singleton-native/Kernel.lean)，39994377803完整PASS；[复用已优化标量乘法995d](../../archive/competition/competitions/floatlib/candidates/f01-d10-bmm-singleton-tuned/Kernel.lean)，39998179051完整PASS。旧53d/47d原件不追认通过. [Original row](https://github.com/HuanHuanHuanFFF/Miner/blob/85eb57dc0bcb220bcd552bf6da82f1d6cb703345/competitions/floatlib/research/RESULTS.md#L77).

### M29

行内外提A的原生转换、预转换B并经total map/getD等式读取，仍等于原n=1乘积、负零归一化及NaN原字回退

**Evidence and limits / 证据与边界:** [f448行缓存](../../archive/competition/competitions/floatlib/candidates/f01-d10-bmm-singleton-row-cache/Kernel.lean)与[ce683双侧缓存](../../archive/competition/competitions/floatlib/candidates/f01-d10-bmm-singleton-double-cache/Kernel.lean)，40000065474均完整PASS。853仅3600个n=1输出且m=1，B缓存分支未触发，不能据该组否定其性能机制. [Original row](https://github.com/HuanHuanHuanFFF/Miner/blob/85eb57dc0bcb220bcd552bf6da82f1d6cb703345/competitions/floatlib/research/RESULTS.md#L81).

### M35

n=1 时，每行中、列循环外解码一次的 A 值可作为列回调的 unboxed Float32 参数；展开原 `dotLoop 1`，保留原 `+0 + fa*fb`、结果守卫和 raw replay。行等式可运输到原连续输出前缀及完整规格

**Evidence and limits / 证据与边界:** [8661 源码](../../archive/competition/competitions/floatlib/candidates/f01-r13-n1-prepared-row-output/Kernel.lean)：`R13N1Prepared.onePreparedDot_eq/row_eq/output_eq/output_prefix/core_eq_reference`。完整 gate PASS；[发现组](../../archive/competition/competitions/floatlib/candidates/f01-d7-research/round3h-20261024T112622Z/result-1324009-f01-r13-n1-prepared-row-output-vs-f01-d12-scalar-combined.json)整包=0.997634、BMM=0.993289，未达0.97门槛；statement-build 生成 C 的审查观察到实际共享参数，最终机器成本与该 C 构建的边界仍分开. [Original row](https://github.com/HuanHuanHuanFFF/Miner/blob/85eb57dc0bcb220bcd552bf6da82f1d6cb703345/competitions/floatlib/research/RESULTS.md#L164).

### T07

单遍 checked prepare 的 `out.size=k`、已处理内容等价、终止长度与越界正零不变量可支持去除重复 encode

**Evidence and limits / 证据与边界:** [R2-W04](../../archive/competition/competitions/floatlib/research/materials/20261022/R2-W04/R2-W04/R2-W04.md)有完整证明尝试；原包 Lean 未运行，后续不能继承双遍父本通过状态. [Original row](https://github.com/HuanHuanHuanFFF/Miner/blob/85eb57dc0bcb220bcd552bf6da82f1d6cb703345/competitions/floatlib/research/RESULTS.md#L115).

### M15

Float32→Float→Float32 可用逐元素 raw-word 运行时比较建立本次存储读取等式，无须假设 opaque 转换的一般数值往返定理

**Evidence and limits / 证据与边界:** [checked FloatArray](../../archive/competition/competitions/floatlib/candidates/f01-d2-checked-floatarray/Kernel.lean)、[39663131701 验收索引](../../archive/competition/competitions/floatlib/candidates/f01-d2-checked-floatarray/manifest.json)。单遍 prepare 是另一个尚未完成验收的版本. [Original row](https://github.com/HuanHuanHuanFFF/Miner/blob/85eb57dc0bcb220bcd552bf6da82f1d6cb703345/competitions/floatlib/research/RESULTS.md#L49).

## Evidence and further reading / 原始证据

- [competitions/floatlib/research/RESULTS.md](../../archive/competition/competitions/floatlib/research/RESULTS.md) · [original revision](https://github.com/HuanHuanHuanFFF/Miner/blob/85eb57dc0bcb220bcd552bf6da82f1d6cb703345/competitions/floatlib/research/RESULTS.md)

The archive reorganizes existing findings; it does not claim priority or certify a new build. Preserve the original assumptions and exact source revision when citing. See [rights and source scope](../../RIGHTS.md).
