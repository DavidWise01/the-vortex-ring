"""v0+15 · S1-S4: ramp shape at T_R 9, ε_off −16000 (exact 3-level). Fast: ≈ 5 s."""
import json, os, sys, time
import numpy as np
_here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, _here)
from floor import compare
V14 = open(os.path.join(_here, "run_calls_v14.py")).read()
exec(V14[:V14.index("ok = True; res = {}")])                   # build(eoff, tr), make(), vertex(), amp() from v0+14, unchanged
SHAPES = {"soft": ("(1 - np.sin(np.pi * xs / 2))", "(1 - np.sin(np.pi * np.clip(s, 0, TR) / (2 * TR)))"),
          "cosine": ("((1 + np.cos(np.pi * xs)) / 2)", "((1 + np.cos(np.pi * np.clip(s, 0, TR) / TR)) / 2)"),
          "linear": ("(1 - xs)", "(1 - np.clip(s, 0, TR) / TR)"),
          "gentle": ("((1 - np.sin(np.pi * xs / 2)) ** 1.5)", "((1 - np.sin(np.pi * np.clip(s, 0, TR) / (2 * TR))) ** 1.5)")}
_V8_orig = V8
def use_shape(name):
    global V8
    a, b = SHAPES[name]; src = _V8_orig.replace(SHAPES["soft"][0], a).replace(SHAPES["soft"][1], b)
    assert name == "soft" or (src != _V8_orig and a in src and b in src), "shape substitution failed"
    V8 = src
ok = True; res = {}
def say(tag, good, msg):
    global ok; ok &= bool(good); print(f"{tag} {'PASS' if good else 'FAIL'}  {msg}")
def scored(tag, lit, msg): print(f"{tag} SCORED {'LIT' if lit else 'DEAD'}  {msg}"); return bool(lit)
E, TRm = -16000.0, 9
for name in ("soft", "cosine", "linear"):
    use_shape(name); P, bs = make(E, TRm); v, pv = vertex(P); a = amp(P, v, E)
    res[name] = dict(fold=v, P=pv, amp=a); print(f"   {name:6}: fold {v:6.2f}  P(vertex) {pv:.6f}  ripple {a:.2e}")
use_shape("soft")
s_, c_, l_ = res["soft"], res["cosine"], res["linear"]
say("S0", abs(s_["P"] - 0.999728) < 2e-6 and abs(s_["fold"] - 13.09) < .02, f"instrument: soft landing reproduces v0+14 (P {s_['P']:.6f}, fold {s_['fold']:.2f})")
res["S1_lit"] = scored("S1", c_["amp"] < s_["amp"] / 2, f"cosine ripple {c_['amp']:.2e} vs soft {s_['amp']:.2e} (ratio {c_['amp']/s_['amp']:.2f})")
v = compare(s_["P"], c_["P"], s_["amp"], c_["amp"]); res["S2"] = v
res["S2_lit"] = scored("S2", v in ("TIE", "LIT"), f"cosine P {c_['P']:.6f} vs soft {s_['P']:.6f}, floor {s_['amp']+c_['amp']:.1e} → {v}")
res["S3_lit"] = scored("S3", abs(c_["fold"] - 13.09) <= 2, f"cosine fold {c_['fold']:.2f} vs 13.09")
say("S4", l_["amp"] > 2 * s_["amp"], f"KNOWN-BAD linear ramp: ripple {l_['amp']:.2e} must exceed {2*s_['amp']:.2e}")
use_shape("soft"); P, _ = make(E, 9 / np.sqrt(2)); v5, p5 = vertex(P); a5 = amp(P, v5, E); res["S5"] = dict(fold=v5, P=p5, amp=a5)
res["S5_lit"] = scored("S5", .5 <= a5 / c_["amp"] <= 2, f"soft landing at T_R 6.36: ripple {a5:.2e} vs cosine at 9 {c_['amp']:.2e} (ratio {a5/c_['amp']:.2f})")
use_shape("gentle"); P, _ = make(E, TRm); vg, pg = vertex(P); ag = amp(P, vg, E); res["gentle"] = dict(fold=vg, P=pg, amp=ag); use_shape("soft")
print(f"   gentle: fold {vg:6.2f}  P(vertex) {pg:.6f}  ripple {ag:.2e}")
res["S6_lit"] = scored("S6", ag < s_["amp"], f"gentle landing ripple {ag:.2e} vs soft {s_['amp']:.2e}")
v7 = compare(s_["P"], pg, s_["amp"], ag); res["S7"] = v7
res["S7_lit"] = scored("S7", v7 in ("TIE", "LIT"), f"gentle P {pg:.6f} vs soft {s_['P']:.6f}, floor {s_['amp']+ag:.1e} → {v7}")
fgp = os.path.join(_here, "..", "records", "results-v0p15-five-gentle.json")
if os.path.exists(fgp):
    fg = json.load(open(fgp)); res["G1_lit"] = scored("G1", abs(fg["vertex"] - vg) <= .3, f"five-level gentle fold {fg['vertex']:.3f} vs 3-level {vg:.3f}")
    g2 = compare(0.999728, fg["Pv"], 2.26e-6, ag); res["G2"] = g2
    res["G2_lit"] = scored("G2", g2 == "LIT", f"five-level gentle P {fg['Pv']:.6f} vs soft 0.999728, floor {2.26e-6+ag:.1e} → {g2}")
    res["G3_lit"] = scored("G3", fg["leak"] <= 2e-4, f"leak {fg['leak']:.1e} (soft landing: 4.8e-5)")
    if res["G1_lit"] and res["G2_lit"] and res["G3_lit"]: res["default"] = dict(eps_off=-16000, T_R=9, shape="gentle"); print("   DEFAULT → ε_off −16000, T_R 9, gentle landing g = (1 − sin(πx/2))^1.5")
json.dump(res, open(os.path.join(_here, "..", "records", "results-v0p15.json"), "w"), indent=1, default=float)
print("ALL CALLS v0+15 (instrument):", "PASS" if ok else "FAIL"); sys.exit(0 if ok else 1)
