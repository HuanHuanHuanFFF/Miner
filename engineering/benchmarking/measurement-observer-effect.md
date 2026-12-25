# Performance observation changes the measured workload

**性能观察器效应：插桩比例不等于可回收时间**

**Status / 状态:** Counterexample.

Even correct exclusive phase accounting does not remove instrumentation overhead. A local phase share can be misleading when the measurement boundary or weighting differs from the target.

## Result and scope / 结论与适用域

FloatLib element-level instrumentation amplified row/cross examples about 8.0× and 4.69×. Outer probes were about 1.009× and 1.003× on two paths but Cross remained ~1.181×; high-batch sum was perturbed. The reported ~99% output phase mixed calls with unscored raw fallback, so its scored phase fraction remained unknown. Compression diagnostics also found a heavy parser-only share that could not directly translate to the original equal-file total time ratio (which includes encoder).

Define inclusive/exclusive boundaries, actual weights and probe overhead. Map phase shares back to weighted target before estimating an Amdahl-like reduction. For unaffected components holding fixed, weighted potential reduction Σw_i(1−1/s_i) is a planning model. It is not a causal estimate when phases interlock, inputs change or downstream work shifts. Keep uninstrumented paired controls; measure the actual modified whole program.

## Evidence and further reading / 原始证据

- [competitions/deflate/docs/research/optimization-methods.md](../../archive/competition/competitions/deflate/docs/research/optimization-methods.md) · [original revision](https://github.com/HuanHuanHuanFFF/Miner/blob/85eb57dc0bcb220bcd552bf6da82f1d6cb703345/competitions/deflate/docs/research/optimization-methods.md)
- [competitions/floatlib/research/RESULTS.md](../../archive/competition/competitions/floatlib/research/RESULTS.md) · [original revision](https://github.com/HuanHuanHuanFFF/Miner/blob/85eb57dc0bcb220bcd552bf6da82f1d6cb703345/competitions/floatlib/research/RESULTS.md)
- [competitions/floatlib/candidates/f01-d7-research/round3h-20261024T112622Z/profile-whole-multi-analysis-summary.md](../../archive/competition/competitions/floatlib/candidates/f01-d7-research/round3h-20261024T112622Z/profile-whole-multi-analysis-summary.md) · [original revision](https://github.com/HuanHuanHuanFFF/Miner/blob/85eb57dc0bcb220bcd552bf6da82f1d6cb703345/competitions/floatlib/candidates/f01-d7-research/round3h-20261024T112622Z/profile-whole-multi-analysis-summary.md)
- [competitions/deflate/evidence/round24/closing-profile-analysis.json](../../archive/competition/competitions/deflate/evidence/round24/closing-profile-analysis.json) · [original revision](https://github.com/HuanHuanHuanFFF/Miner/blob/85eb57dc0bcb220bcd552bf6da82f1d6cb703345/competitions/deflate/evidence/round24/closing-profile-analysis.json)

The archive reorganizes existing findings; it does not claim priority or certify a new build. Preserve the original assumptions and exact source revision when citing. See [rights and source scope](../../RIGHTS.md).
