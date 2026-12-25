# Proof interface scope: totality, legal output and semantic equivalence

**证明接口边界：总性、合法性不等于语义等价或最优性**

**Status / 状态:** Counterexample.

Existing extracted function specifications may prove only termination or valid outputs. A new representation requires its own semantic invariant and exact extracted-interface proof.

## Result and scope / 结论与适用域

In the inspected original compression parser, a_dp_pass_spec has a True postcondition (totality). The final parse_spec proves token count bound, unchanged output length and LZ77.Valid. It does not prove DP optimality or equal winning decisions with a new representation. Deleting an owner array changes actual extracted loop states. Shared source helper bodies can guide a proof only after extracted signatures and dependencies agree; new recursion needs termination, state and array bounds.

A later short-path change yielded twelve new extracted loops; copying the parent proof did not discharge them. A saved corrected pair eventually passed the exact full gate, which must be distinguished from failed versions and older timing receipts. A failed Lean goal is not performance evidence; finite decoder or test equality cannot replace the missing general proof. Avoid new axioms that merely hide unproved implementation relations.

## Evidence and further reading / 原始证据

- [competitions/deflate/evidence/round26/route-b/b38-no-owner-proof-preaudit.md](../../archive/competition/competitions/deflate/evidence/round26/route-b/b38-no-owner-proof-preaudit.md) · [original revision](https://github.com/HuanHuanHuanFFF/Miner/blob/85eb57dc0bcb220bcd552bf6da82f1d6cb703345/competitions/deflate/evidence/round26/route-b/b38-no-owner-proof-preaudit.md)
- [competitions/deflate/evidence/round26/extension90m/route-e/e1-real-clone-preflight.json](../../archive/competition/competitions/deflate/evidence/round26/extension90m/route-e/e1-real-clone-preflight.json) · [original revision](https://github.com/HuanHuanHuanFFF/Miner/blob/85eb57dc0bcb220bcd552bf6da82f1d6cb703345/competitions/deflate/evidence/round26/extension90m/route-e/e1-real-clone-preflight.json)
- [competitions/deflate/candidates/r26-e-658-short-same-proof3/VERIFICATION.json](../../archive/competition/competitions/deflate/candidates/r26-e-658-short-same-proof3/VERIFICATION.json) · [original revision](https://github.com/HuanHuanHuanFFF/Miner/blob/85eb57dc0bcb220bcd552bf6da82f1d6cb703345/competitions/deflate/candidates/r26-e-658-short-same-proof3/VERIFICATION.json)

The archive reorganizes existing findings; it does not claim priority or certify a new build. Preserve the original assumptions and exact source revision when citing. See [rights and source scope](../../RIGHTS.md).
