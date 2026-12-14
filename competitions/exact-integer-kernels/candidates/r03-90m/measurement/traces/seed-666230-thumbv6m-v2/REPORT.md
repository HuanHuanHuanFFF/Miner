# Thumbv6-M fast-path trace

This report counts the observed instructions in the supplied unsigned and quadratic Thumbv6-M assembly listings for each input in the fresh exp corpus at seed 666230. Each simulated return value matched the corresponding compiled C probe.

| Kernel | Input group | Inputs | Fast-path fallback sentinels | Mean instructions | Min–max |
|---|---:|---:|---:|---:|---:|
| unsigned | typical | 2,000 | 1,278 | 33.84 | 9–63 |
| unsigned | wide | 1,000 | 977 | 10.34 | 9–63 |
| unsigned | hard | 300 | 300 | 9.41 | 9–50 |
| unsigned | uniform | 1,000 | 997 | 9.16 | 9–63 |
| unsigned | target sample | 32,768 | 32,669 | 9.19 | 9–63 |
| quadratic | typical | 2,000 | 1,131 | 26.82 | 9–45 |
| quadratic | wide | 1,000 | 975 | 9.93 | 9–45 |
| quadratic | hard | 300 | 300 | 9.31 | 9–40 |
| quadratic | uniform | 1,000 | 997 | 9.11 | 9–45 |
| quadratic | target sample | 32,768 | 32,652 | 9.14 | 9–45 |

“Fallback sentinel” means the fast-path function returned zero so its caller would continue to the incumbent. The instruction counts include only the probe assembly. They do not add incumbent fallback instructions or represent the official full score. The interpreter counts each executed mnemonic once, including push/pop, branches, literal loads, and table loads; it models retired instructions, not cycles or memory wait states.

All five groups have zero compiled-C mismatches for both kernels. The raw per-input trace, histograms, source hashes, and DLL hashes are in trace.jsonl and summary.json. The trace SHA-256 is 1ae28ecb91fff4500e4df6cfc1d45d6716f11d7eea0ef83070901ba927e10f79; the summary SHA-256 is 1260800e48a5fe5a4ae1d0c3aa2d9fe5788b186564a581dae725930a34608f7b.

The trace uses corpus digest 220b3faa1fee94c2d1ad575eedad9732d1d6a74b10a17598fc808d7103fc7ff6. The disposable C-check libraries are under .runtime/eik-r03-thumbtrace/; no official candidate, contract, gate, benchmark, or reference source was changed.
