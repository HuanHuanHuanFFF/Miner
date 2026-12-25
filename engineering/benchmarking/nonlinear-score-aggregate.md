# Why scoring a mean coordinate is not averaging nonlinear scores

**为什么非线性评分不能先平均坐标再评价**

**Status / 状态:** Counterexample.

For a scoring rule with thresholds and changing frontier neighbors, a mean coordinate can fall in a high-score window that none of its underlying measured blocks supports.

## Result and scope / 结论与适用域

The retained data includes instances where the aggregate coordinate produced a high projected value while individual blocks did not. For each pre-specified block compute candidate coordinate under the actual reference, replay scorer on the fixed set, and then summarize the distribution including zeros and failed states. A defined score s(x,y) does not generally commute with averaging: s(mean x,mean y) need not equal mean s(x,y). The window between two archived neighbors was about 0.108%, smaller than the observed same-binary 0.97% timing difference.

Useful controls are same source/binary replicas, reference swaps, fixed measurement with changed snapshot, and fresh runner confirmation. Preserve alternative legitimate data views; neither a favorable mean nor a count of successful sample blocks predicts the probability of future success without a distribution model.

## Evidence and further reading / 原始证据

- [competitions/deflate/docs/research/optimization-methods.md](../../archive/competition/competitions/deflate/docs/research/optimization-methods.md) · [original revision](https://github.com/HuanHuanHuanFFF/Miner/blob/85eb57dc0bcb220bcd552bf6da82f1d6cb703345/competitions/deflate/docs/research/optimization-methods.md)
- [competitions/deflate/evidence/round17/dna-variance-diagnosis.json](../../archive/competition/competitions/deflate/evidence/round17/dna-variance-diagnosis.json) · [original revision](https://github.com/HuanHuanHuanFFF/Miner/blob/85eb57dc0bcb220bcd552bf6da82f1d6cb703345/competitions/deflate/evidence/round17/dna-variance-diagnosis.json)
- [competitions/deflate/evidence/round24/final-geometry-29647.json](../../archive/competition/competitions/deflate/evidence/round24/final-geometry-29647.json) · [original revision](https://github.com/HuanHuanHuanFFF/Miner/blob/85eb57dc0bcb220bcd552bf6da82f1d6cb703345/competitions/deflate/evidence/round24/final-geometry-29647.json)
- [competitions/deflate/evidence/round24/confirmation-29647/summary.json](../../archive/competition/competitions/deflate/evidence/round24/confirmation-29647/summary.json) · [original revision](https://github.com/HuanHuanHuanFFF/Miner/blob/85eb57dc0bcb220bcd552bf6da82f1d6cb703345/competitions/deflate/evidence/round24/confirmation-29647/summary.json)

The archive reorganizes existing findings; it does not claim priority or certify a new build. Preserve the original assumptions and exact source revision when citing. See [rights and source scope](../../RIGHTS.md).
