# Reduced-modulus lifting for two shifted affine operands

Recorded 2026-12-10 at approximately 18:53 Beijing. This simpler argument strengthens and supersedes the narrow staircase case analysis in `wrapped-staircase-extension.md` and `wrapped-staircase-generalization.md`. The inverse-threshold agent independently checked the reduction argument on receipt. Earlier files remain historical evidence. No inverse target data is rerun here.

Let `M=2^w`, let `0<=s1,s2<w`, and let L be a power of two divisible by both `2^s1` and `2^s2`. Put

`R_i = ((((a*i+b) mod M) >> s1) * (((c*i+d) mod M) >> s2) + C) mod M`,

with ordinary representatives `0<=R_i<M`. Assume a and c are zero or signed integer powers of two; b, d and C are arbitrary integers. The right shifts are logical shifts of the nonnegative inner residues. Unshifted affine operands are the special case s=0. Define `K=M/2^max(s1,s2)`.

Fix one residue `i=r+L*j` over consecutive j-values. If all ordinary second differences satisfy `abs(Delta2 R_j)<=B` and `2B<K`, then R is an ordinary quadratic on that residue. Its quadratic coefficient is zero or a signed power of two. Three or more points suffice; a five-point hypothesis is unnecessary.

## Proof

For any integer x and `N=M/2^s`, Euclidean division gives

`((x mod M) >> s) = floor(x/2^s) mod N`.

This includes negative x. On a fixed residue, the ordinary quotient is affine:

`floor((a*(r+L*j)+b)/2^s1) = alpha*j+beta`,

where `alpha=a*L/2^s1` is integral and `beta=floor((a*r+b)/2^s1)`. The second operand similarly has slope `nu=c*L/2^s2` and intercept kappa. Since K divides each N and also M, reducing the entire low-word product modulo K removes every inner and outer wrap:

`R_j = (alpha*j+beta)*(nu*j+kappa)+C (mod K)`.

Consequently each ordinary second difference obeys

`Delta2 R_j = 2*alpha*nu (mod K)`.

Two such integers lie in `[-B,B]`, so their difference has absolute value at most `2B<K`. Being a multiple of K, that difference must be zero. All second differences are therefore one constant d, and R is an ordinary quadratic with coefficient d/2.

Both alpha and nu are zero or signed integer powers of two, so `2*alpha*nu` is zero or a signed power of two. K is also a power of two. The unique representative with absolute value less than K/2 is accordingly zero or a signed power of two, and its half is zero or signed dyadic. The residue exactly K/2 cannot occur under the strict premise. This proves the claim.

## Scope and connection to output data

For L=256, this covers both shifts up to 8 when `2B<2^24`; for L=512 it covers both shifts up to 9 when `2B<2^23`. Each residue's B and feasibility constraints must be checked from its actual data. The final output-quotient and fixed-offset lifting hypotheses in the inverse analysis remain necessary to obtain B. The earlier wrapped-operand counterexample violates the small-B premise and does not contradict this theorem.

This result covers two affine integer operands, each optionally wrapped modulo M and then logically right-shifted by a fixed amount, multiplied with a fixed additive constant modulo M. It does not claim a bound for arbitrary masks, variable shifts, independent extra nonlinear operations, table lookups, or arbitrary integer programs. In particular, passing a modulo wrap through a logical shift is not asserted as an equality over the integers; only the reduced-modulus congruence is used.

Two immediate scope refinements follow from the same proof. A fixed affine summand may replace C because its second difference is zero. Arbitrary integer a and c still give the ordinary-quadratic conclusion when L is divisible by both shift denominators; the signed-power-of-two restriction is required only for the signed-dyadic curvature conclusion used by the inverse feasibility tests. Neither refinement was used to claim additional measured exclusions here.

`check_reduced_modulus_lifting.py` and `reduced-modulus-check.json` provide independent small-modulus falsification, including both shifted operands, signed offsets/slopes and the three-point boundary. They are supplementary checks of this explicit proof, not a replacement for target-data premise checks or a formal proof system.
