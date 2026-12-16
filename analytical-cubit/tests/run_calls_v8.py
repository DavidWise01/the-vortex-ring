"""v0+8 · B1-B7: BB1 in the five-level model with real soft-landing exchange pulses.
Usage: run_calls_v8.py [calibrate]   (calibrate re-tunes the three holds and records them; default reuses the record)"""
import json, os, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "sim"))
import dot5 as d
ok = True; res = {}
def say(tag, good, msg):
    global ok; ok &= bool(good); print(f"{tag} {'PASS' if good else 'FAIL'}  {msg}")
def scored(tag, lit, msg): print(f"{tag} SCORED {'LIT' if lit else 'DEAD'}  {msg}"); return bool(lit)
T_, EOFF, DB, TR = 1.0, -4000.0, 0.01, 6.0; A8 = np.sqrt(8); U0 = np.arctan(EOFF / A8); JON = d.J_formula(0.0, T_)
PHI = np.arccos(-0.25)
RP = os.path.join(os.path.dirname(__file__), "..", "records", "results-v0p8.json")
rec = json.load(open(RP)) if os.path.exists(RP) else {}
xs = (np.arange(40000) + .5) / 40000; es = A8 * np.tan(U0 * (1 - np.sin(np.pi * xs / 2)))
AREA = 2 * np.sum(d.J_formula(es, T_)) * TR / 40000
def hold_for(theta):
    target = (-theta) % (2 * np.pi); m = 0
    while target + 2 * np.pi * m - AREA < 0: m += 1
    return (target + 2 * np.pi * m - AREA) / JON
def c(v):
    f = lambda s: v; f.const = True; return f
up = lambda s, dl=0.0: A8 * np.tan(U0 * (1 - np.sin(np.pi * np.clip(s, 0, TR) / (2 * TR)))) + dl
dn = lambda s, dl=0.0: up(TR - s, dl)
def zpulse(H, dl):
    return [(lambda s: up(s, dl), TR, T_, None), (c(dl), H, T_, None), (lambda s: dn(s, dl), TR, T_, None)]
def xturn(theta, dl): return [(c(EOFF + dl), theta / DB, T_, None)]
def run(segs, delta):
    full = [(f, T, t, DB + delta) for f, T, t, _ in segs]
    return d.run(full, d.adiabatic_singlet(EOFF, T_), float(os.environ.get("CUBIT_DT", "0.001")))   # v0+23: step from the environment, default unchanged
def bb1(holds, delta=0.0, dl=0.0, phi=PHI):
    h1, h2, h3 = holds
    segs = xturn(np.pi, dl) + zpulse(h1, dl) + xturn(np.pi, dl) + zpulse(h2, dl) + xturn(2 * np.pi, dl) + zpulse(h3, dl) + xturn(np.pi, dl)
    return run(segs, delta)
def plain(delta=0.0, dl=0.0):
    hs = rec.get("plain_hold", 1.753)
    segs = xturn(np.pi / 2, dl) + zpulse(hs, dl) + xturn(np.pi / 2, dl)
    return run(segs, delta)
P = lambda psi: float(abs(psi[d.G]) ** 2)
def leak(psi):
    w, V = np.linalg.eigh(d.H5(EOFF, T_, 0)); upper = V[:, np.argmax(abs(V[d.BW, :]))]; return float(abs(upper @ psi) ** 2)
naive = [hold_for(-PHI), hold_for(-2 * PHI), hold_for(2 * PHI)]
if "plain_hold" not in rec: rec["plain_hold"] = 1.753
if len(sys.argv) > 1 and sys.argv[1] == "calibrate":
    from scipy.optimize import minimize
    f = lambda h: 1 - P(bb1(np.array(naive) + h))
    r = minimize(f, np.zeros(3), method="Nelder-Mead", options={"xatol": 1e-4, "fatol": 1e-7, "maxiter": 160, "initial_simplex": np.array([[0, 0, 0], [.05, 0, 0], [0, .05, 0], [0, 0, .05]])})
    rec["calibrated"] = (np.array(naive) + r.x).tolist(); rec["calib_evals"] = int(r.nfev)
if len(sys.argv) > 1 and sys.argv[1] in ("calibrate", "calibrate_bounded"):
    from scipy.optimize import minimize
    b = 0.15 / JON
    g = lambda h: 1 - P(bb1(np.array(naive) + h))
    r2 = minimize(g, np.zeros(3), method="Powell", bounds=[(-b, b)] * 3, options={"xtol": 1e-4, "ftol": 1e-8, "maxfev": 120})
    rec["calibrated_bounded"] = (np.array(naive) + r2.x).tolist(); rec["calib_bounded_evals"] = int(r2.nfev)
