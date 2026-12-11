# r05 · #50 整包控制流

**交主控验证的冻结件：[`entry.c`](entry.c)，162,168 B，SHA-256 `b3bf66143646b28f79499b1ad748a264bb65c3e3eb1b739ca4eb3d1c79ba52bf`。** 同源 [`prune.c`](prune.c) 只删已证死边并化简一处冷除法，用来分辨收益来自死边还是尾续算。两版都有三函数、所有原符号和范围。33 个 `static const` 声明及预处理行原样保留；不前移入口判定、不另添入口包装、不新增平台探测，继承 #50 原 `EIK_SEL`。观察到本机 CFG 和保存寄存器缩小，**尚无官方目标动态收益**，不是五倍候选。

## 改动依据

- **Thumb：** `uint32_t` 的平方模 8 仅为 `0,1,4`；原 `exp/tanh/sigmoid` 中模 8 为 5 的等式是假边，不靠输入分布。另一个条件 `w*(w>>1)==37` 对偶数 `w` 不可能；奇数写成 `2k+1`，在每一位唯一提升的 32 位同余根 `k=0xa3b1f253` 超出 `k≤0x7fffffff`。消除这些假边后，慢分支不再给多个热块带入指针、表参数和状态。
- **RV：** `ex8_r.hi` 的 256 个表字符号位均为 1；负 exp 的两段真实 kink 入口共核对 **161** 行，所有 `F1` 符号位为 1 的行都不可能给出 `B==0`，所以不会改变 `negmain_` 的原表基址。因而 `T==0` 回边不可达。对剩余冷返回，\(\lfloor cV\cdot 2^{32}/(2^{32}+b)\rfloor=cV-[b=1\wedge cV\ne 0]\)，移除一次 64 位除法。负 sigmoid 的 `dtier_` 同样不能循 `T` 非负回热入口；tanh 三个 `c1==0` 行由 `rt_cell_r` 的乘积绝对界证明 `V!=0`，删掉跨公开入口的 exp 调用。`c1==0` 的实际重新取表和低裕量续算仍保留。
- **真正的续算：** Thumb tanh 和两符号 sigmoid 共用 `cfg_t_finish(w,V,base,mode)`：调用方只尾返回，不再把 `base` 跨 `t_mt` 调用保活；`cfg_t_pd` 也是四字返回续算。两个 selector 的深负 sigmoid 入口各只移交 `w`；RV 的另一路短负 sigmoid 整数化简续算入口是 `(w,a1,a2)`，两条冷路径共用原来的 `excore`，后者五个 32 位寄存器实参都在 RV32 ABI 的 `a0..a7` 内。RV tanh 高精续算仅传 `(w,V)`，从它们重建位移状态；RV 小指数 exp 续算传四个数，不从热入口再取指针或查询。原数值算式及取整次序未调换。

## 热／冷证据（不冒充目标源码实编）

实际 C 在本机 GCC 13.1.0、`-O2` 下：selector 0 的 sigmoid/tanh 入口 callee-save 次数从 **7/7 → 2/2 → 2/1**（父本 → 删边 → 完整），sigmoid 的 GIMPLE PHI **73 → 6**，tanh **20 → 5**，exp **45 → 17**。selector 1 的 exp 主体保存寄存器 **7 → 4**，tanh 不再保留原跨 exp 调用的 32 B 栈预留。RV 版 sigmoid 的 GIMPLE 块/PHI **80/47 → 74/30 → 68/22**，但 x86-64 本机静态保存寄存器仍 6 个、栈预留反而 **40 → 56 B**；不能把块数减少计成目标动态收益。x86 的寄存器和调用约定不是目标的。

[单边 ABI 判别](layout.json)：明示外部续算不被内联的前后形状，LLVM 20.1.8 输出 [RV32IM](abi-rv32im.s) 和 [M0+](abi-thumbv6m.s)。前序必须保留 `base`，分别用 `s0`／`r4` 跨调用；改为结果直接返回后该活跃值消失。这个骨架的热路 RV **11→4** 条且成尾跳，M0+ **7→6** 条，仍有 `push {r7,lr}`/`pop`；**不假定 M0+ 会做尾跳，也不依靠编译器轮廓属性或禁内联。** 某些提取函数在本机又被内联；固定版本须记录真实函数入口、调用框架及实际热/冷路径退役数。

## 本机正确性与冻结

[`FROZEN.json`](FROZEN.json) 绑定原 #50、生成器、代码、ABI 布局和两 selector 回执。GCC 的 `-fsanitize=undefined -fsanitize-undefined-trap-on-error -ftrapv` 同时用于父本、删边和完整候选。每个 selector **646,660,392** 次对照（两候选各 323,330,196 次与父本比），**零差异、零 trap**。包括所有符号/指数层、阈值整数邻域、`0.5≤|x|<4` 三函数密扫、负 exp kink 和 exp/sigmoid 深尾密扫、两个 Inf/NaN 完整指数区间。无评测种子；不是官方全域 gate，也不据此宣称独立 exact-c 全域验证。

```powershell
python -B build.py --prune-only
python -B build.py
python -B check.py
python -B audit_layout.py
python -B freeze.py
```

## 固定官方 runner 的决定门槛（由主控跑）

1. 首先静态 gate、三个目标的 sample、64 KiB 码表及 8 KiB 栈通过。固定官方 kit 上可复用 r04 的 [`profile_targets.py`](../../r04-4h/measurement/profile_targets.py) 做 `base/prune/cfg` 三路自然 binade 逐条配对：核对目标零差异，明确入口后仍在热路运行的栈/保存代码，以及深尾与真正近中点续算的代价；带外部 `cold_finish` 的 ABI 骨架不能当实际 C 的统计。
2. 只在冻结后用新的独立同输入 compare 作工程验收，不用回执输入做选择器或枝条调参。[`runner_gate.py`](runner_gate.py) 要求绑定 #50／候选 SHA、相同工具指纹和输入哈希、`S_cfg/S_50 ≤ 0.97`，任一主计分架构不慢过 1%；每 lane 的 Wide/Uniform 不超过 `max(parent+0.5 条, 1.02×parent)`，Hard `p99.9` 不增逾 32 条。若另跑 `--prune` 同输入，只有 `S_cfg/S_prune ≤ 0.99` 才把增益归给提取；若删边版通过而提取版不通过，保留删边、不硬解释 ABI。固定工具链完整动态计分未做。
3. 在不变尺寸／尾罚、只有 Typical 改进的乐观模型里，3% 整包工程改善至少要求两个目标 Typical 六 lane 几何均值降 **5.39%**，或只有 M0+ 三 lane 均衡改善时降 **10.48%**。冷区局部短几条不是通过证据。可把 `S_cfg/S_50≤0.90` 作为值得继续投入这条控制流路线的强信号；若两变体都不过工程门槛，不再调整同一入口分派或 atlas，转向不同的、可运行的全域核心机制。全局仍另需同输入 #56 的 **`S < 6.557081889669365`** 以及官方完整 gate。

2026-12-11 17:25–约 17:45（UTC+08），仅写原 worktree 的 `whole-cfg/`，未动 Git/CI/远端。实际模型 `openai/gpt-6.2-sol`；先前 17:01 用户报周余 83%，本轮末最新值及 token/缓存归因 UNKNOWN，底线 40%。根 `scripts/project.py check` 通过（不覆盖 EIK）。共享任务树余下评审名额未核实，未开新子线程；主控在送固定 gate 前仍应独立复核表索引范围与五参数的 RV 冷入口。
