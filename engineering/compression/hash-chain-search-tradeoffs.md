# LZ77 hash-chain depth, table size and skip trade-offs

**LZ77 哈希链深度、扩表与跳步的质量/时间交换**

**Status / 状态:** Experimental result.

In the retained DEFLATE parser tests, shallow matching depth improved compression but cost time; cutting search sometimes gave a useful opposite trade-off.

## Result and scope / 结论与适用域

The comparison uses the same public files and original encoder, with total time and file/corpus-weighted size axes. Depth 1→2 reduced size by 0.300287 percentage points with 0.86–1.22% extra time. Depth 2→3 improved size by another 0.114884 pp with 0.33–1.81% time increase. Expanding the head table reduced size by only 0.021354 pp and gave inconsistent speed. A two-table bucket replacing shallow chain chasing produced identical public output but slower means (0.6127% and 0.1219%) on two independent runners. The fast3 combined skip/depth change was about 6.558% faster than probe3 in four blocks but increased size 0.681301 pp.

The changes are real measurements on these exact source families. No mechanism alone is universally faster; changing multiple switches prevents single-switch attribution. Compare initialization/cache/maintenance and encoder costs, not merely collision count or number of probes.

## Evidence and further reading / 原始证据

- [competitions/deflate/docs/research/optimization-methods.md](../../archive/competition/competitions/deflate/docs/research/optimization-methods.md) · [original revision](https://github.com/HuanHuanHuanFFF/Miner/blob/85eb57dc0bcb220bcd552bf6da82f1d6cb703345/competitions/deflate/docs/research/optimization-methods.md)
- [competitions/deflate/docs/rounds/round01.md](../../archive/competition/competitions/deflate/docs/rounds/round01.md) · [original revision](https://github.com/HuanHuanHuanFFF/Miner/blob/85eb57dc0bcb220bcd552bf6da82f1d6cb703345/competitions/deflate/docs/rounds/round01.md)
- [competitions/deflate/docs/rounds/round02.md](../../archive/competition/competitions/deflate/docs/rounds/round02.md) · [original revision](https://github.com/HuanHuanHuanFFF/Miner/blob/85eb57dc0bcb220bcd552bf6da82f1d6cb703345/competitions/deflate/docs/rounds/round02.md)
- [competitions/deflate/docs/rounds/round03.md](../../archive/competition/competitions/deflate/docs/rounds/round03.md) · [original revision](https://github.com/HuanHuanHuanFFF/Miner/blob/85eb57dc0bcb220bcd552bf6da82f1d6cb703345/competitions/deflate/docs/rounds/round03.md)

The archive reorganizes existing findings; it does not claim priority or certify a new build. Preserve the original assumptions and exact source revision when citing. See [rights and source scope](../../RIGHTS.md).
