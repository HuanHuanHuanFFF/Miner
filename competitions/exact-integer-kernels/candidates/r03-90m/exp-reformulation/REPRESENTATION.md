# Representation discriminators

The tested architectures do not support a fivefold whole-package improvement.
Their local correctness and table construction are useful evidence, but target
instruction cost rejects the factorized and fused kernels. The later canonical
lookup closes a representation gap; its complete target cost remains UNKNOWN.
A different representation
would need to remove table-field decoding and output construction, not merely
one polynomial multiply.

## One table value plus a simple bit operation

On the negative input interval -4<x<=-1, the exact exponential's binary32
output word decreases strictly for every successive input word. In each input
and output binade, the derivative magnitude of the real encoded output with
respect to the integer input word is `normalized_exp * 2^input_exponent`,
strictly greater than or equal to one. At binade boundaries the encoded map
is continuous. Nearest rounding therefore does not create duplicate adjacent
output words on this interval. The numerical probes use the published parent
to obtain the exact rounded words.

Consider a contiguous input cell with a p-bit raw residual t covering all
integers 0 through 2^p-1, one constant table value C, and one output operation:

- `C +/- t`, or a fixed power-of-two scale of t, is affine.
- `C XOR t` can decrease strictly on the whole cell only when all p relevant
  bits of C are one. Induct over the carry at each bit: an unset C bit produces
  an upward step at that carry. In the decreasing case it equals `C-t`, so it
  is affine. The same argument covers a shifted residual field.
- AND/OR cannot erase any variable residual bit while remaining injective.
  Preserving every variable bit gives the identity (or its complement when
  the input was complemented), again an affine expression.
- XOR with Gray-coded residuals fails strict monotonicity for p>=2: a Gray
  edge changes only one bit, and that bit changes in both directions in the
  traversal. One fixed XOR mask cannot make both directions decreasing.

Thus these particularly cheap operations do not evade the affine-cell
obstruction. The completed all-point bound and independent audit are in the
sibling [inverse report](../inverse/README.md), so this role did not repeat
that full scan. Its discarded 1M-word all-pairs pilot is retained as
`affine-exact-first1m.txt`; it is not additional full-domain evidence.

This argument assumes a contiguous high-bit index and the stated residual
operations. It does not exclude hashed/noncontiguous indices, multi-level
tables, arbitrary bit circuits, or compressed nonlinear representations.

A separate exact census checks all 16,777,216 output words in this interval:
every adjacent output-word drop is 1 through 4, with no duplicate or upward
step (`monotone-word-results.txt`). Therefore a table word combined *only*
with one clz/ctz/popcount result needs at least 258,112 rows even if a 64-bit
primitive is generously allowed 65 possible results. This holds for any
index assignment: each row can produce at most 65 distinct outputs. Even
one byte per row exceeds 64 KiB. It does not exclude algorithms that also
use other input bits in further arithmetic.

## Nonlinear canonicalization: dictionary size is not index size

The fresh canonical probe supplies the *true output binade* for free, reduces
the input to exp2's interval [0,1], and evaluates a shared degree-2 through
degree-7 Chebyshev polynomial in binary64. These are deliberate optimistic
diagnostic privileges, not legal candidate code. It then records the exact
integer correction needed at every one of the 16,777,216 inputs in -4<x<=-1.

| Degree | Distinct correction words | Nonzero corrections | Best tested raw/delta zlib stream |
|---:|---:|---:|---:|
| 2 | 44,193 | 16,776,945 | 690,115 B |
| 3 | 1,903 | 16,771,138 | 682,233 B |
| 4 | 67 | 16,598,790 | 461,760 B |
| 5 | 3 | 9,592,040 | 379,552 B |
| 6 | 3 | 233,419 | 276,227 B |
| 7 | 3 | 5,266 | 76,620 B |

Only three correction values do not imply a tiny lookup: the input-to-value
map dominates. Zlib bytes are measured encodings, not a lower bound. In fact,
an exact Elias-Fano sparse index plus signs represents degree 7 in **9,599 B**,
and reconstructs every correction. Degree 6 takes **266,205 B** in that same
representation. The 9,599-byte fit is a real counterexample to claiming a
universal correction-storage obstruction from zlib sizes alone.

Replacing the degree-7 binary64 polynomial with rounded Q32 Horner products
raises the nonzero count to **30,772**. Its exact sparse index takes **46,425 B**
and reconstructs every correction. The binade and initial argument reduction
remain oracle/binary64 privileges. The polynomial already needs seven
32-by-32-to-64 products, before correction membership, sign extraction and
output construction. Consequently this storage fit has no demonstrated
instruction advantage, particularly on M0+.

These measurements concern the specified polynomials, arithmetic and domain.
They do not prove that degree 7 is necessary for every nonlinear transform,
or that an untested codec cannot do better. Elias-Fano decoding is not one
constant-time indexed lookup; a real implementation still owes rank/select
or predecessor search and exact membership.

Raw correction streams are retained losslessly as `.zlib` files, together
with SHA-256 values of both raw and compressed bytes. `.ef` files are the
verified alternative encodings. `canonical_correction.py`,
`canonical_integer.py` and `sparse_corrections.py` reproduce the experiment.

## Shared correction keyed by argument and polynomial value

The next discriminator avoids an input-indexed exception list. With a degree-5
Q32 polynomial, key a two-bit correction by the reduced argument's top h bits
and p bits of the polynomial's fractional rounding phase. For each key, the
table accepts only when *all* input words with that key require the same
correction; conflicting keys defer. The complete 16,777,216-word census gives:

| Argument bits h | Phase bits p | Table bytes | Accepted words |
|---:|---:|---:|---:|
| 8 | 4 | 1,024 | 15,097,468 (89.99%) |
| 8 | 6 | 4,096 | 15,863,193 (94.55%) |
| 10 | 6 | 16,384 | 16,365,262 (97.54%) |
| 10 | 8 | 65,536 | 16,562,065 (98.72%) |
| 12 | 8 | 262,144 | 16,685,943 (99.46%) |

This is an actual compact shared correction representation, not an affine
cell table. The lookup itself returns -1, 0, +1 or defer, and needs one final
integer addition. It leaves the earlier oracle/binade privilege, five wide
Horner products, key construction and fallback. Thus it closes a storage
unknown but does not establish a speed improvement. `value-table-results.txt`
contains all nine configurations; the packed `.bin` tables and their
generator are retained. `canonical_integer_core.c` provides only optimistic
arithmetic fragments for the coordinator's target instruction screen.
