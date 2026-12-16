#!/usr/bin/env bash
# v0+18 R2/R3: say which machine ran the gate, before it runs. FAILS if the CPU model can't be read (CPUINFO overridable for the known-bad).
CPUINFO=${CPUINFO:-/proc/cpuinfo}
model=$(grep -m1 '^model name' "$CPUINFO" 2>/dev/null | cut -d: -f2- | sed 's/^ *//')
[ -n "$model" ] || { echo "FINGERPRINT: FAIL (no CPU model in $CPUINFO)"; exit 1; }
flags=$(grep -m1 '^flags' "$CPUINFO" | grep -oE '\b(avx512f|avx2|fma|sse4_2)\b' | sort -u | tr '\n' ' ')
echo "FINGERPRINT cpu: $model · $(grep -c '^processor' "$CPUINFO") cores · simd: $flags"
echo "FINGERPRINT os: $(uname -sr) · glibc $(ldd --version 2>/dev/null | head -1 | grep -oE '[0-9]+\.[0-9]+$')"
python3 - <<'PY'
import numpy, scipy, sys
from numpy._core._multiarray_umath import __cpu_dispatch__ as d
try:
    import threadpoolctl; b = "; ".join(f"{i['internal_api']} {i.get('version')} {i.get('architecture')}" for i in threadpoolctl.threadpool_info())
except Exception: b = "threadpoolctl absent"
print(f"FINGERPRINT py: {sys.version.split()[0]} · numpy {numpy.__version__} · scipy {scipy.__version__} · numpy dispatch {' '.join(d)} · blas {b}")
PY
echo "FINGERPRINT pins: OPENBLAS_CORETYPE=${OPENBLAS_CORETYPE:-unset} NPY_ENABLE_CPU_FEATURES=${NPY_ENABLE_CPU_FEATURES:-unset}"
echo "FINGERPRINT: PASS"