cal = rec.get("calibrated", naive); calb = rec.get("calibrated_bounded", naive)
x, w = np.polynomial.hermite_e.hermegauss(20); w = w / w.sum(); sd = np.sqrt(2) * 0.1 * DB
def avg_loss(fn, p0): return float(p0 - np.sum(w * np.array([P(fn(sd * xi)) for xi in x])))
p_plain0 = P(plain()); l_plain = avg_loss(lambda dd: plain(dd), p_plain0)
res["B1"] = [p_plain0, l_plain]; res["B1_lit"] = scored("B1", abs(l_plain - 0.047) <= 0.005, f"plain: P(swap) {p_plain0:.4f}, nuclear loss {l_plain:.4f}")
pn0 = P(bb1(naive)); res["B2"] = pn0; res["B2_lit"] = scored("B2", pn0 >= 0.99, f"BB1 naive at delta 0: P(swap) {pn0:.4f} (holds {', '.join(f'{h:.3f}' for h in naive)})")
ln = float(1 - np.sum(w * np.array([P(bb1(naive, sd * xi)) for xi in x]))) - (1 - pn0)
res["B3"] = ln; res["B3_lit"] = scored("B3", ln <= 0.2 * l_plain, f"BB1 naive nuclear loss {ln:.4f} vs plain {l_plain:.4f}: recovered {1 - ln/l_plain:.1%}")
pc0 = P(bb1(cal)); lc = avg_loss(lambda dd: bb1(cal, dd), pc0)
res["B4"] = [pc0, lc, cal]; res["B4_lit"] = scored("B4", pc0 >= 0.999 and lc <= 0.1 * l_plain, f"BB1 calibrated: P(swap) {pc0:.5f}, nuclear loss {lc:.5f}: recovered {1 - lc/l_plain:.1%}")
pb0 = P(bb1(calb)); lb = avg_loss(lambda dd: bb1(calb, dd), pb0)
res["B4b"] = [pb0, lb, calb]; res["B4b_lit"] = scored("B4b", pb0 >= 0.998 and lb <= 0.06 * l_plain, f"BB1 bounded calibration: P(swap) {pb0:.5f}, nuclear loss {lb:.5f}: recovered {1 - lb/l_plain:.1%} (phase shifts {', '.join(f'{(c-n)*JON:+.3f}' for c, n in zip(calb, naive))} rad)")
lk = leak(bb1(calb)); res["B5"] = lk; res["B5_lit"] = scored("B5", lk <= 1e-3, f"leak into (0,2) after BB1: {lk:.2e}")
xt, wt = np.polynomial.hermite_e.hermegauss(12); wt = wt / wt.sum()
tp = float(p_plain0 - np.sum(wt * np.array([P(plain(0.0, .1 * xi)) for xi in xt])))
tb = float(pc0 - np.sum(wt * np.array([P(bb1(cal, 0.0, .1 * xi)) for xi in xt])))
def direct(delta=0.0, dl=0.0): return run(xturn(np.pi, dl), delta)
pd0 = P(direct()); td = float(pd0 - np.sum(wt * np.array([P(direct(0.0, .1 * xi)) for xi in xt])))
tbb = float(pb0 - np.sum(wt * np.array([P(bb1(calb, 0.0, .1 * xi)) for xi in xt])))
res["B6b"] = [pd0, td, tbb]; res["B6b_lit"] = scored("B6b", td < 1e-3, f"direct Rx(pi): P {pd0:.4f}, tilt loss {td:.2e}; BB1 (bounded cal) tilt loss {tbb:.4f}")
res["B6"] = [tp, tb]; res["B6_lit"] = scored("B6", tb >= 1.5 * tp, f"tilt noise sigma 0.1: plain loss {tp:.4f}, BB1 loss {tb:.4f} (ratio {tb/tp:.2f})")
z = [hold_for(0.0)] * 3
p00 = P(bb1(z, phi=0.0)); l0 = avg_loss(lambda dd: bb1(z, dd, phi=0.0), p00)
res["B7"] = [p00, l0]; say("B7", l0 > l_plain, f"KNOWN-BAD phi = 0 (all turns along x): nuclear loss {l0:.4f} vs plain {l_plain:.4f} (must be worse)")
say("B-instrument", pn0 > 0.9 and pc0 >= pn0 - 1e-9, "BB1 runs end near T0 and calibration did not lower P at delta 0 (robustness is scored in B4, not here)")
rec.update(res); json.dump(rec, open(RP, "w"), indent=1, default=float)
print("ALL CALLS v0+8 (instrument):", "PASS" if ok else "FAIL"); sys.exit(0 if ok else 1)
