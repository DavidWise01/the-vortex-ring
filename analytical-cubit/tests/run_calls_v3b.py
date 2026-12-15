"""v0+3 · R5, R6: the zero-speed-landing ramp inside a whole pulse."""
import json, os, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "sim"))
import dot5 as d
T_, EOFF, DB = 1.0, -4000.0, 0.01; A8 = np.sqrt(8); U0 = np.arctan(EOFF / A8); TR = 4.0
up = lambda s, dl=0.0: A8 * np.tan(U0 * (1 - np.sin(np.pi * np.clip(s, 0, TR) / (2 * TR)))) + dl
dn = lambda s, dl=0.0: up(TR - s, dl)
JON = d.J_formula(0.0, T_)
def five(tau):
    c = lambda v: (lambda s: v)
    segs = [(c(EOFF), np.pi / (2 * DB), T_, DB), (up, TR, T_, DB), (c(0.0), tau, T_, DB), (dn, TR, T_, DB), (c(EOFF), np.pi / (2 * DB), T_, DB)]
    for f in (segs[0][0], segs[2][0], segs[4][0]): f.const = True
    return abs(d.run(segs, d.adiabatic_singlet(EOFF, T_), 0.0005)[d.G]) ** 2
taus = [k * (2 * np.pi / 8) / JON for k in range(9)]
P5 = [five(t) for t in taus]
def U2(Hd, Ho, h):
    w, V = np.linalg.eigh(np.array([[Hd, Ho], [Ho, 0.0]])); return V @ np.diag(np.exp(-1j * w * h)) @ V.conj().T
def two(tau, dl=0.0, dt=0.0005):
    psi = np.array([1, 0], complex)
    def seg(f, T, const=False):
        nonlocal psi
        n = 1 if const else max(1, int(round(T / dt))); h = T / n
        for k in range(n):
            e = f((k + .5) * h); cS = d.adiabatic_singlet(e, T_)[d.S].real
            psi = U2(-d.J_formula(e, T_), cS * DB / 2, h) @ psi
    seg(lambda s: EOFF + dl, np.pi / (2 * DB), True); seg(lambda s: up(s, dl), TR); seg(lambda s: dl, tau, True); seg(lambda s: dn(s, dl), TR); seg(lambda s: EOFF + dl, np.pi / (2 * DB), True)
    return abs(psi[1]) ** 2
P2 = [two(t) for t in taus]; agree = max(abs(a - b) for a, b in zip(P5, P2))
print(f"R5 five-level rows: {', '.join(f'{p:.4f}' for p in P5)}  (2-level agrees to {agree:.1e})")
r5 = max(P5) >= 0.98 and min(P5) <= 0.02
print(f"R5 SCORED {'LIT' if r5 else 'DEAD'}  swap peak {max(P5):.4f}, return {min(P5):.4f}")
x, w = np.polynomial.hermite_e.hermegauss(24); w = w / w.sum()
ts = np.linspace(0, 2 * np.pi / JON, 25)
avg = [float(np.sum(w * np.array([two(t, 0.1 * xi, 0.002) for xi in x]))) for t in ts]
V = max(avg) - min(avg)
print(f"R6 SCORED {'LIT' if V >= 0.90 else 'DEAD'}  visibility at sigma 0.1: {V:.4f} (design A: 0.5631)")
json.dump({"R5": P5, "R5_two": P2, "R6": V, "R6_curve": [ts.tolist(), avg]}, open(os.path.join(os.path.dirname(__file__), "..", "records", "results-v0p3b.json"), "w"), indent=1)
ok = agree < 0.01
print("ALL CALLS v0+3b (instrument):", "PASS" if ok else "FAIL"); sys.exit(0 if ok else 1)
