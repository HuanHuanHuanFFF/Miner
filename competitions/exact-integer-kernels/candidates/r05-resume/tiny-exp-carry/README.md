# 近零 exp：原始字格上的确定进位

范围 `2^-25 ≤ |x| < 2^-18`，无守卫、无近中点后备。把负侧输入反序、正侧正序接成单调坐标 `u`，令 \(W=2^{18}\)。在这个区间，两个符号各自的连续输出字单位斜率小于 \(1/W\)，且每行不跨输入 binade 或两符号边界。生成器另外直接认证每行端点的 RNE 输出只差 0 或 1。

若某行中第一个高输出的行内字为 `cut`，存入低字偏置 `((low_rank+1)−row_index)*W−cut`；运行时仅用 `(u + packed[u>>18]) >> 18` 得到正确秩，不另取余或作阈值比较。全行常量时直接把加法对齐回其秩。所有计算用 unsigned，生成器证明最终求商的和在非回绕范围。表 **1,792 B**。`generate.py` 的 Decimal 指数有向包络加有理数取整认证端点及每个内部过渡的两侧；单调性补齐其间所有字，无须用任何评分样本。

- 探针 [`probe.c`](probe.c)：两个 #50 selector 各穷举 **117,440,512** 个字，误差 0；独立 exact-c 在所有行内过渡两侧和固定格点共 **3,777** 字再比，误差 0。见 [host.json](host.json)。
- [`entry.c`](entry.c) 保持三函数互相可用，只替换 #50 原 exp 的小输入分派内部，不新增 Typical 外层检查。冻结 SHA-256 `1357b396ef38c497273d96ad269062d0205ef60a4dc69ef0cdc3408e629380ac`。
- 整包主机 [entry-host.json](entry-host.json)：两个 selector 各 **150,994,944** 次稠密 exp 对比及 **196,608** 次三函数固定网格对比，候选启用 GCC UB trap，零差异。该范围与局部独立检查都不能代替全域 gate。

复跑：

```text
python -B generate.py probe.c generated.json
python -B host.py probe.c host.json
python -B build_entry.py entry.c entry-build.json
python -B check_entry.py entry.c entry-host.json
```

只作为 Wide 开销的一次完整、可拆分的实验；不代表三函数主体已提速。须计入码表成本和在同一入口编译后的 CPU 路径。

## 固定工具链：不晋升

[48756963948](https://github.com/HuanHuanHuanFFF/Miner/actions/runs/48756963948)，种子 `1418596728`、静态与目标抽样通过，整包 **34.4032624517 / 33.7707896127**（慢 1.87%）。独立网格无输出差异，同区间 `e=-19` 的正／负两路径，RV32IM 由 `21/21` 到 `23/28` 条，M0+ 由 `28/26` 到 `32/30` 条。tanh 和 sigmoid 的开发网格计数未变。无乘法的进位本身不抵取址和控制流，保留精确构造，不叠加到主体候选。原始 ZIP SHA-256 `5e4d82b05ab37205d15aaee6f7c1220bf71c4b899af980484a29998efcc603fb`。
