"""v0+10 · T4-T6 (fold, then averaged tune) and M0-M5 (the sideways push in a 2x2 model).
Usage: run_calls_v10.py [tune]   tune computes and records (≈ 11 min); default scores from the record."""
import json, os, sys
import numpy as np
from scipy.linalg import expm
_here = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(_here, "run_calls_v9.py")).read().split('x8, w8 = np.polynomial')[0])   # v0+8 model + bb1f (v0+9), unchanged
mode = sys.argv[1] if len(sys.argv) > 1 else "score"
r8 = json.load(open(os.path.join(_here, "..", "records", "results-v0p8.json")))
r9 = json.load(open(os.path.join(_here, "..", "records", "results-v0p9.json")))
naive = [hold_for(-PHI), hold_for(-2 * PHI), hold_for(2 * PHI)]
FB = r9["fold_best_wide"][0]
R10 = os.path.join(_here, "..", "records", "results-v0p10.json")
rec10 = json.load(open(R10)) if os.path.exists(R10) else {}
x8, w8 = np.polynomial.hermite_e.hermegauss(8); w8 = w8 / w8.sum()
x20, w20 = np.polynomial.hermite_e.hermegauss(20); w20 = w20 / w20.sum()
sd = np.sqrt(2) * 0.1 * DB
def avg_fail(holds, f, xs, ws): return float(np.sum(ws * np.array([1 - P(bb1f(holds, f, sd * xi)) for xi in xs])))
if mode == "tune":
    from scipy.optimize import minimize
    obj = lambda h: avg_fail(np.array(naive) + h, FB, x8, w8)
    r = minimize(obj, np.zeros(3), method="Nelder-Mead", options={"maxfev": 120, "xatol": 1e-4, "fatol": 1e-7,
                 "initial_simplex": np.array([[0, 0, 0], [.04, 0, 0], [0, .04, 0], [0, 0, .04]])})
    rec10.update(tuned=(np.array(naive) + r.x).tolist(), evals=int(r.nfev), obj=[obj(np.zeros(3)), float(r.fun)], converged=bool(r.success))
    json.dump(rec10, open(R10, "w"), indent=1); print("recorded tune", rec10); sys.exit(0)
ok = True; res = {}
def say(tag, good, msg):
    global ok; ok &= bool(good); print(f"{tag} {'PASS' if good else 'FAIL'}  {msg}")
def scored(tag, lit, msg): print(f"{tag} SCORED {'LIT' if lit else 'DEAD'}  {msg}"); return bool(lit)
# ---------- 2x2 model (S, T0) ----------
SX = np.array([[0, 1], [1, 0]], complex); SY = np.array([[0, -1j], [1j, 0]]); SZ = np.diag([1., -1.]).astype(complex)
def H2(eps, dB): return np.array([[-d.J_formula(eps, T_), dB / 2], [dB / 2, 0]], complex)
def seg_const(eps, T, dB): return expm(-1j * H2(eps, dB) * T)
def seg_ramp(fn, T, dB, n=int(3000 * float(__import__("os").environ.get("CUBIT_REFINE", "1")))):   # v0+24 refine
    U = np.eye(2, dtype=complex); dt = T / n
    for k in range(n): U = expm(-1j * H2(fn((k + .5) * dt), dB) * dt) @ U
    return U
_cache = {}
def zp2(h, dB):
    key = (round(h, 9), dB)
    if key not in _cache: _cache[key] = seg_ramp(dn, TR, dB) @ seg_const(0.0, h, dB) @ seg_ramp(up, TR, dB)
    return _cache[key]
HUM = [True]
def xt2(theta, cut, dB):
    if HUM[0]: return seg_const(EOFF, theta / DB - cut, dB)
    return expm(-1j * np.array([[0, dB / 2], [dB / 2, 0]], complex) * (theta / DB - cut))
def seq2(holds, f, dB=DB, dB_in_pulse=None):
    dp = dB if dB_in_pulse is None else dB_in_pulse; h1, h2, h3 = holds
    U = xt2(np.pi, f / 2, dB); U = zp2(h1, dp) @ U; U = xt2(np.pi, f, dB) @ U; U = zp2(h2, dp) @ U
    U = xt2(2 * np.pi, f, dB) @ U; U = zp2(h3, dp) @ U; U = xt2(np.pi, f / 2, dB) @ U
    psi = U @ np.array([1, 0], complex); return float(abs(psi[1]) ** 2)
p2_0, p2_f = seq2(naive, 0.0), seq2(naive, FB)
res["M0"] = [p2_0, p2_f]
say("M0", abs(p2_0 - r8["B2"]) < .002 and abs(p2_f - r9["fold_best_wide"][1]) < .002, f"2x2 instrument: f=0 {p2_0:.5f} (5-level {r8['B2']:.5f}), f={FB:.2f} {p2_f:.5f} (5-level {r9['fold_best_wide'][1]:.5f})")
def rotvec(E):
    E = E / np.sqrt(np.linalg.det(E)); c0 = np.real(np.trace(E)) / 2; c0 = np.clip(c0, -1, 1); ang = 2 * np.arccos(c0)
    v = np.array([np.imag(np.trace(E @ S)) / -2 for S in (SX, SY, SZ)]); n = np.linalg.norm(v)
    return (v / n * ang) if n > 1e-15 else np.zeros(3)
pulses = []
for h in naive:
    Uh = zp2(h, DB); Uq = zp2(h, 0.0); a = rotvec(Uq.conj().T @ Uh)
    phase = np.angle(Uq[0, 0] / Uq[1, 1]); pulses.append((a, phase))
