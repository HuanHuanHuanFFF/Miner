# One wrapped staircase operand: restricted extension

This extends the independent reviewer's period-16 argument to any fixed power-of-two period L. It is a bound for a stated expression family, not arbitrary integer programs.

Let M=2^32, S=2^s, and L be a power of two divisible by S. Consider

    R_i = ((a*i+b) * (((c*i+d) mod M) >> s) + C) mod M,

where a and c are zero or signed integer powers of two. The first operand is affine and is not independently shifted or masked. Wrapping that first operand before multiplication does not affect the final low word. Final output is a constant offset plus or minus floor(R_i/2^q), subject to the fixed-lift conditions in `MODULAR_BOUND.md`.

Fix i=r+L*j over at least five consecutive j-values. Suppose the output data imply |Delta^2 R_j|<=B and 2B<M/S. Then R_j is an ordinary quadratic on this residue, with zero or signed-power-of-two curvature. After the final quotient its curvature is zero or signed dyadic. Thus the exact fixed-curvature screen remains a necessary condition even if the second operand changes uint32 wrap count.

## Proof

Set N=M/S, alpha=a*L, beta=a*r+b. Since S divides L,

    floor((c*i+d)/S)=nu*j+kappa,  nu=c*L/S.

The wrapped shifted operand equals (nu*j+kappa) mod N. Put h_j=floor((nu*j+kappa)/N). Modulo M,

    R_j = P(j) - J*h_j,
    J=N*(beta mod S), leading(P)=alpha*nu.

The omitted term N*alpha*j*h_j vanishes modulo M because S divides alpha. If c=0, h is constant. If |c|*L>=M, the slope c*L/M is integral, so h is affine. These cases already give a quadratic modulo M.

Otherwise h_j=floor(plus_or_minus j/D+theta), where D=M/(|c|*L) is a power of two at least two. For D>=4, the second differences of h are 0 or +/-1. Among any three consecutive second differences (five original points), a nonzero value is accompanied by a zero. If both occur, two second differences of R differ modulo M by +/-J. Their ordinary difference is at most 2B. Every nonzero centered representative of J has magnitude at least N, contradicting 2B<N. Therefore J=0 modulo M, or h has zero second differences throughout the segment. Either leaves a quadratic modulo M.

For D=2, second differences of h alternate +1 and -1. The same argument forces 2J=0 modulo M. If J=M/2, then |c|=M/(2L) and

    2*alpha*nu = plus_or_minus a*M*L/S,

which is divisible by M. Every second difference of R would then be congruent to M/2, contradicting B<M/2. Hence J=0 in this case too.

In all surviving cases, Delta^2 R has the constant residue 2*alpha*nu modulo M. Since B<M/2, there is a unique ordinary representative. Half this representative is zero or a signed integer power of two because alpha*nu is zero or signed power of two modulo M. This proves the stated claim.

## Evidence and scope

The source argument is the existing rounding role's `../rounding/wrapped-staircase-extension.md`; its original restriction was L=16 and s<=4. The generalization above changes only L and the D=2 divisibility calculation. Review status and exact tested counts are recorded in `MATHEMATICAL_REVIEW.md` and the packed-curvature audit receipts.

The premise can be checked uniformly for every s<=log2(L) by requiring 2B<M/L. This is sufficient, not necessary. It does not cover a separately shifted or masked first operand, non-power-of-two slopes, an independently varying output baseline, or arbitrary bit extraction. Passing the necessary residue test does not establish coupled integer operands or a competitive implementation.
