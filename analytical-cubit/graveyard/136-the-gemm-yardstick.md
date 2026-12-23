# 136 · the GEMM yardstick

**WHAT IT WAS.** Gate line 4cp's first workload: 112 products of 900×900 matrices and 112 2-D FFTs, about 3 s here, as the numeric yardstick that scales numpy-heavy gate lines.

**KILLED BY.** CI run 51205884640, job A, on an AMD EPYC 9V45 runner (numpy 2.5.5, OpenBLAS pinned to the Haswell kernel by the gate): `EXIT 139`, signal 11, 0.45 s in. Job B, on a Xeon Platinum 8370C, ran it clean. The gate failed on A.

**CAUSE.** Not found. The workload called large BLAS products and FFTs that no other gate line calls at that size, on a CPU family the gate hadn't run that path on. A yardstick brought a new failure mode into the gate it was meant to measure.

**REPLACED BY.** A workload with no BLAS and no FFT: elementwise maths, a cumulative sum and a sort on a million numbers, 110 rounds, about 3 s here.

**WHY IT'S KEPT.** A measuring line must not exercise code the measured lines don't. And the crash is a real finding about the pinned OpenBLAS kernel on Zen 5, still open.
