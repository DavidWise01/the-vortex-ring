"""v0+7 · E0-E5 (composite pulse vs nuclear rate error), P1 (scan the hold for the T = 6 pulse)."""
import json, os, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "sim"))
import dot5 as d
ok = True; res = {}
def say(tag, good, msg):
    global ok; ok &= bool(good); print(f"{tag} {'PASS' if good else 'FAIL'}  {msg}")
def scored(tag, lit, msg): print(f"{tag} SCORED {'LIT' if lit else 'DEAD'}  {msg}"); return bool(lit)

DB = 0.01; JOFF = d.J_formula(-4000.0, 1.0)
sx = np.array([[0, 1], [1, 0]], complex); sz = np.array([[1, 0], [0, -1]], complex)
def U(H, t):
    w, V = np.linalg.eigh(H); return V @ np.diag(np.exp(-1j * w * t)) @ V.conj().T
def Rz(phi): return np.diag([np.exp(-1j * phi / 2), np.exp(1j * phi / 2)])    # ideal exchange rotation
def Rx_time(theta, delta, joff):
    """rotate by theta about x at rate DB+delta, with the hum joff on S (index 0) during it"""
    H = (DB + delta) / 2 * sx - joff * np.diag([1.0, 0.0])
    return U(H, theta / DB)
def R_axis(phi, theta, delta, joff): return Rz(phi) @ Rx_time(theta, delta, joff) @ Rz(-phi)
def plain(delta, joff=0.0): return Rx_time(np.pi, delta, joff)
PHI = np.arccos(-np.pi / (4 * np.pi))                 # BB1 for theta = pi
def bb1(delta, joff=0.0):
    return R_axis(PHI, np.pi, delta, joff) @ R_axis(3 * PHI, 2 * np.pi, delta, joff) @ R_axis(PHI, np.pi, delta, joff) @ Rx_time(np.pi, delta, joff)
def flip(delta, joff=0.0): return Rx_time(np.pi / 2, delta, joff) @ R_axis(np.pi, np.pi / 2, delta, joff)   # R_-x = Rz(pi) Rx Rz(-pi)
S0 = np.array([1, 0], complex)
def Pswap(Uf): return float(abs((Uf @ S0)[1]) ** 2)
x, w = np.polynomial.hermite_e.hermegauss(40); w = w / w.sum()
def avg_loss(seq, sig_frac, joff=0.0):
    sd = np.sqrt(2) * sig_frac * DB
    return float(1 - np.sum(w * np.array([Pswap(seq(sd * xi, joff)) for xi in x])))

l_plain = avg_loss(plain, 0.1); exact = (1 - np.exp(-np.pi ** 2 * (np.sqrt(2) * 0.1) ** 2 / 2)) / 2
res["E0"] = [l_plain, exact]; res["E0_lit"] = scored("E0", abs(l_plain - exact) < 1e-6, f"plain swap loss {l_plain:.6f} vs exact {exact:.6f}")
pf = Pswap(flip(0.0)); res["E1"] = pf; say("E1", pf < 1e-12, f"KNOWN-BAD flip-the-sense-midway: P(swap) at delta 0 = {pf:.1e} (it kills the swap)")
l_bb1 = avg_loss(bb1, 0.1); res["E2"] = l_bb1
res["E2_lit"] = scored("E2", l_bb1 <= 0.05 * l_plain, f"BB1 loss at sigma 0.1 dB: {l_bb1:.2e} (plain {l_plain:.4f}); recovered {1 - l_bb1/l_plain:.2%}")
l3p, l3b = avg_loss(plain, 0.3), avg_loss(bb1, 0.3); res["E3"] = [l3p, l3b]
res["E3_lit"] = scored("E3", l3b <= 0.06, f"sigma 0.3 dB: plain {l3p:.4f}, BB1 {l3b:.4f}")
tp, tb = np.pi / DB, 5 * np.pi / DB; res["E4"] = [tp, tb]
res["E4_lit"] = scored("E4", abs(tb / tp - 5) < 1e-12, f"x-rotation time: plain {tp:.1f}, BB1 {tb:.1f} (x{tb/tp:.0f})")
l5 = avg_loss(bb1, 0.1, JOFF); l5p = avg_loss(plain, 0.1, JOFF); res["E5"] = [l5, l5p]
res["E5_lit"] = scored("E5", 0.003 <= l5 <= 0.05, f"with the hum J_off {JOFF:.4f} on during x-rotations: BB1 {l5:.4f}, plain {l5p:.4f}")
curve = [[f, avg_loss(plain, f), avg_loss(bb1, f)] for f in np.linspace(0.0, 0.5, 26)]
res["curve"] = curve

# ---------- rec 2: scan the hold ----------
T_, EOFF = 1.0, -4000.0; A8 = np.sqrt(8); U0 = np.arctan(EOFF / A8); JON = d.J_formula(0.0, T_)
def area(T):
    xx = (np.arange(40000) + .5) / 40000; e = A8 * np.tan(U0 * (1 - np.sin(np.pi * xx / 2)))
    return 2 * np.sum(d.J_formula(e, T_) - d.J_formula(EOFF, T_)) * T / 40000
PHIT = area(4.0) + JON * 7 * (2 * np.pi / 8) / JON
a6 = area(6.0); m = max(0, np.ceil((a6 - PHIT) / (2 * np.pi))); H6 = (PHIT + 2 * np.pi * m - a6) / JON
def pulse(hold):
    T = 6.0; u = lambda xx: U0 * (1 - np.sin(np.pi * np.clip(xx, 0, 1) / 2))
    up = lambda s: A8 * np.tan(u(s / T)); dn = lambda s: A8 * np.tan(u((T - s) / T)); c = lambda v: (lambda s: v)
    segs = [(c(EOFF), np.pi / (2 * DB), T_, DB), (up, T, T_, DB), (c(0.0), hold, T_, DB), (dn, T, T_, DB), (c(EOFF), np.pi / (2 * DB), T_, DB)]
    for f in (segs[0][0], segs[2][0], segs[4][0]): f.const = True
    return float(abs(d.run(segs, d.adiabatic_singlet(EOFF, T_), 0.001)[d.G]) ** 2)
step = (2 * np.pi / JON) / 64
sw = [[H6 + k * step, pulse(H6 + k * step)] for k in range(-8, 9) if H6 + k * step >= 0]
rt = [[H6 + np.pi / JON + k * step, pulse(H6 + np.pi / JON + k * step)] for k in range(-8, 9)]
bs, br = max(sw, key=lambda r: r[1]), min(rt, key=lambda r: r[1])
res["P1"] = {"swap_scan": sw, "return_scan": rt, "best_swap": bs, "best_return": br, "computed_hold": H6}
res["P1_lit"] = scored("P1", bs[1] >= 0.98 and br[1] <= 0.02, f"scanned: best swap {bs[1]:.4f} at hold {bs[0]:.3f} (computed {H6:.3f}); best return {br[1]:.4f} at {br[0]:.3f}")
say("P1-instrument", bs[1] >= 0.975, "scan found a swap at least as good as the computed hold's 0.9795")
json.dump(res, open(os.path.join(os.path.dirname(__file__), "..", "records", "results-v0p7.json"), "w"), indent=1, default=float)
print("ALL CALLS v0+7 (instrument):", "PASS" if ok else "FAIL"); sys.exit(0 if ok else 1)
