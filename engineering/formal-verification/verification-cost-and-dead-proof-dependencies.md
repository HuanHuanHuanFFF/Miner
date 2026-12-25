# Removing unreachable proof dependencies without changing executable bytes

**不改变 Rust 字节的不可达证明依赖精简**

**Status / 状态:** Experimental result.

Dead branches in a fixed configuration can be removed from a proof package, improving verifiability without changing the executable parser.

## Result and scope / 结论与适用域

A fixed CFG excluded an unused B branch. The authors removed 104 proof declarations while preserving Rust bytes, and two exact packages passed a complete original gate. Their Parse validation calls were 591.5 and 646.3 seconds under the historical 900-second limit. Because measurements are from different runners, these numbers are not a valid same-machine speed ratio.

This is useful for proof-resource management: prove concrete branch unreachability under the fixed configuration; preserve runtime source hashes; rerun the original extracted correctness obligations and allowed-axiom check; do not call a proof-size reduction an algorithm speedup. Changed CFG or extraction changes the dependency scope.

## Evidence and further reading / 原始证据

- [competitions/deflate/docs/research/optimization-methods.md](../../archive/competition/competitions/deflate/docs/research/optimization-methods.md) · [original revision](https://github.com/HuanHuanHuanFFF/Miner/blob/85eb57dc0bcb220bcd552bf6da82f1d6cb703345/competitions/deflate/docs/research/optimization-methods.md)
- [competitions/deflate/candidates/r5-h16-small-proofopt/VERIFICATION.json](../../archive/competition/competitions/deflate/candidates/r5-h16-small-proofopt/VERIFICATION.json) · [original revision](https://github.com/HuanHuanHuanFFF/Miner/blob/85eb57dc0bcb220bcd552bf6da82f1d6cb703345/competitions/deflate/candidates/r5-h16-small-proofopt/VERIFICATION.json)
- [competitions/deflate/candidates/r5-h16-smallc-proofopt/VERIFICATION.json](../../archive/competition/competitions/deflate/candidates/r5-h16-smallc-proofopt/VERIFICATION.json) · [original revision](https://github.com/HuanHuanHuanFFF/Miner/blob/85eb57dc0bcb220bcd552bf6da82f1d6cb703345/competitions/deflate/candidates/r5-h16-smallc-proofopt/VERIFICATION.json)

The archive reorganizes existing findings; it does not claim priority or certify a new build. Preserve the original assumptions and exact source revision when citing. See [rights and source scope](../../RIGHTS.md).
