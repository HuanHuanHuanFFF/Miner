# Compiler lowering and actual callsite scope before performance claims

**先查真实调用与编译 lowering，再判定优化机会**

**Status / 状态:** Experimental result.

An apparent source-level performance cost may already have been compiled away. Exact build context and true caller scope matter.

## Result and scope / 结论与适用域

In the retained Rust parser, official shim/release lowering already vectorized a DP reduction; removing two checked increments changed only a panic-position symbol. Most terminal reads in another path were already removed by the compiler. Only one lazy subpath retained a concrete machine-code change and it did not demonstrate whole-time benefit. Another source-level outline/inline change did not change the relevant H16 candidate machine code. In FloatLib, a tagged immediate wrapper and small hot path also contradicted naive allocation/body-size inference.

Check the exact binary with original compiler flags, callsite specialization and actual path coverage. Distinguish source differences, extracted semantics, actual machine-code differences and complete timing. Not observing a source mechanism in generated code means that specific optimization may offer no opportunity, not that all related rewrites are useless.

## Evidence and further reading / 原始证据

- [competitions/deflate/docs/research/optimization-methods.md](../../archive/competition/competitions/deflate/docs/research/optimization-methods.md) · [original revision](https://github.com/HuanHuanHuanFFF/Miner/blob/85eb57dc0bcb220bcd552bf6da82f1d6cb703345/competitions/deflate/docs/research/optimization-methods.md)
- [competitions/floatlib/research/RESULTS.md](../../archive/competition/competitions/floatlib/research/RESULTS.md) · [original revision](https://github.com/HuanHuanHuanFFF/Miner/blob/85eb57dc0bcb220bcd552bf6da82f1d6cb703345/competitions/floatlib/research/RESULTS.md)
- [competitions/deflate/evidence/round26/route-b/b26-checked-lowering-feedback.json](../../archive/competition/competitions/deflate/evidence/round26/route-b/b26-checked-lowering-feedback.json) · [original revision](https://github.com/HuanHuanHuanFFF/Miner/blob/85eb57dc0bcb220bcd552bf6da82f1d6cb703345/competitions/deflate/evidence/round26/route-b/b26-checked-lowering-feedback.json)
- [competitions/deflate/evidence/round26/route-a/a14-a20-route-summary.md](../../archive/competition/competitions/deflate/evidence/round26/route-a/a14-a20-route-summary.md) · [original revision](https://github.com/HuanHuanHuanFFF/Miner/blob/85eb57dc0bcb220bcd552bf6da82f1d6cb703345/competitions/deflate/evidence/round26/route-a/a14-a20-route-summary.md)

The archive reorganizes existing findings; it does not claim priority or certify a new build. Preserve the original assumptions and exact source revision when citing. See [rights and source scope](../../RIGHTS.md).
