"""v0+30 · A1s A4s A6s S1s S5s S6s: v0+14 A1 A4 A6 and v0+15 S1 S5 S6 re-scored with every ripple-amplitude window started at a STATED
point instead of round(vertex, 3) recomputed each run (v0+29: the rounded anchor jumps when the vertex crosses a 1e-3 edge, and the
amplitude jumps with it). The points below are the 1x vertices rounded to 1e-3, written down once. v0+14 and v0+15 are unchanged."""
import json, os, sys
import numpy as np
_here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, _here)
from floor import compare
V15 = open(os.path.join(_here, "run_calls_v15.py")).read()
exec(V15[:V15.index("\nok = True; res = {}")])                 # make(), vertex(), amp(), use_shape() (v0+15, unchanged)
STATED = {"soft-3": 28.205, "soft-6": 12.148, "soft-9": 13.089, "soft-12": 14.426, "soft-18": 16.305,
          "cosine-9": 15.685, "gentle-9": 11.977, "soft-6.36": 12.508}
ok = True; res = {}
def say(tag, good, msg):
    global ok; ok &= bool(good); print(f"{tag} {'PASS' if good else 'FAIL'}  {msg}")
def scored(tag, lit, msg): print(f"{tag} SCORED {'LIT' if lit else 'DEAD'}  {msg}"); return bool(lit)
E = -16000.0; a = {}; v = {}
for key in STATED:
    shape, tr = key.split("-"); use_shape(shape); P, _ = make(E, 9 / np.sqrt(2) if tr == "6.36" else float(tr))
    v[key] = vertex(P)[0]; a[key] = amp(P, STATED[key], E)
    if key == "soft-6": A16 = amp(P, 12.15, E)                 # v0+14's floor amplitude at its own stated point (unchanged)
    print(f"   {key:9}: window at {STATED[key]:.3f} (vertex now {v[key]:.4f})  ripple {a[key]:.3e}")
use_shape("soft"); res.update(amp=a, vertex=v)
sl = float(np.polyfit(np.log([6, 9, 12, 18]), np.log([a[f"soft-{t}"] for t in (6, 9, 12, 18)]), 1)[0]); res["A1s"] = sl
res["A1s_lit"] = scored("A1s", -2.5 <= sl <= -1.5, f"log-log slope of the ripple, T_R 6 → 18, stated windows: {sl:.2f} (called T_R⁻²)")
say("A4s", a["soft-3"] > 2 * a["soft-6"], f"KNOWN-BAD T_R 3, stated window: amplitude {a['soft-3']:.2e} must exceed {2*a['soft-6']:.2e}")
f9 = json.load(open(os.path.join(_here, "..", "records", "results-v0p14-five9.json")))
a6 = compare(0.999673, f9["Pv"], A16, a["soft-9"]); res["A6s"] = a6
res["A6s_lit"] = scored("A6s", a6 == "LIT", f"five-level P at the vertex {f9['Pv']:.6f} vs T_R 6 0.999673, floor {A16+a['soft-9']:.1e} → {a6}")
res["S1s_lit"] = scored("S1s", a["cosine-9"] < a["soft-9"] / 2, f"cosine ripple {a['cosine-9']:.2e} vs soft {a['soft-9']:.2e}, stated windows (ratio {a['cosine-9']/a['soft-9']:.2f})")
r5 = a["soft-6.36"] / a["cosine-9"]; res["S5s_lit"] = scored("S5s", .5 <= r5 <= 2, f"soft at T_R 6.36 {a['soft-6.36']:.2e} vs cosine at 9 {a['cosine-9']:.2e}, stated windows (ratio {r5:.2f})")
res["S6s_lit"] = scored("S6s", a["gentle-9"] < a["soft-9"], f"gentle ripple {a['gentle-9']:.2e} vs soft {a['soft-9']:.2e}, stated windows")
json.dump(res, open(os.path.join(_here, "..", "records", "results-v0p30.json"), "w"), indent=1)
sys.exit(0 if ok else 1)
