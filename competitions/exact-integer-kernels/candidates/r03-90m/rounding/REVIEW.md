# Frozen integration review

Reviewed `entry.c`, SHA-256 `8748103e0d1d19f51196058162530c98b0a6c59597530fc554eafdf0da7a1b90`, without changing it. A separate review harness linked the previously frozen candidate and parent objects. It compared every covered input for positive/negative sigmoid and tanh under both parent selectors: **469,762,048 pairwise comparisons, zero differences** (`integration-review.json`). This is a separate harness on the same host, not an independent runner or official acceptance.

The parent source prefix differs only in renaming the two sigmoid/tanh entry functions to static fallback names. The exp source body is byte-for-byte identical after ordinary newline decoding. The added source remains within 256 KiB, has no 64-bit or floating-point types, and native objects have zero writable data. Official target code/table size and stack bounds remain UNKNOWN.

## Arithmetic review

For signed integer `a`, write `a=2^15*h+l`, with `0<=l<2^15`. Then

`floor(a*t/2^15) = h*t + floor(l*t/2^15)`.

`rounding_mul15` implements this identity. It is not claimed safe for arbitrary full-range `int32_t` arguments: the generated coefficient ranges are necessary. `audit_u32_ranges.py` propagates conservative integer intervals through every caller and checks both partial products and the partial sum against signed-32 limits. The largest direct quartic product is below `2^31`; the low product is bounded by `32767*32768`.

For the final wide step, write `C0=2^16*A+B`, `C1=2^16*H+L`, and let `M` be the already-truncated lower-degree term. If `H*t=2^15*Q+R`, `0<=R<2^15`, then the 64-bit mathematical numerator equals

`C0 + floor((C1+M)*t/2^15)`

`= 2^16*(A+Q) + B + 2*R + floor((L+M)*t/2^15)`.

The implementation retains this as a 24-bit-scale mantissa plus a 16-bit fraction. No information from the original integer Horner evaluation is discarded. Arithmetic right shifts are used for floor division; this is implementation-defined C behavior, not undefined overflow, and still needs pinned-target confirmation.

For positive sigmoid, `1-p` lies in `(1/2,1)`. Rounding is the reflected integer-grid operation `RN(2^24-u)=2^24-RN(u)`; the even constant preserves tie parity. For tanh, `floor((1-2p)*2^31)` and the exact fractional-nonzero flag are retained before normalization. The reviewed variable shifts are within `[0,31]`, and every `clz` argument is positive. Negative tanh applies the sign after positive rounding; ±0 and all specials bypass the new core.

The ambiguity gate checks the exact distance to a binary32 midpoint in internal numerator units. Radius 25 for p/1-p and 50 for 1-2p follows the analytic bound. Near a binade boundary the omitted lower-side midpoint cannot be within this radius: the audited minimum original rounding shift is 13, whose quarter-spacing is 2048. All 155,070 gate hits were independently enclosed and rounded using the integer interval oracle, including 151,649 that did not need a correction.

A separate instrumented build compared the split32 gate classification with the original certified 64-bit gate over every covered word. The entire ordered `(word, kind)` sequence is identical: 45,940 / 11,923 / 97,207 gate hits for p / 1-p / 1-2p (`gate-equivalence-review.json`). The split representation does not introduce extra correction lookups. The frozen candidate was not edited for this check.

An additional GCC `-ftrapv` build completed all 176,160,768 covered output evaluations without a signed-overflow trap, reproducing the same output SHA-256 (`trapv-review.json`). This checks signed overflow only and is explicitly not a UBSan/ASan substitute. The initial DLL load did not start any numerical test because Python's search path omitted the existing GCC runtime; the retry used that compiler's runtime directory (`review-incidents.json`).

## Regression review

The host data support a performance rejection for this implementation, not a cross-architecture impossibility theorem. All six tanh typical pairs were slower: selector 0 ratios `[1.539,1.751]`, selector 1 `[4.274,5.420]`. Selector 1 sigmoid was slower in every pair `[1.267,1.410]`. Selector 0 sigmoid was noisy `[0.936,1.152]`, median 1.124; its result should not be treated as a precise target regression. Exp control ratios span roughly ±8%, exposing the host measurement noise. No samples were removed.

The new state evaluator executes nine 32-bit products per covered call, plus table addressing, output conversion, and an ambiguity gate. Sharing tables across functions does not share execution across independent calls. Retaining all original fallback tables adds 35,188 data bytes. Using native section sizes only as an illustrative proxy, the size-factor ratio is 1.183–1.193. With exp fixed and equal sigmoid/tanh cost ratios, reaching an overall factor 0.2 would then require each of those two function metrics to fall to about 0.069 of baseline (14.4–14.6× faster). This conditional calculation is not a predicted competition score; current-champion internals and target measurements are unavailable here.

Review found no new correctness defect in the frozen integration. It also found no reason to broaden expensive validation before a cheap pinned-target performance/size screen. Full-domain and per-target acceptance remain unverified.
