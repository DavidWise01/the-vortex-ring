#!/usr/bin/env python3
"""v0+72: two fixed workloads, each the whole job of its own gate line, so each machine gets two scales: one for gate lines that only
run Python (4co) and one for gate lines whose processes load numpy or scipy (4cp). It prints no time; the time is read from the log.
  calib_v0p72.py --python   ten Python starts and a pure-Python loop of N squares (gate line 4co)
  calib_v0p72.py --numpy    matrix products and FFTs on fixed sizes, threads as the gate sets them (gate line 4cp)"""
import subprocess, sys
N, M, K = 68_000_000, 900, 112
if sys.argv[1:] == ["--python"]:
    for _ in range(10): subprocess.run([sys.executable, "-c", "pass"], check=True)
    t = sum(i * i for i in range(N)); print(f"CALIB PYTHON v0+72: ten Python starts and a loop of {N} squares, sum {t}")
elif sys.argv[1:] == ["--numpy"]:
    import numpy as np
    r = np.random.default_rng(72); a = r.standard_normal((M, M)); s = 0.0
    for _ in range(K): a = a @ a.T; a /= np.abs(a).max(); s += float(np.abs(np.fft.rfft2(a)).max() > 0)
    print(f"CALIB NUMPY v0+72: {K} products of {M}x{M} matrices and {K} 2-D FFTs, every FFT non-zero: {s == K}")
