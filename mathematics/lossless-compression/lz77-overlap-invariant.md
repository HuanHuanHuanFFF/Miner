# An inherited LZ77 match is a length–distance pair, not two independent values

**LZ77 继承重叠匹配的长度距离不变量及反例**

**Status / 状态:** Counterexample.

Inherited matches rely on a coupled length–distance invariant. Taking length from one valid match and distance from another can yield an invalid match at the previous position.

## Result and scope / 结论与适用域

When extending a match backward one byte, preserve the same shifted source and verify the new preceding byte; capped length min(L+1,258) remains valid if the original prefix is valid and full input bounds hold. Segment-tail boundaries and empty records require special handling.

The finite model checked 16,380 trajectories with arbitrary record subsets/order and segment tails. At input position 16, valid pairs (5,5) and (3,6) coexist. Carrying old length 5 and new distance 6 back to position 15 produces invalid (6,6). Changing both inherited fields to a shorter winner also changes subsequently available edges, even if legal. Distinguish inherited extension state from planned cost winner state.

This is a conditional local validity argument and finite counterexample, not a complete Rust/Lean proof or general optimal parser theorem. The archived source also distinguishes normal record interval offers from fixed-only record endpoints; packed U32 objectives wrap, so a smaller apparent cost is not automatically an improved comparison.

## Evidence and further reading / 原始证据

- [competitions/deflate/evidence/round26/route-b/overlap-recurrence-boundary.md](../../archive/competition/competitions/deflate/evidence/round26/route-b/overlap-recurrence-boundary.md) · [original revision](https://github.com/HuanHuanHuanFFF/Miner/blob/85eb57dc0bcb220bcd552bf6da82f1d6cb703345/competitions/deflate/evidence/round26/route-b/overlap-recurrence-boundary.md)
- [competitions/deflate/evidence/round26/route-b/overlap-invariant-model.json](../../archive/competition/competitions/deflate/evidence/round26/route-b/overlap-invariant-model.json) · [original revision](https://github.com/HuanHuanHuanFFF/Miner/blob/85eb57dc0bcb220bcd552bf6da82f1d6cb703345/competitions/deflate/evidence/round26/route-b/overlap-invariant-model.json)

The archive reorganizes existing findings; it does not claim priority or certify a new build. Preserve the original assumptions and exact source revision when citing. See [rights and source scope](../../RIGHTS.md).
