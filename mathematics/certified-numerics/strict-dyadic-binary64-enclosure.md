# Deterministic binary64 fold enclosure for exact binary32 products

**binary32 精确乘积的 binary64 有序累加误差界**

**Status / 状态:** Mathematical derivation (not fully formalized).

A power-of-two magnitude envelope yields a deterministic error bound for a binary64 fold of exact products, without needing a gamma denominator. The representability hypothesis is essential.

## Result and scope / 结论与适用域

Represent exact finite binary32 products as signed p_i·2^(I_i−298), with p_i<2^48 and I_i≤H≤506. Each nonzero product is exactly representable normal binary64. Let n≤2^L, L≤51, M=2^(H−250); every |t_i|<M. Each integer j≤n gives representable jM. With s_j=RNE64(s_(j−1)+t_j), monotonicity gives |s_j|≤jM, while the input to rounding is strictly below jM.

The products and nonzero sums lie on the 2^-298 lattice and avoid binary64 subnormals. Since the unrounded j-th result has magnitude <2^(H+L−250), its half-ULP error is ≤2^(H+L−304). Telescoping and the exact first addition yield |s_n−Σt_i|≤(n−1)2^(H+L−304). Therefore 2^(H+2L−303) is a conservative radius.

Counterexample to an unsafe replacement: take 33 copies of the product of words 0x3fffffff and 0x3ffffffd. The separable maximum is not a power of two, and the rounded fold exceeds 33M_sep by 2^-46. The power-of-two argument cannot be reused without a different recurrence.

Bias is an extra term; zero signs require original semantics. Rounded endpoints are not automatically outward enclosures. Strict comparison against an exactly representable midpoint can nevertheless be sound by monotonicity. The fixed source review identifies native/model bridges and unclosed cross-width cast, multiplication and fold obligations; it is not a compiled theorem.

## Evidence and further reading / 原始证据

- [competitions/floatlib/candidates/f01-d7-research/round7h-20261028T203856Z/research/rounding-review/notes/F64-ENCLOSURE-REVIEW.md](../../archive/competition/competitions/floatlib/candidates/f01-d7-research/round7h-20261028T203856Z/research/rounding-review/notes/F64-ENCLOSURE-REVIEW.md) · [original revision](https://github.com/HuanHuanHuanFFF/Miner/blob/85eb57dc0bcb220bcd552bf6da82f1d6cb703345/competitions/floatlib/candidates/f01-d7-research/round7h-20261028T203856Z/research/rounding-review/notes/F64-ENCLOSURE-REVIEW.md)

The archive reorganizes existing findings; it does not claim priority or certify a new build. Preserve the original assumptions and exact source revision when citing. See [rights and source scope](../../RIGHTS.md).
