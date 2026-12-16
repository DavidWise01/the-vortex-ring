"""v0+9 · T1-T3 (field-averaged tune) and F1-F4 (fold the exchange-time gradient turn).
Usage: run_calls_v9.py [tune|fold|score]   tune / fold compute and record; score (default) reuses the record."""
import json, os, sys
import numpy as np
_here = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(_here, "run_calls_v8.py")).read().split("naive = [")[0])   # shared model + helpers (v0+8, unchanged)
mode = sys.argv[1] if len(sys.argv) > 1 else "score"
R9 = os.path.join(_here, "..", "records", "results-v0p9.json")
rec9 = json.load(open(R9)) if os.path.exists(R9) else {}
r8 = json.load(open(os.path.join(_here, "..", "records", "results-v0p8.json")))
naive = [hold_for(-PHI), hold_for(-2 * PHI), hold_for(2 * PHI)]
def bb1f(holds, f=0.0, delta=0.0, dl=0.0):
    h1, h2, h3 = holds
    def xt(theta, cut): return [(c(EOFF + dl), theta / DB - cut, T_, None)]
    segs = (xt(np.pi, f / 2) + zpulse(h1, dl) + xt(np.pi, f) + zpulse(h2, dl) + xt(2 * np.pi, f) + zpulse(h3, dl) + xt(np.pi, f / 2))
    return run(segs, delta)
x8, w8 = np.polynomial.hermite_e.hermegauss(8); w8 = w8 / w8.sum()
x20, w20 = np.polynomial.hermite_e.hermegauss(20); w20 = w20 / w20.sum()
sd = np.sqrt(2) * 0.1 * DB
def avg_fail(holds, f, xs, ws): return float(np.sum(ws * np.array([1 - P(bb1f(holds, f, sd * xi)) for xi in xs])))
L_PLAIN = r8["B1"][1]
if mode == "tune":
    from scipy.optimize import minimize
    obj = lambda h: avg_fail(np.array(naive) + h, 0.0, x8, w8)
    r = minimize(obj, np.zeros(3), method="Nelder-Mead", options={"maxfev": 60, "xatol": 1e-4, "fatol": 1e-7,
                 "initial_simplex": np.array([[0, 0, 0], [.04, 0, 0], [0, .04, 0], [0, 0, .04]])})
    rec9.update(tuned=(np.array(naive) + r.x).tolist(), tune_evals=int(r.nfev), tune_obj=[obj(np.zeros(3)), float(r.fun)])
    rec9["T3_obj_B4"] = avg_fail(r8["calibrated"], 0.0, x8, w8)
if mode == "fold":
    fs = np.arange(0, 60.01, 2.0) if "wide" in sys.argv else np.arange(0, 14.01, 0.5); ps = [P(bb1f(naive, f)) for f in fs]
    rec9.update(**{("fold_scan_wide" if "wide" in sys.argv else "fold_scan"):[[float(a), float(b)] for a, b in zip(fs, ps)]})
    i = int(np.argmax(ps)); lo, hi = fs[max(i - 1, 0)], fs[min(i + 1, len(fs) - 1)]
    from scipy.optimize import minimize_scalar
    m = minimize_scalar(lambda f: 1 - P(bb1f(naive, f)), bounds=(lo, hi), method="bounded", options={"xatol": 1e-3})
    rec9.update(**{("fold_best_wide" if "wide" in sys.argv else "fold_best"): [float(m.x), float(1 - m.fun)]})
if mode in ("tune", "fold"):
    old = json.load(open(R9)) if os.path.exists(R9) else {}; old.update(rec9); json.dump(old, open(R9, "w"), indent=1); print("recorded", mode); sys.exit(0)
ok = True
def say(tag, good, msg):
    global ok; ok &= bool(good); print(f"{tag} {'PASS' if good else 'FAIL'}  {msg}")
def scored(tag, lit, msg): print(f"{tag} SCORED {'LIT' if lit else 'DEAD'}  {msg}"); return bool(lit)
res = {}
def score20(holds, f):
    p0 = P(bb1f(holds, f)); fail = avg_fail(holds, f, x20, w20); loss = fail - (1 - p0); return p0, loss, 1 - loss / L_PLAIN
p0n, ln, rn = score20(naive, 0.0); res["base"] = [p0n, ln, rn]; print(f"base   untuned: P0 {p0n:.4f}, loss {ln:.5f}, recovered {rn:.1%}")
if "tuned" in rec9:
    th = rec9["tuned"]; p0t, lt, rt = score20(th, 0.0)
    shifts = [(a - b) * JON for a, b in zip(th, naive)]
    res["T1"] = [p0t, lt, rt]; res["T1_lit"] = scored("T1", rt > rn and p0t >= 0.994, f"averaged tune: P0 {p0t:.4f}, loss {lt:.5f}, recovered {rt:.1%} (untuned {rn:.1%}); {rec9['tune_evals']} evals, objective {rec9['tune_obj'][0]:.5f} -> {rec9['tune_obj'][1]:.5f}")
    res["T2_lit"] = scored("T2", max(abs(s) for s in shifts) < 0.3, f"phase shifts {', '.join(f'{s:+.3f}' for s in shifts)} rad")
    say("T3", rec9["T3_obj_B4"] > L_PLAIN, f"KNOWN-BAD: 8-node objective on B4's holds = {rec9['T3_obj_B4']:.4f} vs plain loss {L_PLAIN:.4f} (must be worse)")
if "fold_best" in rec9:
    fb, pb = rec9["fold_best"]
    res["F1_lit"] = scored("F1", pb >= 0.999, f"best fold f = {fb:.3f}: P0 {pb:.5f} (untuned 0.9944)")
    res["F2_lit"] = scored("F2", 2 <= fb <= 12, f"best f {fb:.3f} in [2, 12]")
    if "fold_best_wide" in rec9:
        fb, pb = rec9["fold_best_wide"]
        res["F1b_lit"] = scored("F1b", pb >= 0.999 and fb < 59, f"wide scan peak f = {fb:.3f}: P0 {pb:.5f}")
        res["F2b_lit"] = scored("F2b", 1.25 <= fb <= 20, f"peak f {fb:.3f} vs the shortfall-angle estimate 5 (x4 band 1.25-20); total trim 3*f*dB = {3*fb*DB:.3f} rad vs 0.15")
    p0f, lf, rf = score20(naive, fb); res["F3"] = [p0f, lf, rf]
    res["F3_lit"] = scored("F3", rf >= 0.96, f"folded: P0 {p0f:.5f}, loss {lf:.5f}, recovered {rf:.1%}")
    pw = P(bb1f(naive, -fb)); res["F4"] = pw; say("F4", pw < p0n, f"KNOWN-BAD lengthen by f: P0 {pw:.4f} < untuned {p0n:.4f}")
say("instrument", abs(p0n - r8["B2"]) < 1e-9, f"f = 0 reproduces v0+8's untuned BB1 exactly ({p0n:.6f} vs {r8['B2']:.6f})")
old = json.load(open(R9)) if os.path.exists(R9) else {}; old.update(res); json.dump(old, open(R9, "w"), indent=1, default=float)
print("ALL CALLS v0+9 (instrument):", "PASS" if ok else "FAIL"); sys.exit(0 if ok else 1)
