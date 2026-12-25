# Native arithmetic with exact result guards and ordered fallback

**原生加乘结果守卫与有序回退**

**Status / 状态:** Historical formal proof and scoped partial results.

A finite or non-NaN final value can support a backward condition through an ordered computation, permitting a fast native path and complete exact fallback.

## Result and scope / 结论与适用域

The reference sum starts from +0 and rounds after every input. The reference dot rounds each multiplication and then each addition in the original order. A finite addition or multiplication result implies necessary finite-input conditions for the accepted model; the corresponding backward induction supports finite final guards. In the inspected non-NaN variant the final Inf can also be accepted, provided its exact native/model bridges hold; a NaN terminal word must use the raw-word path. These implications neither authorize reassociation nor erase NaN payload.

验证需绑定每个具体原义务和回退实现，不能用普通数值等号替代逐位规范。已闭合与只局部编译的版本分别保留。

## Source-level evidence / 精确声明与验收记录

The following claim–evidence pairs are extracted from the original result register and retain its validation distinctions. IDs are historical cross-reference keys, not research chronology. K denotes [the frozen full source](../../archive/competition/competitions/floatlib/candidates/f01-d5-stream-pack/Kernel.lean) (SHA-256 `8eb63a2fea39f8c483eb16857cb1dcc35ac4a30168ab91046a48aa1cb561e045`).

### M02

对有限输入，原生 Float32 加法连接 ExecFloat 规格；非有限输入用原软件运算

**Evidence and limits / 证据与边界:** K：`Submission.add_spec`；公开 FloatLib 加法桥的归属保留于源码. [Original row](https://github.com/HuanHuanHuanFFF/Miner/blob/85eb57dc0bcb220bcd552bf6da82f1d6cb703345/competitions/floatlib/research/RESULTS.md#L36).

### M03

原生乘法通过目标指数、精确模型及表示桥连接规格，涵盖有符号零与舍入分支

**Evidence and limits / 证据与边界:** K：`NativeBridge.modelMulFinite`、`toModelNativeMul`、`ofFloat32Mul`、`nativeMul_spec`. [Original row](https://github.com/HuanHuanHuanFFF/Miner/blob/85eb57dc0bcb220bcd552bf6da82f1d6cb703345/competitions/floatlib/research/RESULTS.md#L37).

### M07

原生加法或乘法的结果有限 ⇒ 两个操作数有限，包括零；Inf×0、NaN 和溢出结果不能通过终点守卫

**Evidence and limits / 证据与边界:** K：`FinalFinite.add_finite_inputs`、`mul_finite_inputs`. [Original row](https://github.com/HuanHuanHuanFFF/Miner/blob/85eb57dc0bcb220bcd552bf6da82f1d6cb703345/competitions/floatlib/research/RESULTS.md#L41).

### M08

对从 +0 开始、原顺序逐项舍入的 sum，以及每步先 mul 后 add 的 dot，最终有限性可支撑回溯归纳；否则由原始 Binary32 输入重算

**Evidence and limits / 证据与边界:** K：`NativeFinal.sumLoop_eq`、`dotLoop_eq`、`dot_eq`、`originalSum_spec`. [Original row](https://github.com/HuanHuanHuanFFF/Miner/blob/85eb57dc0bcb220bcd552bf6da82f1d6cb703345/competitions/floatlib/research/RESULTS.md#L42).

### M21

非NaN原生add/mul连接实际Model/ExecFloat规格，包含Inf；终点非NaN反推各步所需条件，原顺序sum/dot可接受Inf终点而不重算，NaN仍回到原始字

**Evidence and limits / 证据与边界:** [nonnan-runtime](../../archive/competition/competitions/floatlib/candidates/f01-r7-nonnan-runtime/Kernel.lean)，c7605688；805、807完整PASS；首次运算桥bb199701仅编译阶段，集成接受另计. [Original row](https://github.com/HuanHuanHuanFFF/Miner/blob/85eb57dc0bcb220bcd552bf6da82f1d6cb703345/competitions/floatlib/research/RESULTS.md#L66).

### T10

非NaN原始字包含Inf，可精确往返；native add/mul结果非NaN可推出两个输入非NaN

**Evidence and limits / 证据与边界:** [notnan-probe](../../archive/competition/competitions/floatlib/candidates/f01-d6-notnan-probe/Kernel.lean)，dfef26d5；706 statement PASS。该R6探针自身仅数学桥；当时缺的允许Inf操作规格桥已由R7 M21实际完整闭合，不回写R6原件. [Original row](https://github.com/HuanHuanHuanFFF/Miner/blob/85eb57dc0bcb220bcd552bf6da82f1d6cb703345/competitions/floatlib/research/RESULTS.md#L118).

### T19

对任意native参数，ofFloat32无条件保持实际add/mul；exact native image对原序运算闭合，故原始+0及各非NaN读入字允许sum/dot/BMM直接导入native结果，途中和终点可NaN

**Evidence and limits / 证据与边界:** MR11/W12精确普通编译与269项原公理报告已核；W12c公共宿主另实际验原四spec及41项公理。任意raw初值须保留image条件，4792实际矩阵扫描和3d9单遍sum不继承公共宿主的新Lean或完整gate/收益. [Original row](https://github.com/HuanHuanHuanFFF/Miner/blob/85eb57dc0bcb220bcd552bf6da82f1d6cb703345/competitions/floatlib/research/RESULTS.md#L132).

### T20

旧decoder低分支拒绝考虑UInt32幅值减1回绕后仍蕴含finite；任意native前态可与原始非NaN逐步精确相加，首次原始NaN的实际修复必quiet

**Evidence and limits / 证据与边界:** MR12/W12b成功快照及369项原公理报告已核；3d9的9条新循环/映射/spec定理仍未编译，右quiet与右signaling的原始优先级反例保留. [Original row](https://github.com/HuanHuanHuanFFF/Miner/blob/85eb57dc0bcb220bcd552bf6da82f1d6cb703345/competitions/floatlib/research/RESULTS.md#L133).

## Evidence and further reading / 原始证据

- [competitions/floatlib/research/RESULTS.md](../../archive/competition/competitions/floatlib/research/RESULTS.md) · [original revision](https://github.com/HuanHuanHuanFFF/Miner/blob/85eb57dc0bcb220bcd552bf6da82f1d6cb703345/competitions/floatlib/research/RESULTS.md)

The archive reorganizes existing findings; it does not claim priority or certify a new build. Preserve the original assumptions and exact source revision when citing. See [rights and source scope](../../RIGHTS.md).
