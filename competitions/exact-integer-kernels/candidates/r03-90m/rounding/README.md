# Shared certified logistic-tail representation — r03

**Decision at 18:00 Beijing:** the representation is implementable and removes arithmetic fallback inside its covered interval, but the integrated candidate is a negative performance result on the available host. Do not promote it as a fivefold improvement. Official target score, target size, complete gate, and all-input acceptance remain **UNKNOWN**. No contest submission, Git mutation, CI dispatch, or external source upload was performed by this research task.

The reviewable whole file is `entry.c`, SHA-256 `8748103e0d1d19f51196058162530c98b0a6c59597530fc554eafdf0da7a1b90`, 257,327 bytes; source-cap margin 4,817 bytes. `integrate_parent.py` reproduces it from public #50, SHA-256 `88617bb49e36a06cabd7d84ce6fe504ee337f8f41ad7c55bc72f696db94060c3`. Exact original parent bytes are archived as `parent-50.c`; the recorded initial build used `E:/Download/entry.c`. Only the two guarded sigmoid/tanh entry paths use the new representation. Exp and all out-of-domain behavior retain the parent implementation.

| Entry | New path, absolute input | Common coordinate |
|---|---|---|
| sigmoid | `[0.125,16)`; words `[0x3e000000,0x41800000)` | `z=abs(x)`; negative gives `p(z)`, positive gives `1-p(z)` |
| tanh | `[0.0625,8)`; words `[0x3d800000,0x41000000)` | `z=2*abs(x)` by exact exponent increment; gives signed `1-2p(z)` |

Here `p(z)=1/(1+exp(z))`. Composition uses an extended dyadic value, never an already-rounded binary32 result. The candidate shares 896 quartic cells indexed by all input-word bits above the lowest 16. Its polynomial core uses nine 32-bit products and no 64-bit arithmetic. Tables total 35,188 bytes: 21,504 coefficient bytes and 13,684 bytes for 3,421 sparse corrections derived from the entire covered domain, independently of any scorer/test selection. The per-call work is not shared between separate entry-point calls; only the representation and tables are shared.

## Evidence and limits

| Evidence | Observed result | Exact artifact |
|---|---|---|
| All covered words | 58,720,256 words × three output mappings; corrected result equals public #50 everywhere | `corrected-replay.json` |
| Independent ambiguity certification | All 155,070 ambiguity cases certified by 224-bit outward integer intervals; exactly 3,421 need ±1 correction | `ambiguity-certificate.json`, `certified-ambiguities.npz` |
| Coefficient quantization | Every generated integer coefficient lies in the unique nearest-integer cell of its enclosed real coefficient | `coefficient-certificate.json`, `build_certified_tail.py` |
| Interpolation/integer bounds | Total polynomial error below 25 internal units; all audited products fit signed 64-bit | `analytic-certificate.json`, `derive_bounds.py` |
| 32-bit representation | 176,160,768 mapped outputs equal the certified 64-bit fragment, zero differences | `u32-replay.json`, `shared_tail_u32.c` |
| Whole-file smoke | Both explicit parent selectors; 18 typical/uniform/boundary groups, zero differences | `paired-smoke.json`, `paired-inputs.npz` |
| Frozen integration review | Both selectors, both signs, complete covered intervals: 469,762,048 pairwise comparisons, zero differences; signed-32 range audit and gate-set equivalence pass | `REVIEW.md`, `integration-review.json`, `u32-range-audit.json`, `gate-equivalence-review.json` |

These are reproducible numerical/finite-domain certificates, not a Lean proof or a replacement for official gates. The C ambiguity enumerator and arithmetic-shift behavior must be replayed/verified on the pinned targets. Coverage outside the stated intervals depends on the retained public parent. No sanitizer or full `2^32`-input official run was claimed.

The interval generator uses no floating-point arithmetic: it bounds Chebyshev nodes with integer square roots, bounds exp with an 80-term positive Taylor series after division by 16, adds a rational tail bound, then squares four times. The same independent interval oracle certified every ambiguous case, including those needing no correction. Its interval-bound stream hash is `7217fbec2068af8f039726eb009e3044e8df0e85c1e7ba923257197fe540fef6`.

For `p` in `[0,1/2]`, `-p^(5)/p = 1-31p+180p²-390p³+360p⁴-120p⁵`. Substituting `t=2p`, its degree-14 Bernstein coefficients lie in `[-3903/4004,1]`, proving `abs(p^(5))<=p`. A quartic at five Chebyshev roots has interpolation error at most `p_max*h^5/1920`. With half-width `h<=1/32`, its error in the cell-center binary32 ulp is bounded by `2^24*exp(2h)*h^5/1920`. After scaling by `2^16`, coefficient rounding contributes at most `5/2` units and four Horner truncations at most four; total is below 25. Linear output maps transfer this bound exactly, with radius 50 for `1-2p`.

