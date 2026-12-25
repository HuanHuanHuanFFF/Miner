# Sharp length limits for a two-register 32/32-bit split accumulator

**32/32 位分割两寄存器累加的精确长度上界**

**Status / 状态:** Mathematical derivation (not fully formalized).

Separately summing signed high digits and unsigned low digits can defer carry, but the two fixed-width state registers yield exact worst-case length limits.

## Result and scope / 结论与适用域

Let B=2^32, M=B². Split signed 64-bit p=qB+r with q in [−B/2,B/2−1], 0≤r<B. Maintain Q=Σq and R=Σr, then recover BQ+R in wider arithmetic. For n≤B, −M/2≤Q<M/2 and R≤n(B−1)<M, so signed Q and unsigned R fit. The bound is sharp for this representation: at n=B+1 and each p=−2^63+1, Q=−2^63−2^31 and the wrapped result differs by 2^96.

For unsigned input both digits are ≤B−1, so n≤B+1 is uniformly safe, since (B+1)(B−1)=M−1. At n=B+2 with all p=M−1 both sums exceed capacity. The general w-bit split requires both digit sums to fit; balanced w=32 gives the stated maximum common guarantee.

这是固定表示的数学边界，不是所有累加器的复杂度下界；真实调用域更小，原保守 guard 未改。Lean/实际 Kernel/新机器成本均未闭合。

## Evidence and further reading / 原始证据

- [competitions/torchlean/candidates/r28-3h-20261030T171558Z/research/overlap-accumulator/SHARP-LENGTH.md](../../archive/competition/competitions/torchlean/candidates/r28-3h-20261030T171558Z/research/overlap-accumulator/SHARP-LENGTH.md) · [original revision](https://github.com/HuanHuanHuanFFF/Miner/blob/85eb57dc0bcb220bcd552bf6da82f1d6cb703345/competitions/torchlean/candidates/r28-3h-20261030T171558Z/research/overlap-accumulator/SHARP-LENGTH.md)
- [competitions/torchlean/candidates/r28-3h-20261030T171558Z/research/overlap-accumulator/OVERLAP32.md](../../archive/competition/competitions/torchlean/candidates/r28-3h-20261030T171558Z/research/overlap-accumulator/OVERLAP32.md) · [original revision](https://github.com/HuanHuanHuanFFF/Miner/blob/85eb57dc0bcb220bcd552bf6da82f1d6cb703345/competitions/torchlean/candidates/r28-3h-20261030T171558Z/research/overlap-accumulator/OVERLAP32.md)

The archive reorganizes existing findings; it does not claim priority or certify a new build. Preserve the original assumptions and exact source revision when citing. See [rights and source scope](../../RIGHTS.md).
