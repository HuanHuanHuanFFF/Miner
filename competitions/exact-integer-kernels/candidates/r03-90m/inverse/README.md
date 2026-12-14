# Inverse thresholds and exact discrete representations — r03 research

Status: RESEARCH ONLY. No contest submission, official gate, target score, or fivefold claim. Parent source is published former champion #50, SHA-256 `88617bb49e36a06cabd7d84ce6fe504ee337f8f41ad7c55bc72f696db94060c3`. Local mathematical probes use GCC 13.1.0, `-O2 -std=c11`, and the parent's `EIK_SEL=0` implementation. The task coordinator owns Git, CI, and competitive integration.

## Exact affine tables: a certified size obstacle

An ordinary table of contiguous affine pieces cannot cover the central domain cheaply enough. This statement concerns the family `floor(a*w+b)` with arbitrary real coefficients per piece, including ordinary integer multiply/shift affine encodings. It does not exclude compressed nonlinear representations, modular tricks, or general integer algorithms.

| Function | Input words / real range | Words checked | Minimum affine pieces | At 8 bytes/piece |
|---|---|---:|---:|---:|
| sigmoid positive | `3e000000:41800000`, [0.125,16) | 58,720,256 | 24,807 | 198,456 B |
| tanh positive | `3e000000:41000000`, [0.125,8) | 50,331,648 | 32,757 | 262,056 B |
| sigmoid negative | `be000000:c1800000`, magnitudes [0.125,16) | 58,720,256 | 109,056 | 872,448 B |
| exp negative | `be000000:c1000000`, magnitudes [0.125,8) | 50,331,648 | 73,581 | 588,648 B |

The 8-byte row is a conventional payload estimate, not an information-theoretic lower bound. Addressing and the other functions would cost additional bytes. Even sigmoid positive alone exceeds the entire 64 KiB code/table cap under this representation.

`digital_lines.c` computes the longest feasible prefix from each start using exact rational slope bounds and upper/lower convex hulls. It allows CLOSED strips

    y_i - 1/2 <= a*i+b <= y_i + 1/2.

For every i<j, feasibility requires

    (y_j-y_i-1)/(j-i) <= a <= (y_j-y_i+1)/(j-i).

The intersection is sufficient as well: a slope inside every pairwise bound makes the intercept intervals pairwise intersect, hence all intersect on the real line. Closed strips relax tie parity, so the counts are lower bounds for exact nearest-even affine evaluation. A floor formula is covered by shifting its intercept by 1/2.

The longest-prefix greedy partition is optimal for this interval-hereditary feasibility property. Any alternative first piece ends no later; restricting its remaining pieces to the greedy suffix never increases their count. Apply this argument inductively.

`audit_lines.c` is independent of the hull search. It checks a feasible rational line against EVERY word of each reported piece and verifies two explicit conflicting slope inequalities at every extension boundary. Four complete audits passed, totaling 218,103,808 words. The generator also cross-checks its hull bounds against all-pairs bounds on 10,000 deterministic short sequences per invocation. Output correctness is relative to the exact published parent; these are not new official exact-c fullchecks.

## Inverse midpoint tails: complete accepted-domain prototype

`build_tail.py` generates all 4,096 transitions nearest saturation for each function. A transition between output words `0x3f800000-k` and `0x3f800001-k` lies at:

    sigmoid: log((1-d)/d), d=(k-1/2)*2^-24
    tanh:    (1/2)*log((2-d)/d), d=(k-1/2)*2^-24.

These thresholds cannot equal a finite binary32 input: their nonzero logarithms of algebraic numbers are transcendental. The transition word is the least binary32 greater than the real threshold.

`inverse_tail.c` stores one presence bit per 256-input-word bucket, a rank prefix per 16 buckets, and the low byte of every present threshold. The minimum adjacent-threshold separation is 256 input words, so no bucket contains two thresholds. Masking the earlier presence bits, two byte-popcount lookups, and at most one low-byte comparison recover the exact output rank.

| Helper | Accepted positive input | Saturation word | Table bytes, including shared 256-byte popcount | Nominal typical mass |
|---|---|---|---:|---:|
| `inverse_sigmoid` | word >= `41051412` (8.3173999786), through +infinity | `418aa123` | 12,900 B | 0.278166% of N(0,3) |
| `inverse_tanh` | magnitude word >= `40902bb4` (4.5053348541), through +infinity | `41102cb4` | 12,548 B | 0.0006627% of N(0,1), both signs |

