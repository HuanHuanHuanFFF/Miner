# Recovering a dynamic-programming match owner from a covering record

**动态规划长度赢家的来源恢复条件**

**Status / 状态:** Mathematical derivation (not fully formalized).

A proposed owner-free representation can reconstruct the cached distance from the first record that covers a winning length, under an exact interval-offer invariant. Totality proofs do not establish this semantic invariant.

## Result and scope / 结论与适用域

For the inspected DP, each normal cached record fills newly covered lengths above the previous maximum stop. For winning length ℓ use the first record whose decoded stop covers ℓ: every earlier stop is <ℓ; the selected record therefore offers ℓ and later fills cannot overwrite the owner, since they only start beyond previously covered maximum. No global monotonicity of record stops is needed. If ℓ exceeds the final maximum and an inherited extension is valid, the corresponding inherited distance handles it. Other odd/fixed/tail routes retain fallback.

Archived 1,376 complete state comparisons and 28-file output identities support only the finite domain. Removing the stored owner changes extracted loop states; a fresh semantic equivalence proof must bind concrete getter/termination/state assumptions. The old a_dp_pass_spec has a True/totality postcondition, not optimality or winner equality. As of the source audit the new proof was a draft and its full cost unverified.

## Evidence and further reading / 原始证据

- [competitions/deflate/evidence/round26/route-b/b38-no-owner-proof-preaudit.md](../../archive/competition/competitions/deflate/evidence/round26/route-b/b38-no-owner-proof-preaudit.md) · [original revision](https://github.com/HuanHuanHuanFFF/Miner/blob/85eb57dc0bcb220bcd552bf6da82f1d6cb703345/competitions/deflate/evidence/round26/route-b/b38-no-owner-proof-preaudit.md)

The archive reorganizes existing findings; it does not claim priority or certify a new build. Preserve the original assumptions and exact source revision when citing. See [rights and source scope](../../RIGHTS.md).
