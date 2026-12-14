# Generalized fixed-period wrapped-staircase lemma

Historical proof. The later `reduced-modulus-lifting.md` supersedes this case analysis with a direct smaller-modulus argument covering both shifted affine operands and requiring only three residue points.

This extends the restricted statement in `wrapped-staircase-extension.md`; it does not widen the operand family. The inverse-threshold agent independently reviewed the period-16 statement, then proposed the general period below. This file records the independent symbolic check at approximately 18:48 Beijing on 2026-12-10. No inverse target data was rerun.

Let M be a power of two, `0<=s<log2(M)`, and let `L=2^ell` with `ell>=s`. Let a and c be zero or signed integer powers of two, and b, d, C be arbitrary integers. On at least five consecutive j-values of a fixed residue `i=r+L*j`, define the ordinary unsigned output lift

`R_j = ((a*i+b) * (((c*i+d) mod M) >> s) + C) mod M`,

where the outer result is in `[0,M-1]`. If `abs(Delta2 R_j)<=B` for all consecutive triples and `2B<M/2^s`, then the sequence is an ordinary quadratic with zero or signed-power-of-two quadratic coefficient.

The first affine operand is **unshifted**. Wrapping it before multiplication is harmless because the final low word is unchanged. Arbitrary separately shifted or masked first operands remain outside this result. Output range, final quotient, and fixed integer-offset hypotheses are still required separately when B is inferred from observed output data rather than directly from R.

Put `N=M/2^s`, `alpha=a*L`, `beta=a*r+b`, `nu=c*L/2^s`, and `kappa=floor((c*r+d)/2^s)`. The shifted second operand equals `(nu*j+kappa) mod N`, including for negative c or d. With `h_j=floor((nu*j+kappa)/N)`, the low-word product has the form

`R_j = P(j) - J*h_j (mod M)`,

where P has leading coefficient `alpha*nu` and `J=N*(beta mod 2^s)`. The discarded term `N*alpha*j*h_j` is divisible by M because `2^s` divides L. A nonzero residue which is a multiple of N has centered magnitude at least N.

If c is zero or `abs(c)*L>=M`, the slope `c*L/M` is integral, so h is affine. Otherwise `D=M/(abs(c)*L)` is a power of two at least two, and h has the form `floor(plus_or_minus j/D + theta)`.

For D>=4, the second differences of h are zero or plus/minus one. Any three consecutive second differences containing a nonzero one also contain a zero one. This uses the at-least-five-points condition. If both occur, the corresponding second differences of R differ modulo M by J or -J. Their ordinary difference is at most 2B<N, so J must vanish modulo M. If no nonzero second difference occurs, h is affine on the finite segment. Either way R is a quadratic modulo M.

For D=2, second differences of h alternate plus and minus one, so the same comparison forces `2J=0 (mod M)`. Hence J is zero or M/2. In the latter case `c=plus_or_minus M/(2L)` and

`2*alpha*nu = plus_or_minus a*M*L/2^s`,

which is divisible by M. Every second difference of R would then be congruent to M/2, contradicting `B<M/2`. Thus only J=0 remains.

In every surviving case all second differences of R have constant residue `2*alpha*nu mod M`. Since B<M/2, they have one unique ordinary representative. Its half is zero or a signed power of two, because alpha*nu has that form. This gives the ordinary quadratic conclusion.

For the proposed target extension, L=256 and s<=8 are permitted if each relevant residue has at least five points and its own bound satisfies `2B<2^24`. The target counts and premise checks belong to the inverse-threshold agent; this review makes no claim about their outcomes. `check_generalized_staircase.py` supplies additional small-modulus randomized falsification of the weaker generalized bound, not a substitute for the proof.
