# Dyadic rescaling and terminal signed recovery for exact Winograd transforms

**Winograd 整数域四倍重标度与模 128 终点恢复**

**Status / 状态:** Mathematical derivation (not fully formalized).

For an integer-scaled convolution transform producing T=4S, changing the final dyadic exponent removes the integer divide by four. Prove modular 128-bit operations throughout and recover a signed representative only where needed.

## Result and scope / 结论与适用域

If original value is S·2^(B0−298), then for B0≥2 the identity T·2^((B0−2)−298)=S·2^(B0−298) holds. The bias numerator must also be multiplied by four under the new scale, before one final rounding. At B0=0/1 retain fallback; the bias shift grows by two and needs new range proof. Integer zero cannot determine raw float zero sign.

Under original product exponent-span guard sx+sw≤31, k=9cin<256, the body magnitude is <2^87 and T<2^89. First guarantee each signed64 split block is exact (e.g. ≤14 terms under the separate bound). Wide addition/subtraction and the inverse transform preserve residue mod 2^128. Once the final signed bound <2^127 is known, the unique signed representative equals the exact T. Intermediate signed-128 range need not be established separately; earlier signed64 wrapping cannot be ignored.

Paper argument plus finite exact model, no completed actual producer/Lean/all-operator verification. The source notes preserve a bias omission counterexample 1→0.25.

## Evidence and further reading / 原始证据

- [competitions/torchlean/candidates/r28-3h-20261030T171558Z/research/winograd-bounds/REBASE-NOT-DIVIDE.md](../../archive/competition/competitions/torchlean/candidates/r28-3h-20261030T171558Z/research/winograd-bounds/REBASE-NOT-DIVIDE.md) · [original revision](https://github.com/HuanHuanHuanFFF/Miner/blob/85eb57dc0bcb220bcd552bf6da82f1d6cb703345/competitions/torchlean/candidates/r28-3h-20261030T171558Z/research/winograd-bounds/REBASE-NOT-DIVIDE.md)
- [competitions/torchlean/candidates/r28-3h-20261030T171558Z/research/winograd-bounds/MODULAR-CLOSURE.md](../../archive/competition/competitions/torchlean/candidates/r28-3h-20261030T171558Z/research/winograd-bounds/MODULAR-CLOSURE.md) · [original revision](https://github.com/HuanHuanHuanFFF/Miner/blob/85eb57dc0bcb220bcd552bf6da82f1d6cb703345/competitions/torchlean/candidates/r28-3h-20261030T171558Z/research/winograd-bounds/MODULAR-CLOSURE.md)
- [competitions/torchlean/candidates/r28-3h-20261030T171558Z/research/winograd-bounds/BLOCK-BOUND.md](../../archive/competition/competitions/torchlean/candidates/r28-3h-20261030T171558Z/research/winograd-bounds/BLOCK-BOUND.md) · [original revision](https://github.com/HuanHuanHuanFFF/Miner/blob/85eb57dc0bcb220bcd552bf6da82f1d6cb703345/competitions/torchlean/candidates/r28-3h-20261030T171558Z/research/winograd-bounds/BLOCK-BOUND.md)

The archive reorganizes existing findings; it does not claim priority or certify a new build. Preserve the original assumptions and exact source revision when citing. See [rights and source scope](../../RIGHTS.md).
