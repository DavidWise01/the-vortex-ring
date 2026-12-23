#!/usr/bin/env python3
"""v0+72: two fixed workloads, each the whole job of its own gate line, so each machine gets two scales: one for gate lines that only
run Python (4co) and one for gate lines whose processes load numpy or scipy (4cp). It prints no time; the time is read from the log.
  calib_v0p72.py --python   ten Python starts and a pure-Python loop of N squares (gate line 4co)
  calib_v0p72.py --numpy    elementwise maths, cumulative sums and sorts on a million numbers, no BLAS, no FFT (gate line 4cp)"""
import subprocess, sys
N, L, K = 68_000_000, 1_000_000, 110
if sys.argv[1:] == ["--python"]:
    for _ in range(10): subprocess.run([sys.executable, "-c", "pass"], check=True)
    t = sum(i * i for i in range(N)); print(f"CALIB PYTHON v0+72: ten Python starts and a loop of {N} squares, sum {t}")
elif sys.argv[1:] == ["--numpy"]:   # v0+72, after CI: no BLAS and no FFT (the 900x900 product and FFT version died with signal 11 on an EPYC 9V45 runner: tombstone 136)
    import numpy as np
    r = np.random.default_rng(72); a = r.standard_normal(L); ok = True
    for _ in range(K):
        b = np.sort(np.exp(np.sin(a)) * np.cumsum(np.abs(a)) / L); a = np.roll(a, 7) + 1e-3 * (b - b.mean()); ok &= bool(np.isfinite(b).all())
    print(f"CALIB NUMPY v0+72: {K} rounds of elementwise maths, a cumulative sum and a sort on {L} numbers, no BLAS and no FFT, every round finite: {ok}")
