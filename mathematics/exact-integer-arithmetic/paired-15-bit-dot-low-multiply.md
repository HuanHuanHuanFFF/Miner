# Two signed 15-bit products from one low UInt64 multiplication

**一次 UInt64 低乘提取两项 15 位有符号点积**

**Status / 状态:** Mathematical derivation (not fully formalized).

Two bounded signed products can be recovered from the middle digit of one low-word multiplication by shifting and reversing one pair. Offsets and carry bounds are part of the identity.

## Result and scope / 结论与适用域

Let M=2^14, B=2^32 and x_i,y_i∈[−M,M−1], a_i=x_i+M, b_i=y_i+M. Put P=a_0+a_1B, Q=b_1+b_0B. Then PQ=a_0b_1+(a_0b_0+a_1b_1)B+a_1b_0B². The low coefficient <2^30 and middle coefficient <2^31, both below B; no cross-digit carry. Thus ((PQ) mod 2^64)>>32 gives the exact middle coefficient.

Recover signed pair dot by subtracting M(a_0+a_1+b_0+b_1) and adding 2M². For even n≤2^30, aggregate middle sums and offset terms fit stated 64-bit bounds; odd length pads with real quantized 0 (encoded M), not encoded 0. Actual wider dot sign certificates also require quantization residual, bias, exponent scales and fallback. This identity alone neither certifies a sign nor establishes speed.

原报告 21,296 有限配对检查和纸面恒等式，不是实际 Kernel 或 Lean 编译。

## Evidence and further reading / 原始证据

- [competitions/torchlean/candidates/r27-5h-20261029T194443Z/research/follow-on/paired15/PAIR15.md](../../archive/competition/competitions/torchlean/candidates/r27-5h-20261029T194443Z/research/follow-on/paired15/PAIR15.md) · [original revision](https://github.com/HuanHuanHuanFFF/Miner/blob/85eb57dc0bcb220bcd552bf6da82f1d6cb703345/competitions/torchlean/candidates/r27-5h-20261029T194443Z/research/follow-on/paired15/PAIR15.md)
- [competitions/torchlean/candidates/r27-5h-20261029T194443Z/research/MATHEMATICS-RESULTS.md](../../archive/competition/competitions/torchlean/candidates/r27-5h-20261029T194443Z/research/MATHEMATICS-RESULTS.md) · [original revision](https://github.com/HuanHuanHuanFFF/Miner/blob/85eb57dc0bcb220bcd552bf6da82f1d6cb703345/competitions/torchlean/candidates/r27-5h-20261029T194443Z/research/MATHEMATICS-RESULTS.md)

The archive reorganizes existing findings; it does not claim priority or certify a new build. Preserve the original assumptions and exact source revision when citing. See [rights and source scope](../../RIGHTS.md).
