# Verified floating-point helpers versus whole-kernel performance

**逐位正确的 Float32 组件不等于整包提速**

**Status / 状态:** Negative experimental result.

Bit-exact proof and successful vector lowering do not imply net speedup. The retained float kernel experiments provide concrete counterexamples and performance boundaries.

## Result and scope / 结论与适用域

The 2×4 and 2×8 tiled kernels passed but were about 9% and 0.6% slower, respectively; explicit two-step unfolding about 4% slower. Uniform matrix numeric decoding passed the gate yet slowed about 2.3%. The stream-pack matrix submeasurement decreased BMM time 22.9% while the corresponding whole package slowed roughly 2%. R9 direct decode passed the full gate but matrix slowed 17.3%, whole 4.0%; event replay passed and was slower 2.2%/0.8%. Later public MUL/ADD connections were correct and about 1.4%/24.2% slower on the full package.

A source-level box need not allocate: one observed ELF64 UInt32 wrapper was a tagged immediate. Large function body need not mean a large hot path: the normal multiplication path occupied 89 bytes/26 instructions despite its low-scale branch. These are scope-specific observations, not proof that other wrappers allocate nothing, or that a compiler always lowers the same source identically.

Use exact output/correctness validation, representative whole measurements, and separate call-path observations. Preserve negative cases and do not attribute regressions to absent SIMD when the actual machine code shows SIMD.

## Evidence and further reading / 原始证据

- [competitions/floatlib/research/RESULTS.md](../../archive/competition/competitions/floatlib/research/RESULTS.md) · [original revision](https://github.com/HuanHuanHuanFFF/Miner/blob/85eb57dc0bcb220bcd552bf6da82f1d6cb703345/competitions/floatlib/research/RESULTS.md)
- [competitions/floatlib/candidates/f01-d7-research/round3h-20261024T112622Z/README.md](../../archive/competition/competitions/floatlib/candidates/f01-d7-research/round3h-20261024T112622Z/README.md) · [original revision](https://github.com/HuanHuanHuanFFF/Miner/blob/85eb57dc0bcb220bcd552bf6da82f1d6cb703345/competitions/floatlib/candidates/f01-d7-research/round3h-20261024T112622Z/README.md)
- [competitions/floatlib/candidates/f01-d7-research/round11h-20261025T173831Z/development-round-results.json](../../archive/competition/competitions/floatlib/candidates/f01-d7-research/round11h-20261025T173831Z/development-round-results.json) · [original revision](https://github.com/HuanHuanHuanFFF/Miner/blob/85eb57dc0bcb220bcd552bf6da82f1d6cb703345/competitions/floatlib/candidates/f01-d7-research/round11h-20261025T173831Z/development-round-results.json)

The archive reorganizes existing findings; it does not claim priority or certify a new build. Preserve the original assumptions and exact source revision when citing. See [rights and source scope](../../RIGHTS.md).
