# A bound for modular and staircase one-product representations

This note concerns a restricted, concrete family. It is not an impossibility result for arbitrary integer programs.

Let an integer input index `i` range over one contiguous cell. Consider

    y_i = K + floor((P(i) mod M)/Q),
    P(i)=A*i*i+B*i+C, M=2^32, Q=2^q,

or the same expression with the final quotient subtracted from K. The offset is constant on the cell. For q>=1 and observed ordinary output span below M/2, final unsigned addition/subtraction has one fixed wrap state throughout the cell: either all outputs wrap or none do. Choose the corresponding fixed integer lift K'. At q=0 the constant can be absorbed into C; subtraction also replaces P by -P.

Write the polynomial residue as `R_i=Q*(y_i-K)+l_i`, with `0<=l_i<Q` (reverse the output sign for subtraction). If the output span is T, a necessary condition is `2^(32-q)>=T+1`. If `|Delta^2 y_i|<=D`, then

    |Delta^2 R_i| <= (D+2)*Q-2.

But `Delta^2 R_i` is congruent to the constant `2*A` modulo M. When the displayed bound is less than M/2, only one centered representative of this residue can occur. Therefore `Delta^2 R_i` is constant as an ordinary integer, and `R_i` is an ordinary quadratic throughout the cell. Modular wrap has not created an additional fitting degree of freedom.

If A is zero or a signed power of two modulo 2^32, this ordinary quadratic has either zero or signed-power-of-two curvature. The apparent exception `A=2^31` gives centered `2*A=0`, hence an affine residue. The free-real-affine-residual feasibility test in `fixed_curvature.c` is therefore a necessary condition for this modular family as well.

`modular_bound.py` checks the numerical premises against every point in each tested cell. In the 1,024 cells of 2^14 words spanning positive magnitudes [0.5,2), sigmoid positive has minimum output span 3,221 words and adjacent changes 0 or 1; tanh positive has minimum span 2,320 and adjacent changes 0, 1, or 2. These force q<=20, far inside the unique-centered-residue condition. The exact per-cell second-difference bounds are retained in the JSON receipts.

Consequently, the direct one-product modular family can survive only the same 7 sigmoid-positive cells and no tanh cells found by the nonmodular signed-dyadic screen. The six nonlinear sigmoid survivors have an exact integer factorization, but require 41-bit products (`factor-survivors.json`). This does not provide a broad candidate.

## Fixed staircase operands

A fixed right shift inside an operand, such as `(i+a)*((i+b)>>s)`, becomes a quadratic on each residue class modulo `2^s` **when the pre-shift affine value is an ordinary unwrapped integer, or its wrap count is constant within the residue sequence**. Products of such affine operands whose slopes are signed powers of two retain signed-dyadic curvature there. Allowing every residue an independent real linear coefficient and intercept is more permissive than such an implementation.

The same lifting lemma also applies if that residue polynomial is reduced modulo 2^32. `modular_bound.py --period 16` verifies the required output-span and second-difference bounds separately on every residue. Thus an otherwise qualifying fixed staircase period dividing 16 cannot evade the residue feasibility screen through low-word multiplication alone. This does not automatically cover a changing uint32 wrap before an internal logical shift.

For periods 2 and 16, exact obstruction audits give:

| Original function/cells | Period | Cells with every residue feasible | Cells excluded |
|---|---:|---:|---:|
| sigmoid positive, 1,024 cells | 2 | 12 | 1,012 |
| tanh positive, 1,024 cells | 2 | 0 | 1,024 |
| sigmoid positive, 1,024 cells | 16 | 38 | 986 |
| tanh positive, 1,024 cells | 16 | 1 | 1,023 |

These survivors pass only necessary conditions. Their residue coefficients need not satisfy the coupling imposed by actual integer operands. No competitive synthesis is claimed. The packed-data mapping, original source hash, rational obstruction witnesses, and independent audits are retained.

Not covered: arbitrary shift/add slopes outside the tested curvature family, data-dependent shifts, an independently varying output baseline, arbitrary bit extraction, or general table/program decompositions. The 16-bit signed-digit curvature experiments in the README are a separate restricted extension; the modular lifting conclusion does not automatically preserve that sparsity after reducing a large coefficient modulo 2^32.

Independent review identified a concrete inner-wrap counterexample to the unqualified residue claim. With M=2^32, s=1, a=1, b=M-1, the expression `((i+a)*(((i+b) mod M)>>1)) mod M` at i=0,2,4,6,8 is `[M/2-1,0,5,14,27]`; its residue-sequence second differences modulo M are `[M/2+4,4,4]`. This does not satisfy the small-second-difference premise and does not invalidate the recorded restricted exclusions. It demonstrates why inner wrap must remain an explicit scope boundary.

## A bounded extension for ordinary affine baselines

`baseline_modular.py` additionally allows an independently chosen **ordinary, nonwrapping integer-affine** baseline `m*j+k` on each period-16 residue. Subtracting this baseline preserves every second difference. For an integer output sequence v, let d_min and d_max be its minimum and maximum adjacent differences. For m outside [d_min,d_max], the residual v-m*j is monotone with every step's magnitude at least one, hence span at least length-1. Inside that finite slope interval, the script checks each integer m exactly and computes the minimum residual span. This gives a bound on q uniform over all such baselines.

