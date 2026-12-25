# Search, cite and verify / 检索、引用与验证

Search the [bilingual topic map](topics.md) or use the UTF-8 machine-readable [results.jsonl](results.jsonl). The record IDs and paths are stable source-level keys; evidence URLs pin the exact archival revision, not a moving branch. Each article states the claim, applicability, evidence and limits. Search by exact theorem name, numeric format, mechanism, counterexample, or problem domain, rather than old competition rounds.

```sh
python3 tools/find-research.py "NaN payload"
python3 tools/find-research.py "舍入" --json
python3 tools/find-research.py "Winograd 15"
python3 tools/find-research.py "prefix" --archive
```

Evidence types are deliberately non-interchangeable:
- **Historical formal proof and scoped partial results:** completed formal checks exist for an exact source; some extensions may be only partial and are labeled separately.
- **Mathematical derivation (not fully formalized):** an archived mathematical argument and possibly finite checks; inspect proof assumptions and interfaces.
- **Counterexample:** a concrete model or observation contradicts a precise claim; not a universal impossibility result.
- **Experimental result / Negative experimental result:** empirical evidence tied to exact source, data, procedure and reference; not a mathematical generalization.

To cite, state the title, the article’s repository revision, and the original source(s) with pinned revision. Distinguish original derivations, independent rediscoveries, third-party contributions and existing library theorems. No novelty or blanket license claim is made.

[Archive file index](archive-documents.tsv) lists headings/paths of original Markdown documents to help locate remaining detailed records. [Manifest](../archive/manifest.json) identifies the exact archived tree. The new catalog is a selected set of independently reusable findings; it does not turn every file or every failed experiment into a new theorem.

[Mathematics](../mathematics/README.md) · [Engineering](../engineering/README.md) · [Rights and source scope](../RIGHTS.md)
