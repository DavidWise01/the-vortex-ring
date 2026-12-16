"""v0+17 · K1-K5: sweep-rate schedules (ε̇ ∝ Δ², Δ³, Δ³·window) at ε_off −16000, T_R 9 (exact 3-level). Fast: ≈ 3 s.
In u = arctan(ε/√8): Δ = √8·sec u, so dε/Δ² ∝ du (u linear in time) and dε/Δ³ ∝ cos u du (sin u linear in the adiabatic work G)."""
import json, os, sys
import numpy as np
_here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, _here)
V16 = open(os.path.join(_here, "run_calls_v16.py")).read()
exec(V16[:V16.index("\nok = True; res = {}")])                 # v0+15/16 shape framework, unchanged
from floor import compare
def sched(name, G_xs, G_s):
    """g = u/U0 with sin u = sin U0 · (1 − G): the Δ³ family; G_* are G(x) as text in xs and in s"""
    SHAPES[name] = (f"(np.arcsin(np.sin(U0) * (1 - ({G_xs}))) / U0)", f"(np.arcsin(np.sin(U0) * (1 - ({G_s}))) / U0)")
XS, XT = "xs", "(np.clip(s, 0, TR) / TR)"
SHAPES["d2"] = (f"(1 - {XS})", f"(1 - {XT})")                                                          # u linear: ε̇ ∝ Δ²
sched("d3", XS, XT)                                                                                   # ε̇ ∝ Δ³
sched("d3hann", f"({XS} - np.sin(2 * np.pi * {XS}) / (2 * np.pi))", f"({XT} - np.sin(2 * np.pi * {XT}) / (2 * np.pi))")
sched("d3inv", f"({XS} + np.sin(2 * np.pi * {XS}) / (2 * np.pi))", f"({XT} + np.sin(2 * np.pi * {XT}) / (2 * np.pi))")
ok = True; res = {}
def say(tag, good, msg):
    global ok; ok &= bool(good); print(f"{tag} {'PASS' if good else 'FAIL'}  {msg}")
def scored(tag, lit, msg): print(f"{tag} SCORED {'LIT' if lit else 'DEAD'}  {msg}"); return bool(lit)
E = -16000.0; rows = {}
for name in ("d2", "d3", "d3hann", "d3inv"):
    use_shape(name); P, _ = make(E, 9); v, pv = vertex(P); a = amp(P, v, E); rows[name] = dict(fold=v, P=pv, amp=a)
    print(f"   {name:7}: fold {v:6.2f}  P(vertex) {pv:.6f}  ripple {a:.2e}")
use_shape("soft"); res["schedules"] = rows
r16 = json.load(open(os.path.join(_here, "..", "records", "results-v0p16.json")))["powers"]
lin, p2, p3 = json.load(open(os.path.join(_here, "..", "records", "results-v0p15.json")))["linear"], r16["2"], r16["3"]
d2, d3, dh, di = rows["d2"], rows["d3"], rows["d3hann"], rows["d3inv"]
res["K1_lit"] = scored("K1", abs(d2["fold"] - lin["fold"]) <= 1e-3 and abs(d2["amp"] / lin["amp"] - 1) <= 1e-3, f"Δ² schedule: fold {d2['fold']:.4f} vs linear {lin['fold']:.4f}; ripple {d2['amp']:.4e} vs {lin['amp']:.4e}")
res["K2_lit"] = scored("K2", p2["amp"] < d3["amp"] < d2["amp"], f"Δ³: ripple {d3['amp']:.2e} (Δ² {d2['amp']:.2e}, p 2 {p2['amp']:.1e})")
res["K3_lit"] = scored("K3", dh["amp"] < p2["amp"], f"Δ³·Hann: ripple {dh['amp']:.2e} vs p 2 {p2['amp']:.1e}")
k4 = compare(p3["P"], dh["P"], p3["amp"], dh["amp"]); res["K4"] = k4
res["K4_lit"] = scored("K4", k4 in ("TIE", "LIT"), f"Δ³·Hann P {dh['P']:.6f} vs p 3 {p3['P']:.6f}, floor {p3['amp']+dh['amp']:.1e} → {k4}")
say("K5", di["amp"] > 10 * p2["amp"], f"KNOWN-BAD inverted window: ripple {di['amp']:.2e} must exceed {10*p2['amp']:.1e}")
json.dump(res, open(os.path.join(_here, "..", "records", "results-v0p17.json"), "w"), indent=1, default=float)
print("ALL CALLS v0+17 (instrument):", "PASS" if ok else "FAIL"); sys.exit(0 if ok else 1)
