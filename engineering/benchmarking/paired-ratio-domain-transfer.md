# Paired ratio calibration and failure of cross-family coefficient transfer

**配对比值校准：跨算法族系数失效反例**

**Status / 状态:** Counterexample.

A historical compression calibration factor transferred across unrelated algorithms produced false optimism. Matched pair ratios and fixed snapshot replay reduce confounding but do not prove generalization.

## Result and scope / 结论与适用域

For a given same-runner measurement block estimate target time as reference target time × candidate public time/reference public time. Do the same for size under the fixed objective. Aggregate within runner before giving runners equal weight. A historical #427 observation used factors 1.014402891 (time) and 1.007027799 (size); applying cross-family predicted the already eliminated #407 would remain frontier. Different H-family actual target result used time factor 0.938234547 and size 1.007541388, yet was dominated despite passing correctness. Conditional stress factors are not statistical confidence bounds.

This is a domain-transfer failure example and guidance on matched controls, not a general calibrated model for unknown corpora. Keep source family, reference version, block and raw results attached; no model should automatically turn held-out error into an assumed universal threshold.

## Evidence and further reading / 原始证据

- [competitions/deflate/docs/research/optimization-methods.md](../../archive/competition/competitions/deflate/docs/research/optimization-methods.md) · [original revision](https://github.com/HuanHuanHuanFFF/Miner/blob/85eb57dc0bcb220bcd552bf6da82f1d6cb703345/competitions/deflate/docs/research/optimization-methods.md)
- [competitions/deflate/evidence/round6/formal-474/calibration.json](../../archive/competition/competitions/deflate/evidence/round6/formal-474/calibration.json) · [original revision](https://github.com/HuanHuanHuanFFF/Miner/blob/85eb57dc0bcb220bcd552bf6da82f1d6cb703345/competitions/deflate/evidence/round6/formal-474/calibration.json)
- [competitions/deflate/evidence/round7/public361-calibration.json](../../archive/competition/competitions/deflate/evidence/round7/public361-calibration.json) · [original revision](https://github.com/HuanHuanHuanFFF/Miner/blob/85eb57dc0bcb220bcd552bf6da82f1d6cb703345/competitions/deflate/evidence/round7/public361-calibration.json)
- [competitions/deflate/docs/rounds/round03.md](../../archive/competition/competitions/deflate/docs/rounds/round03.md) · [original revision](https://github.com/HuanHuanHuanFFF/Miner/blob/85eb57dc0bcb220bcd552bf6da82f1d6cb703345/competitions/deflate/docs/rounds/round03.md)

The archive reorganizes existing findings; it does not claim priority or certify a new build. Preserve the original assumptions and exact source revision when citing. See [rights and source scope](../../RIGHTS.md).
