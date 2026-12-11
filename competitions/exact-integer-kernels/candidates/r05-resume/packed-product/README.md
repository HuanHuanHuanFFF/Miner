# EIK r05 · 单低字乘法：把舍入相位放进操作数

**保留推进版 [`phase-b11.c`](phase-b11.c)**。在 `−2 < x ≤ −1` 的整段上接受 **7,068,967 / 8,388,608（84.269%）**；接受值逐字和固定官方模板中的 exact-c 一致。唯一低字乘法同时给出主位移和舍入相位。显式等价 IR 的 LLVM 20.1.8 布局，含域检查、三次取数、守卫、返回，命中 **RV32IM 31 / M0+ 33 条**，两边各一条 `MUL`，非官方 Clang C 前端或上板计数。整包 `S < 6.557081889669365` 对同输入 #56 `32.785409448346826` 仍未测。

| C 探针 | 表 B | 整段接受 | RV32IM / M0+ 命中布局 | 作用 |
|---|---:|---:|---:|---|
| [`packed_exp.c`](packed_exp.c) | 8,704 | 71.806% | 37 / 39 | 从完整输入字直接抵消乘积高位；斜率与加性相位同字 |
| [`center-b12.c`](center-b12.c) | 8,448 | 71.850% | 41 / 43 | 中心的高位就是量化斜率，最低位还带 output binade |
| [`center-b11.c`](center-b11.c) | 16,512 | 84.351% | 40 / 43 | 同上、加密分行；整段 exact-c 通过，但码数代价反增 |
| [`phase-b12.c`](phase-b12.c) | 16,640 | 71.776% | 31 / 33 | 本路线的紧凑表对照 |
| [`phase-b11.c`](phase-b11.c) | 32,896 | 84.269% | **31 / 33** | 优先保留；多花表空间去掉热路径的相位加法和中心解码 |

`phase-b11` 守卫退回布局 29 / 29 条（未调用后备），域外 6 / 9；[RV 汇编](layout-phase-b11-rv32im.s)、[M0+ 汇编](layout-phase-b11-thumbv6m.s)、[绑定回执](layout-phase-b11.json)。这不是 r03 两段 affine 乘法：除了 `w` 原字低乘积的同余抵消，`t` 还含 128 项非仿射 warp；相位在生成时解同余，不在运行时加到乘积上。没有沿用 r04 的两乘主体或调它的守卫。

## 整数、舍入与闭包

令 `b=11`、`n=2^b`、`H=2^23`、`F=32`、`Q=2^20`；每行右端输入字 `w_end` 的后一字为数学原点 `c`，`r=c−w ∈ [1,n]`。同输出 binade 的真实结果以其 ULP 为单位是 \(M\exp(r/H)\)，\(M=\exp(x_c)/\mathrm{ulp}\)。斜率 \(D=M/H\)；共享 warp 用 \(r+r^2/(2H)\) 作为位移单位，保留完整线性 `r`，每 16 字用有理中点量化曲率。实际位移操作数是 `T=(r−1)*F+g`, 其中 `g` 含一个 `F`；`|T/F − H*(exp(r/H)−1)|` 的证明界是 [`phase-b11.json`](phase-b11.json) 的 `warp_operand_error_words_exact`。三阶余项用 \(\exp(n/H)\le 1/(1-n/H)\)。

行记录 `d=(s<<16)|lo`。C 只算 `p=(d>>16)*(d+g−(w<<5))` 的低字。离线算 `ip = s*((s<<16)−F*w_end) mod 2^32`，于是 \(p\equiv P_0+sT\bmod 2^{32}\)，\(P_0=(ip+s\cdot lo)\bmod 2^{32}\)。[`phase.py`](phase.py) 用 `gcd(s,Q)` 及约化模逆寻找 `lo`，使 `P0 mod Q` 接近 `Q*(M+1/2 mod 1)`，并逐行证明 \(0\le P_0+sT<2^{32}\)。基字取 `binade_offset + nearest_integer(M+1/2−P0/Q)`。中心 `Decimal.exp` 取相邻包络，之后系数、相位、斜率与余项都用有理数界；保留行总误差 **< 0.074767 ULP < 5/64 ULP**。守卫拒绝 `p mod Q` 距整数边界不足 `5Q/64` 的位置，故返回的移位是精确 RNE（可能的 ties 也不会被接受）。跨输出 binade / 未拟合行的 `d=0` 自动触发守卫；具体五行见 JSON。

探针返回 `0` 表示退回（主体内真实 `exp` 不为零）。闭包配方 [`close_exact.py`](close_exact.py) 产出 [`entry-exact-closure.c`](entry-exact-closure.c)：域外（含 ±0/∞、NaN 和下/上溢）、五个整行例外及舍入不确定均调用原封 exact-c；另两函数也保持原样。精确主机参照的 6,144 字 × 3 函数闭包 smoke 无差异，源码 150,193 B；这只验证组合，不把慢闭包作为计分候选，也不代替官方全域 gate。32,896 B 表给 64 KiB 目标留 32,640 B 码/表空间，最终目标链接尺寸未验。

## 复现与验收边界

在本目录（原 `D:/CodingProject/Bitget` worktree）：

```powershell
python -B phase.py --bits 11
python -B check.py --candidate phase-b11 --full-exact
python -B layout.py --candidate phase-b11
python -B close_exact.py
```

[`check-phase-b11-full-exact.json`](check-phase-b11-full-exact.json) 含 exact-c / #50 双 selector 原字节 SHA、GCC 13.1.0 `-ftrapv` 与候选哈希；在 i7-12650H 上全段执行约 48 秒，零差异。所有实验只用自然输入位区间、完整枚举和确定性小网格，不读取历史评测种子、确认输入字或 hard 池。布局脚本从 C 提取表、核对计算体及常数，经手工降 IR，再由 LLVM 后端给出汇编；可带 `--clang PATH` 额外取得实际 C 前端布局。未做固定工具链／模拟器验证、官方 cap/stack gate、官方全域 gate 或同输入计分。根 `scripts/project.py check` 通过（不检查 EIK）。

## 下个切片的决策

- **不要把 31/33 条原样搬到三函数然后计分。** 若六路 Typical 都等于相应的这个命中成本，即便 Wide / Hard / Uniform 全为 1、码表免费，\(S=(\sqrt{31\cdot33})^{0.55}=6.72536\)，仍超目标；不是任意布局的下界。`phase-b11` 在域内仅按相同后备均值、免费融合前提，后备均值也须超过 **36.41 / 38.41** 才划算。需减少指令、表，且同时解决 Wide，不要再单纯缩守卫。
- 可接手的结构试验：将 `lo` 上两位作为 `f''/f'` 的 warp 类，模逆 `fit` 限制在相应的 14 位窗口。先在 `tanh [0.5,1)` 验证差异化表示；此段 `f''/f'=−2 tanh(x)`，四类引入的误差可用 \(h r^2/2\) 乘类内最大偏差单独计。同时尝试让 warp 类和 row 共享取址，或计算无表 warp；只有实际布局降幅和覆盖预算支持，才扩展覆盖并组成三函数。保留 `phase-b11` 对照。

切片：2026-12-11 16:15–16:39（UTC+08），仅写本目录，未动 Git、CI 或远端；实际模型 `openai/gpt-6.2-sol`。16:14 用户给定周剩 85%、底线 40%；本切片末账户最新值和精确 token／缓存归因 UNKNOWN。此为可继续的切片交接，非整包达标或收尾。
