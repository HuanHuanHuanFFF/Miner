# Match-cache and range-minimum layouts: count reductions without speedups

**匹配缓存、范围最小值与布局优化的真实成本**

**Status / 状态:** Negative experimental result.

A smaller representation, fewer calls or a sophisticated range-query structure can lose when the actual range distribution is short or maintenance dominates.

## Result and scope / 结论与适用域

The reduced chain-node representation saved about 27.7% of logical words but the packed variant was 1.4456% slower than the record reference. A cost table rebuild reduction of 24.53% produced nearly no extra whole-time improvement. Range minimum cache rmq8 was about 5.13% slower; prefixmask averaged only 4.02 range width, increased logical calls and was 7.85% slower with an extraction rejection. Two-table buckets matched original output but did not gain speed. Later fixed row index reduced first-source fetch and even improved public quality slightly while total time slowed 9.18%/9.61%.

These specific workloads show the need to measure read/write, decoding, maintenance, recovery, querying and peak memory separately. A source representation’s size is not RSS, and isolated maintenance replay on another runner cannot supply a causal subtraction from whole cost. This is not a general complexity lower bound.

## Evidence and further reading / 原始证据

- [competitions/deflate/docs/research/optimization-methods.md](../../archive/competition/competitions/deflate/docs/research/optimization-methods.md) · [original revision](https://github.com/HuanHuanHuanFFF/Miner/blob/85eb57dc0bcb220bcd552bf6da82f1d6cb703345/competitions/deflate/docs/research/optimization-methods.md)
- [competitions/deflate/docs/rounds/round10.md](../../archive/competition/competitions/deflate/docs/rounds/round10.md) · [original revision](https://github.com/HuanHuanHuanFFF/Miner/blob/85eb57dc0bcb220bcd552bf6da82f1d6cb703345/competitions/deflate/docs/rounds/round10.md)
- [competitions/deflate/evidence/round26/route-a/cycle-a12-screen-feedback.json](../../archive/competition/competitions/deflate/evidence/round26/route-a/cycle-a12-screen-feedback.json) · [original revision](https://github.com/HuanHuanHuanFFF/Miner/blob/85eb57dc0bcb220bcd552bf6da82f1d6cb703345/competitions/deflate/evidence/round26/route-a/cycle-a12-screen-feedback.json)
- [competitions/deflate/evidence/round26/route-a/cycle-a13-feedback.json](../../archive/competition/competitions/deflate/evidence/round26/route-a/cycle-a13-feedback.json) · [original revision](https://github.com/HuanHuanHuanFFF/Miner/blob/85eb57dc0bcb220bcd552bf6da82f1d6cb703345/competitions/deflate/evidence/round26/route-a/cycle-a13-feedback.json)

The archive reorganizes existing findings; it does not claim priority or certify a new build. Preserve the original assumptions and exact source revision when citing. See [rights and source scope](../../RIGHTS.md).
