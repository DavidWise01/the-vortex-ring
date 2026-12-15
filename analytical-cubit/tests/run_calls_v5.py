"""v0+5 · S1-S4 (spin-orbit), T1-T3 (longer soft landing)."""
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
def ramp_u(design, T=4.0):
    if design == "A": T = abs(U0) / (0.02 * A8); return (lambda x: U0 * (1 - np.clip(x, 0, 1))), T
    return (lambda x: U0 * (1 - np.sin(np.pi * np.clip(x, 0, 1) / 2))), T
HOLD = {"A": 4 * (2 * np.pi / 8) / JON, "C": 7 * (2 * np.pi / 8) / JON}
def swap_leak(design, Bz, so, dt=None):
    u, T = ramp_u(design); dt = dt or (0.002 if design == "A" else 0.001)
    up = lambda s: A8 * np.tan(u(s / T)); dn = lambda s: A8 * np.tan(u((T - s) / T))
    c = lambda v: (lambda s: v)
    segs = [(c(EOFF), np.pi / (2 * DB), T_, DB), (up, T, T_, DB), (c(0.0), HOLD[design], T_, DB), (dn, T, T_, DB), (c(EOFF), np.pi / (2 * DB), T_, DB)]
    for f in (segs[0][0], segs[2][0], segs[4][0]): f.const = True
    Hf = lambda e, t, dB: d.H5so(e, t, dB, Bz, so)
    psi = d.run_H(Hf, segs, d.adiabatic_singlet(EOFF, T_).astype(complex), dt)
    return float(abs(psi[d.R]) ** 2 + abs(psi[d.B]) ** 2), float(abs(psi[d.G]) ** 2)

# S1
sos = [0.003, 0.01, 0.03, 0.1]; slopes = {}; tab = {}
for des in "AC":
    L = [swap_leak(des, 0.0, s)[0] for s in sos]; tab[des] = L
    slopes[des] = float(np.polyfit(np.log(sos), np.log(L), 1)[0])
res["S1"] = {"so": sos, "leak": tab, "slope": slopes}
say("S1-instrument", True, "Bz 0 leak vs t_so: " + "; ".join(f"{k}: " + ", ".join(f"{v:.1e}" for v in tab[k]) + f" (slope {slopes[k]:.2f})" for k in "AC"))
res["S1_lit"] = scored("S1", all(abs(s - 2) <= 0.2 for s in slopes.values()), f"slopes A {slopes['A']:.2f}, C {slopes['C']:.2f} (call 2.0 +/- 0.2)")
# S2, S3
LA, gA = swap_leak("A", 0.5, 0.01); LC, gC = swap_leak("C", 0.5, 0.01)
res["S2"] = [LA, LC, gA, gC]
res["S2_lit"] = scored("S2", LA / LC >= 3, f"Bz 0.5, t_so 0.01: A {LA:.2e}, C {LC:.2e}, ratio {LA/LC:.1f} (swap P(g): A {gA:.3f}, C {gC:.3f})")
# LZ estimate from the crossing point
ec = 0.5 - 2 / 0.5; lo = -ec / 2 - np.sqrt(ec * ec / 4 + 2); w02 = abs(lo) / np.hypot(np.sqrt(2), lo); g = 0.01 * w02
def speed(design):
    u, T = ramp_u(design); xs = np.linspace(0, 1, 200001); es = A8 * np.tan(u(xs)); k = np.argmin(abs(es - ec))
    return Jp(ec) * (es[k + 1] - es[k - 1]) / (2 * (T / 200000))
lz = {des: 2 * (1 - np.exp(-2 * np.pi * g * g / speed(des))) for des in "AC"}
res["S3"] = {"lz2": lz, "g": g, "w02": w02}
inA = lz["A"] / 3 <= LA <= lz["A"] * 3; inC = lz["C"] / 3 <= LC <= lz["C"] * 3
res["S3_lit"] = scored("S3", inA and inC, f"2 x Landau-Zener: A {lz['A']:.2e} (sim {LA:.2e}), C {lz['C']:.2e} (sim {LC:.2e}); crossing at eps {ec}, S(0,2) weight {w02:.3f}")
# S4 known-bad
z = max(swap_leak(des, Bz, 0.0)[0] for des in "AC" for Bz in (0.0, 0.5))
res["S4"] = z; say("S4", z < 1e-12, f"KNOWN-BAD t_so = 0: leak {z:.1e} at Bz 0 and 0.5 (the room is closed without spin-orbit)")

