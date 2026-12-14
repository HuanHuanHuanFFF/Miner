# 研究恢复入口 · 2026-12-15

此分支以 EIK R06 的 256f5df7 为起点，保留此前各赛道提交历史，补入 R01 至 R06 尚未归档的开发材料。各轮 README 反映当时状态。R06 当前记录优先于根目录较早的看板。

```sh
git clone -c core.longpaths=true -c core.autocrlf=false -b codex/research-recovery-20261215-01a2754e https://github.com/HuanHuanHuanFFF/Miner.git Miner
cd Miner
python -B scripts/verify-recovery.py
```

校验使用 Python 标准库，覆盖此次补入的研究文件及下列关键入口。完整版本由 Git 提交固定。重启实验前先核对官方最新规则、基线、公开授权和预算，不沿用旧的执行授权。

## 继续研究

- [Exact Integer Kernels](competitions/exact-integer-kernels/README.md) 从 [R06](competitions/exact-integer-kernels/candidates/r06-macro/README.md) 和 [此前的同输入下界](competitions/exact-integer-kernels/candidates/r05-resume/SCORE-FLOOR.md) 继续。先前预跑、逆阈值分析和追踪证据见 [R03](competitions/exact-integer-kernels/candidates/r03-90m/README.md)。本次补齐早期记录，未产生新成绩。旧的“未同步”描述保留作当时记录。
- [FloatLib](competitions/floatlib/research/RESULTS.md)、[TorchLean](competitions/torchlean/README.md)、[DEFLATE](competitions/deflate/docs/TASK_INDEX.md) 各有独立规则。保留各轮结论与失败记录，运行前读对应赛道说明和 [开发入口](DEVELOPMENT.md)。
- [官方输入准备脚本](competitions/exact-integer-kernels/candidates/r04-4h/measurement/prepare_host_refs.py) 与各轮 README 说明了如何恢复外部依赖。需要联网的下载、工具链、固定环境测试、正式提交和钱包操作都不会因文件校验而运行。
- 本次仅补入研究代码、公开输入、测量结果和技术记录。私人对话、账号用量原文、钱包、私有配置、外部工作区及来源授权不明的附件不在补入范围。旧报告里的绝对路径仅用于历史定位。
