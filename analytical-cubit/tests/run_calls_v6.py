"""v0+6 · K1-K4 (recheck the T = 6 landing), H1-H4 (hyperfine fields)."""
import json, os, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "sim"))
import dot5 as d
ok = True; res = {}
def say(tag, good, msg):
    global ok; ok &= bool(good); print(f"{tag} {'PASS' if good else 'FAIL'}  {msg}")
def scored(tag, lit, msg): print(f"{tag} SCORED {'LIT' if lit else 'DEAD'}  {msg}"); return bool(lit)
T_, EOFF, DB = 1.0, -4000.0, 0.01; A8 = np.sqrt(8); U0 = np.arctan(EOFF / A8); JON = d.J_formula(0.0, T_)
Jp = lambda e: 0.5 + e / (4 * np.sqrt(e * e / 4 + 2 * T_ * T_))

def ramp(design):
    if design == "A": T = abs(U0) / (0.02 * A8); return (lambda x: U0 * (1 - np.clip(x, 0, 1))), T
    T = 4.0 if design == "C4" else 6.0
    return (lambda x: U0 * (1 - np.sin(np.pi * np.clip(x, 0, 1) / 2))), T
def area(design):
    u, T = ramp(design); x = (np.arange(40000) + .5) / 40000; e = A8 * np.tan(u(x))
    return 2 * np.sum(d.J_formula(e, T_) - d.J_formula(EOFF, T_)) * T / 40000
PHI = area("C4") + JON * 7 * (2 * np.pi / 8) / JON
def swap_hold(design):
    a = area(design); m = max(0, np.ceil((a - PHI) / (2 * np.pi))); return (PHI + 2 * np.pi * m - a) / JON
HOLD = {des: swap_hold(des) for des in ("A", "C4", "C6")}

def pulse(design, hold, Hf, dt=None):
    u, T = ramp(design); dt = dt or (0.002 if design == "A" else 0.001)
    up = lambda s: A8 * np.tan(u(s / T)); dn = lambda s: A8 * np.tan(u((T - s) / T)); c = lambda v: (lambda s: v)
    segs = [(c(EOFF), np.pi / (2 * DB), T_, DB), (up, T, T_, DB), (c(0.0), hold, T_, DB), (dn, T, T_, DB), (c(EOFF), np.pi / (2 * DB), T_, DB)]
    for f in (segs[0][0], segs[2][0], segs[4][0]): f.const = True
    return d.run_H(Hf, segs, d.adiabatic_singlet(EOFF, T_).astype(complex), dt)

# ---------- rec 1 ----------
H0 = lambda e, t, dB: d.H5(e, t, dB, 0.0).astype(complex)
ps = abs(pulse("C6", HOLD["C6"], H0)[d.G]) ** 2; pr = abs(pulse("C6", HOLD["C6"] + np.pi / JON, H0)[d.G]) ** 2
res["K1"] = [ps, pr, HOLD["C6"]]; res["K1_lit"] = scored("K1", ps >= 0.98 and pr <= 0.02, f"C6 whole pulse: swap {ps:.4f}, return {pr:.4f} (hold {HOLD['C6']:.3f})")

def path(design, dt=0.01):
    u, T = ramp(design); n = int(round(T / dt)); x = (np.arange(n) + .5) / n; up = A8 * np.tan(u(x)); h = T / n
    return np.concatenate([up, np.zeros(int(round(HOLD[design] / h))), up[::-1]]), h
def ou(rates, sig, n, h, N, rng):
    tot = np.zeros((N, n))
    for g, s in zip(rates, sig):
        a = np.exp(-g * h); b = s * np.sqrt(1 - a * a); x = rng.normal(0, s, N)
        for k in range(n): tot[:, k] += x; x = a * x + b * rng.normal(size=N)
    return tot
def vis(design, model, N=2000):
    eps, h = path(design); n = len(eps); rng = np.random.default_rng(6)
    dl = rng.normal(0, .1, (N, 1)) * np.ones((1, n)) if model == "QS" else ou(np.logspace(-6, 1, 15), np.full(15, .1 / np.sqrt(15)), n, h, N, rng)
    phi = np.sum(d.J_formula(eps[None] + dl, T_) - d.J_formula(eps[None], T_), axis=1) * h
    return float(abs(np.mean(np.exp(1j * phi))))
V = {f"{des}_{m}": vis(des, m) for des in ("A", "C6") for m in ("QS", "1f")}
res["K23"] = V
res["K2_lit"] = scored("K2", V["C6_QS"] >= 0.88 and V["C6_QS"] >= V["A_QS"] + 0.25, f"frozen sigma 0.1: C6 {V['C6_QS']:.4f}, A {V['A_QS']:.4f}")
res["K3_lit"] = scored("K3", V["C6_1f"] >= 0.90 and V["C6_1f"] >= V["A_1f"] + 0.25, f"1/f sigma 0.1: C6 {V['C6_1f']:.4f}, A {V['A_1f']:.4f}")
Hso = lambda e, t, dB: d.H5so(e, t, dB, 0.5, 0.01).astype(complex)
trap = {}
for des in ("A", "C4", "C6"):
    p = pulse(des, HOLD[des], Hso); trap[des] = float(abs(p[d.R]) ** 2 + abs(p[d.B]) ** 2)
