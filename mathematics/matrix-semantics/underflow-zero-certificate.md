# An exact zero certificate for tiny binary32 matrix products

**极小 binary32 矩阵乘积的下溢零证书**

**Status / 状态:** Historical formal proof and scoped partial results.

An accepted guarded matrix candidate proves that every product rounds to signed zero under its explicit small-magnitude bound; a +0-seeded ordered fold then returns +0.

## Result and scope / 结论与适用域

Do not infer this condition from a few random samples or a final output. Scan the entire required input, preserve the finite-mantissa and exponent-scale implications in the exact proof, and use fallback on a miss. The condition is sufficient, not necessary. A zero shortcut without provenance is invalid for other contracts that preserve a different exact-dot zero sign. The historical acceptance applies only to the linked candidate, not an arbitrary sparse kernel.

## Source-level evidence / 精确声明与验收记录

The following claim–evidence pairs are extracted from the original result register and retain its validation distinctions. IDs are historical cross-reference keys, not research chronology. K denotes [the frozen full source](../../archive/competition/competitions/floatlib/candidates/f01-d5-stream-pack/Kernel.lean) (SHA-256 `8eb63a2fea39f8c483eb16857cb1dcc35ac4a30168ab91046a48aa1cb561e045`).

### M31

全部原字满足指定小幅值强界时，每个实际binary32乘积均为带符号零；原+0种子的逐步加法因此全为+0。须扫描完整输入，miss仍用原路径

**Evidence and limits / 证据与边界:** [下溢证书6a69d6ed](../../archive/competition/competitions/floatlib/candidates/f01-d11-bmm-underflow-zero-proof2/Kernel.lean)，40030638967完整PASS；有限尾数、scale及原舍入引理前提均保留，不推广为必要条件. [Original row](https://github.com/HuanHuanHuanFFF/Miner/blob/85eb57dc0bcb220bcd552bf6da82f1d6cb703345/competitions/floatlib/research/RESULTS.md#L92).

## Evidence and further reading / 原始证据

- [competitions/floatlib/research/RESULTS.md](../../archive/competition/competitions/floatlib/research/RESULTS.md) · [original revision](https://github.com/HuanHuanHuanFFF/Miner/blob/85eb57dc0bcb220bcd552bf6da82f1d6cb703345/competitions/floatlib/research/RESULTS.md)

The archive reorganizes existing findings; it does not claim priority or certify a new build. Preserve the original assumptions and exact source revision when citing. See [rights and source scope](../../RIGHTS.md).
