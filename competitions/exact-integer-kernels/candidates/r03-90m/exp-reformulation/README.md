# R03 exp reformulation

Status: research only; no competitive candidate or fivefold result. Parent is
public #50, SHA-256 `88617bb49e36a06cabd7d84ce6fe504ee337f8f41ad7c55bc72f696db94060c3`.
This role owns only this directory and `.runtime/eik-r03-exp`; no Git, CI,
external source upload or competition submission was performed by this role.

## Decisions and evidence

| Architecture | Actual removed work | Local correctness evidence | Target screen / decision |
|---|---|---|---|
| Separable exp factors | log2 range-reduction multiplication | All 117,440,512 words in +/-[1/16,8) checked against both #50 paths; accepted outputs match | 63-69 RV32IM; 69-71 M0+ plus helpers. Reject for cost. |
| Split32 factor product | 64-bit multiplication helper | Same full covered-domain sweep against #50 ARM path; accepted outputs match | 84-86 RV32IM; 89-94 M0+. Reject for cost. |
| Direct fused signed quadratic | input-to-Q conversion, factors, normalization | Full (-4,-1] sweep; 13,821,665 accepted, zero mismatches | 71 RV32IM; 96-100 M0+. Reject for cost. |
| Direct fused unsigned quadratic | signed-product reconstruction as well | Full (-4,-1] sweep; 12,697,442 accepted, zero mismatches | 55 RV32IM; 60-63 M0+. Reject for cost. |
| Integer canonical polynomial plus shared correction | input-specific correction list and oracle binade | Full (-4,-1] sweep; 16,365,479 accepted, zero mismatches against both #50 paths | Complete target cost UNKNOWN; six wide products including reduction. No speed claim. |

The coordinator's screens use Clang 22.1 constituent code with external
arrays. They are static accepted-path counts, not official retired counts or
whole-entry scores. The previous quadratic probe was 40/45 instructions in
that comparison. The latest raw screen is in
`../analysis/assembly/unsigned.cpp`, `unsigned-rv32im.s` and
`unsigned-thumbv6m.s`. Official target execution, full gate and score remain
UNKNOWN.

The separable path's 2,304 rounded table constants and 2,048 coarse binades
are independently certified by integer Taylor enclosures; see
`certify_tables.py`, `table-certification.json` and [PROOF.md](PROOF.md).
Its full covered sweep also passed GCC undefined-behavior instrumentation in
trap mode. The normal sanitizer runtime was unavailable (`-lubsan` missing);
trap instrumentation is not the official ASan/UBSan whole-entry gate.

The latest structural discriminator is [REPRESENTATION.md](REPRESENTATION.md):
simple monotone one-table bit operations reduce to the already-rejected
affine class. Oracle-normalized nonlinear transforms reduce the correction
dictionary dramatically, but their index and polynomial evaluation still
cost work. Degree-7 binary64 correction storage fits in 9,599 B; integer Q32
Horner arithmetic raises it to 46,425 B, before range reduction and random
access. This is a measured representation tradeoff, not a fast candidate.

The oracle gap is now closed by [INTEGER_CANONICAL.md](INTEGER_CANONICAL.md):
a fully integer reduction and degree-5 polynomial with a 16 KiB shared
correction table accepts 97.5459% of (-4,-1], with complete local parent
agreement. An integrated #50 research source is 228,729 bytes and passes
117,440,512-word local exp equivalence. This closes representation and source
integration questions; it does not establish a performance gain.
The exact integrated source is retained as
[integer-canonical-research-entry.c](integer-canonical-research-entry.c).

## Reproduction

Native diagnostic compiler: MinGW GCC 13.1.0. Parent object compilation uses
`-std=c11 -O2 -ffreestanding -fno-builtin -include .runtime/eik-r01/eik.h`,
`-DEIK_SEL=0` or `1`, and all three exported symbols renamed to `baseline_*`.
The official template is compiled with symbols renamed to `template_*`.

`build.py OUTPUT` generates the wide factor probe; `--product split32` emits
the 32-bit-only product. `--parent E:/Download/entry.c` inserts the selected
factor into the pinned parent, but no such integrated source passed a gate.
`build_fused.py` and `build_fused_unsigned.py` generate the two direct-cell
prototypes. Link `verify.c` with a probe, pinned parent object and template
object, then run with step `1` for the full local covered-domain comparison.
Generated exported helpers are diagnostic programs, not legal entry files.

`canonical_correction.py --generate PATH` emits the oracle-normalized
diagnostic. Compile it with `-O2 -ffp-contract=off` and the pinned parent
object. `--exe PATH` records all degree-2 through degree-7 correction streams.
`canonical_integer.py INPUT_C OUTPUT_C` replaces the degree-7 evaluation with
Q32 arithmetic; analyze with `--degrees 7 --tag q32-`. The sparse codec runs
as `sparse_corrections.py`, or `--degrees 7 --tag q32-` for that variant.

Local activity began about 17:32 Beijing, 2026-12-10. The shared deadline is
19:00:44; this page is an interim report. CI occupancy is zero. Attributable
tokens, cached inputs and available token budget are UNKNOWN. Tests and
coordinator messages use exploratory inputs only; no frozen confirmation set
was opened. Existing foreign changes and worktrees were preserved.