res["K4"] = trap
res["K4_lit"] = scored("K4", trap["C6"] > trap["C4"] and trap["C6"] <= 0.2 * trap["A"], f"trap door: A {trap['A']:.2e}, C4 {trap['C4']:.2e}, C6 {trap['C6']:.2e} (C6/A {trap['C6']/trap['A']:.3f})")

# ---------- rec 2: hyperfine ----------
sx = np.array([[0, 1], [1, 0]], complex) / 2; sy = np.array([[0, -1j], [1j, 0]]) / 2; sz = np.array([[1, 0], [0, -1]], complex) / 2
I2 = np.eye(2)
U = np.zeros((4, 4), complex)            # rows: T+, T0, T-, S ; columns: product uu, ud, du, dd
U[0, 0] = 1; U[1, 1] = U[1, 2] = 1 / np.sqrt(2); U[2, 3] = 1; U[3, 1] = 1 / np.sqrt(2); U[3, 2] = -1 / np.sqrt(2)
def hf_block(BL, BR):
    Hp = sum(BL[k] * np.kron(s, I2) + BR[k] * np.kron(I2, s) for k, s in enumerate((sx, sy, sz)))
    Hb = U @ Hp @ U.conj().T; H5 = np.zeros((5, 5), complex)
    idx = [d.R, d.G, d.B, d.S]
    for a in range(4):
        for b in range(4): H5[idx[a], idx[b]] = Hb[a, b]
    return H5
# check: the block reproduces the designed gradient term of H5 (dB/2 between S and T0) for a pure z difference
chk = hf_block([0, 0, DB / 2], [0, 0, -DB / 2]); say("H-instrument", abs(abs(chk[d.S, d.G]) - DB / 2) < 1e-15 and abs(chk[d.R, d.R] - 0) < 1e-15, f"hyperfine block: z-difference gives S-T0 element {abs(chk[d.S, d.G]):.4f} (= dB/2 {DB/2})")
def hf_runs(design, sig, N=24, zonly=False, seed=0):
    rng = np.random.default_rng(seed); sw, lk = [], []
    for _ in range(N):
        BL, BR = rng.normal(0, sig, 3), rng.normal(0, sig, 3)
        if zonly: BL[:2] = 0; BR[:2] = 0
        Hh = hf_block(BL, BR)
        Hf = lambda e, t, dB, Hh=Hh: d.H5(e, t, dB, 0.5).astype(complex) + Hh
        p = pulse(design, HOLD[design], Hf); sw.append(abs(p[d.G]) ** 2); lk.append(abs(p[d.R]) ** 2 + abs(p[d.B]) ** 2)
    return float(np.mean(sw)), float(np.mean(lk))
base = {des: float(abs(pulse(des, HOLD[des], lambda e, t, dB: d.H5(e, t, dB, 0.5).astype(complex))[d.G]) ** 2) for des in ("A", "C6")}
r1 = {des: hf_runs(des, 0.001, seed=11) for des in ("A", "C6")}
r3 = {des: hf_runs(des, 0.003, seed=13) for des in ("A", "C6")}
loss1 = {des: base[des] - r1[des][0] for des in r1}; loss3 = {des: base[des] - r3[des][0] for des in r3}
pred = (np.pi * np.sqrt(2) * 0.001 / (2 * DB)) ** 2
res["H"] = {"base": base, "s001": r1, "s003": r3, "loss001": loss1, "loss003": loss3, "pred_loss": pred}
res["H1_lit"] = scored("H1", all(pred / 1.5 <= loss1[k] <= pred * 1.5 for k in loss1) and abs(loss1["A"] - loss1["C6"]) <= 0.01, f"sigma 0.001: swap loss A {loss1['A']:.4f}, C6 {loss1['C6']:.4f} (predicted {pred:.4f})")
res["H2_lit"] = scored("H2", all(v >= 0.25 for v in loss3.values()), f"sigma 0.003: swap loss A {loss3['A']:.3f}, C6 {loss3['C6']:.3f}")
lA, lC = r1["A"][1], r1["C6"][1]
res["H3_lit"] = scored("H3", 1.4e-4 / 3 <= lA <= 1.4e-4 * 3 and 2.2e-5 / 3 <= lC <= 2.2e-5 * 3 and lA / lC >= 3, f"sigma 0.001 leak to r, b: A {lA:.2e}, C6 {lC:.2e}, ratio {lA/lC:.1f}")
zl = max(hf_runs(des, 0.003, N=4, zonly=True, seed=17)[1] for des in ("A", "C6"))
res["H4"] = zl; say("H4", zl < 1e-12, f"KNOWN-BAD z-only nuclear fields: leak {zl:.1e} (the trap door needs a transverse part)")
_rp = os.path.join(os.path.dirname(__file__), "..", "records", "results-v0p6.json")
_old = json.load(open(_rp)) if os.path.exists(_rp) else {}
_old.update(res)          # v0+7: merge, never replace (the gate had wiped the 200-draw record twice)
json.dump(_old, open(_rp, "w"), indent=1, default=float)
print("ALL CALLS v0+6 (instrument):", "PASS" if ok else "FAIL"); sys.exit(0 if ok else 1)