When this uniform bound satisfies the lifting inequality on an already infeasible residue, the added ordinary baseline cannot help. This excludes 985/1,024 sigmoid-positive cells and 1,017/1,024 tanh-positive cells. The remaining 39 and 7 cells are unresolved, not synthesized. Baselines that wrap and require a different integer lift at different inputs remain outside this extension; it must not be presented as a universal bound for arbitrary modular baselines.

## Direct bounded synthesis of a larger-period staircase

`staircase_product.c` searches

    base + ((u*((B-u)>>s)+C)>>q), B>=u,

on eight 2^14-word cells spread uniformly through [0.5,2), separately for sigmoid positive and tanh positive. It enumerates q=16..20, s=6..12, and every possible inner offset `B mod 2^s`. Writing B=K*2^s+r leaves K and C as affine unknowns. Exact closed-strip feasibility relaxes these unknowns to real values before any integer-factor constraints are imposed.

None of the 325,120 configurations per function fits every output. `audit_staircase.py` independently verifies one explicit contradictory pair of slope inequalities for every rejected configuration. The test is exhaustive only in this stated parameter grid and sampled cell set. It does not exclude a shifted first operand, B-u wrapping, different q/s ranges, or other expression families. A legal broad candidate was therefore not built.

The follow-up `shifted_staircase.c` permits a centered first operand `u+A` with every integer A in [-16,384,16,384], retaining q=16..20 and s=6..10. For each inner offset, a failed affine residual supplies an exact half-line constraint on A. Integer bisection eliminates the full A interval, while the other slope/intercept remain relaxed to real numbers. On the same eight cells per function, all 158,720 combined (cell,q,s,inner-offset) configurations are excluded. `audit_shifted_staircase.py` independently validates all 220,311 offset-cut witnesses and the exhausted integer intervals. No real-feasible remainder or signed32 fit was found. B-u wrapping, offsets outside the stated interval, and other q/s ranges remain untested.

An offset-independent block count supplies another necessary condition. With one shifted operand of period P, there are at most N/P+1 constant-quotient blocks in N input words, and each block must produce a rounded affine mapping. The exact greedy affine count per core cell excludes 1,006 sigmoid-positive cells and 1,022 tanh-positive cells at P=4,096, regardless of either operand's offset. At P=2,048 it excludes 501 and 1,017 respectively. `staircase-block-bound.json` records smaller periods, where this count alone does not exclude every cell.

## Two explicitly scoped inner-wrap extensions

First, divide every original 2^14-word cell into four disjoint 2^12-word quarters. If an otherwise qualifying period16 staircase is infeasible on any residue within a quarter, at least one internal wrap-count change must occur inside that quarter. Distinct bad quarters require distinct changes. `inner_wrap_multi_bound.py` checks the lifting premise and counts these witnesses; all underlying coefficient and packed-word audits passed.

| Function | Cells with >=2 bad quarters | >=3 | >=4 |
|---|---:|---:|---:|
| sigmoid positive, 1024 cells | 141 | 29 | 0 |
| tanh positive, 1024 cells | 929 | 865 | 657 |

These respectively exclude implementations with at most one, two, or three internal wrap-count changes per cell, provided each constant-wrap sector has the stated period16 signed-dyadic form and a constant output offset. One slope +/-1 pre-shift operand has at most one wrap per cell. Larger slopes and additional branches can require more changes and are outside a corresponding count bound. The earlier residue-zero-only quarter screen is retained as a weaker exploration result.

Second, `WRAPPED_STAIRCASE.md` proves an independently reviewed extension for one **unshifted affine operand** times one **wrapped and right-shifted affine operand**, both with zero or signed-power-of-two slopes. A sufficient condition on period L is 2B<M/L, covering every inner shift s<=log2(L). At L=256, each residue has64 points. Exact coefficient and packing audits exclude 723/1024 sigmoid-positive cells and 1013/1023 fixed-binade tanh-positive cells. For every included cell B<=4,194,302, so 2B<=8,388,604<16,777,216=M/256. These counts therefore apply even with changing inner wrap in this narrow family for s<=8.

The tanh cell numbered50 crosses an output binade and is explicitly omitted from the period256 result. The initial unfiltered probe stopped there with `unsupported large curvature`; its partial raw certificates and failure receipt are retained. It is not counted as rejected or accepted. Arbitrarily shifted/masked first operands and varying output baselines remain outside the wrapped-staircase extension.

The later `SHIFTED_PRODUCT.md` reduced-modulus proof supersedes that last first-operand restriction: both affine operands may be wrapped and shifted independently, provided the slopes are zero or signed powers of two and 2B<K=M/2^max(s1,s2). At period512 the measured margin is still strict:2B<=8,388,604<8,388,608. The exact audits exclude526/1024 sigmoid cells and1012/1023 fixed-binade tanh cells for any pair of inner shifts<=9. Arbitrary masks, changing output baselines and additional nonlinear operations remain outside scope.
