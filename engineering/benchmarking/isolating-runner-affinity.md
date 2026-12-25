# Actual CPU affinity versus outer driver telemetry

**CPU 绑核请求、驱动器与真实执行进程的遥测区分**

**Status / 状态:** Counterexample.

A requested affinity and a driver’s affinity field do not prove the measured child process ran on that CPU. Direct runtime identity and placement evidence are needed.

## Result and scope / 结论与适用域

The initial archive’s process_affinity described Python driver, not the actual sandboxed engine. A later exact executable/PID/start-time binding found that under a CPU0 request the engine still allowed CPUs 0–3, with CPU0 and CPU2 sampled. The observed user.slice did not enable downstream cpuset. That accounts for one runtime placement issue; it cannot backfill causes of historical mismatches. Another same-CPU endpoint pair showed disjoint timing ranges, so matching endpoints neither rules out intermediate migration nor establishes stable measurement.

Keep actual function measurement, process IDs, executable hashes, cgroup/affinity state and timing protocol separate. Do not apply a CPU correction factor inferred from endpoint observations, or replace official timing with diagnostic timing. Restrict any statement about frequency/scheduling to measured evidence.

## Evidence and further reading / 原始证据

- [competitions/deflate/docs/research/optimization-methods.md](../../archive/competition/competitions/deflate/docs/research/optimization-methods.md) · [original revision](https://github.com/HuanHuanHuanFFF/Miner/blob/85eb57dc0bcb220bcd552bf6da82f1d6cb703345/competitions/deflate/docs/research/optimization-methods.md)
- [competitions/deflate/evidence/round26/measurement-diagnosis/affinity-scope/receipt.json](../../archive/competition/competitions/deflate/evidence/round26/measurement-diagnosis/affinity-scope/receipt.json) · [original revision](https://github.com/HuanHuanHuanFFF/Miner/blob/85eb57dc0bcb220bcd552bf6da82f1d6cb703345/competitions/deflate/evidence/round26/measurement-diagnosis/affinity-scope/receipt.json)
- [competitions/deflate/evidence/round26/route-a/a20-placement-feedback.json](../../archive/competition/competitions/deflate/evidence/round26/route-a/a20-placement-feedback.json) · [original revision](https://github.com/HuanHuanHuanFFF/Miner/blob/85eb57dc0bcb220bcd552bf6da82f1d6cb703345/competitions/deflate/evidence/round26/route-a/a20-placement-feedback.json)
- [competitions/deflate/evidence/round26/extension4h/v1-analysis.json](../../archive/competition/competitions/deflate/evidence/round26/extension4h/v1-analysis.json) · [original revision](https://github.com/HuanHuanHuanFFF/Miner/blob/85eb57dc0bcb220bcd552bf6da82f1d6cb703345/competitions/deflate/evidence/round26/extension4h/v1-analysis.json)

The archive reorganizes existing findings; it does not claim priority or certify a new build. Preserve the original assumptions and exact source revision when citing. See [rights and source scope](../../RIGHTS.md).