NaNs are outside the helpers' accepted domain. The tanh caller must restore the original sign. The helpers are exported for measurement and therefore are NOT a legal standalone EIK submission.

Verification:

- `verify_tail.c`: every word from each domain entry through saturation plus 4,096 words agrees with #50: 8,756,498 sigmoid and 8,392,961 tanh words.
- `audit_thresholds.c`: the official template/exact-c implementation agrees immediately below and at all 8,194 transitions, including the two domain-entry boundaries: 16,388 evaluations, PASS.
- Exact-function monotonicity and monotonic nearest rounding settle every interval between these certified transitions. Above the final transition, both positive functions remain at 1. The mpmath generator is not itself an interval proof; the exact-c transition checks supply the independent boundary evidence.

Coverage and size strongly disfavor this as the fivefold route. Gaussian mass alone is not a rigorous bound on whole-score improvement; target instruction concentration and the hard/wide sets still matter. No retired-instruction claim is made here.

## Quadratic rounding-bin experiment

`discrete_quadratic.py` and `partition_quadratic.py` test whether a quadratic chosen directly to fit integer output bins can avoid a midpoint fallback. Remez only proposes evidence: exact Fraction arithmetic then proves a four-point obstruction or checks a rational polynomial at every input in the cell. For four distinct abscissae, weights `1/product(x_i-x_j)` annihilate every quadratic. Consequently `abs(sum(weight_i*y_i))/sum(abs(weight_i)) > 1/2` is an exact infeasibility certificate.

The scope is the 16,777,216 positive magnitude words in [0.5,2), tested separately for sigmoid positive, tanh positive, and exp negative. Sample results and adaptive-partition results are stored separately. An infeasible coarse cell is a mathematical obstruction to that cell, not to all decompositions or higher-degree algorithms. The integer probe uses two staged wide products and measures all-word disagreement for several guard precisions; failing one quantization is not a proof that every integer coefficient choice fails.

Current summary is in the corresponding `*-quadratic-partition.json` files. Target costs and complete legal integration remain UNKNOWN.

## Fixed-curvature and one-product follow-up

The coordinator's three-point screen left open cheap quadratics with a signed dyadic curvature. `fixed_curvature.c` subtracts a fixed `A*i*i` from every exact output word, then applies the exact affine-strip hull. A failed pair comparison yields a rational half-line constraint on A; these constraints prune the next coefficient trials. `audit_fixed_curvature.py` independently checks every witness against the original output data, verifies that all allowed coefficients have been excluded, and scans every point for each surviving feasible line.

For a 2^14-word cell, the initial three-point curvature interval excludes |A|>=1. After zero curvature fails, an explicit nonzero obstruction has magnitude at least `1/(2*n^3)`. This closes the exponent tails: the search over all signed powers of two is complete. The sparse extensions allow odd numerators below 2^16, with either ordinary popcount or minimum signed-digit weight at most three. Their exponent tail is also closed; larger odd numerators remain outside scope.

Each column below covers all 1,024 cells in the indicated function's positive magnitude interval [0.5,2). All listed counts passed independent exact audits. A feasible cell has free real linear/intercept coefficients; it does not yet imply cheap integer operands.

| Curvature family | sigmoid positive | tanh positive | exp negative | sigmoid negative |
|---|---:|---:|---:|---:|
| zero or signed power of two | 7 | 0 | — | — |
| odd 16-bit numerator, <=2 positive bits | 47 | 3 | — | — |
| odd 16-bit numerator, <=3 positive bits | 212 | 46 | — | — |
| odd 16-bit numerator, <=3 signed digits | 344 | 76 | 103 | 223 |

At smaller 2^12-word cells, the pure signed-power-of-two family still has 2,885 excluded sigmoid-positive intervals, 3,985 tanh-positive intervals, 3,833 exp-negative intervals, and 3,407 sigmoid-negative intervals. Each disjoint excluded interval requires at least one interior partition boundary, even if piece boundaries need not be aligned. Thus the first three alone require at least 10,706 pieces for [0.5,2). Conventional 8-byte records would consume 85,648 bytes before the other sign/domains and addressing. This is not an information-theoretic bound on compressed representations.