# ---------- rec 2: longer soft landing, single pass ----------
def single_pass(design, T=4.0, trc=None):
    u, T = ramp_u(design, T); dt = 0.002 if design == "A" else 0.001
    if trc is None:
        f = lambda s: A8 * np.tan(u(s / T)); tot = T
    else:
        tot = T + 6 * trc + 1.0; n = int(round(tot / dt)); s_ = (np.arange(n) + .5) * dt
        cmd = np.where(s_ < T, A8 * np.tan(u(s_ / T)), 0.0); act = np.empty(n); x = EOFF; a = np.exp(-dt / trc)
        for k in range(n): x = cmd[k] + (x - cmd[k]) * a; act[k] = x
        f = lambda t_, act=act: act[min(int(t_ / dt), n - 1)]
    psi = d.run([(f, tot, T_, 0.0)], d.adiabatic_singlet(EOFF, T_), dt)
    ws, Vs = np.linalg.eigh(np.array([[0, np.sqrt(2) * T_], [np.sqrt(2) * T_, -f(tot - 1e-9)]]))
    upv = np.zeros(5, complex); upv[d.S], upv[d.BW] = Vs[0, 1], Vs[1, 1]
    return float(abs(upv.conj() @ psi) ** 2)
def same_job_S(design, T=4.0):
    u, T = ramp_u(design, T); xs = (np.arange(40000) + .5) / 40000; es = A8 * np.tan(u(xs))
    area_r = 2 * np.sum(d.J_formula(es, T_) - d.J_formula(EOFF, T_)) * T / 40000; S_r = 2 * np.sum(Jp(es)) * T / 40000
    uC, TC = ramp_u("C"); xc = (np.arange(40000) + .5) / 40000; ec_ = A8 * np.tan(uC(xc))
    PHI = 2 * np.sum(d.J_formula(ec_, T_) - d.J_formula(EOFF, T_)) * TC / 40000 + JON * HOLD["C"]
    m = max(0, np.ceil((area_r - PHI) / (2 * np.pi))); H = (PHI + 2 * np.pi * m - area_r) / JON
    return S_r + 0.5 * H
LA1 = single_pass("A"); SA = same_job_S("A")
rows = [[T, single_pass("C", T), same_job_S("C", T)] for T in (4, 6, 8, 12, 16, 24)]
res["T"] = {"A": [LA1, SA], "C": rows}
say("T-instrument", True, f"A: leak {LA1:.1e}, same-job S {SA:.2f} | C: " + "; ".join(f"T {r[0]}: {r[1]:.1e}, S {r[2]:.2f}" for r in rows))
below = [r for r in rows if r[1] < LA1]; Tstar = below[0][0] if below else None
res["T1_lit"] = scored("T1", Tstar is not None and 6 <= Tstar <= 12, f"first T with C's single-pass leak below A's ({LA1:.1e}): {Tstar}")
if Tstar is not None:
    rs = [r for r in rows if r[0] == Tstar][0]
    res["T2_lit"] = scored("T2", rs[2] < 0.7 * SA, f"same-job smear at T* {Tstar}: {rs[2]:.2f} vs A {SA:.2f} (ratio {rs[2]/SA:.2f})")
    Lrc = single_pass("C", Tstar, 0.05); LArc = single_pass("A", trc=0.05)
    res["T3"] = [Lrc, LArc]; res["T3_lit"] = scored("T3", Lrc < LArc, f"tau_rc 0.05 at T* {Tstar}: C {Lrc:.1e} vs A {LArc:.1e}")
else:
    res["T2_lit"] = scored("T2", False, "no T* found"); res["T3_lit"] = scored("T3", False, "no T* found")
json.dump(res, open(os.path.join(os.path.dirname(__file__), "..", "records", "results-v0p5.json"), "w"), indent=1, default=float)
print("ALL CALLS v0+5 (instrument):", "PASS" if ok else "FAIL"); sys.exit(0 if ok else 1)
