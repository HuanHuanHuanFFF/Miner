# 百倍目标：固定计分下界

**在约定的 #56 同输入锚上不可达。** 2026-12-11 18:34:04（北京时间）[官方榜单](https://conjectures.io/competitions/exact-integer-kernels)仍列 #56 为总榜冠军，RV32IM 和 Cortex-M0+ 分榜分别为 #52 和 #53。取 [#56 官方报告](https://conjectures.io/v1/competitions/exact-integer-kernels/submissions/56/report)的 `evaluations[id=168].decision.entry_S = 32.785409448346826`，种子 `664217976`，`job_results[0].compare.inputs_sha256 = 6c2fd53a155205bf43ecf890dcf6cdd85fa44e00913977f89ec76251407da026`。因此百倍门槛是 **`S < 0.32785409448346826`**。该回执的 `champion_S` 是当时 #56 所挑战的 #50，不是 #56。

## 为什么合法整包的 `S ≥ 1`

1. [模拟器](https://github.com/conjectures-io/exact-integer-kernels-miner/blob/5a32428ad4aa23bce737d50a738ace24ddeeed2e/eik/emu.py#L56-L104)从真正的 `eik_<fn>` 入口执行，只有到达返回地址才算完成；有效调用至少执行一条指令，即使只有返回也计入。`Core.call` 启用基本块指令计数，`measure` 取原始计数算组均值，不扣调用开销。20M 条是上限，未返回则拒绝，不产生折扣。
2. [计分器](https://github.com/conjectures-io/exact-integer-kernels-miner/blob/5a32428ad4aa23bce737d50a738ace24ddeeed2e/eik/score.py#L16-L64)中四组均值都 `≥ 1`，权重均为正；尾部因子的惩罚项经 `max(0, …)` 后非负，码表字节数也非负，所以尾部、码表因子都 `≥ 1`。三个函数取几何均值后，每个目标的 `S` 仍 `≥ 1`。
3. [总榜](https://github.com/conjectures-io/exact-integer-kernels-miner/blob/5a32428ad4aa23bce737d50a738ace24ddeeed2e/eik/stages.py#L142-L161)取 RV32IM 与 Cortex-M0+ 的几何均值，所以总分亦 `≥ 1`。M4 不参与总榜。

即使把 `1` 当作可达到的最佳情况，这组输入上的冠军分数／候选分数也至多 `32.785409448346826` 倍；**不声称 `S=1` 能达到**。公式下界与种子无关，但冠军分数随输入而定。若换种子，必须在同一新输入上重测冠军；严格百倍改善至少要求冠军在该批输入的分数 `> 100`。旧回执不说明任意新种子上的冠军分数。

## 证据与边界

- [官方报告原字节](measurement/official-56-report-20261211.json)，抓取时间 2026-12-11 18:33:29+08:00，SHA-256 `5a7df5d4793fdc6351a4104871bd21c08f23d95b00438189fcf58be56cf88494`。榜单 HTML 原字节留本机，SHA-256 `212fc941720ba709403cc1e5fa2d498bc04e51755630bb6663bdc7badbd2cca0`。
- [固定官方规则](https://github.com/conjectures-io/exact-integer-kernels-miner/blob/5a32428ad4aa23bce737d50a738ace24ddeeed2e/RULES.md#score-lower-is-better)与以下计分文件逐字节匹配固定 kit `5a32428ad4aa23bce737d50a738ace24ddeeed2e` 的 Git blob：

  | 文件 | SHA-256 |
  |---|---|
  | `RULES.md` | `d9a56849153fff88e3873f3550035e426b88d6fbcbe064e42c4456819b08352e` |
  | `eik/emu.py` | `99b02149f2b91c0746407f3e466989316299ede262afd4f672d62da62a7d7bc0` |
  | `eik/score.py` | `d0aa34730f3032cf1d7af6d40c2dda8145849f8290c4d718730a24ee47a64e21` |
  | `eik/config.py` | `d42e77915c2ba537abcd751d055b3c941979d95425ecff0b7fa4a35b136cee46` |
  | `eik/stages.py` | `0653717b5450b816caa79370270cde86fd54a31a643bfa6e78a87c1f12c3c489` |

这是计分下界，不是候选正确性或性能验收。最后一批[开发对照](measurement/FAMILY-48762547013.md)是公开 #50，不是 #56；没有达标候选、全域 gate 或正式竞赛提交。
