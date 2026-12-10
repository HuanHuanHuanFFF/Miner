# r04 affine route: full-rank output LSB in the central binades

**Decision: drop the low-width affine-hash/direct-table candidate and any ≤8-instruction pure bitwise straight-line fast path for whole aligned cells here.** This is a restricted negative result, not an impossibility for carry operations, variable shifts, nonlinear hashes, shared compressed encodings or arbitrary C. No candidate is promoted.

## Exact finite-domain evidence

The domain is `0.5 <= |x| < 2`. Each row scans every magnitude word for each stated function/sign, once per partition. Oracle: published #50, `EIK_SEL=0`, SHA-256 `88617bb49e36a06cabd7d84ce6fe504ee337f8f41ad7c55bc72f696db94060c3`. The tanh minus sign follows analytically from oddness and sign-symmetric RNE; its output LSB is unchanged. The census does not test the oracle on all 2³² inputs. No benchmark seed was used.

| Lane | Words scanned | Full-rank cells, low 14 bits | Full-rank cells, low 16 bits | Typical probability of cells (per function) |
|---|---:|---:|---:|---:|
| sigmoid+ | 16,777,216 | 1,024 / 1,024 | 256 / 256 | 20.221638% |
| sigmoid− | 16,777,216 | 1,024 / 1,024 | 256 / 256 | 20.221638% |
| tanh± | 16,777,216 (positive) | 1,024 / 1,024 | 256 / 256 | 40.443276% |

LSB full rank implies the LSB cannot be affine over GF(2), and hence neither can the whole output word. It also implies all `k` low input bits are individually relevant. Thus a fixed bit permutation/projection, including fanout, xor with constants, or arbitrary XOR combinations of input bits, qualifies on **zero** of these cells. The probability is obtained from the pinned generator's 80% `N(0,3²)` / 20% `N(0,1²)` mixture for **both** functions, integrated between binary32 RNE midpoints, not an observed finite-sample pass rate. Combined sign coverage for sigmoid is also 40.443276%.

[Census receipt](census.jsonl) · [independent pinned exact-c template witness receipt](exact-c-witnesses.jsonl). The template independently confirms odd output-LSB counts on `[0x3f008000,0x3f00c000)` for sigmoid+ (8,191 ones), `[0xbf008000,0xbf00c000)` for sigmoid− (8,191), and `[0x3f000000,0x3f004000)` for tanh+ (8,189). This is 49,152 exact-c evaluations, not a second full census. In any `k>=2` odd-weight cell, a nonzero XOR displacement must have a nonconstant derivative: if all paired outputs agree the number of ones is even, and if all disagree the number of ones is exactly `2^(k-1)`, also even. Any one of these witnesses can therefore independently falsify all rank-deficient hash expressions on that cell.

## Proof and candidate cutoff

Let `r = w & ((1u << k) - 1)` within an aligned cell and let `f(r)` be the required output LSB. Consider the candidate expression

```text
lsb = parity(P & r) ^ b ^ T[H(r) ^ c];
```

Here `H` is any GF(2)-linear hash into `m` bits, `P,b,c` are free per cell, and `T` is an arbitrary single lookup (table values may also be shared). For `d` in the kernel of `H`, the XOR derivative `f(r ^ d) ^ f(r)` must be constant, equal to `parity(P & d)`. Interpreting `g(r)=(-1)^f(r)`, translating by `d` multiplies each Walsh coefficient at `u` by `(-1)^(u·d)`. The derivative is constant iff this multiplier is the same at every nonzero coefficient, i.e. `d` is orthogonal to the span of `{u ^ u0 : Walsh[u] != 0}` for any one supported `u0`. Thus `rank(H)` is at least that span's rank, computed exactly by integer Walsh butterflies and binary elimination. If `rank=k`, no checksum, bit field, linear address swizzle, or two adjacent tables with a smaller **combined** affine address rank can evade this when the only other nonconstant term is affine. The same restriction holds for many nonlinearly combined lookup results if all their addresses are affine and their joint rank is `< k`.

In the proposed **direct packed array** this gives at least 2 KiB for one 14-bit cell or 8 KiB for one 16-bit cell for the LSB alone. Distinct dedicated arrays would require 2 MiB per lane for all tested cells, even before upper output bits. Shared or compressed arrays are not subject to that additive byte conclusion. Full rank is not an entropy bound and does not rule out specialized nonlinear decoders.

## Independent instruction lower bound on a different family

Model a complete cell's kernel as a fixed straight-line RV32IM or Thumbv6-M path from one input word and free constants, using only pointwise two-register bitwise combiners (`and`, `or`, `xor`, etc.) and unary fixed bit moves (constant shifts or permutations, constant overlays). Free copies and constant masks do not increase dependency. No instruction can both mix two input-dependent bits and perform a nontrivial shift on a source in this subset on these two ISAs. Arithmetic, variable shifts, data-dependent memory and data-dependent control inside the cell are excluded.

* With `m` two-input combiners, each output bit can depend on at most `2^m` source bits (the maximum dependency set size at most doubles per combiner). Four combiners are necessary in both partitions.
* With `s` fixed bit moves, follow an output bit's backward data paths. Its index is unchanged by the pointwise combiners. A path's subset of move instructions determines its source index, since each unary move applies a fixed index map, and the subset is traversed in reverse instruction order. At most `2^s` source indices are possible. Four moves are necessary in both partitions, even granting arbitrary fixed bit maps as single instructions.
* Thus this family needs **at least 8 transform instructions, 9 including a separate return** on a path serving a full cell. Selection, constants, caller/sign handling and register management are not charged. This is a structural bound, not a compiler estimate or a bound for an individual input on branching code. Across the two central binades of each function it applies to 40.44% of the typical population if that entire domain uses this family; even there it alone cannot rule out `S < 6.557081889669365`.

**Triage:** do not synthesize this affine hash below width `k`, allocate dedicated truth tables across these cells, or budget fewer than nine instructions for the stated pure bitwise family. A candidate using arithmetic carries or nonlinear indexing would need its own exact condition and both-ISA instruction evidence; this result does not prioritize or authorize another batch.

## Reproduction and scope

From the repository root, with Python 3.11+ and GCC (observed 13.1.0):

```powershell
python competitions/exact-integer-kernels/candidates/r04-4h/route-affine/reproduce.py
python competitions/exact-integer-kernels/candidates/r04-4h/route-affine/reproduce.py --witnesses
```

The first command checks the existing r03 cache byte lengths and hashes, or regenerates the data from pinned #50 with the r03 offline dumper and local official header if the cache is absent. The second compiles the local pinned official template plus the same dumper, then uses a direct Python parity count rather than the spectrum scan. All temporary files are scoped to this directory and removed on exit. r03's shared wide-product tail and restricted modular product families are not assumed.

First observed work `2026-12-11 05:43:14+08`; census and independent witness batch finished by `05:48:40+08`; handoff at about `05:50+08`, before common deadline `09:41+08`. Actual visible model `openai/gpt-6.2-sol` (not overridden); reasoning level, route token/cache split and live remaining quota UNKNOWN. Shared week allocation last supplied as 85% at start; updated hard stop is 40% remaining. Two local bounded evidence passes, no added paid/remote calls, no Git/CI/worktrees, wallet/signature or submission; only this directory modified. Official all-input gate, target retired-instruction measurement and complete score UNKNOWN.
