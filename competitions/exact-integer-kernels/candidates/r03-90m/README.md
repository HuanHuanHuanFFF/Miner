# Exact Integer Kernels · 90 分钟优化收尾

2026-12-10 北京时间 17:30:44–19:00:44。目标为同输入综合指令分 **S < 6.557081889669365**，仅研发与公开验证。正式参赛提交、CI 和远端变更均为零。

## 源码与同输入基线

当前总榜 #56 的成绩为 **32.785409448346826**，源码仍由赛方保密。实际起点为最近公开的前总榜冠军 [#50 源码](analysis/public-champion-50.c)，在同一回执输入上的成绩为 **33.863913005465704**。#50 源码 SHA-256 为 `88617bb49e36a06cabd7d84ce6fe504ee337f8f41ad7c55bc72f696db94060c3`。公开工具包固定于 `5a32428ad4aa23bce737d50a738ace24ddeeed2e`。输入种子 664217976 的公开生成器复现了官方输入哈希 `6c2fd53a155205bf43ecf890dcf6cdd85fa44e00913977f89ec76251407da026`。 [官方排行榜](https://conjectures.io/competitions/exact-integer-kernels) · [#56 回执](https://conjectures.io/competitions/exact-integer-kernels/submissions/56) · [回执数据摘录](analysis/score-reference.json)

## 结果

**本轮未达到五倍目标，完整候选正式 S 未测。** 三方向均重写了核心计算。按实际基线，若其余两个函数保持同样的指令成本，且慷慨地将两种架构上被替换的那个函数记为每次 1 条指令，再忽略全部大小及尾部惩罚，单独重写 exp、tanh、sigmoid 的整包分数下界分别为 9.161、9.982、9.624。 [计算及前提](analysis/score-feasibility-result.json)

| 路线 | 可验证结果 | 目前限制 |
|---|---|---|
| 重新约简 exp，再用共享表修正舍入 | 整数表版在 `(-4,-1]` 接受 16,365,479 / 16,777,216 个输入，接受的输出与 #50 一致。集成版另外通过 117,440,512 次覆盖域比较。 | 整数约简和五次宽乘积仍在热路径，完整目标指令数未知。 |
| 共用 sigmoid/tanh 的未舍入尾值 | 双编译路径对覆盖域做 469,762,048 次比对，零差异。 | 原生典型输入耗时为基线 1.12–1.37 倍（sigmoid）和 1.64–4.69 倍（tanh），目标计分未知。 |
| 反求舍入阈值与短表达式 | 逆阈值原型通过 17,149,459 个整段比较及全部边界检查。限制乘法表达式族时，精确证书排除中央域 526 / 1,024 个 sigmoid 单元、1,012 / 1,023 个固定输出指数的 tanh 单元。 | 尾部表约 25 KiB，典型分布命中低。排除范围限于证明所述表达式族。 |

[整数 exp 的源码和证据](exp-reformulation/INTEGER_CANONICAL.md) · [共享尾值交接](rounding/HANDOFF.md) · [反求阈值交接](inverse/HANDOFF.md)

## 指令测量范围

- 两套同种子公开输入用于 RV32IM 汇编逐条重放，新种子 666230 也用于两条 Thumbv6-M 快路径。每个模拟返回值与对应本机编译的 C 探针交叉比对。RV32IM 因子分解 exp 在典型组接受 1,825 / 2,000，假定回退仅加 2 条指令时的 exp 加权均值为 39.14。Thumbv6-M 无符号融合 exp 在相同典型组接受 722 / 2,000，快路径连同探针本身平均 33.84 条，尚未加入原实现的回退成本。
- 两套汇编为 Compiler Explorer Clang 22.1.0 对独立探针的输出。完整 #50 源码导入文件选择器的调用约 54 分钟才恢复，超出共同截止时间。页面恢复时显示 `entry.c` 已载入，调用日志未返回授权弹窗类型。完整 #50 的同工具链汇编与正式候选计分均未完成。
- 标准 Linux runner 复现配方已保存。当前远端默认分支无该赛道的手动工作流，连接器也无派发接口。官方完整 gate、目标尺寸和同输入 S 保持 UNKNOWN。

[RV32IM 逐组结果](analysis/rv32im-666230-summary.json) · [Thumbv6-M 逐组结果](measurement/traces/seed-666230-thumbv6m-v2/REPORT.md) · [原始 trace 校验](analysis/raw-trace-manifest.json) · [官方评测复现入口](measurement/README.md)

初始计划分配约为探索 60%、实现与证明 20%、反证 15%、协调 5%。实际模型 token、缓存拆分与路线级占用未取得精确值，记 UNKNOWN。

