# Bounded integer products and exact binary32 rounding shortcuts

**24×24 位乘积边界与精确舍入捷径**

**Status / 状态:** Historical formal proof and scoped partial results.

Once the significand and exponent guards are proved, some full integer rounder operations can be replaced by exact case splits; the constraints are essential.

## Result and scope / 结论与适用域

Two 24-bit significands have product below 2^48. For products in [2^46,2^48), floor(log2(product)) is 46 or 47; a comparison against 2^47 replaces a search within this exact domain. An independent low-scale path uses product < 2^48 and scale ≤123 to prove equality to the general rounder. Removing a syntactic check is justified only when caller premises recover its semantic condition. All special inputs and excluded exponent ranges use the original path.

真实公共版本的证明通过可能仍对应负性能结果。更广 normal guard、边界、位级返回和原义务需精确核查。

## Source-level evidence / 精确声明与验收记录

The following claim–evidence pairs are extracted from the original result register and retain its validation distinctions. IDs are historical cross-reference keys, not research chronology. K denotes [the frozen full source](../../archive/competition/competitions/floatlib/candidates/f01-d5-stream-pack/Kernel.lean) (SHA-256 `8eb63a2fea39f8c483eb16857cb1dcc35ac4a30168ab91046a48aa1cb561e045`).

### M04

`product < 2^48 ∧ scale ≤ 123` 时，低尺度 rounder 与通用 `roundP` 相等；带守卫选择器对所有输入等价

**Evidence and limits / 证据与边界:** K：`LowScale.roundLow_eq`、`roundSelect_eq`、`mul_spec`；不能删掉乘积和尺度前提. [Original row](https://github.com/HuanHuanHuanFFF/Miner/blob/85eb57dc0bcb220bcd552bf6da82f1d6cb703345/competitions/floatlib/research/RESULTS.md#L38).

### M18

从原finiteMantissa定义可证乘积<2^48；外层ex+ey<128排除特殊输入，因此可证明删去两处重复运行时守卫

**Evidence and limits / 证据与边界:** [web-lowguards](../../archive/competition/competitions/floatlib/candidates/f01-r6-web-lowguards/Kernel.lean)，75ddbcff；706完整PASS。逻辑上的乘积/尺度条件仍需证明，不能无条件删除；旧版整包未见稳定收益. [Original row](https://github.com/HuanHuanHuanFFF/Miner/blob/85eb57dc0bcb220bcd552bf6da82f1d6cb703345/competitions/floatlib/research/RESULTS.md#L54).

### M19

对product∈[2^46,2^48)，log2只可能为46或47，可按2^47阈值选择；域外回到原搜索，故新整数roundP/core与原规格相等

**Evidence and limits / 证据与边界:** [normal-mul-proof1](../../archive/competition/competitions/floatlib/candidates/f01-r6-normal-mul-proof1/Kernel.lean)，96865cba；707完整PASS，但整包约慢14%，停放该运行替换. [Original row](https://github.com/HuanHuanHuanFFF/Miner/blob/85eb57dc0bcb220bcd552bf6da82f1d6cb703345/competitions/floatlib/research/RESULTS.md#L56).

### 整数乘法宽正常域与回退闭合

[f90d公共源](../../archive/competition/competitions/floatlib/candidates/f01-r23-dev-outline-public1/Kernel.lean)，40708758777原四义务、两模块、49根公理通过；[精确回执](../../archive/competition/competitions/floatlib/candidates/f01-d7-research/round40m-20261028T142626Z/development-probe2-accepted.json)

**Evidence and limits / 证据与边界:** 未跑新源checksum/25轮，不能继承旧性能；[原生/整数域交叉与两处溢出反例](../../archive/competition/competitions/floatlib/candidates/f01-d7-research/round40m-20261028T142626Z/development-math/NEXT-MUL-INTERFACE.md)只约束假想放宽guard，当前guard正确回退. [Original row](https://github.com/HuanHuanHuanFFF/Miner/blob/85eb57dc0bcb220bcd552bf6da82f1d6cb703345/competitions/floatlib/research/RESULTS.md#L13).

## Evidence and further reading / 原始证据

- [competitions/floatlib/research/RESULTS.md](../../archive/competition/competitions/floatlib/research/RESULTS.md) · [original revision](https://github.com/HuanHuanHuanFFF/Miner/blob/85eb57dc0bcb220bcd552bf6da82f1d6cb703345/competitions/floatlib/research/RESULTS.md)
- [competitions/floatlib/candidates/f01-d7-research/round40m-20261028T142626Z/development-math/NEXT-MUL-INTERFACE.md](../../archive/competition/competitions/floatlib/candidates/f01-d7-research/round40m-20261028T142626Z/development-math/NEXT-MUL-INTERFACE.md) · [original revision](https://github.com/HuanHuanHuanFFF/Miner/blob/85eb57dc0bcb220bcd552bf6da82f1d6cb703345/competitions/floatlib/candidates/f01-d7-research/round40m-20261028T142626Z/development-math/NEXT-MUL-INTERFACE.md)

The archive reorganizes existing findings; it does not claim priority or certify a new build. Preserve the original assumptions and exact source revision when citing. See [rights and source scope](../../RIGHTS.md).
