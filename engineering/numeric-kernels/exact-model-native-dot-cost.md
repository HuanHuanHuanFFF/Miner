# Native FP64 exact-dot prototypes: model-level cost and shape heterogeneity

**FP64 原生精确点积原型的完整模型成本与形状差异**

**Status / 状态:** Experimental result.

A complete-model prototype can improve convolution-heavy workloads while degrading small dense workloads. Matching checksums are finite evidence, not an all-input correctness proof.

## Result and scope / 结论与适用域

The archived original complete model generator used two root seeds, six workloads each, 30 cells and five repeats: 1,800 paired checksums matched. Against that exact retained reference, whole overall time ratio was 0.7854, ResNet 0.4646, MobileNet 0.5845, Mixer 0.8081, but MLP 1.1902 and normalized MLP 1.1500. The small-batch MLP ratios were 2.99/1.98, whereas large-batch MLP was 0.474. This indicates shape-dependent fixed versus hot-loop costs, not an established causal breakdown.

The native prototype lacked the new complete Submission.correct proof and failed its performance guards; initial CI errors happened before candidate compilation. Later dense/Mixer/add combinations passed full source proof but still did not establish strong whole performance. Keep precise source hashes, workload sizes, complete model timings and negative data. Do not equate finite checksum match with a verified exact kernel.

## Evidence and further reading / 原始证据

- [competitions/torchlean/candidates/r26-1h-20261029T085515Z/README.md](../../archive/competition/competitions/torchlean/candidates/r26-1h-20261029T085515Z/README.md) · [original revision](https://github.com/HuanHuanHuanFFF/Miner/blob/85eb57dc0bcb220bcd552bf6da82f1d6cb703345/competitions/torchlean/candidates/r26-1h-20261029T085515Z/README.md)
- [competitions/torchlean/candidates/r26-1h-20261029T085515Z/native-summary.json](../../archive/competition/competitions/torchlean/candidates/r26-1h-20261029T085515Z/native-summary.json) · [original revision](https://github.com/HuanHuanHuanFFF/Miner/blob/85eb57dc0bcb220bcd552bf6da82f1d6cb703345/competitions/torchlean/candidates/r26-1h-20261029T085515Z/native-summary.json)
- [competitions/torchlean/candidates/r26-1h-20261029T085515Z/verification/analysis-40852769757-final-root.json](../../archive/competition/competitions/torchlean/candidates/r26-1h-20261029T085515Z/verification/analysis-40852769757-final-root.json) · [original revision](https://github.com/HuanHuanHuanFFF/Miner/blob/85eb57dc0bcb220bcd552bf6da82f1d6cb703345/competitions/torchlean/candidates/r26-1h-20261029T085515Z/verification/analysis-40852769757-final-root.json)
- [competitions/torchlean/candidates/r27-5h-20261029T194443Z/README.md](../../archive/competition/competitions/torchlean/candidates/r27-5h-20261029T194443Z/README.md) · [original revision](https://github.com/HuanHuanHuanFFF/Miner/blob/85eb57dc0bcb220bcd552bf6da82f1d6cb703345/competitions/torchlean/candidates/r27-5h-20261029T194443Z/README.md)
- [competitions/torchlean/candidates/r28-3h-20261030T171558Z/README.md](../../archive/competition/competitions/torchlean/candidates/r28-3h-20261030T171558Z/README.md) · [original revision](https://github.com/HuanHuanHuanFFF/Miner/blob/85eb57dc0bcb220bcd552bf6da82f1d6cb703345/competitions/torchlean/candidates/r28-3h-20261030T171558Z/README.md)

The archive reorganizes existing findings; it does not claim priority or certify a new build. Preserve the original assumptions and exact source revision when citing. See [rights and source scope](../../RIGHTS.md).
