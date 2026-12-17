"""v0+16 · W1-W4: landing power p at ε_off −16000, T_R 9 (exact 3-level). Fast: ≈ 4 s."""
import json, os, sys
import numpy as np
_here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, _here)
V15 = open(os.path.join(_here, "run_calls_v15.py")).read()
exec(V15[:V15.index("\nok = True; res = {}")])                 # build(), make(), vertex(), amp(), SHAPES, use_shape() (v0+15, unchanged)
from floor import compare
def add_power(p):
    k = f"p{p}"; SHAPES[k] = (f"((1 - np.sin(np.pi * xs / 2)) ** {p})", f"((1 - np.sin(np.pi * np.clip(s, 0, TR) / (2 * TR))) ** {p})"); return k
ok = True; res = {}
def say(tag, good, msg):
    global ok; ok &= bool(good); print(f"{tag} {'PASS' if good else 'FAIL'}  {msg}")
def scored(tag, lit, msg): print(f"{tag} SCORED {'LIT' if lit else 'DEAD'}  {msg}"); return bool(lit)
E = -16000.0; rows = {}
for p in (0.5, 1, 1.5, 2, 3, 4):
    use_shape(add_power(p)); P, _ = make(E, 9); v, pv = vertex(P); a = amp(P, v, E); rows[p] = dict(fold=v, P=pv, amp=a)
    print(f"   p {p:>3}: fold {v:6.2f}  P(vertex) {pv:.6f}  ripple {a:.2e}")
use_shape("soft"); res["powers"] = {str(k): v for k, v in rows.items()}
say("W0", abs(rows[1.5]["P"] - 0.999806) < 2e-6 and abs(rows[1]["P"] - 0.999728) < 2e-6, "instrument: p = 1 and 1.5 reproduce v0+14/v0+15")
seq = [rows[p]["amp"] for p in (1.5, 2, 3, 4)]
res["W1_lit"] = scored("W1", all(b < a or (a < 1e-8 and b < 1e-8) for a, b in zip(seq, seq[1:])), "ripple p 1.5 → 4: " + " → ".join(f"{x:.1e}" for x in seq))
best = 1.5; chain = []
for p in (2, 3, 4):
    c = compare(rows[best]["P"], rows[p]["P"], rows[best]["amp"], rows[p]["amp"]); chain.append(c)
    if c == "LIT": best = p
from floor import carry_pick; best = carry_pick(best, chain)   # v0+27: the pick carries the comparisons that made it
res["best_p"] = best
res["W2_lit"] = scored("W2", best in (1.5, 2), f"best p by the tie rule: {best} (P: " + ", ".join(f"p{p} {rows[p]['P']:.6f}" for p in (1.5, 2, 3, 4)) + ")")
res["W3_lit"] = scored("W3", rows[4]["fold"] > rows[1.5]["fold"], f"fold p 4 {rows[4]['fold']:.2f} vs p 1.5 {rows[1.5]['fold']:.2f}")
say("W4", rows[0.5]["amp"] > rows[1]["amp"], f"KNOWN-BAD p 0.5: ripple {rows[0.5]['amp']:.2e} must exceed the soft landing's {rows[1]['amp']:.2e}")
f2p = os.path.join(_here, "..", "records", "results-v0p16-five.json")
if os.path.exists(f2p):
    f2 = json.load(open(f2p)); pb = f2["p"]
    res["X1_lit"] = scored("X1", abs(f2["vertex"] - rows[pb]["fold"]) <= .3, f"five-level p {pb} fold {f2['vertex']:.3f} vs 3-level {rows[pb]['fold']:.3f}")
    x2 = compare(0.999806, f2["Pv"], rows[1.5]["amp"], rows[pb]["amp"]); res["X2"] = x2
    res["X2_lit"] = scored("X2", x2 == "LIT", f"five-level p {pb} P {f2['Pv']:.6f} vs default 0.999806 → {x2}")
    res["X3_lit"] = scored("X3", f2["leak"] <= 2e-4, f"leak {f2['leak']:.1e}")
    if res["X1_lit"] and res["X2_lit"] and res["X3_lit"]: res["default"] = dict(eps_off=-16000, T_R=9, p=pb); print(f"   DEFAULT → p {pb}")
json.dump(res, open(os.path.join(_here, "..", "records", "results-v0p16.json"), "w"), indent=1, default=float)
print("ALL CALLS v0+16 (instrument):", "PASS" if ok else "FAIL"); sys.exit(0 if ok else 1)
