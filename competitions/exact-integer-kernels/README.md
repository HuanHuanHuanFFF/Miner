# Exact Integer Kernels

目标：用纯整数 C11 实现对全部 binary32 输入逐位正确的 `sigmoid`、`tanh`、`exp`。RV32IM 与 Cortex-M0+ 的指令分取几何均值，S 越低越好；Cortex-M4 只报告。规则见[官方固定工具包](https://github.com/conjectures-io/exact-integer-kernels-miner/blob/5a32428ad4aa23bce737d50a738ace24ddeeed2e/RULES.md)。

- **当前：[百倍目标不可达](candidates/r05-resume/SCORE-FLOOR.md)。** 2026-12-11 18:34（北京时间）复核[官方榜单](https://conjectures.io/competitions/exact-integer-kernels)，总榜仍是 #56，源码未公开。[官方评估 168](https://conjectures.io/v1/competitions/exact-integer-kernels/submissions/56/report)在种子 `664217976` 的 `S=32.785409448346826`；同输入百倍要求 `S < 0.32785409448346826`，但合法整包 `S ≥ 1`。已停止研发，不改门槛或口径。
- **工程基线：** [公开 #50 源码](https://conjectures.io/v1/competitions/exact-integer-kernels/submissions/50/source)，同种子 [Actions 自对照](https://github.com/HuanHuanHuanFFF/Miner/actions/runs/48650059488)综合 `S=33.863913005465704`。对 #50 的配对不等于对现任冠军的正式配对。
- **前序：** [r05 五倍阶段记录](candidates/r05-resume/README.md)及 [r04 历史记录](candidates/r04-4h/README.md)。未同步的 r03 证据以原工作区为准；旧回执不覆盖。
- **本机复现：** 实验分支保留公开 #50 原字节。`python -B candidates/r04-4h/measurement/prepare_host_refs.py` 只往忽略目录写入校验过的官方头文件与模板；实际验证参数见各候选的 README。
