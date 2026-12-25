# Token count is not encoded size or total encoder time

**更少 token 不等于更少字节或更少编码时间**

**Status / 状态:** Counterexample.

Concrete parser experiments show that fewer/longer matches can produce a larger stream, and even reducing tokens and output bytes may increase end-to-end time.

## Result and scope / 结论与适用域

An EF32 fourth-byte auxiliary key produced longer matches/fewer tokens but added 3,485 bytes; a price-filtered version saved only 217 bytes and lacked full timing/proof. In a later short-file experiment, tokens and bytes both fell, yet the active length/distance symbol set expanded and encoder cost rose; independent runner observations retained the trade-off.

The complete coding cost includes alphabet/tree construction, table queries and downstream emission. Changing online token emission may alter future folding/parse state: an offline sparse rewrite did not reproduce the actual parser’s token count. The original encoder, byte output and paired total-time denominator are essential. Off-line rewrites and local bit-price differences are screening or counterexample evidence, not actual final program scores.

## Evidence and further reading / 原始证据

- [competitions/deflate/docs/research/optimization-methods.md](../../archive/competition/competitions/deflate/docs/research/optimization-methods.md) · [original revision](https://github.com/HuanHuanHuanFFF/Miner/blob/85eb57dc0bcb220bcd552bf6da82f1d6cb703345/competitions/deflate/docs/research/optimization-methods.md)
- [competitions/deflate/docs/rounds/round13.md](../../archive/competition/competitions/deflate/docs/rounds/round13.md) · [original revision](https://github.com/HuanHuanHuanFFF/Miner/blob/85eb57dc0bcb220bcd552bf6da82f1d6cb703345/competitions/deflate/docs/rounds/round13.md)
- [competitions/deflate/docs/rounds/round25.md](../../archive/competition/competitions/deflate/docs/rounds/round25.md) · [original revision](https://github.com/HuanHuanHuanFFF/Miner/blob/85eb57dc0bcb220bcd552bf6da82f1d6cb703345/competitions/deflate/docs/rounds/round25.md)
- [competitions/deflate/evidence/round25/cost-confirm-a-vs-combo.json](../../archive/competition/competitions/deflate/evidence/round25/cost-confirm-a-vs-combo.json) · [original revision](https://github.com/HuanHuanHuanFFF/Miner/blob/85eb57dc0bcb220bcd552bf6da82f1d6cb703345/competitions/deflate/evidence/round25/cost-confirm-a-vs-combo.json)
- [competitions/deflate/evidence/round25/sparse-offline-replay.json](../../archive/competition/competitions/deflate/evidence/round25/sparse-offline-replay.json) · [original revision](https://github.com/HuanHuanHuanFFF/Miner/blob/85eb57dc0bcb220bcd552bf6da82f1d6cb703345/competitions/deflate/evidence/round25/sparse-offline-replay.json)

The archive reorganizes existing findings; it does not claim priority or certify a new build. Preserve the original assumptions and exact source revision when citing. See [rights and source scope](../../RIGHTS.md).
