"""v0+29: do the growing ripple amplitudes grow because of the STEP, or because their fit window's anchor (vertex rounded to 1e-3) moves?
Fits each amplitude twice: at the scorer's own anchor, and at a FIXED anchor (the 1x anchor, read from records/anchor-probe-v0p29-anchors.json).
Also v0+11 P4's peak with minimize_scalar xatol 1e-7 (100x under its default 1e-5). Writes /tmp/anchor_probe_R<refine>.json."""
import os, sys, json, numpy as np
from scipy.optimize import minimize_scalar
HERE = os.path.dirname(os.path.abspath(__file__)); R = os.environ.get("CUBIT_REFINE", "1")
sys.path.insert(0, HERE); _here = HERE
V15 = open(os.path.join(HERE, "run_calls_v15.py")).read(); exec(V15[:V15.index("\nok = True; res = {}")])   # make, vertex, amp, use_shape (v0+15)
E = -16000.0; AF = os.path.join(HERE, "..", "records", "anchor-probe-v0p29-anchors.json")
fixed = json.load(open(AF)) if os.path.exists(AF) else None
out = {"refine": R, "rows": {}}
for shape, tr in (("soft", 3), ("soft", 6), ("soft", 9), ("soft", 12), ("soft", 18), ("cosine", 9), ("gentle", 9)):
    use_shape(shape); P, _ = make(E, tr); v, pv = vertex(P); key = f"{shape}-{tr}"
    row = dict(vertex=v, P=pv, anchor=round(v, 3), amp_own=amp(P, v, E))
    if fixed: row["amp_fixed"] = amp(P, fixed[key], E)
    out["rows"][key] = row; print(key, {k: f"{x:.9g}" for k, x in row.items()})
use_shape("soft")
if not fixed and R == "1": json.dump({k: r["anchor"] for k, r in out["rows"].items()}, open(AF, "w"), indent=1)
V11 = open(os.path.join(HERE, "run_calls_v11.py")).read(); exec(V11[:V11.index("p0 = seq(0.0)")])
def peak_tight(xatol, **kw):
    ps = [seq(f, **kw) for f in np.arange(-10, 60.01, 1.0)]; f0 = -10 + int(np.argmax(ps))
    m = minimize_scalar(lambda f: -seq(f, **kw), bounds=(f0 - 1, f0 + 1), method="bounded", options={"xatol": xatol}); return float(m.x)
PROJ[0] = False; out["P4_default"] = peak()[0]; out["P4_tight"] = peak_tight(1e-7); PROJ[0] = True
print("P4", out["P4_default"], out["P4_tight"])
json.dump(out, open(f"/tmp/anchor_probe_R{R}.json", "w"), indent=1)
