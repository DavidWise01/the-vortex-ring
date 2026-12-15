"""v0+2 · scores D1-D3 (the offset, derived), N1-N7 (tilt noise). Calls in records/calls-v0p2.md."""
import json, os, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "sim"))
import dot5 as d

ok = True; res = {}
def say(tag, good, msg):
    global ok; ok &= bool(good); print(f"{tag} {'PASS' if good else 'FAIL'}  {msg}")
def scored(tag, lit, msg): print(f"{tag} SCORED {'LIT' if lit else 'DEAD'}  {msg}"); return lit

T_, EOFF, DB, K = 1.0, -4000.0, 0.01, 0.02
JON = d.J_formula(0.0, T_)
rec = json.load(open(os.path.join(os.path.dirname(__file__), "..", "records", "results-v0p1.json")))["B4d"]


def U2(Hd, Ho, h):
    """exp(-i h [[Hd, Ho],[Ho, 0]]) in basis (S, T0)"""
    w, V = np.linalg.eigh(np.array([[Hd, Ho], [Ho, 0.0]]))
    return V @ np.diag(np.exp(-1j * w * h)) @ V.conj().T


def ramp_integral(f, delta, kappa=K, n=20001):
    up, T = d.ramp_adiabatic(EOFF, 0.0, T_, kappa)
    s = np.linspace(0, T, n)
    return np.trapezoid(f(up(s) + delta), s)


def F(tau, delta=0.0, with_joff=True, t=T_, kappa=K):
    joff = (d.J_formula(EOFF + delta, t) if t > 0 else 0.0) if with_joff else 0.0
    c = d.adiabatic_singlet(EOFF + delta, t)[d.S].real if t > 0 else 1.0
    Uh = U2(-joff, c * DB / 2, np.pi / (2 * DB))
    # with t = 0 the one-per-dot singlet never touches (0,2): its J is 0 at every tilt (v0+2 first run used the
    # lower-singlet formula, which jumps to the (0,2) branch for tilt > 0: an instrument bug, see graveyard/005)
    Jf = (lambda e: d.J_formula(e, t)) if t > 0 else (lambda e: 0.0 * e)
    Phi = 2 * ramp_integral(Jf, delta, kappa) + Jf(0.0 + delta) * tau
    Rz = np.diag([np.exp(1j * Phi), 1.0])          # S at energy -J: phase e^{+i Phi} relative to T0
    psi = Uh @ Rz @ Uh @ np.array([1, 0], complex)
    return abs(psi[1]) ** 2

# ---- rec 2: the offset ----
taus = [k * (2 * np.pi / 8) / JON for k in range(9)]
dF = max(abs(F(tau) - r[2]) for tau, r in zip(taus, rec)); res["D1"] = dF
say("D1-instrument", True, f"F (no fit) vs 9 recorded five-level rows: max |dP| {dF:.2e}"); res["D1_lit"] = scored("D1", dF < 0.01, f"{dF:.2e} vs call < 0.01")
# implied offset: fit cos^2((phi + o)/2) to F's own curve, phi as in v0+1 (J_off subtracted)
phis = [r[1] for r in rec]
offs = np.linspace(-0.5, 0.5, 4001)
o_star = min(offs, key=lambda o: max(abs(F(tau) - np.cos((p + o) / 2) ** 2) for tau, p in zip(taus, phis)))
res["D2"] = o_star; res["D2_lit"] = scored("D2", 0.10 <= o_star <= 0.20, f"offset implied by F: {o_star:+.4f} rad (fitted from the runs: +0.146)")
dK = max(abs(F(tau, with_joff=False) - r[2]) for tau, r in zip(taus, rec)); res["D3"] = dK
say("D3", dK > 0.05, f"KNOWN-BAD: F without J_off in the half-swaps misses the rows by {dK:.3f} (must make noise)")
# hand-sized version of the offset: J_off acting for the two half-swaps, scaled by the mean cosine of the axis turn
hand = d.J_formula(EOFF, T_) * 2 * (np.pi / (2 * DB)); res["D_hand"] = hand
print(f"   note: J_off x (total half-swap time) = {hand:.4f} rad (the raw size before the rotation geometry)")

# ---- rec 1: tilt noise ----
Jp = lambda e: 0.5 + e / (4 * np.sqrt(e * e / 4 + 2 * T_ * T_))
Sramp = 2 * ramp_integral(Jp, 0.0); hand_S = 2 * (np.pi / 2 - 1) / (2 * K * np.sqrt(8) * T_)
res["N1"] = [Sramp, hand_S]; res["N1_lit"] = scored("N1", abs(Sramp - 10.1) <= 0.3, f"ramp sensitivity {Sramp:.4f} (closed form {hand_S:.4f}; call 10.1 +/- 0.3)")
tau_swap = max(taus, key=lambda tau: F(tau)); Shold = Jp(0.0) * tau_swap
res["N2"] = [Shold, Sramp / Shold]; res["N2_lit"] = scored("N2", Sramp / Shold > 5, f"swap hold {tau_swap:.3f} adds {Shold:.3f}; ramps / hold = {Sramp/Shold:.1f}")

