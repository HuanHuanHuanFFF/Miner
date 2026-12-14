# EIK r03 Linux measurement preflight

Status: recipe prepared; no runner has been dispatched.

## Pins and inputs

- Official miner kit: [conjectures-io/exact-integer-kernels-miner](https://github.com/conjectures-io/exact-integer-kernels-miner), commit `5a32428ad4aa23bce737d50a738ace24ddeeed2e`.
- Kit rules blob at that commit: `d626531cf877fdc2534a779663b807f8176d4beb`.
- Public former champion #50: [source endpoint](https://conjectures.io/v1/competitions/exact-integer-kernels/submissions/50/source), expected SHA-256 `88617bb49e36a06cabd7d84ce6fe504ee337f8f41ad7c55bc72f696db94060c3`. The runner downloads it without credentials and refuses to continue if the bytes do not match.
- Candidate: a tracked UTF-8 `.c` file below `competitions/exact-integer-kernels/candidates/r03-90m/`, at most 256 KiB. The default path in the inactive workflow example is a placeholder until a combined candidate exists.

The repo's current main branch was read-only inspected. It is public, and its workflow directory contains ten DEFLATE workflows and one FloatLib workflow; none runs EIK. The GitHub connector exposes workflow reads and reruns, but no new workflow dispatch operation.

## Dispatch feasibility

GitHub requires a `workflow_dispatch` workflow file on the repository's default branch before the Actions UI offers **Run workflow**. The UI then lets the operator select a branch. Since no EIK workflow exists on `main`, there is no EIK Actions run button yet. The companion `workflow-dispatch.example.yml` is deliberately outside `.github` and inactive. Activating it would require a later reviewed change on `main`, which this task does not make.

The repo is public. GitHub documents standard public `ubuntu-24.04` runners as free; its current runner reference lists 4 CPUs and 16 GB RAM. The example requires both `github.event.repository.private == false` and `allow_private == false`; setting the input true skips the job. It requests contents read only, does not reference repository secrets, and disables checkout credential persistence.

## Manual run, once the example is installed on main

From **Actions**, choose **EIK r03 manual compare**, select the branch containing the candidate, keep `allow_private` false, and supply the candidate path and seed. The default seed is `20261210`. The job uploads its raw logs, source copies, environment, fingerprint, and JSON report as a 7-day artifact.

The local shell entry point, suitable for that job, is:

~~~bash
EIK_SEED=20261210 bash competitions/exact-integer-kernels/candidates/r03-90m/measurement/run-eik-compare.sh competitions/exact-integer-kernels/candidates/r03-90m/entry.c
~~~

The runner script checks out the pinned kit, installs only its hash-pinned evaluator requirements, runs `python -m eik setup`, records the evaluator fingerprint, downloads and hashes #50, then runs the official static checks and same-seed compare:

~~~bash
python -m eik check former-50.c
python -m eik check candidate.c
python -m eik compare candidate.c --seed 20261210 \
  --champion rv32im=former-50.c \
  --champion thumbv6m=former-50.c \
  --champion overall=former-50.c \
  --out compare.json
~~~

Use `compare` for this comparison. The convenience command `python -m eik evaluate --quick` compares against the local incumbent created by `setup`, not against #50 or the live champion. The compare report scores the candidate and #50 on the same seeded target inputs; it is not evidence against a current board champion.

## Raw scorer corpus

`generate-public-inputs.py` reuses the pinned upstream `eik/inputs.py`, `eik/config.py`, published hard-pool files, and standalone `harness/hardscan.c`. It uses Python's standard library and the already-installed host `gcc`; it installs no packages and does not clone a repository.

~~~powershell
python competitions/exact-integer-kernels/candidates/r03-90m/measurement/generate-public-inputs.py --seed 666230 --hard-mode fresh --out competitions/exact-integer-kernels/candidates/r03-90m/measurement/corpus/seed-666230-fresh
~~~

Fresh mode compiles the pinned scanner in a temporary directory and uses the evaluator's 2^26 samples/function, -18 log2-ulp threshold, and seed derivation. It stores all 12,900 raw score-set words, the 32,768 stratified target-sample words, the generated hard pools, per-set hashes, and a manifest. Published mode uses the pinned public hard lists to make a faster development corpus.

Seed 666230 generated input digest `220b3faa1fee94c2d1ad575eedad9732d1d6a74b10a17598fc808d7103fc7ff6`. As a source-reconstruction check, seed 664217976 generated `6c2fd53a155205bf43ecf890dcf6cdd85fa44e00913977f89ec76251407da026`, exactly matching public report #56 evaluation 168. This confirms the corpus generator reproduces the pinned evaluator's input stream on the installed environment.

The #56 reproduction packet also contains raw inputs and its source seed; it is evidence for input generation only. Do not treat the former #50 comparison as a current-champion score.

The [Thumbv6-M fast-path trace](traces/seed-666230-thumbv6m-v2/REPORT.md) runs both observed assembly listings over the exp groups and the target sample, then crosschecks every return value against compiled C. It reports probe-only instruction envelopes; it excludes incumbent fallback cost and is not the official full score.

## Scope and limitations

- No workflow file was added to `.github`; no push, dispatch, GitHub CLI auth, secrets access, wallet operation, or submission was performed.
- The #50 source is historical and is not a current champion. Current champion source is unavailable, so current takeover ratios are UNKNOWN.
- This preflight runs the static gate/build and seeded comparison, not the full 2^32 host or target checks. A passing comparison is measurement evidence only, not competition acceptance.
- No candidate source was present at the default path during preparation, so this recipe has not produced scores. It fails closed if the candidate is missing or untracked.

## Evidence used

- [Pinned kit README](https://github.com/conjectures-io/exact-integer-kernels-miner/blob/5a32428ad4aa23bce737d50a738ace24ddeeed2e/README.md) and [rules](https://github.com/conjectures-io/exact-integer-kernels-miner/blob/5a32428ad4aa23bce737d50a738ace24ddeeed2e/RULES.md).
- [GitHub manual workflow instructions](https://docs.github.com/en/actions/how-tos/manage-workflow-runs/manually-run-a-workflow) and [public runner billing/specs](https://docs.github.com/en/actions/reference/runners/github-hosted-runners).