The preceding quantization probe falsified the cheap-Q8/small-exception assumption: all 58.7M positive-sigmoid words needed 68,052 Q8 corrections versus 393 at Q16; tanh needed 58,839 versus 531. Those Q8 exception tables alone exceed the target budget under ordinary fixed-width encodings. This is a measured failure of these representations, not an information-theoretic impossibility theorem. The first 768 recorded probe discrepancies were independently confirmed at 90 decimal digits (`mp-confirmation.json`).

## Same-host screening result

Windows 11, i7-12650H, GCC 13.1.0. Six alternating-order pairs per group; all raw observations retained. Numbers below are median new/old wall-clock ratios on fixed typical inputs, **not target retired-instruction scores**.

| Parent selector | Sigmoid | Tanh | Exp control | Native text + read-only data, old → new |
|---|---:|---:|---:|---:|
| 0 | 1.124 | 1.641 | 0.986 | 25,392 → 61,824 B |
| 1 | 1.365 | 4.691 | 1.009 | 20,816 → 57,264 B |

`native-build-evidence.json` binds compiler, prelude, source, objects, DLLs and input bytes; `section-sizes.stdout.txt` preserves raw section sizes. Neither selector build is an emulated ARM/RISC-V benchmark. Native section sizes suggest little remaining space, but target cap status is UNKNOWN.

## Handoff and next decision

The whole-file integration requested for 18:22 is ready ahead of that checkpoint. Main-file coordination and any Git/CI work remain with the parent. A cheap pinned-target size/instruction screen can close the remaining architecture question; an expensive full gate is not justified by current performance evidence. Further arithmetic/table micro-tuning of this version has no evidence of the required fivefold ceiling. A future attempt would need to remove the legacy tables entirely and materially reduce common-path work, while retaining the full-domain ambiguity certificate boundary.

Started approximately 17:30 Beijing, 2026-12-10; common round deadline 19:00:44. All research outputs stay within this directory, temporary native binaries within `.runtime/eik-r03-rounding`. Token/CI accounting: token availability UNKNOWN, CI occupancy zero; local probes used one process at a time. This checkpoint does not claim the collaboration duration or overall competition objective is complete.

Primary algorithm context: [RLIBM project](https://github.com/rutgers-apl/The-RLIBM-Project) and [RLIBM-32 paper](https://arxiv.org/abs/2104.04043). These motivate rounding-interval generation; their floating-point implementation was not copied into the candidate. The present interval generator and shared integer representation were developed in this directory.

## Independent peer reviews after the integration freeze

The tested whole-file `entry.c` remains frozen at the hash above. Peer review artifacts below are separate mathematical checks and do not change the candidate or transfer another route's correctness/performance claims to it.

- `exp-canonical-review.json` and `review_exp_canonical.py` bind a read-only review of the integer exp lookup source with SHA-256 `5bb3d0dc8fc6ad2b91b90fe436ddbe02b50dca446af85afee889527ddeb3a15f`. Its 64-bit multiply/add bounds, unsigned negative-constant field extraction, reduction-constant enclosure, and table/census byte identity passed. The reduction error bound is not a claim that the reduced Q32 value is itself correctly rounded; the census remains relative to the two public-parent paths.
- `inverse-modular-review.md` and `inverse-counterexample.json` document a scope correction accepted by the inverse-threshold agent: wrapping an affine operand before a logical right shift needs a separate argument. The counterexample refutes an unconditional intermediate quadratic assertion, not the measured target-cell exclusions. Fixed integer lifts handle the final unsigned offset.
- `wrapped-staircase-extension.md` gives that separate argument for one unshifted affine first operand, with period 16 and a sufficiently small second-difference bound. The inverse-threshold agent independently reviewed the proof. `wrapped-staircase-generalization.md` then verifies their proposed extension to any fixed power-of-two period L with `L>=2^s`, at least five residue points, and `2B<M/2^s`; arbitrary shifted/masked first operands remain outside scope. `generalized-staircase-check.json` records 200,000 independent small-modulus attempts, 153,681 satisfying the premise, with no counterexample. These experiments do not rerun the inverse target data.
- `reduced-modulus-lifting.md` supersedes the preceding staircase case argument with a simpler, stronger proof: two independently wrapped and fixed-right-shifted affine operands become affine modulo `K=M/2^max(s1,s2)` on any power-of-two period divisible by both shift denominators. If `2B<K`, ordinary second differences have one unique lift, yielding zero or signed-dyadic curvature. Three residue points suffice. The inverse-threshold agent independently agreed with this reduction. `reduced-modulus-check.json` records 500,000 toy trials with zero modular-invariant failures and 415,155 premise-satisfying trials with zero theorem counterexamples, including 309,049 with both operands shifted. Actual target-data premise checks remain with that agent. This does not extend to arbitrary masks or arbitrary programs.

Additional frozen-source checks are in `trapv-review.json` (176,160,768 outputs under GCC signed-overflow traps, zero traps and unchanged output hash) and `review-incidents.json` (preserved infrastructure-only failures). This is not a sanitizer or pinned-target gate claim. `manifest.json` records the final file inventory and hashes; `HANDOFF.md` is the concise coordination handoff.
