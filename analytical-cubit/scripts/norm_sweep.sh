#!/usr/bin/env bash
# v0+38: one instrumented 1x run per scorer in a clean copy (/tmp/acNorm_TAG), logging the largest single-leap norm.
# usage: norm_sweep.sh TAG OUTDIR scorer...   → OUTDIR/<scorer>.jsonl (one line per process; children included)
TAG=$1; O=$2; shift 2; D=/tmp/acNorm_$TAG; R=$(cd "$(dirname "$0")/.." && pwd)
rm -rf "$D"; mkdir -p "$O"; cp -r "$R" "$D"; cd "$D/tests" || exit 1
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 OPENBLAS_CORETYPE=Haswell NPY_ENABLE_CPU_FEATURES=X86_V3 PYTHONPATH="$R/sim/norm_site${PYTHONPATH:+:$PYTHONPATH}"
for s in "$@"; do rm -f "$O/$s.jsonl"; t0=$(date +%s); CUBIT_NORMLOG="$O/$s.jsonl" python3 "$s.py" >/dev/null 2>"$O/$s.err"; echo "$s rc=$? $(( $(date +%s)-t0 ))s" >> "$O/_progress.txt"; done
echo DONE >> "$O/_progress.txt"
