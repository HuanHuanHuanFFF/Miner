# Integer canonical transform and value-dependent correction

`canonical_lookup.c` removes the oracle and floating-point privileges from
the earlier storage probe. It remains research-only: correctness evidence is
local, and official gate, target execution and score are UNKNOWN.

For input words `bf800000 <= w < c0800000`, write
`|x| = m * 2^(e-23)`, with 2^23<=m<2^24 and e in {0,1}. The reduction uses

    I = round(2^39 / ln(2)) = 793129986396,
    magnitude = round(m*I / 2^(30-e)),
    q = -magnitude mod 2^32,
    bias = 127 - floor(magnitude/2^32) - (q != 0).

The constant is certified by an exact rational enclosure of
`ln(2)=2*sum(1/((2k+1)*3^(2k+1)))`, with 128 terms and a geometric tail.
Both reciprocal endpoints round to I. Multiplying by |x|<4 gives less than
1/64 Q32 unit of constant error; the integer rounding adds at most 1/2 unit.
The product fits uint64 and the shift is 29 or 30. All special inputs and
all values outside the stated interval defer before this arithmetic.

The degree-5 polynomial for `2^t-1` uses the Q32 coefficients

    8133612, 38438198, 239918321, 1031401256, 2977075864, -437.

Each of its five products rounds by adding 2^31 before shifting 32. Before
the final subtraction, all intermediates are nonnegative and below 2^32;
even the sum of the positive coefficients is 2^32-45. Thus every product
plus its rounding constant fits uint64. The negative constant is applied
with defined unsigned arithmetic. The expression
`(uint32_t)(((uint64_t)a-181u)>>9)` produces the rounded Q23 prediction,
including the possible -1 represented by `UINT32_MAX` near t=0. Adding it
to the biased output word uses defined uint32 wrapping.

The table key has 10 high argument bits and 6 fractional phase bits from
`a-437`. It therefore has exactly 65,536 possible values. One packed
two-bit entry gives defer, -1, 0 or +1. The generator visits every one of
the 16,777,216 possible input words. It keeps a correction only if every
input word mapped to that key needs the same correction from the pinned
parent output. Conflicting keys defer. No scored sample or hidden evaluator
input selected the table.

Results for the exact integer arithmetic:

- 65,536 keys visited; 1,637 have conflicting corrections.
- 16,365,479 input words accepted, 411,737 deferred (97.5459% accepted).
- Every accepted output agrees with each implementation in public #50.
- 314 accepted deterministic boundary samples per run agree with the official
  template. These are samples, not an independent all-input exact-c proof.
- The full accepted-domain sweep passes GCC undefined-behavior trap
  instrumentation. This does not replace official ASan/UBSan or target checks.

The standalone tested source's raw-byte SHA-256 is
`5bb3d0dc8fc6ad2b91b90fe436ddbe02b50dca446af85afee889527ddeb3a15f`.
The logical LF text hash is
`4a75c4c1fc666aac5919710f6c39aa17273ba82f0481c7503fe72ba9f2e4e4f9`;
Windows newline translation explains the difference. Current generation
receipts hash the bytes actually written and retain both identities.

The fully integrated #50 research entry is 228,729 source bytes, raw SHA-256
`a11749d6ee413c5b58bbaaf4167232026e163394ea70b3fae61fd2fe2d645968`.
The exact bytes are retained in `integer-canonical-research-entry.c`.
It passes local exp equivalence against #50 on all 117,440,512 words in
both signs of [1/16,8), including all new fast-path inputs and fallbacks.
That test also includes 2,240 official-template samples. Source size fits
the 256 KiB limit; target code/table size, stack bounds and official legality
remain UNKNOWN. The source is reproducible with `build_integer_lookup.py
entry ... --parent E:/Download/entry.c --input integer-value-table-h10-p6.bin`.

The key storage result is constructive. It is not a speed claim: the full
path still performs the Q39 range-reduction product, five wide polynomial
products, packed-key extraction, lookup and output construction. The target
instruction screen determines whether that work is competitive.

An independent read-only review found no overflow, unsigned-wrap,
range-reduction-bound or table-packing defect for the raw source hash above.
It independently certified I using a 64-term rational atanh enclosure and
repacked all 4,096 table words to the retained binary. The receipts are
`../rounding/exp-canonical-review.json` and `review_exp_canonical.py`.
The review preserves the census's stated scope: it is not an independent
all-input exact-c proof or official gate.
