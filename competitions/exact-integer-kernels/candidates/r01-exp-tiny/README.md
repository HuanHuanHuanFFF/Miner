# Exact Integer Kernels 首轮试验

12 月 10 日北京时间约 05:43–05:50。目标是建立榜首基线、验证公开前冠军可复用，并验证一条整数 `exp` 快路径的输出。使用本机已有 MinGW GCC 13.1.0。Token、缓存输入、推理消耗为 UNKNOWN，CI 未启动。

## 官方基线

| 比较 | 综合 S | 证据 |
|---|---:|---|
| 开赛官方基线 | 234.7 | [赛页](https://conjectures.io/competitions/exact-integer-kernels)种子 `20261119` |
| 总榜 #56 与前任 #50 同场 | 32.8 对 33.9，官方比值 0.968× | [#56](https://conjectures.io/competitions/exact-integer-kernels/submissions/56)种子 `664217976` |
| 后续 #62 与 #56 同场 | 33.8 对 32.9 | [#62](https://conjectures.io/competitions/exact-integer-kernels/submissions/62)种子 `491238500` |

`234.7 / 32.8 = 7.16`，综合 S 约降 86.0%，属于跨种子量级对比。按 #56 两次公开分数估算，总榜 3% 门槛对应约 31.8–31.9，正式结果取同种子配对。

约 05:45 读取的官方 [boards](https://conjectures.io/v1/competitions/exact-integer-kernels/boards) 和 [overall](https://conjectures.io/v1/competitions/exact-integer-kernels/leaderboard?board=overall) JSON 正文，保存浏览器显示的 UTF-8 正文。快照发布哈希 `d4e64a8af20a92bdae3f31f3c7caff1703c584ff325c017ffa4c07c94ebb7389`，总榜 promotion 61，submission 56。

| 文件 | SHA-256 |
|---|---|
| `boards.json` | `a22bfb2e3671e4db56f91f9fce70351af23b99e43226c222f80c615bfaf457e8` |
| `overall.json` | `8edbc38658874cb08f41ccf4f7721d6c3f1f0f284f391ce6e0e03557a630868e` |
| 公开 #50 | `88617bb49e36a06cabd7d84ce6fe504ee337f8f41ad7c55bc72f696db94060c3` |
| 公开 #48 | `c858c54e3e0b07b469d4445028a5ddd7c7ce579932bf42d4575cc3044ef61661` |
| 重建 `entry.c` | `da83b2ab02f06b53033316ecbaa9214348b083ff221d8aa4260b8804405e5f79` |

## 候选和验证

以官方按 MIT 或 Apache-2.0 发布的 [前冠军 #50 源码](https://conjectures.io/v1/competitions/exact-integer-kernels/submissions/50/source) 为父本。`build.py` 按源哈希重建候选，改动限于 `exp` 的 `|x| < 2⁻²⁴`。正侧最大输入为 `2⁻²⁴ − 2⁻⁴⁸`，泰勒余项小于 `2⁻⁴⁸`，所以结果在 1 向上的舍入中点之下。负侧 `|x| ≤ 2⁻²⁵` 时由 `exp(−|x|) ≥ 1 − |x|` 得到 1。下一可表示的绝对值多 `2⁻⁴⁸`，余项小于该差，而且整个区间仍高于再下一格的中点，因此舍入到 1 的前驱。

官方工具包固定在 [`5a32428`](https://github.com/conjectures-io/exact-integer-kernels-miner/tree/5a32428ad4aa23bce737d50a738ace24ddeeed2e)，模板 SHA-256 `3c18cfc155333a15fb5e3b8fffa041b793e5892f13f8b4b1c67d5424da0ca2df`，`eik.h` SHA-256 `a87eb20f00a6261f17fdd575cb72bf5f19c78eca6515ac35e2c900a2269c56ca`。两条父本实现分别在 Windows x86-64 上用 GCC `-O2 -ffreestanding -fno-builtin` 编译并执行 `smoke.c`。每条通过 12,288 个模板对照边界样本和 1,048,576 个父本差分样本，随机种子 `0x93b0151f`。正式 gate、全量检查及目标指令计数均为 UNKNOWN。

在临时目录重建和编译。`MODE` 分别设为 `0`、`1` 以覆盖两条父本实现。

```sh
python build.py parent.c entry.c
gcc -std=c11 -O2 -ffreestanding -fno-builtin -include eik.h -Deik_exp=template_exp -Deik_sigmoid=template_sigmoid -Deik_tanh=template_tanh -c template.c -o reference.o
gcc -std=c11 -O2 -ffreestanding -fno-builtin -include eik.h -DEIK_SEL=$MODE -Deik_exp=baseline_exp -Deik_sigmoid=baseline_sigmoid -Deik_tanh=baseline_tanh -c parent.c -o parent.o
gcc -std=c11 -O2 -ffreestanding -fno-builtin -include eik.h -DEIK_SEL=$MODE -c entry.c -o candidate.o
gcc -std=c11 -O2 smoke.c reference.o parent.o candidate.o -o smoke
./smoke
```

此实验优先判别快路径的额外分支能否用宽范围和均匀输入的收益抵消。典型 `exp` 的离零区间占主导，候选给这些调用增加判断。后续优先测 Cortex-M0+ 的主体 `exp` 区间归约与表求值。公开 #50 同场综合 33.9 距估算过线 31.8 约 6.1%，按现有得分量级，整包竞争需要覆盖比本实验更宽的工作。
