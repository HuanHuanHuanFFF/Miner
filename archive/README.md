# Original research archive / 原始研究归档

The full original tracked tree at commit [85eb57dc0bcb220bcd552bf6da82f1d6cb703345](https://github.com/HuanHuanHuanFFF/Miner/tree/85eb57dc0bcb220bcd552bf6da82f1d6cb703345) is preserved in `competition/`. It includes 53,491 tracked entries, source code, proof work, archived licenses, negative results and original documentation. Its Git tree object ID is `a2ec049853ab9058cdf3ba5093ca9263ba6b068e` at both the original revision and this archive path.

- [Original root README](competition/README.md)
- [DEFLATE](competition/competitions/deflate/README.md)
- [FloatLib](competition/competitions/floatlib/README.md)
- [TorchLean](competition/competitions/torchlean/README.md)
- [Technical reward survey](competition/research/reward-review-2026-10/README.md)
- [Original document index](../catalog/archive-documents.tsv)

Archived paths preserve their original internal relationships. The archived operational instructions, old work plans, competition actions and CI workflows are historical only. Do not execute them because they are present. Git-root-dependent scripts, original workflow paths and exact line-ending/verification procedures should be reproduced in a clean clone/checkout of the pinned old revision, with its original attributes and authorization.

To check preservation in the new Git revision:

```sh
git rev-parse HEAD:archive/competition
git ls-tree -r HEAD:archive/competition | wc -l
```

Expected tree and count are in [manifest.json](manifest.json). This checks exact path, blob, and mode identity for the original tracked tree; it does not imply that every external CI record or archived code sample was rerun.
