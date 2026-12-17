#!/bin/bash
# v0+25: every scorer the gate runs, instrumented by tests/margins.py, in a clean copy.  usage: margins_all.sh REFINE → /tmp/mar_REFINE/
R=$1; D=/tmp/acMar$R; rm -rf $D /tmp/mar_$R; mkdir -p $D /tmp/mar_$R; cp -r "$(cd "$(dirname "$0")/.." && pwd)" $D/
cd $D/analytical-cubit/scripts; export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 OPENBLAS_CORETYPE=Haswell NPY_ENABLE_CPU_FEATURES=X86_V3 CUBIT_REFINE=$R
for s in run_calls run_calls_v1 run_calls_v2 run_calls_v3 run_calls_v3c run_calls_v4 run_calls_v4b run_calls_v5 run_calls_v6 run_calls_v6b run_calls_v7 run_calls_v8 run_calls_v9 run_calls_v10 run_calls_v11 run_calls_v12 run_calls_v13 run_calls_v14 run_calls_v15 run_calls_v16 run_calls_v17 precision_probe run_calls_v18 run_calls_v19 run_calls_v20 run_calls_v21 run_calls_v21b run_calls_v30 run_calls_v31 run_calls_v33; do
  st=$(date +%s); python3 ../tests/margins.py ../tests/$s.py /tmp/mar_$R/$s.json > /tmp/mar_$R/$s.txt 2>&1; echo "$s rc=$? $(( $(date +%s)-st ))s" >> /tmp/mar_$R/_progress.txt
done; echo DONE >> /tmp/mar_$R/_progress.txt
