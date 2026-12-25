# Exact nonnegative-input dot product with one-sided unsigned offset

**非负输入点积的单边整数偏移与 unsigned64 乘积**

**Status / 状态:** Mathematical derivation (not fully formalized).

One-sided offsetting preserves an exact dot product and retains a larger unsigned span than a two-sided offset; it requires an actual nonnegative input guard.

## Result and scope / 结论与适用域

For a_i≥0 with a_i<2^(24+sx), |b_i|<2^(24+sw), sx+sw≤15, put Q=2^(24+sw) and v_i=b_i+Q. Then Σa_i b_i=Σa_i v_i−QΣa_i. The row sum can be shared across output columns. Because 0<v_i<2^(25+sw), each product <2^(49+sx+sw)≤2^64, so low UInt64 multiplication is exact, but products may exceed 2^63; the wide accumulator must use unsigned carry, not signed extension. For k<2^20 and sx≤15 the row sum <2^59.

Nonfinite or negative nonzero inputs use exact fallback; +/−0 preserves original provenance. Bias is added after correction at the original scale and rounded once. The archived signed-carry witness 4200003f→c1ffff82 rejects the wrong implementation. A shared sum need not amortize for a short row; no complete program proof or performance measurement was established.

## Evidence and further reading / 原始证据

- [competitions/torchlean/candidates/r28-3h-20261030T171558Z/research/sparse-input/ONE-SIDED-POSITIVE-DOT.md](../../archive/competition/competitions/torchlean/candidates/r28-3h-20261030T171558Z/research/sparse-input/ONE-SIDED-POSITIVE-DOT.md) · [original revision](https://github.com/HuanHuanHuanFFF/Miner/blob/85eb57dc0bcb220bcd552bf6da82f1d6cb703345/competitions/torchlean/candidates/r28-3h-20261030T171558Z/research/sparse-input/ONE-SIDED-POSITIVE-DOT.md)
- [competitions/torchlean/candidates/r28-3h-20261030T171558Z/research/MATHEMATICS-RESULTS.md](../../archive/competition/competitions/torchlean/candidates/r28-3h-20261030T171558Z/research/MATHEMATICS-RESULTS.md) · [original revision](https://github.com/HuanHuanHuanFFF/Miner/blob/85eb57dc0bcb220bcd552bf6da82f1d6cb703345/competitions/torchlean/candidates/r28-3h-20261030T171558Z/research/MATHEMATICS-RESULTS.md)

The archive reorganizes existing findings; it does not claim priority or certify a new build. Preserve the original assumptions and exact source revision when citing. See [rights and source scope](../../RIGHTS.md).
