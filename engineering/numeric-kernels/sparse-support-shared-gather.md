# Shared sparse-input support: exact work count and amortization

**共享稀疏输入支撑：gather 节省与摊销判据**

**Status / 状态:** Mathematical derivation (not fully formalized).

Sharing two sparse row supports can reduce weight gathers, but does not itself reduce multiply-accumulate count, and may not amortize preprocessing.

## Result and scope / 结论与适用域

For two length-N rows with supports A/B, a=|A|, b=|B|, t=|A∩B|, u=a+b−t. Independent sparse dot paths do a+b weight gathers and a+b multiply-accumulate steps per output column. Splitting both/A-only/B-only enables u gathers with the same a+b arithmetic operations. Saves at most t gathers, not multiply count. Let ΔP be extra preparation cost and δ the measured independent-minus-shared full-loop cost per column; C columns can only amortize extra preparation if δ>0 and Cδ>ΔP.

This algebra is an accounting identity, not a hardware cost model. Include all index/value allocation, classification, disposal, dispatch and fallback; nonfinite inputs and exact zero semantics remain. Correctness allows dropping provably zero terms only in the original exact modular integer domain, not an arbitrary ordered floating-point reduction. The archived interface was not implemented or measured.

## Evidence and further reading / 原始证据

- [competitions/torchlean/candidates/r28-3h-20261030T171558Z/research/sparse-input/SHARED-SUPPORT-AMORTIZATION.md](../../archive/competition/competitions/torchlean/candidates/r28-3h-20261030T171558Z/research/sparse-input/SHARED-SUPPORT-AMORTIZATION.md) · [original revision](https://github.com/HuanHuanHuanFFF/Miner/blob/85eb57dc0bcb220bcd552bf6da82f1d6cb703345/competitions/torchlean/candidates/r28-3h-20261030T171558Z/research/sparse-input/SHARED-SUPPORT-AMORTIZATION.md)
- [competitions/torchlean/candidates/r28-3h-20261030T171558Z/research/sparse-input/ONE-SIDED-POSITIVE-DOT.md](../../archive/competition/competitions/torchlean/candidates/r28-3h-20261030T171558Z/research/sparse-input/ONE-SIDED-POSITIVE-DOT.md) · [original revision](https://github.com/HuanHuanHuanFFF/Miner/blob/85eb57dc0bcb220bcd552bf6da82f1d6cb703345/competitions/torchlean/candidates/r28-3h-20261030T171558Z/research/sparse-input/ONE-SIDED-POSITIVE-DOT.md)

The archive reorganizes existing findings; it does not claim priority or certify a new build. Preserve the original assumptions and exact source revision when citing. See [rights and source scope](../../RIGHTS.md).
