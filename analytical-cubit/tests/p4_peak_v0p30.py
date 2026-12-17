"""v0+30: why does v0+11 P4's peak position wander with the step? Records, at one CUBIT_REFINE: Brent's peak (default xatol and 1e-7),
and P on 21 points at a STATED window 25.3654 … 25.4654 (no moving anchor), for a parabola fit (height, curvature, position) and for
the error-slope rule. Writes /tmp/p4_R<refine>.json."""
import os, sys, json, numpy as np
from scipy.optimize import minimize_scalar
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); R = os.environ.get("CUBIT_REFINE", "1")
V11 = open(os.path.join(HERE, "run_calls_v11.py")).read(); __file__ = os.path.join(HERE, "run_calls_v11.py"); exec(V11[:V11.index("p0 = seq(0.0)")])
PROJ[0] = False
fs = 25.4154 + np.linspace(-0.05, 0.05, 21); ps = [seq(float(f)) for f in fs]
m = minimize_scalar(lambda f: -seq(f), bounds=(24.4154, 26.4154), method="bounded", options={"xatol": 1e-7})
out = dict(refine=R, brent_default=peak()[0], brent_tight=float(m.x), fs=fs.tolist(), ps=ps)
json.dump(out, open(f"/tmp/p4_R{R}.json", "w")); print(R, out["brent_default"], out["brent_tight"])
