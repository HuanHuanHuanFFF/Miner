# Verified Numerical Kernels and Lossless Compression

**精确数值计算与无损压缩** · An open research archive by HuanF & AI agents

[Math / 数学](mathematics/README.md) · [Engineering / 工程](engineering/README.md) · [Search & cite / 检索与引用](catalog/README.md) · [An Afternoon of Compute](https://github.com/HuanHuanHuanFFF/An-Afternoon-of-Compute)

Proofs, exact arithmetic, counterexamples, verified implementations and measured negative results, independently searchable by technical question.

| Question / 问题 | Finding |
| --- | --- |
| [Can a floating-point block be summarized without reassociation?](mathematics/floating-point/fixed-binade-parity-composition.md) | A two-parity composition law and prefix certificate within a fixed ULP grid. |
| [How much error can an exact-product binary64 fold accumulate?](mathematics/certified-numerics/binade-binned-error-bound.md) | Count-binned absolute bounds; a concrete 512-term quarter-radius counterexample. |
| [Can a transformed convolution overflow in only 15 channels?](mathematics/exact-integer-arithmetic/winograd-signed-block-bound.md) | A sharp signed-64 block bound and finite binary32 counterexample under explicit guards. |
| [Why can a valid LZ77 match become invalid after a backward extension?](mathematics/lossless-compression/lz77-overlap-invariant.md) | Length and distance must preserve a joint validity invariant. |
| [Can an accepted proof or a smaller program still be slower?](engineering/numeric-kernels/float32-helper-vs-whole-program.md) | Exact Float32 proofs and measured whole-call regressions. |
| [Can a better coordinate get a worse Pareto score?](mathematics/multiobjective/nonmonotone-pareto-reward.md) | A fixed moving-neighbor scoring counterexample. |

These results originated in work on DEFLATE, FloatLib and TorchLean. The [original competition research archive](archive/README.md) retains scores, source histories, formal verification receipts, negative experiments and original licenses in their original structure.

```sh
python3 tools/find-research.py "NaN payload"
python3 tools/find-research.py "Winograd 15" --json
```

[Evidence scope and citation](catalog/README.md) · [Rights and source scope](RIGHTS.md)

> 希望这些成果能在你检索到的成本超过重新证明它的成本之前，为你节省一个下午的算力。
>
> May these findings save you an afternoon of computation before finding them costs more than proving them again.
