# Read-only review: modular-quadratic lifting and fixed staircases

Reviewed the first two sections of `../inverse/MODULAR_BOUND.md` on 2026-12-10 at approximately 18:34–18:38 Beijing. No inverse data was rerun and no inverse file was edited. The main lifting argument is valid for its polynomial-residue family. One operand-wrap qualification is needed before extending the claim to concrete uint32 staircase code.

For `N=M/Q` and `q>=1`, the quotient lies in `[0,N-1]`. If final unsigned addition or subtraction switches between wrapped and unwrapped branches, two output words differ by at least `M-(N-1)>M/2`. Thus observed ordinary span `T<M/2` ensures a single branch throughout the cell. All values may wrap, but a fixed integer lift of K then absorbs that wrap. At `q=0`, final addition is absorbed into C; subtraction replaces P by `-P` and absorbs K.

With this fixed lift, `R_i=Q*(±y_i+K')+l_i`, `0<=l_i<=Q-1`. Therefore `abs(Delta² R)<=D*Q+2*(Q-1)`. Since `Delta² R ≡ 2A (mod M)`, a strict bound below `M/2` leaves at most one centered representative, so every second difference is the same integer. The resulting sequence is an ordinary quadratic. The centered coefficient is zero or a signed power of two when A is; A=`2^31` gives zero curvature. A=`±2^30` has no representative strictly inside `(-M/2,M/2)`, so cannot satisfy these premises.

An **unwrapped integer-affine operand** becomes affine on a residue class whose period is divisible by its fixed right-shift denominator. Products of two such operands are quadratic there, with signed-dyadic curvature for signed-power-of-two slopes. Allowing each residue independent real affine terms is a valid relaxation. Period-16 residue failure consequently excludes smaller dividing periods within this stated family.

The italicized qualification cannot be dropped. Let M=`2^32`, shift s=1, a=1, b=M-1, and interpret the inner addition with uint32 wrap. At i=`0,2,4,6,8`, the low-word product

`((i+a) * (((i+b) mod M) >> 1)) mod M`

is `[M/2-1, 0, 5, 14, 27]`. Its second differences modulo M are `[M/2+4, 4, 4]`, which are not constant on this single residue class. This disproves the unconditional “quadratic on each residue” step for wrapped operands, **not** the measured cell exclusions: this illustrative sequence does not satisfy the measured small-second-difference premises. Covering moving inner wrap counts requires an additional argument or splitting at their change points. Low-word multiplication alone is covered by the original lifting lemma; wrapping an operand before a logical right shift is a distinct operation.

Recommended scope wording: right shifts act on ordinary integer-affine operands, or the wrap count of each operand is constant on the residue segment. Otherwise mark the family outside the current theorem. No universal integer-program lower bound follows from this review.
