"""v0+31 · P1p P2p P3p P4p: v0+11 P1–P4 re-scored with each peak position read as the vertex of a parabola fitted to 21 points on a
STATED window (centre ± 0.05), not by Brent's search. v0+30: near a peak of curvature c, values within machine epsilon are
indistinguishable over a width √(ε/c), so a search that compares values wanders there; a fit across the window does not. v0+11 is unchanged."""
import json, os, sys
import numpy as np
_here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, _here)
V11 = open(os.path.join(_here, "run_calls_v11.py")).read()
exec(V11[:V11.index("p0 = seq(0.0)")])                         # seq(), PROJ, HUM, FB, r8, r9, r10 (v0+11, unchanged)
STATED = {"both": 25.3094, "hum": 19.1286, "push": 6.3906, "plain": 25.4154}
ok = True; res = {}
def say(tag, good, msg):
    global ok; ok &= bool(good); print(f"{tag} {'PASS' if good else 'FAIL'}  {msg}")
def scored(tag, lit, msg): print(f"{tag} SCORED {'LIT' if lit else 'DEAD'}  {msg}"); return bool(lit)
def ppeak(name, **kw):
    x = np.linspace(-0.05, 0.05, 21); y = np.array([seq(STATED[name] + float(u), **kw) for u in x])
    c2, c1, c0 = np.polyfit(x, y, 2); r = y - np.polyval([c2, c1, c0], x)
    out = dict(pos=STATED[name] - c1 / (2 * c2), height=c0 - c1 ** 2 / (4 * c2), curvature=-c2, resid=float(r.std()), depth=float(-c2 * 0.05 ** 2))
    print(f"   {name:5}: window {STATED[name]:.4f} ± 0.05  vertex {out['pos']:.9f}  curvature {out['curvature']:.3e}  resid {out['resid']:.1e} (depth {out['depth']:.1e})")
    return out
both = ppeak("both"); hum = ppeak("hum", dpulse=0.0); HUM[0] = False; push = ppeak("push"); HUM[0] = True
PROJ[0] = False; plain = ppeak("plain"); PROJ[0] = True
res.update(both=both, hum=hum, push=push, plain=plain)
b, h, p, q = both["pos"], hum["pos"], push["pos"], plain["pos"]
res["P1p_lit"] = scored("P1p", abs(b - FB) <= .05 * FB, f"projected peak f = {b:.4f} (parabola) vs five-level {FB:.2f}")
res["P2p_lit"] = scored("P2p", abs(h + p - b) <= .05 * b, f"shares: hum {h:.4f} + push {p:.4f} = {h+p:.4f} vs both {b:.4f} (parabola)")
res["P3p_lit"] = scored("P3p", p < 6.50 and abs(h - 19.13) <= .5, f"push share {p:.4f} (plain 6.50), hum share {h:.4f} (plain 19.13), parabola")
say("P4p", abs(q - 25.42) <= .05 and abs(q - FB) > 2, f"KNOWN-BAD α = 1: parabola peak {q:.4f} (plain 2x2 25.42), misses {FB:.2f} by {abs(q-FB):.2f}")
json.dump(res, open(os.path.join(_here, "..", "records", "results-v0p31.json"), "w"), indent=1)
sys.exit(0 if ok else 1)
