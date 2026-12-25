# Count-binned absolute error improves a uniform power-of-two radius

**按 binade 分组的绝对误差锐化及 2720 单位反例**

**Status / 状态:** Mathematical derivation (not fully formalized).

Grouping local absolute rounding bounds by step index sharpens a conservative radius to less than one third in the stated exact-product loop model. A 512-term witness rules out the quarter-radius option.

## Result and scope / 结论与适用域

Using the power-of-two envelope |p_i|<P=2^k and n≤2^L, L≤30, the rounded prefix stays within iP. For 2^(j−1)<i≤2^j, the pre-round magnitude is strictly below 2^(k+j), so local half-ULP error is at most 2^(k+j−54). There are 2^(j−1) terms in each full group. Summing gives

    total_error ≤ 2^(k−53) (4^L−1)/3 < R/3,
    R = 2^(k+2L−53).

For n between powers of two the final group can be shortened. The original 512-term common-grid trace saturates a stronger bound after its first 32 exact additions: error contributions 32+128+512+2048=2720 units. Quarter-radius 2048 units is too small. A later finite model also produces a wrong accepted adjacent word with the quarter-radius checker; the larger frozen choices reject it. The n=1024 structured witness does not reach its common-grid bound, so universal saturation is not claimed.

原数学模型支持较保守的半径选择；未闭合实际 Native Float producer、精确 widen、缓存 getter、原全部义务；不能自动继承为新源性能或形式认证。

## Evidence and further reading / 原始证据

- [competitions/torchlean/candidates/r27-5h-20261029T194443Z/research/fp-proof/follow-on/BINADE-ONE-THIRD-BOUND.md](../../archive/competition/competitions/torchlean/candidates/r27-5h-20261029T194443Z/research/fp-proof/follow-on/BINADE-ONE-THIRD-BOUND.md) · [original revision](https://github.com/HuanHuanHuanFFF/Miner/blob/85eb57dc0bcb220bcd552bf6da82f1d6cb703345/competitions/torchlean/candidates/r27-5h-20261029T194443Z/research/fp-proof/follow-on/BINADE-ONE-THIRD-BOUND.md)
- [competitions/torchlean/candidates/r27-5h-20261029T194443Z/research/fp-proof/follow-on/WRONG-ACCEPT-718.md](../../archive/competition/competitions/torchlean/candidates/r27-5h-20261029T194443Z/research/fp-proof/follow-on/WRONG-ACCEPT-718.md) · [original revision](https://github.com/HuanHuanHuanFFF/Miner/blob/85eb57dc0bcb220bcd552bf6da82f1d6cb703345/competitions/torchlean/candidates/r27-5h-20261029T194443Z/research/fp-proof/follow-on/WRONG-ACCEPT-718.md)
- [competitions/torchlean/candidates/r27-5h-20261029T194443Z/research/fp-cost/POWER-ENDPOINT-PRODUCER.md](../../archive/competition/competitions/torchlean/candidates/r27-5h-20261029T194443Z/research/fp-cost/POWER-ENDPOINT-PRODUCER.md) · [original revision](https://github.com/HuanHuanHuanFFF/Miner/blob/85eb57dc0bcb220bcd552bf6da82f1d6cb703345/competitions/torchlean/candidates/r27-5h-20261029T194443Z/research/fp-cost/POWER-ENDPOINT-PRODUCER.md)
- [competitions/torchlean/candidates/r27-5h-20261029T194443Z/research/MATHEMATICS-RESULTS.md](../../archive/competition/competitions/torchlean/candidates/r27-5h-20261029T194443Z/research/MATHEMATICS-RESULTS.md) · [original revision](https://github.com/HuanHuanHuanFFF/Miner/blob/85eb57dc0bcb220bcd552bf6da82f1d6cb703345/competitions/torchlean/candidates/r27-5h-20261029T194443Z/research/MATHEMATICS-RESULTS.md)

The archive reorganizes existing findings; it does not claim priority or certify a new build. Preserve the original assumptions and exact source revision when citing. See [rights and source scope](../../RIGHTS.md).
