# r02 ARM sigmoid/tanh study — bounded first slice

Status: RESEARCH ONLY. No full correctness gate, official benchmark, or competitive candidate.
Time: 2026-12-10 approximately 06:02–06:08 Beijing (runtime/tool evidence). Probe seeds 6612026 and 6612027.
Scope: public #50 source was read; no mutation outside this directory, no Git/CI/upload, no formal submission.

## Decision

Do not use an identity of already-rounded binary32 kernels. The real identities sigmoid(x)=(1+tanh(x/2))/2 and tanh(x)=2*sigmoid(2*x)-1 need an extended-precision internal result. On one million binary32 inputs from the scorer's nominal typical distributions, direct use of rounded outputs disagreed with binary64-reference rounding for 40.3672% and 50.1015% respectively. These are numerical-probe results, not reference-exact proofs.

A shared fixed-point tanh core also has an unfavorable precision/cost tradeoff on Cortex-M0: even an ideal Q31 tanh value causes 5.9607% interval-ambiguous sigmoid results on N(0,3); Q35 0.8850%, Q39 0.0884%, Q43 0.0064%. The interval here accounts ONLY for quantizing an exact tanh value to that format. Polynomial error would widen it further. Negative sigmoid cancellation causes this sensitivity. Shared high-precision state would require multiword arithmetic, reducing the hoped-for cheap 32-bit multiplication benefit.

Direct quadratic cells remain a viable ordinary implementation technique, but no evidence here supports the requested fivefold score reduction over champion #56. Public #50 already contains narrow integer polynomial cells, so this would be a simplification/reimplementation rather than a new architectural advantage.

## Executed evidence

`probe.py` / `probe-results.json`: quadratic Chebyshev interpolation on cells indexed directly by float input words. Values evaluated at 129 locations per cell, coefficients initially unquantized.

| Function/range | Word stride | Rows / 12-byte payload | Max sampled error (ulp) |
|---|---:|---:|---:|
| tanh [0.125,8] | 2^15 | 1536 / 18432 B | 0.010475 |
| tanh [0.125,8] | 2^16 | 768 / 9216 B | 0.083383 |
| tanh [0.125,8] | 2^17 | 384 / 4608 B | 0.660452 |
| sigmoid positive [0.125,16] | 2^16 | 896 / 10752 B | 0.041692 |
| sigmoid negative [0.125,16] | 2^15 | 1792 / 21504 B | 2.696077 |

`integer-cell-probe.py` / `integer-cell-results.json`: executed a strictly integer arithmetic cell model for positive sigmoid [0.125,16), on 966878 binary32 samples retained from abs(N(0,3)). 896 rows, each representable by 12 bytes. Four 32-bit multiplications per cell, before addressing/branches/rounding. Observed max error 0.050012 ulp, 5247 rounding disagreements (0.543%); a rigorously bounded near-midpoint fallback would be mandatory. No such bound or fallback has been implemented.

Formula: with t=(word & 65535)-32768, B=round((sigmoid(center)-0.5)*2^32), A_H=floor(linear slope), A_L=round(frac(linear slope)*65536), and C=round(quadratic coefficient*2^32), compute

    Y = B + A_H*t + ((A_L*t)>>16) + ((C*((t*t)>>14))>>16)
    output = 0x3f000000 + ((Y+128)>>8)

This expression is a probe description, NOT an approved C implementation: signed right-shift portability and all addition bounds still need review. Multiplication bounds for all table coefficients are favorable: A_H in [0,106], A_L in [5,65533], C in [-10441,0]; |t|<=32768 gives all four individual products in signed 32-bit. Packing B uint32, A_H uint16, A_L uint16, C int16 uses 10 data bytes/row, typically 12 after alignment. Sampled products are recorded in JSON.

## Next useful discriminator

If pursuing a cell route anyway, target the signed sigmoid negative interval independently, use output-exponent scaling or exp range reduction, and first measure retired instruction counts against #50's existing specialized cells. A unified tanh identity does not remove enough work to justify implementing a global fallback/correctness proof first. Do not extrapolate this probe to all 2^32 inputs, exact-c agreement, current #56 internals, or an overall score.

## Cubic tail follow-up

`tail-cubic-probe.py` / `tail-cubic-results.json` adds negative sigmoid cubic Chebyshev interpolation. At 2^16 word stride, [0.125,8] requires 768 rows / 12288 B and sampled max 0.0052303 ulp; extending through16 requires 896 rows /14336 B and max0.0853814 ulp. Using 2^17 stride below8 and2^16 above8 would use 512 rows /8192 B, with sampled errors below0.086ulp before coefficient quantization. An adaptive table is preferable to a uniform high-resolution table if this route is pursued.

There is also a simple real-arithmetic interpolation bound. Put p(x)=1/(1+exp(x)); its fourth derivative divided by p is

    Q(p)=(1-p)(1-14*p+36*p*p-24*p*p*p).

On p in [0,1/2], substitute t=2p. Q has Bernstein degree-4 coefficients [1,-7/8,-2/3,-1/4,0], so |Q|<=1. Cubic interpolation at four Chebyshev roots in a cell of half-width h has |error|<=max(p)*h^4/192. Since max(p)/min(p)<=exp(2h), its error in binary32 ulps is at most

    2^24 * exp(2h) * h^4 / 192.

That yields0.005373664ulp for h=1/64 and0.088707872ulp for h=1/32, conservatively covering the measured cells. This bounds only the exact real polynomial interpolation; coefficient rounding and integer evaluation remain unproved. It is not an acceptance proof for any candidate.

The follow-up also independently checks128 selected positive-sigmoid integer-probe disagreements using80-digit mpmath;128/128 disagree as reported. This confirms the narrow wrong-rounding observation, without replacing official exact-c/fullcheck.

A normalized, extended logistic-tail core might still be shared by all three sigmoid/tanh transforms, but needs output normalization, interval rounding, and small-tanh cancellation handling. That saves tables more plausibly than it saves enough instructions for5x; benchmark this architecture before expensive proof work.

