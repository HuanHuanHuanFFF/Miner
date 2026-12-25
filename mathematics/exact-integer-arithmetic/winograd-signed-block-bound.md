# Sharp signed-64 block length for split spatial Winograd products

**空间 Winograd 25 位分割的 14 项锐界与 15 通道反例**

**Status / 状态:** Counterexample.

For the specified integer-scaled transform and guard, fourteen transformed high products fit a signed-64 block, but fifteen need not. A concrete finite binary32 input flips the sign when the unsafe unblocked variant wraps.

## Result and scope / 结论与适用域

Let M=2^24−1, sx+sw≤31, sw≤6. The spatial input transform has L1 maximum 4 and the integer-scaled weight transform maximum 9: |V|≤4M2^sx, |U|≤9M2^sw. Split V=lo+2^25 hi with 0≤lo<2^25, so |hi|≤ceil(4M2^sx/2^25). At sx=31−sw the division is exact. The uniform high-product bound H=9M²·2^8=648518269031942400 yields 14H<2^63<15H; low products also fit over 14 terms.

The original 15-channel counterexample uses a 5×5 finite input, 3×3 stride-1 padded convolution, one low-exponent corner per channel, other words 0x4c7fffff, low values and weights 0x3cffffff, zero bias. For the interior tile the high sum 9727774035479136000 overflows; exact float output 4d86ffff becomes cd720002 under the modeled signed wrap. This refutes the specific unblocked spatial variant, **not the original valid source**. 203 exponent endpoints were checked; actual kernel/producer and full proof remain open.

## Evidence and further reading / 原始证据

- [competitions/torchlean/candidates/r28-3h-20261030T171558Z/research/winograd-bounds/BLOCK-BOUND.md](../../archive/competition/competitions/torchlean/candidates/r28-3h-20261030T171558Z/research/winograd-bounds/BLOCK-BOUND.md) · [original revision](https://github.com/HuanHuanHuanFFF/Miner/blob/85eb57dc0bcb220bcd552bf6da82f1d6cb703345/competitions/torchlean/candidates/r28-3h-20261030T171558Z/research/winograd-bounds/BLOCK-BOUND.md)
- [competitions/torchlean/candidates/r28-3h-20261030T171558Z/research/MATHEMATICS-RESULTS.md](../../archive/competition/competitions/torchlean/candidates/r28-3h-20261030T171558Z/research/MATHEMATICS-RESULTS.md) · [original revision](https://github.com/HuanHuanHuanFFF/Miner/blob/85eb57dc0bcb220bcd552bf6da82f1d6cb703345/competitions/torchlean/candidates/r28-3h-20261030T171558Z/research/MATHEMATICS-RESULTS.md)

The archive reorganizes existing findings; it does not claim priority or certify a new build. Preserve the original assumptions and exact source revision when citing. See [rights and source scope](../../RIGHTS.md).
