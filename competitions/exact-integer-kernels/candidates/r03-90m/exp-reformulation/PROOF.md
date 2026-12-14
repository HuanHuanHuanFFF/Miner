# Separable exponential prototype: local arithmetic argument

This is a mathematical argument for the new fast path, not a completed official
gate or a formal-machine proof. The public parent #50 remains the fallback.

The fast path accepts input magnitudes in [1/16,8). For all such binary32 words,
the integer `q = x * 2^27` is exact and satisfies |q| < 2^30. The unsigned shift
constructing its magnitude is between 0 and 6, so the C conversion and signed
negation are in range. On the pinned target and host compilers, signed right
shift is arithmetic; thus `q >> 20` is floor(q/2^20). The two bit masks select
the nonnegative remainder, also for negative q. We have exactly

    x = k/128 + j/32768 + R/2^27,
    -1024 <= k <= 1023, 0 <= j <= 255, 0 <= R <= 4095.

Let E=floor((k/128)/ln(2)), A*=2^(31-E) exp(k/128),
B*=2^31 exp(j/32768), and r=R/2^27. The tables are nearest integers A and B,
and store E+127. `certify_tables.py` encloses every transcendental value using
integer-only 384-bit Taylor arithmetic and proves that its interval rounds to
the stored integer; it also checks all coarse binades. There are 2,304 rounded
constants and 2,048 coarse binades. The 256-term Taylor remainder on [0,8] is
less than 2^-300: e^8<3^8 and the script checks
3^8 * 8^257 * 2^300 < 257! with exact integers. Floor errors in every term are
propagated upwards; negative values use an outward-rounded reciprocal.

The computed fine factor is

    C = B + 16 R + floor(floor((B-2^31)/4096) R /32768).

Relative to B(1+r), the nested flooring loses less than 9/8 units: the inner
discard loses less than 1/8 and the final floor less than 1. B differs from B*
by at most 1/2. The omitted exponential tail is bounded by

    2^31 exp(j/32768) (exp(r)-1-r)
      <= 2^31 exp(1/128) r^2/2 < 65/64.

Here exp(1/128)<65/64 follows, for example, from exp(t)<1/(1-t)
for 0<t<1. Consequently C - 2^31 exp(j/32768+r) is in

    ( -(1+2^-15)/2 - 9/8 - 65/64, (1+2^-15)/2 ),

which lies inside (-2.641,0.501). Every intermediate fits uint32: in particular
the residual multiply has factors below 2^13 and 2^12, and C < 2^32.

The wide product computes floor(A*C/2^31), before normalization. Since
A* < 2^32 and C/2^31 < 65/64, the combined coefficient and fine-factor error
has magnitude below 2*2.641 + (65/64)/2 < 5.79. The product floor adds less
than one unit. Thus the eight-unit interval is conservative. The uint64
product is below 2^64; all shifts are 31, 32 or 63. Normalization divides the
error by two if needed. If an approximation changes the normalization choice
at exactly a power of two, the true value and approximation both round to that
same power of two: their distance is below 8 Q31 units whereas the nearest
binary32 midpoint is at least 64 units away there.

The final guard rejects mantissa residues 120 through 136 modulo 256. Every
remaining mantissa is more than eight Q31 units from the binary32 midpoint.
Therefore rounding the approximation gives the same result as rounding the
exact real exponential. The output expression allows a rounded significand to
carry into its exponent. All covered results are normal, finite and nonzero.

The split32 variant computes A + floor(A*(C-2^31)/2^31) except that it omits
the 16-by-16 low-low partial product. Its maximum discarded contribution is
(65535^2)/2^31 < 2, so its floor differs by at most two units. The ten-unit
interval is conservative. The two cross-product low halves are summed before
their shift, so their carry is preserved. All products and sums in this
variant fit uint32; the final significand addition intentionally uses unsigned
wrapping, and `mantissa < a` recovers the carry.

Remaining obligations: official static gate, full sanitizer checks on the
whole entry, all-input exact-c digests, all-target execution and fresh official
paired scoring. Local parent equivalence and this argument do not substitute
for those checks.
