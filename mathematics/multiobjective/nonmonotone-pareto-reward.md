# A faster point can lose reward in a moving-neighbor Pareto score

**移动邻居的非单调分数：更快或更小不保证奖励增加**

**Status / 状态:** Counterexample.

A concrete fixed scoring replay demonstrates nonmonotonicity: improving a minimization coordinate can remove a neighbor, become an endpoint, and lose an incremental axis contribution.

## Result and scope / 结论与适用域

The archived scoring system assigns weights to the Pareto frontier using neighbors, axis increments and normalization. When a candidate crosses and dominates a neighbor, its old contribution geometry changes. On fixed snapshot 30183 at Y=35.641944971%, X=0.45 yielded about 8.49%, while the faster X=0.42 yielded about 0.887%. The earlier global bisection over X assumed monotonicity and was incorrect; local interval scanning preserves disjoint regions instead.

Another replay between neighbors #533/#539 exhibits a high-value interval width around 0.108%, while same-binary timing difference was about 0.97%. Improvement in physical axes, changing an external set, and changing the score are distinct. This is a counterexample for that scorer and snapshots, not a theorem about all Pareto metrics; do not reuse imagined delays or manipulate measurements.

## Evidence and further reading / 原始证据

- [competitions/deflate/docs/research/optimization-methods.md](../../archive/competition/competitions/deflate/docs/research/optimization-methods.md) · [original revision](https://github.com/HuanHuanHuanFFF/Miner/blob/85eb57dc0bcb220bcd552bf6da82f1d6cb703345/competitions/deflate/docs/research/optimization-methods.md)
- [competitions/deflate/evidence/round27/opportunity-scan.json](../../archive/competition/competitions/deflate/evidence/round27/opportunity-scan.json) · [original revision](https://github.com/HuanHuanHuanFFF/Miner/blob/85eb57dc0bcb220bcd552bf6da82f1d6cb703345/competitions/deflate/evidence/round27/opportunity-scan.json)
- [competitions/deflate/evidence/round17/dna-variance-diagnosis.json](../../archive/competition/competitions/deflate/evidence/round17/dna-variance-diagnosis.json) · [original revision](https://github.com/HuanHuanHuanFFF/Miner/blob/85eb57dc0bcb220bcd552bf6da82f1d6cb703345/competitions/deflate/evidence/round17/dna-variance-diagnosis.json)
- [competitions/deflate/evidence/round24/score-algebra-29650.json](../../archive/competition/competitions/deflate/evidence/round24/score-algebra-29650.json) · [original revision](https://github.com/HuanHuanHuanFFF/Miner/blob/85eb57dc0bcb220bcd552bf6da82f1d6cb703345/competitions/deflate/evidence/round24/score-algebra-29650.json)

The archive reorganizes existing findings; it does not claim priority or certify a new build. Preserve the original assumptions and exact source revision when citing. See [rights and source scope](../../RIGHTS.md).
