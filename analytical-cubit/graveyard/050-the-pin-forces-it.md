# 050 · "OPENBLAS_CORETYPE=Haswell pins the same kernel on every CPU, so S2/S3's bit-identical output is partly by construction" (v0+35b caveat, and v0+35 Rec 1)
WHAT IT WAS: The caveat attached to v0+35's C3, and the recommendation built on it: unset OPENBLAS_CORETYPE in CI to get a real second way for S2 and S3.
KILLED BY: reading tests/run_calls_v21b.py while writing v0+36's calls. Its run() pops OPENBLAS_CORETYPE from every child and forces Haswell, Sandybridge, Prescott itself. v0+36 K1 then confirmed it: with the parent pin unset, every operand is bit-identical.
CAUSE: The caveat was reasoned from the workflow's env block, not from the scorer that spawns the computation. Same failure as 049: describing code from the outside instead of reading what it does.
REPLACED BY: v0+36 V2, which unsets NPY_ENABLE_CPU_FEATURES. That pin is the one the children do inherit (numpy's SIMD dispatch).
WHY IT'S KEPT: The caveat had the right instinct (the agreement was by construction) for the wrong reason. The real reason was worse: the kernels are forced, so agreement across CPUs was guaranteed.
