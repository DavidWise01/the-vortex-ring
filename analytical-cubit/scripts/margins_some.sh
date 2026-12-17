#!/bin/bash
# v0+37: optional MS_TAG puts a second run at the same REFINE in its own copy (/tmp/acMsR_TAG).
# v0+26: tests/margins.py on a chosen list of scorers at one REFINE, in a clean copy. usage: margins_some.sh REFINE OUTDIR scorer...
R=$1; O=$2; shift 2; D=/tmp/acMs$R${MS_TAG:+_$MS_TAG}; rm -rf $D $O; mkdir -p $D $O; cp -r "$(cd "$(dirname "$0")/.." && pwd)" $D/
cd $D/analytical-cubit/scripts; export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 OPENBLAS_CORETYPE=Haswell NPY_ENABLE_CPU_FEATURES=X86_V3 CUBIT_REFINE=$R
for s in "$@"; do st=$(date +%s); python3 ../tests/margins.py ../tests/$s.py $O/$s.json > $O/$s.txt 2>&1; echo "$s rc=$? $(( $(date +%s)-st ))s" >> $O/_progress.txt; done; echo DONE >> $O/_progress.txt
