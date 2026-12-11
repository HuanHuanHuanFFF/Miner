# Wide 近零 tanh：一个词的舍入秩

范围：`2^-12 ≤ |x| < 2^-7` 的五个完整指数区间。不是直接返回近似实数，也无近中点退回；只对预先证明的区间查一次表并比较阈值，两符号共用。独立于 Typical 主体路线，不能单独把整包压到五倍目标。

固定输入指数 `e`，输入 ULP 为 \(U=2^{e-23}\)。按输入词取 \(d=(x-\tanh x)/U\)，其增加量小于 \(2^{2e+2}\) 乘输入字步数，因为 \((x-\tanh x)'=\tanh^2 x<x^2\)。块宽取 \(2^{-2e-2}\)，块内 \(d\) 的变化严格小于 1，所以至多一次从 `k` 到 `k+1` 的整数舍入跳变。离线用 `Decimal.exp` 的相邻值与 `Fraction` 验证两个相邻输入字夹住跳变；运行时只作 `base + (residual >= threshold)`，再从输入原词减去。

输出在输入 binade 下方时，格距变成 `U/2`，只影响该指数的第一个块。该块专门储存恒定的 `round(2d)`，以 `2*residual` 比较何时进入原 binade；表生成器验证恒定区间的两端与首个不再落在下 binade 的字。所有检查均用有理数包住结果；非零 dyadic 输入的 tanh 不会等于 dyadic 中点。

两种布局：

| 布局 | 表大小 | 地址计算 |
|---|---:|---|
| `entry.c`（紧凑） | 4,096 B | `mantissa >> bits`，含隐藏位的高位天然给五个指数不交叠的表区 |
| `entry-fixed.c`（固定块） | 10,240 B | 每块固定 14 位，减少变量移位及掩码 |

整包试验插在公开 #50 的既有 tanh 低指数分派内，避免在 Typical 外围再套一次判定。复跑：从本目录 `python -B host.py host-compact.json`，固定块另运行 `python -B host.py host-fixed.json --fixed`。两布局分别在两个 #50 selector 上穷举五个指数的 **83,886,080 个两符号候选字**（正侧求值、负侧按奇对称检查），零差异；独立 exact-c 再比 10,250 个两符号词，也零差异。生成整包：`python -B build.py entry.c entry-build.json --parent ../../r03-90m/analysis/public-champion-50.c`。两布局仍须等目标实测才能决定是否保留。
