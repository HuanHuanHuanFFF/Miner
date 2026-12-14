# Independent mathematical review receipt

Reviewer: existing `/root/certified_rounding` role, message received approximately 18:38 Beijing, 2026-12-10. The reviewer read the first two sections of `MODULAR_BOUND.md`; no data rerun or writes to this role's directory were requested.

Conclusion: the principal lifting lemma is correct under its explicit assumptions. For final unsigned plus/minus K with q>=1 and observed ordinary span T<M/2, one must say that wrap state is fixed (all wrap or none), then choose an integer lift K'. At q=0 the constant is absorbed into C; subtraction also negates P. The bound `(D+2)*Q-2`, strict comparison with M/2, and the affine degeneration at raw A=2^31 are correct.

Required restriction: the statement that an internal right shift yields a quadratic on each residue requires an unwrapped pre-shift affine operand, or a constant wrap count within that residue sequence. A changing uint32 wrap before logical shift is not automatically covered.

The reviewer supplied the counterexample M=2^32, s=1, a=1, b=M-1:

    ((i+a)*(((i+b) mod M)>>1)) mod M

at i=0,2,4,6,8 gives `[M/2-1,0,5,14,27]`, with second differences modulo M `[M/2+4,4,4]`. The example does not satisfy the small-D condition; it refutes only an unqualified intermediate-shift claim, not the retained restricted counts.

Disposition: applied the fixed-lift wording and the no-changing-inner-wrap boundary to `MODULAR_BOUND.md`, `README.md`, and `HANDOFF.md`. The bounded staircase syntheses already required B>=u, so their recorded exclusions and audits are unchanged. No universal exclusion of arbitrary modular programs is claimed.

At approximately 18:45, the same reviewer supplied the optional restricted extension in `../rounding/wrapped-staircase-extension.md`: one unshifted affine first operand, one wrapped-and-shifted affine second operand, integer power-of-two slopes, period16 and inner shift<=4. The stronger small-second-difference premise removes the changing-inner-wrap obstruction for this particular family.

At approximately 18:48, the reviewer accepted the symbolic extension in `WRAPPED_STAIRCASE.md` to any power-of-two L divisible by 2^s, at least five consecutive residue points, and 2B<M/2^s. The review specifically checked N*alpha divisibility, the power-of-two wrap period D, and the identity 2*alpha*nu=+/-a*M*L/2^s when D=2. The reviewer did not rerun the new target data. Independent exact coefficient and packing audits remain the data evidence.

At approximately 18:53, the reviewer supplied a shorter, stronger argument: reduce the full expression modulo K=M/2^max(s1,s2). Both shifted/wrapped affine operands are affine modulo K on each residue, so their product is quadratic there. The same 2B<K premise forces one ordinary second difference. This covers both shifted operands and needs only three points. `SHIFTED_PRODUCT.md` is the preferred statement; `INDEPENDENT_REDUCED_MODULUS.md` preserves the reviewer's source proof. The reviewer independently tested500,000 small-modulus cases: zero invariant failures,415,155 premise-satisfying cases and zero theorem counterexamples. That supplementary result is copied as `independent-reduced-modulus-check.json`; it is not target coverage or a formal proof-system check.
