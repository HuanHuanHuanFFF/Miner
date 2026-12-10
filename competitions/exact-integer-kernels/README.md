# Exact Integer Kernels

目标：用纯整数 C11 实现对全部 binary32 输入逐位正确的 `sigmoid`、`tanh`、`exp`。RV32IM 与 Cortex-M0+ 的指令分取几何均值，S 越低越好；Cortex-M4 只报告。规则见[官方固定工具包](https://github.com/conjectures-io/exact-integer-kernels-miner/blob/5a32428ad4aa23bce737d50a738ace24ddeeed2e/RULES.md)。

- **当前：[r04 五倍目标](candidates/r04-4h/README.md)。** 2026-12-11 核对[官方榜单](https://conjectures.io/competitions/exact-integer-kernels)，总榜 #56 仍未公开源码；[官方评估 168](https://conjectures.io/v1/competitions/exact-integer-kernels/submissions/56/report)在种子 `664217976` 的综合 `S=32.785409448346826`。本项目目标是同输入严格低于 `6.557081889669365`，尚未达成。
- **工程基线：** [公开 #50 源码](https://conjectures.io/v1/competitions/exact-integer-kernels/submissions/50/source)，同种子 [Actions 自对照](https://github.com/HuanHuanHuanFFF/Miner/actions/runs/48650059488)综合 `S=33.863913005465704`。对 #50 的配对不等于对现任冠军的正式配对。
- **前序：[r03 交接](candidates/r03-90m/README.md)**；[评测预跑](candidates/r03-90m/measurement/PREFLIGHT-20261211.md)。尚未在当前分支同步的 r03 本机材料以原工作区为准。r04 的候选、脚本、原始产物按实验分支归档，不覆盖 r03 的历史回执。
