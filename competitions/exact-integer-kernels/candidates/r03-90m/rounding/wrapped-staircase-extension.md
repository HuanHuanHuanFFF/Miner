# Optional extension for one wrapped staircase operand

Historical proof. The later `reduced-modulus-lifting.md` gives a simpler and stronger argument covering both shifted affine operands under the same type of small-bound premise; it supersedes this case analysis without invalidating it.

This is separate from the conservative scope correction in `inverse-modular-review.md`. It does not change any measured cell count or claim a bound for arbitrary integer programs. It closes the inner-wrap issue for the narrower family with one **unshifted affine first operand**:

`R_i = ((a*i+b) * (((c*i+d) mod M) >> s) + C) mod M`,

where M=`2^32`, a and c are zero or signed powers of two, and `0<=s<=4`. Wrapping the first operand before multiplication does not change the final low word. Fix `i=r+16*j` over at least five j-values. If the observed residue lift satisfies `abs(Delta²R_j)<=B` and `2B<M/16`, then R is an ordinary quadratic on that residue, with zero or signed-dyadic curvature. The existing period-16 receipts have maximum B=3,145,726, so their numerical margin satisfies the stronger premise. This statement does not cover a separately shifted/masked first operand without further conditions.

Proof. Put `L=16`, `N=M/2^s`, `alpha=a*L`, `beta=a*r+b`, and write

`floor((c*i+d)/2^s) = nu*j+kappa`, where `nu=c*L/2^s` is integral.

The shifted wrapped operand is `(nu*j+kappa) mod N`. Let `h_j=floor((nu*j+kappa)/N)`. Modulo M,

`R_j ≡ P(j) - J*h_j`,

where P has leading coefficient `alpha*nu` and `J=N*(beta mod 2^s)`. The term `N*alpha*j*h_j` vanishes modulo M because `2^s` divides L.

If c is zero, h is constant. If `abs(c)>=2^28`, its slope `c*L/M` is integral, so h is affine. Both cases already give a quadratic modulo M.

Otherwise h is the floor of `±j/D+theta`, where D=`2^(28-log2(abs(c)))` is a power of two at least two. For D>=4, its second differences are 0 or ±1; on any interval of at least five points, a nonzero second difference is accompanied by a zero one. If both occur and J is nonzero modulo M, two second differences of R differ modulo M by ±J. Their ordinary difference is at most 2B, while every nonzero centered J has magnitude at least N>=M/16. This contradicts the premise. Hence J is zero or h is affine on the segment, again leaving a quadratic modulo M.

For D=2, second differences of h alternate ±1. Two second differences of R therefore differ modulo M by 2J. The same small-bound argument forces `2J=0 (mod M)`, so J is zero or M/2. In the latter case `abs(c)=2^27`, and `2*alpha*nu=a*c*2^9/2^s` is divisible by M for s<=4. Thus every second difference of R would be congruent to M/2, impossible when its absolute value is at most B<M/2. Only J=0 remains.

In every surviving case, `Delta²R` has one constant residue modulo M, namely `2*alpha*nu`. Since B<M/2, it lifts to a unique ordinary integer. Its centered half is zero or a signed power of two, because `alpha*nu` has that property modulo M. This proves the stated restricted extension.

The ordinary final-quotient/offset conditions from the original lifting argument are still required to infer B from output data. `check_wrapped_staircase_extension.py` is only a small-modulus falsification check; it is not a substitute for this argument and does not rerun the target data.
