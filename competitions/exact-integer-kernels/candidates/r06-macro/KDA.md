# 本机 KDA / Humanize 可用性

本机入口 `D:\CodingProject\KDA-kit\START-HERE.md`，`KDA-HMZ` WSL 用户 `kda`、Humanize `0.3.0`。2026-12-11 **18:59:55–19:01:37+08:00** 在现有空 `smoke-git` 实测 `flame_chase`，两个角色均为 `opencode/openai/gpt-6.2-sol:low`。WSL 桥接调用 Windows OpenCode v2，**16 次**实际 `result` 均返回 `KDA_SMOKE_OK`，两个身份严格交替，退出码 0；工作目录未修改。90 秒流程墙钟触发截断下一轮；启动收尾计入外层墙钟。

原始 NDJSON 仅保存在本机忽略目录 `.runtime/eik-r06-kda-smoke/flame-chase.ndjson`，含会话 ID；SHA-256 `88f8fcafd01e253c900742b68abbc16871571bcae77dc1766f71a388a427d961`。此次 `tokens` / `spent` 均空，**实际 token、缓存和费用归因未知**，不能依赖 flow 的 token／美元估算守住周额度。沿用已登录账户、有限墙钟和 Codex CLI 复测；没有登录浏览器、改全局配置、安装新依赖或开放参赛权限。

适合借用的是候选生成、逐阶段排除和独立验证，不是 CUDA 或 Nsight。[官方 wishlist](https://nvlabs.github.io/kda/)只接 B200/B300；本任务继续用原整数 C、RV32IM/M0+ 评测和全域 gate。不要在 Bitget 的脏工作树里直接运行会自动提交或创建克隆的 flow。

[有限两角色流程](kda-round.py)限定提出一个表示、独立质疑一次，后者只接收提案文本，不自行提交或选型。19:07:51–19:09:37 的首次复杂 `high` 推导，在单轮 90 s 耗尽前未产生提案，因此未进入第二角色；退出码 0 **不算研究成功**。本机 NDJSON SHA-256 `a463163a3b11e2f76a332dc733c4b71150d317011aef20f6f801a70c03d1e2f2`。19:08:49 Codex CLI 实读周余 **77%**；该数不归因到任一 KDA 轮。

19:13:34–19:14:18 的聚焦数学任务以 `openai/gpt-6.2-sol:low` **完成真实提案和独立质疑两轮**。复核者指出 515 组是假定起点连续铺满尾数区间时的条件下界，不是实际分组数；实际计数见[本机独立重算](curvature-atlas/README.md)。原始 `bank-bound.ndjson` SHA-256 `27c6a3d3afde03fcef98da49726129d688c57336d92a05f4e6b1e123e0e897cd`，工作目录未改。这次两次 `result` 均有用量字段，分别合计 input **14,051**、output **784**、reasoning **148**（按回执字段分列，缓存未知），不能当实际费用或可靠周额度封顶。

20:42:35–20:43:41 用同一只读流程复核[连续秩装字](carry-rank/README.md)，两个角色均给出非空推导。独立角色核对了幂二缝的非对称步距、负侧环回和近零扩大域时不再适用的条件。原始 `carry-rank.ndjson` SHA-256 `5b91ea81a4bea27e8e98d940e610a7f47b463fc910a091d4a2b75874c406f59d`，仍保存在本机忽略目录；工作目录未改，2 个回执的用量字段为空。结论只辅助证明装字，正确性和目标成本仍用本机独立试验判定。

21:49:36–21:50:19 用同一只读流程复核[精确尾差循环字典](cyclic-rank/README.md)，两个角色均核对反向、环回与两槽空洞不会造成假否决，并给出“虽需不同模板，却可统一生成”的反例，限制字面表界的使用。原始 `cyclic-proof.ndjson` SHA-256 `80bb8216515d4329830655c36bf0550e8c81328690922704f5b51133d897b420`，本机工作目录未变；仅首回执提供用量字段，合计用量与缓存未知。候选槽位检查另由本机完整秩流和独立相位 bitset 重放。
