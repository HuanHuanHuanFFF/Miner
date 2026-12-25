# Rounding carry as exact exponent packing addition

**正规数乘法舍入进位可由指数打包加法表达**

**Status / 状态:** Mathematical derivation (not fully formalized).

The reviewed two forms of binary32 normal product assembly are algebraically equal over an explicit exponent-sum domain. A mask or bitwise OR is not interchangeable with addition at a carry boundary.

## Result and scope / 结论与适用域

Let B=2^23, H=2^47, a,b∈[B,2B−1], P=ab, h=floor(P/H), k=23+h. Define ε=(floor(P/2^k) mod 2), T=P+2^(k−1)−1+ε and Q=floor(T/2^k). For exponent sum 128≤S≤380, the magnitude of the old post-bias normalization equals ((S−128+h)<<23)+Q.

Proof outline: if h=0,T<H, the old fraction is Q−B and addition equals its disjoint OR. If h=0,T≥H then H≤T<H+B, Q=2B exactly; this extra bit increments the exponent, so masking Q or using OR would lose the effect. If h=1, T<2^48 and B≤Q≤2B−2, so normal packing again equals addition. All UInt64 intermediates fit; the magnitude stays below 2^31. The sign can be preserved with XOR of input sign bits.

此为全量词的整数代数审查，证明的是旧 normalCore 的等价改写，不是重新证明 RNE 或扩展 subnormal/special 输入域；当时未写成 Lean 接线或完整测时。

## Evidence and further reading / 原始证据

- [competitions/floatlib/candidates/f01-d7-research/round6h-20261027T211247Z/research/wordcarry-review/PAPER-PROOF.md](../../archive/competition/competitions/floatlib/candidates/f01-d7-research/round6h-20261027T211247Z/research/wordcarry-review/PAPER-PROOF.md) · [original revision](https://github.com/HuanHuanHuanFFF/Miner/blob/85eb57dc0bcb220bcd552bf6da82f1d6cb703345/competitions/floatlib/candidates/f01-d7-research/round6h-20261027T211247Z/research/wordcarry-review/PAPER-PROOF.md)

The archive reorganizes existing findings; it does not claim priority or certify a new build. Preserve the original assumptions and exact source revision when citing. See [rights and source scope](../../RIGHTS.md).