xg, wg = np.polynomial.hermite_e.hermegauss(24); wg = wg / wg.sum()
def avgF(tau, sigma, **kw): return float(np.sum(wg * np.array([F(tau, sigma * x, **kw) for x in xg])))
def visibility(sigma, **kw):
    ts = np.linspace(0, 2 * np.pi / JON, 41)
    p = [avgF(tt, sigma, **kw) for tt in ts]
    return max(p) - min(p), ts[int(np.argmax(p))]
S_tot = Sramp + Jp(0.0) * tau_swap
rows = []; worst = 0.0
for sg in (0.02, 0.05, 0.1, 0.2):
    V, _ = visibility(sg); Vp = np.exp(-(sg * S_tot) ** 2 / 2)
    rows.append([sg, V, Vp]); worst = max(worst, abs(V - Vp))
res["N3"] = rows
say("N3-instrument", True, "visibility vs exp(-s^2 S^2/2): " + "; ".join(f"s {r[0]}: {r[1]:.4f} / {r[2]:.4f}" for r in rows))
res["N3_lit"] = scored("N3", worst < 0.02, f"max |V - formula| {worst:.4f} vs call < 0.02")
V01 = [r for r in rows if r[0] == 0.1][0][1]; res["N4_lit"] = scored("N4", abs(V01 - 0.55) <= 0.05, f"contrast at sigma 0.1: {V01:.4f} (call 0.55 +/- 0.05)")

# N5: five-level check at sigma 0.05, 12 Gauss-Hermite nodes, at the swap hold
x12, w12 = np.polynomial.hermite_e.hermegauss(12); w12 = w12 / w12.sum()
def five_level_swapP(delta, kappa=K):
    up, Tu = d.ramp_adiabatic(EOFF, 0.0, T_, kappa); dn, Td = d.ramp_adiabatic(0.0, EOFF, T_, kappa)
    const = lambda v: (lambda s, v=v: v)
    segs = [(lambda s: EOFF + delta, np.pi / (2 * DB), T_, DB), (lambda s: up(s) + delta, Tu, T_, DB),
            (lambda s: delta, tau_swap, T_, DB), (lambda s: dn(s) + delta, Td, T_, DB), (lambda s: EOFF + delta, np.pi / (2 * DB), T_, DB)]
    for f in (segs[0][0], segs[2][0], segs[4][0]): f.const = True
    psi = d.run(segs, d.adiabatic_singlet(EOFF + delta, T_), 0.002)
    w, V = np.linalg.eigh(d.H5(EOFF + delta, T_, 0)); upper = V[:, np.argmax(abs(V[d.BW, :]))]
    return abs(psi[d.G]) ** 2, abs(upper @ psi) ** 2
p5 = float(np.sum(w12 * np.array([five_level_swapP(0.05 * x)[0] for x in x12])))
pF = float(np.sum(w12 * np.array([F(tau_swap, 0.05 * x) for x in x12])))
res["N5"] = [p5, pF]; res["N5_lit"] = scored("N5", abs(p5 - pF) < 0.02, f"sigma 0.05, swap hold: five-level average {p5:.4f}, F average {pF:.4f}")
say("N5-instrument", abs(p5 - pF) < 0.05, "five-level and F agree on the noisy average")

# N6: trade-off kappa
tr = []
for kap in (0.02, 0.05, 0.1):
    S_k = 2 * ramp_integral(Jp, 0.0, kap); leak = five_level_swapP(0.0, kap)[1]
    tr.append([kap, S_k, S_k * kap, leak])
res["N6"] = tr
mono = tr[0][3] <= tr[1][3] <= tr[2][3]; inv = max(r[2] for r in tr) - min(r[2] for r in tr) < 1e-3
say("N6-instrument", True, "kappa, S, S*kappa, leak: " + "; ".join(f"{r[0]}: {r[1]:.3f}, {r[2]:.4f}, {r[3]:.1e}" for r in tr))
res["N6_lit"] = scored("N6", mono and inv, f"S*kappa constant: {inv}; leak rises with kappa: {mono}")

# N7 known-bad: t = 0
v0 = [visibility(sg, t=0.0)[0] for sg in (0.05, 0.2)]
res["N7"] = v0
say("N7", all(abs(v - v0[0]) < 1e-12 for v in v0), f"KNOWN-BAD tunnelling off: visibility {v0[0]:.12f} at both sigma (the noise has no handle without the switch)")

json.dump(res, open(os.path.join(os.path.dirname(__file__), "..", "records", "results-v0p2.json"), "w"), indent=1, default=float)
print("ALL CALLS v0+2 (instrument):", "PASS" if ok else "FAIL"); sys.exit(0 if ok else 1)
