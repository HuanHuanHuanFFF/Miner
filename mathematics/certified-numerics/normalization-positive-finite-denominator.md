# A positive finite-normal denominator bound for exact normalization

**精确 RMS / LayerNorm 的正规正分母界**

**Status / 状态:** Mathematical derivation (not fully formalized).

For the stated exact-squares / rational stable normalization contract, the rounded denominator is positive finite normal for every finite input and positive finite epsilon.

## Result and scope / 结论与适用域

Let M=2^128−2^104, the largest finite positive binary32. For n>0, finite x_i and positive finite epsilon, |x_i|≤M and 2^-149≤epsilon≤M. Both exact RMS variance v=Σx_i²/n and exact centered variance satisfy 0≤v≤M² (the latter by the rational variance identity). Thus q=v+epsilon is in [2^-149,M²+M] and

    2^-75 < sqrt(q) < M+1/2.

Monotonicity of RNE32 and the representable lower endpoint prevent rounding below 2^-75. The overflow midpoint above M is M+2^103, beyond the upper bound, so the result cannot overflow. Raw exponent E_d lies in 52..254 and the significand is nonzero with 24 bits.

这个数学结论支持一次每行分类/缓存分母，不能假设原生近似 sqrt 准确、不能外推到分阶段舍入 variance 或非稳定输入；未闭合 Lean/性能验收。

## Evidence and further reading / 原始证据

- [competitions/floatlib/candidates/f01-d7-research/round7h-20261028T203856Z/research/scalar/notes/STABLE-DENOMINATOR-BOUND.md](../../archive/competition/competitions/floatlib/candidates/f01-d7-research/round7h-20261028T203856Z/research/scalar/notes/STABLE-DENOMINATOR-BOUND.md) · [original revision](https://github.com/HuanHuanHuanFFF/Miner/blob/85eb57dc0bcb220bcd552bf6da82f1d6cb703345/competitions/floatlib/candidates/f01-d7-research/round7h-20261028T203856Z/research/scalar/notes/STABLE-DENOMINATOR-BOUND.md)
- [competitions/floatlib/candidates/f01-d7-research/round7h-20261028T203856Z/research/scalar/notes/CERTIFIED-RATIONAL-ROUNDING.md](../../archive/competition/competitions/floatlib/candidates/f01-d7-research/round7h-20261028T203856Z/research/scalar/notes/CERTIFIED-RATIONAL-ROUNDING.md) · [original revision](https://github.com/HuanHuanHuanFFF/Miner/blob/85eb57dc0bcb220bcd552bf6da82f1d6cb703345/competitions/floatlib/candidates/f01-d7-research/round7h-20261028T203856Z/research/scalar/notes/CERTIFIED-RATIONAL-ROUNDING.md)

The archive reorganizes existing findings; it does not claim priority or certify a new build. Preserve the original assumptions and exact source revision when citing. See [rights and source scope](../../RIGHTS.md).
