"""v0+17b: MEASURE each fitted number's precision by perturbation instead of trusting a machine to show it.
The fit inputs (200 P values) are perturbed at the size of the last-bit differences seen across machines; the spread of the
fitted amplitude is that method's precision. Also: the fold shifted inside its own 1e-3 class, which moves the scan window."""
import os, sys, json, numpy as np
from scipy.optimize import curve_fit
HERE = os.path.dirname(os.path.abspath(__file__))
V16 = open(os.path.join(HERE, "run_calls_v16.py")).read()
exec(V16[:V16.index("\nok = True; res = {}")])
E = -16000.0
def fitA(fs, ps, f0, per):
    r = ps - np.polyval(np.polyfit(fs, ps, 2), fs)
    (A, Pp, ph), _ = curve_fit(lambda x, A, Pp, ph: A * np.sin(2 * np.pi * (x - f0) / Pp + ph), fs, r, p0=[r.std() * 1.4, per, 0], maxfev=20000)
    return abs(A)
out = {}; rng = np.random.default_rng(17); OUT29 = {}
for p in ("2", "3"):
    use_shape(add_power(float(p))); P, _ = make(E, 9); v, pv = vertex(P)
    per = np.pi / np.sqrt(E ** 2 + 8); fs = v + np.linspace(0, 6 * per, 200); ps = np.array([P(f) for f in fs]); A0 = fitA(fs, ps, v, per)
    row = {"A0": A0}
    for lvl in (1e-12, 1e-10, 1e-9):
        As = [fitA(fs, ps * (1 + lvl * rng.standard_normal(200)), v, per) for _ in range(30)]; row[f"rel_spread_noise_{lvl:.0e}"] = float(np.std(As) / A0)
    As = []
    for dv in (-1e-6, -1e-7, 1e-7, 1e-6):
        f2 = (v + dv) + np.linspace(0, 6 * per, 200); As.append(fitA(f2, np.array([P(f) for f in f2]), v + dv, per))
    row["rel_spread_window_1e-6"] = float(np.std(As) / A0)
    # v0+17b: the DEFINITIONAL spread: anchors anywhere inside the fold's own class (±5e-4) give different "amplitudes"
    Aw = []
    for k in range(-5, 6):
        f2 = (v + k * 1e-4) + np.linspace(0, 6 * per, 200); Aw.append(fitA(f2, np.array([P(f) for f in f2]), v + k * 1e-4, per))
    row["anchor_minmax_over_class"] = [float(min(Aw)), float(max(Aw))]; row["anchor_ratio"] = float(max(Aw) / min(Aw))
    # v0+29 Z2b: the same window test with shifts ten times Z2's, kept OUT of `row` so the v0+17b record is unchanged
    Ab = []
    for dv in (-1e-5, -1e-6, 1e-6, 1e-5):
        f2 = (v + dv) + np.linspace(0, 6 * per, 200); Ab.append(fitA(f2, np.array([P(f) for f in f2]), v + dv, per))
    OUT29[p] = float(np.std(Ab) / A0)
    out[p] = row; print(p, {k: (f"{x:.2e}" if not isinstance(x, list) else [f"{y:.2e}" for y in x]) for k, x in row.items()})
json.dump(out, open(os.path.join(HERE, "..", "records", "precision-probe-v0p17b.json"), "w"), indent=1)
def say(tag, good, msg):   # v0+26: the same "Z2 PASS  …" line, through a call the margin instrument can see
    print(f"{tag} {'PASS' if good else 'FAIL'}  {msg}"); return bool(good)
ok = say("Z2", all(out[p]["rel_spread_window_1e-6"] > 1e-3 for p in out), "KNOWN-BAD anchor shifted 1e-6: amplitude spread " + " / ".join(f"{out[p]['rel_spread_window_1e-6']:.1e}" for p in out))
ok29 = say("Z2b", all(OUT29[p] > 1e-3 for p in OUT29), "KNOWN-BAD anchor shifted 1e-5: amplitude spread " + " / ".join(f"{OUT29[p]:.1e}" for p in OUT29))   # v0+29: noise at every step
json.dump(OUT29, open(os.path.join(HERE, "..", "records", "precision-probe-v0p29.json"), "w"), indent=1)
sys.exit(0 if (ok and ok29) else 1)
