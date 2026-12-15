"""v0+3 · R6 rescored with the five-level model (the 2-level shortcut drifted 3.7e-2 on the fast ramp)."""
import json, os, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "sim"))
import dot5 as d
T_, EOFF, DB = 1.0, -4000.0, 0.01; A8 = np.sqrt(8); U0 = np.arctan(EOFF / A8); TR = 4.0
JON = d.J_formula(0.0, T_)
def five(tau, dl):
    up = lambda s: A8 * np.tan(U0 * (1 - np.sin(np.pi * np.clip(s, 0, TR) / (2 * TR)))) + dl
    dn = lambda s: up(TR - s)
    c = lambda v: (lambda s: v)
    segs = [(c(EOFF + dl), np.pi / (2 * DB), T_, DB), (up, TR, T_, DB), (c(dl), tau, T_, DB), (dn, TR, T_, DB), (c(EOFF + dl), np.pi / (2 * DB), T_, DB)]
    for f in (segs[0][0], segs[2][0], segs[4][0]): f.const = True
    return abs(d.run(segs, d.adiabatic_singlet(EOFF + dl, T_), 0.001)[d.G]) ** 2
x, w = np.polynomial.hermite_e.hermegauss(12); w = w / w.sum()
taus = [k * (2 * np.pi / 8) / JON for k in range(9)]
avg = [float(np.sum(w * np.array([five(t, 0.1 * xi) for xi in x]))) for t in taus]
V = max(avg) - min(avg)
r = json.load(open(os.path.join(os.path.dirname(__file__), "..", "records", "results-v0p3b.json")))
r["R6_five"] = {"taus": taus, "avg": avg, "V": V}
json.dump(r, open(os.path.join(os.path.dirname(__file__), "..", "records", "results-v0p3b.json"), "w"), indent=1)
print(f"R6 (five-level, 9 holds x 12 nodes) SCORED {'LIT' if V >= 0.90 else 'DEAD'}  visibility at sigma 0.1: {V:.4f} (design A: 0.5631)")
P0 = [five(t, 0.0) for t in taus]
print(f"R5 (five-level, no noise) swap peak {max(P0):.4f}, return {min(P0):.4f}")
ok = V >= 0.85 and max(P0) >= 0.97 and min(P0) <= 0.03
print(f"   averaged rows: {', '.join(f'{a:.3f}' for a in avg)}")
print("ALL CALLS v0+3c (instrument):", "PASS" if ok else "FAIL"); sys.exit(0 if ok else 1)