`factor_survivors.py` constructs integer factors for the six nonlinear sigmoid cells that survive the pure-dyadic test. All 98,304 covered inputs match exactly. Every fit uses `u*(B-u)` with q=29 and needs a 41-bit product; none is a one-32-bit-MUL implementation. The remaining survivor is affine. No narrow competitive patch was built.

## Modular and staircase bounds

`MODULAR_BOUND.md` proves a lifting lemma: when output span limits the final shift and output second differences are small, a quadratic modulo 2^32 followed by one quotient must itself lift to an ordinary quadratic on the cell. The numerical premises are checked against every input in the `*-modular*-bound.json` receipts. Direct low-word multiplication therefore does not escape the pure-dyadic exclusions above.

Fixed staircase operands become ordinary quadratics on residue classes when the affine values do not change wrap count before the internal shift. Under that explicit restriction, exact residue audits at period 16 exclude 986/1,024 sigmoid-positive cells and 1,023/1,024 tanh-positive cells, while permitting independently free linear/intercept terms per residue. The same modular lifting condition holds on these residues. A further period-256 affine screen excludes all 1,024 tanh cells and 946 sigmoid cells; this is a separate necessary condition, not a synthesized implementation. Independently varying output baselines, data-dependent shifts, more general bit extraction, and arbitrary integer programs remain open. The independent review and the inner-wrap counterexample are preserved in `MATHEMATICAL_REVIEW.md`.

Two explicit inner-wrap extensions were subsequently verified. Disjoint-quarter witnesses require at least two internal wrap changes in 141 sigmoid and 929 tanh cells, and at least three changes in 29 and 865 cells. Separately, `WRAPPED_STAIRCASE.md` closes inner wrap for one unshifted affine operand times one wrapped/right-shifted affine operand with power-of-two slopes. For inner shifts through8, period256 coefficient and packed-data audits exclude 723/1024 sigmoid cells and 1013/1023 fixed-binade tanh cells. The one tanh output-binade crossing is omitted; its initial unsupported-curvature failure is retained. The symbolic extension received an independent mathematical review. These are restricted necessary conditions, not a bound for arbitrary modular programs.

The preferred final proof is `SHIFTED_PRODUCT.md`: a reduced-modulus invariant handles **both** independently shifted/wrapped affine operands. Period512 audits exclude526/1024 sigmoid cells and1012/1023 fixed-binade tanh cells for all shift pairs through9. The maximum bound2B=8,388,604 is strictly below the required8,388,608. The earlier case proof remains historical; its first-operand limitation is superseded only within this explicitly stated affine-product family. The independent proof snapshot and supplementary toy-model falsification are preserved.

Bounded synthesis then tested larger inner periods directly. The unshifted first-operand family rejects all 325,120 configurations/function on eight representative cells. The centered first-operand extension rejects all 158,720 combined configurations while eliminating every integer first offset in [-16,384,16,384]. Every rejection has an independent exact audit; full grids, assumptions, and remaining limits are in `MODULAR_BOUND.md`. No broad candidate emerged.

## Reproduction and retained evidence

Compile the published parent with `-include .runtime/eik-r01/eik.h -DEIK_SEL=0`, then link each host research harness against that object. `dump_words.c` regenerates the temporary word arrays; their SHA-256 values are recorded by each quadratic experiment. `build_tail.py` regenerates the integer tail source, layout, and threshold CSV. The exact-c audit compiles `.runtime/eik-r01/template.c` with all three public symbols renamed to `template_*`.

Compressed raw affine certificates and raw JSON receipts are in `evidence/`, with their byte lengths and SHA-256 values in `evidence-manifest.json`. Mathematical data, not benchmark inputs, determined the candidate tables. No unseen confirmation data was used.

Resource accounting: local probes only; CI occupancy 0 for this role; model-token availability, cached input tokens, and attributable output/reasoning tokens UNKNOWN. Initial work began approximately 17:32 Beijing on 2026-12-10; common round deadline remains 19:00:44. First two architecture discriminators were complete before 17:55. Subsequent work continues on the discrete-coefficient precision/cost question until coordinator stop or deadline.