res["pulses"] = [[*a.tolist(), float(ph)] for a, ph in pulses]
for i, (a, ph) in enumerate(pulses): print(f"   pulse {i+1}: a = ({a[0]:+.4f}, {a[1]:+.4f}, {a[2]:+.5f}) rad, exchange phase {ph:+.3f}")
m1 = all(np.hypot(a[1], a[2]) > abs(a[0]) for a, _ in pulses)
res["M1_lit"] = scored("M1", m1, "transverse > |a_x| for every pulse: " + ", ".join(f"{np.hypot(a[1],a[2]):.4f} vs {abs(a[0]):.4f}" for a, _ in pulses))
bx = np.mean([a[0] for a, _ in pulses]); fx = 2 * bx / DB; res["M2"] = fx
res["M2_lit"] = scored("M2", fx < 14, f"x-only prediction f = 2·mean(a_x)/ΔB = {fx:.2f}")
# geometric: the trim pair acts as b·(x̂ + n_Φ) in the pulse frame; the sign of Φ follows the rotation the pulse applies
best = None
for sgn in (+1, -1):
    G = [np.array([1 + np.cos(sgn * ph), np.sin(sgn * ph), 0.0]) for _, ph in pulses]
    b = sum(a @ g for (a, _), g in zip(pulses, G)) / sum(g @ g for g in G)
    resid = sum(np.linalg.norm(a - b * g) ** 2 for (a, _), g in zip(pulses, G))
    if best is None or resid < best[2]: best = (sgn, b, resid)
fgeo = 2 * best[1] / DB; res["M3"] = [fgeo, best[0], best[2]]
res["M3_lit"] = scored("M3", abs(fgeo - FB) <= .2 * FB, f"geometric least-squares prediction f = {fgeo:.2f} (sign {best[0]:+d}, residual {best[2]:.2e}) vs measured {FB:.2f}")
fs = np.arange(0, 60.01, 1.0); p2s = [seq2(naive, f) for f in fs]; i = int(np.argmax(p2s))
from scipy.optimize import minimize_scalar
m = minimize_scalar(lambda f: -seq2(naive, f), bounds=(fs[max(i-1,0)], fs[min(i+1,len(fs)-1)]), method="bounded")
res["M4"] = [float(m.x), float(-m.fun)]; res["M4_scan"] = [[float(a), float(b)] for a, b in zip(fs, p2s)]
res["M4_lit"] = scored("M4", abs(m.x - FB) <= .05 * FB, f"2x2 full-sequence peak f = {m.x:.2f} (P {-m.fun:.5f}) vs five-level {FB:.2f}")
def peak(**kw):
    ps = [seq2(naive, f, **kw) for f in np.arange(-10, 60.01, 1.0)]; i = int(np.argmax(ps)); f0 = -10 + i
    mm = minimize_scalar(lambda f: -seq2(naive, f, **kw), bounds=(f0 - 1, f0 + 1), method="bounded"); return float(mm.x), float(-mm.fun)
fk = peak(dB_in_pulse=0.0); res["M5"] = fk
scored("M5", abs(fk[0] - FB) > 20, f"KNOWN-BAD as first written, no push during pulses: optimum f = {fk[0]:.2f}: SILENT, the hum carries a share (re-examined; replaced by M5b)")
HUM[0] = False; f_none = peak(dB_in_pulse=0.0); f_push = peak(); HUM[0] = True; f_both = (float(m.x), float(-m.fun)); f_hum = fk
res.update(M5b=f_none, M6=f_push, M7=[f_hum[0], f_push[0], f_both[0]])
say("M5b", abs(f_none[0] - f_both[0]) > 20, f"KNOWN-BAD push and hum both off: optimum f = {f_none[0]:.2f} (P {f_none[1]:.6f}), must miss {f_both[0]:.2f} by > 20")
res["M6_lit"] = scored("M6", abs(f_push[0] - fgeo) <= .3 * fgeo, f"push only (hum off): optimum f = {f_push[0]:.2f} vs geometric prediction {fgeo:.2f}")
res["M7_lit"] = scored("M7", abs(f_hum[0] + f_push[0] - f_both[0]) <= .15 * f_both[0], f"shares: hum {f_hum[0]:.2f} + push {f_push[0]:.2f} = {f_hum[0]+f_push[0]:.2f} vs both {f_both[0]:.2f}")
res["M8_lit"] = scored("M8", f_hum[0] > f_push[0], f"hum share {f_hum[0]:.2f} > push share {f_push[0]:.2f}")
if "tuned" in rec10:
    th = rec10["tuned"]
    def total20(h, f): return avg_fail(h, f, x20, w20)
    p0 = P(bb1f(th, FB)); tf = total20(th, FB); rob = 1 - (tf - (1 - p0)) / r8["B1"][1]
    res["T4"] = [tf, p0, rob]
    res["T4_lit"] = scored("T4", tf < 0.0020, f"fold + averaged tune: total averaged failure {tf:.5f} (fold alone 0.00253, tune alone 0.00219); {rec10['evals']} evals, converged {rec10['converged']}")
    res["T5_lit"] = scored("T5", p0 >= 0.9995 and rob >= 0.96, f"P0 {p0:.5f}, recovery {rob:.1%}; hold shifts {', '.join(f'{(a-b)*JON:+.3f}' for a, b in zip(th, naive))} rad")
    t0 = total20(th, 0.0); res["T6"] = t0
    say("T6", t0 > 0.0020, f"KNOWN-BAD fold removed, same holds: {t0:.5f} (must exceed 0.0020)")
old = json.load(open(R10)) if os.path.exists(R10) else {}; old.update(res); json.dump(old, open(R10, "w"), indent=1, default=float)
print("ALL CALLS v0+10 (instrument):", "PASS" if ok else "FAIL"); sys.exit(0 if ok else 1)
