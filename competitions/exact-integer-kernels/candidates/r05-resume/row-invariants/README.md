# Thumb exp：从原热路径消去行元数据读取

不是包一层外部快路。保留 #50 Thumb 路径的舍入与高精续算，对于 `2^-9 ≤ |x| < 8` 的 12 个自然输入指数把每行表字段化简为 `C` 与符号对应的 `B`，分配、进尾和幅值外逻辑保持原样。按公开 Typical `N(0,3)`，此幅值段约占 exp Typical 的 99%；两符号都适用。当前为从旧 `prune.c` 导出的诊断构造，仍须接上[寻址修复](../whole-cfg/REVIEW.md)的干净父本，不当作无 UB 或竞赛候选。

每次调用原需行内的 `C, B, M, K` 与次级表指针。逐行核对 `M=−(512<<s)`、`K=1317922824`、`T` 常从 `t_eps[0].t_aux` 所在表取、`B mod 32=9`。改为二字段表，原 32 位目标 384 B 降为 192 B（不计新代码）。对原始 `q=...>>15`，旋转 `ror9` 后的读地址等价于 `16*(q&511)`，指数重建等价于 `(q>>9)<<23`。新代码用结构成员访问 `t_eps[q&511].t_aux`，正常返回不旋转；只有需要向原精确续算传其约定格式时才旋转。保持 `p`, `S`, `D`, `Z` 的各符号算式与 guard 原界。

- 第一版替换后将两个备用进入标签错误地留在可直行的块，UB trap 本机隔离到 `0x3a800000` 和 `0xba800000`，位于新核域外；原实现在同测试不 trap。见 [失败诊断](host-fallthrough.json)，保存对应原字节 [`entry-fallthrough.c`](entry-fallthrough.c)。
- 修正为保留深续算入口但不允许直行后，[诊断源](entry.c) `16a23699274a795b1d7d93a37ca07325d45ab887b2a6c272163863e1de7dfa01` 以 GCC UBSan trap 与 #50 比对 **218,103,808** 个 exp 自然字、再作 **196,608** 次三函数全指数固定网格对比，零差异、零 trap。从 Thumb 的热范围覆盖与变换关系得到本结果，不是独立 exact-c 全域 gate。
- [`bounds.py`](bounds.py) 将每个 `w>>9` 相同的 512 个输入作有符号区间，用固定表实际的 `T` 核对 `S`、`D`、`D*(i>>16)` 及最终相加。`393,216` 个块覆盖该快核的全部 **201,326,592** 词；有向区间算术排除这些表达式的 signed 溢出，不审计继承后备。另按所有 `q` 转换的前后字、binade 边界及自建网格对独立 exact-c 共比 **28,340** 字，零差异。
- 复跑：`python -B build.py entry.c build.json` 再 `python -B host.py entry.c host.json`。对原 `prune.c` 的继承问题等待修复；实际目标指令、大小变化、整包分数均未测，不预估为达标。

## 组合到修复家族

[`range_tail_audit.py`](range_tail_audit.py) 独立核对深正规 `exp` 的尾表，真实流中按符号固定 `ror9(q)>>19` 的低四位为 8／2，所以原字节表达式在 `t_eps` 每行只取 `.t_aux`。诊断 [`typed-tail.c`](typed-tail.c) 用类型正确的下标后，`e=-10..6` 的 **285,212,672** 次 exp 对比与三函数固定网格均零差异。原有 `prune.c` 其他函数的寻址不能由此代证。

随后将主体拼到 [`whole-cfg/repair/entry.c`](../whole-cfg/repair/entry.c)，对比时只增加正常指数的行精简、无延迟到达的深路径改动。修复父本的旧行无动态 `T` 指针，故实际表项从 **336 B** 缩到 **192 B**（不计代码）。[`repaired-entry.c`](repaired-entry.c) SHA-256 `c71b9f35c9880d2465dec056f50257d66b75a11cd0488bcc0ccf85169dc5a06a`，在该组合重新过 218,103,808 字的主机 UBSan trap 对比、三函数 196,608 次固定网格、独立 exact-c 28,340 字。仍不据此宣称全域／固定目标已通过。`repaired-build.json` 绑定父本和源精确哈希，复跑传 `--base ../whole-cfg/repair/entry.c --base-sha256 2df7ea36ee6d5b195b8d1fceca1a6d5a13c44d49e1519786fb8bb8f2f86f88fb`；独立审计选择 `--manifest repaired-build.json`。

[固定目标实测](../measurement/FAMILY-48762547013.md)：整包 `40.1616978711`，同输入修复提取父本 `40.0905492040`、#50 `33.9462875779`。M0+ 热路径虽少一次数据读，却多一次栈读且未减少退休指令。不晋升。
