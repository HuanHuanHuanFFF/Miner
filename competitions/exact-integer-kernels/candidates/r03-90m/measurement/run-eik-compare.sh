#!/usr/bin/env bash
set -euo pipefail

die() {
  printf 'ERROR: %s\n' "$1" >&2
  exit 2
}

if [[ $# -ne 1 ]]; then
  die 'usage: run-eik-compare.sh --baseline-only | REPO_RELATIVE_CANDIDATE.c'
fi

ROOT="$(git rev-parse --show-toplevel)"
RUNNER_TEMP="$(printenv RUNNER_TEMP || printf /tmp)"
RUN_ID="$(printenv GITHUB_RUN_ID || printf manual)"
RUN_ATTEMPT="$(printenv GITHUB_RUN_ATTEMPT || printf 1)"
EIK_SEED="$(printenv EIK_SEED || printf 664217976)"
OUT_DIR="$(printenv EIK_OUT_DIR || printf '%s/eik-r03-90m-%s-%s' "$RUNNER_TEMP" "$RUN_ID" "$RUN_ATTEMPT")"
KIT_DIR="$RUNNER_TEMP/eik-kit-r03-90m-$RUN_ID-$RUN_ATTEMPT"
KIT_PIN=5a32428ad4aa23bce737d50a738ace24ddeeed2e
KIT_URL=https://github.com/conjectures-io/exact-integer-kernels-miner.git
BASE_URL=https://conjectures.io/v1/competitions/exact-integer-kernels/submissions/50/source
BASE_SHA=88617bb49e36a06cabd7d84ce6fe504ee337f8f41ad7c55bc72f696db94060c3
BASE="$OUT_DIR/former-50.c"
CANDIDATE_REL="$1"
BASELINE_ONLY=false

mkdir -p "$OUT_DIR"

record_exit() {
  local status=$?
  printf 'script_exit=%s\n' "$status" > "$OUT_DIR/exit-status.txt" 2>/dev/null || true
}
trap record_exit EXIT

if [[ "$CANDIDATE_REL" == --baseline-only ]]; then
  BASELINE_ONLY=true
  BYTES=166755
else
  case "$CANDIDATE_REL" in
  /*) die 'candidate path must be repository-relative' ;;
  esac

case "$CANDIDATE_REL" in
  *.c) ;;
  *) die 'candidate must be a .c file' ;;
esac

  CANDIDATE="$(realpath -e -- "$ROOT/$CANDIDATE_REL")"
  SCOPE="$(realpath -e -- "$ROOT/competitions/exact-integer-kernels/candidates")"
  case "$CANDIDATE" in
  "$SCOPE"/*) ;;
  *) die 'candidate resolved outside the owned r03-90m directory' ;;
  esac

  if [[ ! -f "$CANDIDATE" || -L "$ROOT/$CANDIDATE_REL" ]]; then
    die 'candidate must be a regular file, not a symlink'
  fi

  git -C "$ROOT" cat-file -e "HEAD:$CANDIDATE_REL" ||
    die 'candidate must be tracked in the checked-out commit'

  BYTES="$(wc -c < "$CANDIDATE")"
  if (( BYTES > 262144 )); then
    die "candidate exceeds the 256 KiB source limit ($BYTES bytes)"
  fi
  cp -- "$CANDIDATE" "$OUT_DIR/candidate.c"
fi

if [[ ! "$EIK_SEED" =~ ^[0-9]+$ ]]; then
  die 'EIK_SEED must be an unsigned decimal integer'
fi
SEED_VALUE=$((10#$EIK_SEED))
if (( SEED_VALUE > 4294967295 )); then
  die 'EIK_SEED must fit in uint32'
fi

if [[ -e "$KIT_DIR" ]]; then
  die "pinned kit checkout path already exists: $KIT_DIR"
fi

{
  printf 'utc='
  date -u +%Y-%m-%dT%H:%M:%SZ
  printf 'repo_commit='
  git -C "$ROOT" rev-parse HEAD
  printf 'repo_branch='
  git -C "$ROOT" branch --show-current
  printf 'worktree_status:\n'
  git -C "$ROOT" status --short
  printf 'candidate_path=%s\n' "$CANDIDATE_REL"
  printf 'candidate_bytes=%s\n' "$BYTES"
  printf 'seed=%s\n' "$SEED_VALUE"
  printf 'kit_url=%s\nkit_pin=%s\n' "$KIT_URL" "$KIT_PIN"
  uname -a
  gcc --version | head -n 1
  python3.12 --version
} > "$OUT_DIR/environment.txt" 2>&1

python3.12 -c 'import sys; assert sys.version_info[:2] == (3, 12), sys.version'

curl --fail --location --silent --show-error --connect-timeout 8 --max-time 45 \
  --retry 2 --retry-max-time 90 "$BASE_URL" --output "$BASE"
printf '%s  %s\n' "$BASE_SHA" "$BASE" | sha256sum --check -
if [[ "$BASELINE_ONLY" == true ]]; then
  cp -- "$BASE" "$OUT_DIR/candidate.c"
fi
sha256sum "$BASE" "$OUT_DIR/candidate.c" >> "$OUT_DIR/environment.txt"

git clone --quiet --no-tags "$KIT_URL" "$KIT_DIR"
git -C "$KIT_DIR" checkout --quiet --detach "$KIT_PIN"
ACTUAL_KIT_PIN="$(git -C "$KIT_DIR" rev-parse HEAD)"
[[ "$ACTUAL_KIT_PIN" == "$KIT_PIN" ]] || die "kit pin mismatch: $ACTUAL_KIT_PIN"
printf 'verified_kit_head=%s\n' "$ACTUAL_KIT_PIN" >> "$OUT_DIR/environment.txt"

python3.12 -m venv "$KIT_DIR/.venv"
PYTHON="$KIT_DIR/.venv/bin/python"
cd "$KIT_DIR"

run_logged() {
  local log="$1"
  shift
  "$@" 2>&1 | tee "$log"
}

run_logged "$OUT_DIR/install.log" "$PYTHON" -m pip install --require-hashes -r "$KIT_DIR/requirements.txt"
run_logged "$OUT_DIR/setup.log" "$PYTHON" -m eik setup
run_logged "$OUT_DIR/fingerprint.log" "$PYTHON" -m eik fingerprint --details --out "$OUT_DIR/fingerprint.json"
run_logged "$OUT_DIR/former-50-check.log" "$PYTHON" -m eik check "$BASE"
run_logged "$OUT_DIR/candidate-check.log" "$PYTHON" -m eik check "$OUT_DIR/candidate.c"

run_logged "$OUT_DIR/compare.log" "$PYTHON" -m eik compare "$OUT_DIR/candidate.c" \
  --seed "$SEED_VALUE" \
  --champion "rv32im=$BASE" \
  --champion "thumbv6m=$BASE" \
  --champion "overall=$BASE" \
  --out "$OUT_DIR/compare.json"

if [[ "$BASELINE_ONLY" == true ]]; then
  "$PYTHON" - "$OUT_DIR/compare.json" "$SEED_VALUE" <<'PY'
import json
from pathlib import Path
import sys

report = json.loads(Path(sys.argv[1]).read_text())
assert report["measure"]["verdict"] == "passed"
assert report["seed"] == int(sys.argv[2])
for board in ("overall", "rv32im", "thumbv6m"):
    assert report["decision"]["boards"][board]["ratio"] == 1.0, board
if report["seed"] == 664217976:
    assert report["measure"]["inputs_sha256"] == "6c2fd53a155205bf43ecf890dcf6cdd85fa44e00913977f89ec76251407da026"
PY
fi

if [[ "$BASELINE_ONLY" == true ]]; then
  for fn in sigmoid tanh exp; do
    run_logged "$OUT_DIR/host-$fn.log" "$PYTHON" -m eik fullcheck "$OUT_DIR/candidate.c" \
      --function "$fn" --chunks 1016:1017 --threads 2 --out "$OUT_DIR/host-$fn.json"
    for target in rv32im thumbv6m thumbv7em; do
      run_logged "$OUT_DIR/target-$target-$fn.log" "$PYTHON" -m eik targetcheck "$OUT_DIR/candidate.c" \
        --target "$target" --function "$fn" --chunks 1016:1017 --jobs 1 \
        --out "$OUT_DIR/target-$target-$fn.json"
    done
  done
fi

# Separate signed-binade diagnostic on the r04 comparison branch. The
# official compare above, its corpus, and its pinned kit stay unchanged.
R04="$ROOT/competitions/exact-integer-kernels/candidates/r04-4h"
if [[ "$CANDIDATE_REL" == competitions/exact-integer-kernels/candidates/r04-4h/route-logistic-short/entry.c && -f "$R04/measurement/profile_targets.py" ]]; then
  run_logged "$OUT_DIR/binade-profile.log" "$PYTHON" "$R04/measurement/profile_targets.py" \
    "$OUT_DIR/binade-profile.json" "base=$BASE" "logistic=$OUT_DIR/candidate.c" \
    "exp-two-mul=$R04/route-exp-quadratic/entry.c" \
    "exp-canonical=$ROOT/competitions/exact-integer-kernels/candidates/r03-90m/exp-reformulation/integer-canonical-research-entry.c"
fi

R05="$ROOT/competitions/exact-integer-kernels/candidates/r05-resume"
if [[ "$CANDIDATE_REL" == competitions/exact-integer-kernels/candidates/r05-resume/single-load-exp/entry*.c && -f "$R05/single-load-exp/profile.py" ]]; then
  run_logged "$OUT_DIR/r05-path-profile.log" "$PYTHON" "$R05/single-load-exp/profile.py" \
    "$BASE" "$OUT_DIR/candidate.c" "$OUT_DIR/r05-path-profile.json"
fi
if [[ "$CANDIDATE_REL" == competitions/exact-integer-kernels/candidates/r05-resume/wide-rank/entry*.c || "$CANDIDATE_REL" == competitions/exact-integer-kernels/candidates/r05-resume/tiny-exp-carry/entry.c ]] && [[ -f "$R04/measurement/profile_targets.py" ]]; then
  run_logged "$OUT_DIR/r05-wide-profile.log" "$PYTHON" "$R04/measurement/profile_targets.py" \
    "$OUT_DIR/r05-wide-profile.json" "base=$BASE" "wide=$OUT_DIR/candidate.c"
fi
if [[ "$CANDIDATE_REL" == competitions/exact-integer-kernels/candidates/r03-90m/analysis/public-champion-50.c && -f "$R05/public-portfolio/profile.py" ]]; then
  run_logged "$OUT_DIR/r05-public-portfolio.log" "$PYTHON" "$R05/public-portfolio/profile.py" \
    "$BASE" "$OUT_DIR/r05-public-portfolio.json"
fi
if [[ "$CANDIDATE_REL" == competitions/exact-integer-kernels/candidates/r05-resume/whole-cfg/repair/entry.c ]]; then
  run_logged "$OUT_DIR/r05-family.log" "$PYTHON" "$R05/measurement/compare_family.py" \
    "$ROOT" "$R05/measurement/family-plan.json" "$BASE" "$OUT_DIR/compare.json" \
    "$OUT_DIR/family" "$SEED_VALUE"
  run_logged "$OUT_DIR/r05-exp-hot-trace.log" "$PYTHON" "$R05/measurement/exp_hot_trace.py" \
    "$OUT_DIR/family" "$BASE" "$OUT_DIR/r05-exp-hot-trace.json"
fi

cat "$OUT_DIR/compare.json"
printf 'evidence_dir=%s\n' "$OUT_DIR"
