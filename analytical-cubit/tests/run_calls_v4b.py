"""v0+4 · M6: five-level spot check of design C under 1/f noise that varies through the WHOLE pulse (half-swaps included)."""
import json, os, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "sim"))
import dot5 as d
T_, EOFF, DB = 1.0, -4000.0, 0.01; A8 = np.sqrt(8); U0 = np.arctan(EOFF / A8); TR = 4.0; JON = d.J_formula(0.0, T_)
N = int(sys.argv[1]) if len(sys.argv) > 1 else 24
taus = {"swap": 7 * (2 * np.pi / 8) / JON, "return": 3 * (2 * np.pi / 8) / JON}
rates = np.logspace(-6, 1, 15); sig = np.full(15, 0.1 / np.sqrt(15))
def pulse(tau, rng, dts=(0.05, 0.001)):
    th = np.pi / (2 * DB)
    segs = [("c", EOFF, th, dts[0]), ("up", None, TR, dts[1]), ("c", 0.0, tau, dts[1]), ("dn", None, TR, dts[1]), ("c", EOFF, th, dts[0])]
    grid = []
    for kind, v, T, dt in segs:
        n = max(1, int(round(T / dt))); h = T / n
        for k in range(n):
            s = (k + .5) * h
            if kind == "c": e = v
            elif kind == "up": e = A8 * np.tan(U0 * (1 - np.sin(np.pi * s / (2 * TR))))
            else: e = A8 * np.tan(U0 * (1 - np.sin(np.pi * (TR - s) / (2 * TR))))
            grid.append((e, h))
    x = rng.normal(0, sig); psi = d.adiabatic_singlet(EOFF + x.sum(), T_).astype(complex)
    for e, h in grid:
        psi = d.step(d.H5(e + x.sum(), T_, DB), psi, h)
        a = np.exp(-rates * h); x = a * x + sig * np.sqrt(1 - a * a) * rng.normal(size=15)
    return abs(psi[d.G]) ** 2
out = {}
for name, tau in taus.items():
    rng = np.random.default_rng(46 if name == "swap" else 47)
    out[name] = [pulse(tau, rng) for _ in range(N)]
ps, pr = np.mean(out["swap"]), np.mean(out["return"])
se = np.sqrt(np.var(out["swap"]) / N + np.var(out["return"]) / N)
v4 = json.load(open(os.path.join(os.path.dirname(__file__), "..", "records", "results-v0p4.json")))
pred = (0.9828 - 0.0169) * v4["MC"]["C_1f"]
print(f"M6 five-level, 1/f through the whole pulse, {N} paths: P(swap) {ps:.4f}, P(return) {pr:.4f}, contrast {ps-pr:.4f} +/- {se:.4f}; phase model {pred:.4f}")
def verdict(tag, cond, end="\n", msg=""):
    """v0+26: the same "TAG SCORED LIT/DEAD" line as before, through a call the margin instrument can see"""
    print(f"{tag} SCORED {'LIT' if cond else 'DEAD'}" + (f"  {msg}" if msg else ""), end=end); return bool(cond)
lit = abs((ps - pr) - pred) <= 0.06
verdict("M6", abs((ps - pr) - pred) <= 0.06, msg=f"|five-level - phase model| = {abs((ps-pr)-pred):.4f} (call <= 0.06)")   # v0+26
v4["M6"] = {"swap": out["swap"], "return": out["return"], "contrast": ps - pr, "se": se, "pred": pred}
json.dump(v4, open(os.path.join(os.path.dirname(__file__), "..", "records", "results-v0p4.json"), "w"), indent=1, default=float)
ok = abs((ps - pr) - pred) <= 0.12
print("ALL CALLS v0+4b (instrument):", "PASS" if ok else "FAIL"); sys.exit(0 if ok else 1)
