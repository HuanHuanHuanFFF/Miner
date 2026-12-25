# Price-aware LZ77 parsing: dynamic programming versus complete encoded cost

**LZ77 价感知规划：局部价格与实际编码成本**

**Status / 状态:** Negative experimental result.

Searching a better approximate path or reducing local match cost does not guarantee a smaller or faster encoded stream; complete block boundaries and downstream encoding matter.

## Result and scope / 结论与适用域

The H-family cached matches and iteratively fitted bit prices, reducing public size to approximately 33.86% at considerable time cost. A complete-cost chooser small-select did not improve size but added about 8.23% time. Correcting byte endpoints and block constraints in sameend saved only six bytes (0.0000417083 pp) with about 0.250% extra total time. On another fixed public baseline, one backward block pass improved size by 0.02426 pp with 23.395% time cost; two passes improved 0.02669 pp at 38.889% cost. A q9 tree preprocessing attempt created more opportunities but averaged 3.608× the whole original parser cost on relevant files.

New matching prices can be valid only over the modeled candidate graph; re-fitting Huffman tables, boundaries, backtracking and actual encoding may change the realized cost. Preserve original encoder and compare final bytes/time. Do not treat count of matches or candidate edges as realized compression gain; negative results do not rule out all price-aware algorithms.

## Evidence and further reading / 原始证据

- [competitions/deflate/docs/research/optimization-methods.md](../../archive/competition/competitions/deflate/docs/research/optimization-methods.md) · [original revision](https://github.com/HuanHuanHuanFFF/Miner/blob/85eb57dc0bcb220bcd552bf6da82f1d6cb703345/competitions/deflate/docs/research/optimization-methods.md)
- [competitions/deflate/docs/rounds/round05.md](../../archive/competition/competitions/deflate/docs/rounds/round05.md) · [original revision](https://github.com/HuanHuanHuanFFF/Miner/blob/85eb57dc0bcb220bcd552bf6da82f1d6cb703345/competitions/deflate/docs/rounds/round05.md)
- [competitions/deflate/docs/rounds/round07.md](../../archive/competition/competitions/deflate/docs/rounds/round07.md) · [original revision](https://github.com/HuanHuanHuanFFF/Miner/blob/85eb57dc0bcb220bcd552bf6da82f1d6cb703345/competitions/deflate/docs/rounds/round07.md)
- [competitions/deflate/docs/rounds/round09.md](../../archive/competition/competitions/deflate/docs/rounds/round09.md) · [original revision](https://github.com/HuanHuanHuanFFF/Miner/blob/85eb57dc0bcb220bcd552bf6da82f1d6cb703345/competitions/deflate/docs/rounds/round09.md)
- [competitions/deflate/evidence/round7/block-cost-diagnostic.json](../../archive/competition/competitions/deflate/evidence/round7/block-cost-diagnostic.json) · [original revision](https://github.com/HuanHuanHuanFFF/Miner/blob/85eb57dc0bcb220bcd552bf6da82f1d6cb703345/competitions/deflate/evidence/round7/block-cost-diagnostic.json)

The archive reorganizes existing findings; it does not claim priority or certify a new build. Preserve the original assumptions and exact source revision when citing. See [rights and source scope](../../RIGHTS.md).
