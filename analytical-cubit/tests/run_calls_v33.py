"""v0+33 · S1x: v0+5 S1 (the spin-orbit leak slope, called 2.0 ± 0.2 for designs A and C) recomputed with the state and the step
propagator in long double (CUBIT_LD=1, set here before sim/dot5.py is imported). v0+31 and v0+32: in double, one-way round-off grows
∝ N and is 42× the step error at 32× for this verdict; in long double the value converges at order 2. v0+5 is unchanged."""
import json, os, sys
os.environ["CUBIT_LD"] = "1"
import numpy as np
_here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, _here)
V5 = open(os.path.join(_here, "run_calls_v5.py")).read()
exec(V5[:V5.index("# S1")])                                     # swap_leak(), ramp_u(), HOLD, constants (v0+5, unchanged)
assert d._LD, "S1x must run in long double"
ok = True; res = {}
sos = [0.003, 0.01, 0.03, 0.1]; slopes = {}; tab = {}
for des in "AC":
    L = [float(swap_leak(des, 0.0, s)[0]) for s in sos]; tab[des] = L
    slopes[des] = float(np.polyfit(np.log(sos), np.log(L), 1)[0])
res["S1x"] = {"so": sos, "leak": tab, "slope": slopes}
print("   long double: Bz 0 leak vs t_so: " + "; ".join(f"{k}: " + ", ".join(f"{v:.1e}" for v in tab[k]) + f" (slope {slopes[k]:.6f})" for k in "AC"))
res["S1x_lit"] = scored("S1x", all(abs(s - 2) <= 0.2 for s in slopes.values()), f"long double: slopes A {slopes['A']:.2f}, C {slopes['C']:.2f} (call 2.0 +/- 0.2)")
json.dump(res, open(os.path.join(_here, "..", "records", "results-v0p33.json"), "w"), indent=1)
sys.exit(0 if ok else 1)
