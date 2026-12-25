# Exact quotient rounding cells at power-of-two boundaries

**二次幂目标的精确有理舍入 cell：half / quarter 守卫**

**Status / 状态:** Counterexample.

A quotient checker must use the full-width ordered numerator gap; asymmetric binade boundaries and unsigned arithmetic make several tempting shortcuts wrong.

## Result and scope / 结论与适用域

For M=2^23 and D>0 let P=M·D and g=|N−P|, with N and P fully compared as 128-bit values. Require high gap=0 and g<D before evaluating g≤D−g (equivalent to 2g≤D). On the upper side, or the lower side at the minimum normal E=1, this half-cell is sufficient. On the lower side of a normal power-of-two with E≥2, the finer grid requires 4g≤D. The first comparison makes t=g+g safe; test t≤D−t. M is even, so ties at the stated endpoints may be accepted.

Four witnesses from the original finite model: omitting high word accepts N=P+2^64; omitting g<D permits subtraction underflow at D=1,g=2^63; doubling before the half-guard wraps for D=2^64−1,g=2^63; using the same closed interval for odd M accepts the wrong tie at D=2,N=2M+1. D=0 is rejected.

153,246 model samples agreed with the inspected reference; acceptance frequency is not probability. This is a mathematical/model result and concrete counterexamples, not a completed native or Lean integration.

## Evidence and further reading / 原始证据

- [competitions/floatlib/candidates/f01-d7-research/round7h-20261028T203856Z/development-scalar/quotient-boundary/GAP-BOUNDARY.md](../../archive/competition/competitions/floatlib/candidates/f01-d7-research/round7h-20261028T203856Z/development-scalar/quotient-boundary/GAP-BOUNDARY.md) · [original revision](https://github.com/HuanHuanHuanFFF/Miner/blob/85eb57dc0bcb220bcd552bf6da82f1d6cb703345/competitions/floatlib/candidates/f01-d7-research/round7h-20261028T203856Z/development-scalar/quotient-boundary/GAP-BOUNDARY.md)
- [competitions/floatlib/candidates/f01-d7-research/round7h-20261028T203856Z/development-scalar/quotient-boundary/gap-boundary-model.py](../../archive/competition/competitions/floatlib/candidates/f01-d7-research/round7h-20261028T203856Z/development-scalar/quotient-boundary/gap-boundary-model.py) · [original revision](https://github.com/HuanHuanHuanFFF/Miner/blob/85eb57dc0bcb220bcd552bf6da82f1d6cb703345/competitions/floatlib/candidates/f01-d7-research/round7h-20261028T203856Z/development-scalar/quotient-boundary/gap-boundary-model.py)
- [competitions/floatlib/candidates/f01-d7-research/round7h-20261028T203856Z/development-scalar/quotient-boundary/gap-boundary-model.json](../../archive/competition/competitions/floatlib/candidates/f01-d7-research/round7h-20261028T203856Z/development-scalar/quotient-boundary/gap-boundary-model.json) · [original revision](https://github.com/HuanHuanHuanFFF/Miner/blob/85eb57dc0bcb220bcd552bf6da82f1d6cb703345/competitions/floatlib/candidates/f01-d7-research/round7h-20261028T203856Z/development-scalar/quotient-boundary/gap-boundary-model.json)

The archive reorganizes existing findings; it does not claim priority or certify a new build. Preserve the original assumptions and exact source revision when citing. See [rights and source scope](../../RIGHTS.md).
