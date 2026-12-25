# When exponent separation absorbs a smaller float addend

**正规浮点加法指数差吸收条件**

**Status / 状态:** Historical formal proof and scoped partial results.

An accepted binary32 addition bridge supplies a guarded exponent-gap optimization, not a generic permission to drop small terms.

## Result and scope / 结论与适用域

In the inspected bounded normal-input FloatLib adder, an exponent separation of at least 26 supports returning the larger operand under the exact signed boundary handling and fallback of the accepted candidate. Opposite-sign subtraction near a power of two has a different neighbor gap. Special exponent fields, NaNs, subnormals and excluded conditions must use the existing model.

完整验证记录显示数学桥成立但整包没有收益。精确守卫和代码是结论的一部分；不能把“差距很大”扩成无条件舍入吸收。

## Source-level evidence / 精确声明与验收记录

The following claim–evidence pairs are extracted from the original result register and retain its validation distinctions. IDs are historical cross-reference keys, not research chronology. K denotes [the frozen full source](../../archive/competition/competitions/floatlib/candidates/f01-d5-stream-pack/Kernel.lean) (SHA-256 `8eb63a2fea39f8c483eb16857cb1dcc35ac4a30168ab91046a48aa1cb561e045`).

### M20

对有限normal操作数，指数差≥26可精确返回较大操作数；保留异号二次幂边界和原fallback，TunedAdd规格桥连接原obligation

**Evidence and limits / 证据与边界:** [absorption26-proof2](../../archive/competition/competitions/floatlib/candidates/f01-r6-web-absorption26-proof2/Kernel.lean)，65cd1338；720新版public-v2完整PASS；该样本add约慢7.7%、整包约慢0.4%，保留证明、停放运行路径. [Original row](https://github.com/HuanHuanHuanFFF/Miner/blob/85eb57dc0bcb220bcd552bf6da82f1d6cb703345/competitions/floatlib/research/RESULTS.md#L58).

### DeepSeek p≤8路由与加法域边界

[最终总结](../../archive/competition/competitions/floatlib/research/deepseek-20261025/SUMMARY.md)、[word-add检查](../../archive/competition/competitions/floatlib/research/deepseek-20261025/word-add-boundary-check.md)

**Evidence and limits / 证据与边界:** 路由首次D未过，后续不重置为首D；9,223,371例有限检查不代替Lean，E=255必须回退. [Original row](https://github.com/HuanHuanHuanFFF/Miner/blob/85eb57dc0bcb220bcd552bf6da82f1d6cb703345/competitions/floatlib/research/RESULTS.md#L18).

## Evidence and further reading / 原始证据

- [competitions/floatlib/research/RESULTS.md](../../archive/competition/competitions/floatlib/research/RESULTS.md) · [original revision](https://github.com/HuanHuanHuanFFF/Miner/blob/85eb57dc0bcb220bcd552bf6da82f1d6cb703345/competitions/floatlib/research/RESULTS.md)
- [competitions/floatlib/research/deepseek-20261025/word-add-boundary-check.md](../../archive/competition/competitions/floatlib/research/deepseek-20261025/word-add-boundary-check.md) · [original revision](https://github.com/HuanHuanHuanFFF/Miner/blob/85eb57dc0bcb220bcd552bf6da82f1d6cb703345/competitions/floatlib/research/deepseek-20261025/word-add-boundary-check.md)

The archive reorganizes existing findings; it does not claim priority or certify a new build. Preserve the original assumptions and exact source revision when citing. See [rights and source scope](../../RIGHTS.md).
