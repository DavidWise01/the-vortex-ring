"""v0+21 Rec 1: the operating point rebuilt at a converged ramp step; tie rule on converged envelopes; step-halving accuracy check."""
import os, sys, json, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
V20 = open(os.path.join(HERE, "run_calls_v20.py")).read()
exec(V20[:V20.index("use_shape(add_power(PW))")])                 # make_n (ramp step as a parameter), line(), framework
ok = True; res = {}
def scored(tag, lit, msg): print(f"{tag} SCORED {'LIT' if lit else 'DEAD'}  {msg}"); return bool(lit)
def say(tag, good, msg):
    global ok; ok &= bool(good); print(f"{tag} {'PASS' if good else 'FAIL'}  {msg}")
E = -16000.0; NC = 8000   # second round: the first step whose halving moves the p 3 fold by ≤ 1e-3 (C8)
def envelope(P, C):
    fs = np.linspace(C - 1e-3, C + 1e-3, 2000); ps = np.array([P(f) for f in fs]); r = ps - np.polyval(np.polyfit(fs - C, ps, 2), fs - C)
    return float(np.max(np.abs(r)))
OLD = json.load(open(os.path.join(HERE, "..", "records", "results-v0p18.json")))["rows"]
rows = {}
for name in ("p1.5", "p2", "p3", "p4", "d3hann"):
    use_shape(add_power(float(name[1:])) if name[0] == "p" else name); P = make_n(E, NC); v, pv = vertex(P); env = envelope(P, round(v, 3))
    rows[name] = dict(fold=v, P=pv, envelope=env, fold_1000=OLD[name]["fold"], env_1000=OLD[name]["envelope"])
    print(f"   {name:7s} fold {v:7.3f} (nper 1000: {OLD[name]['fold']:7.3f})  P {pv:.6f}  envelope {env:.2e} (nper 1000: {OLD[name]['envelope']:.2e}, ×{env/OLD[name]['envelope']:.2f})", flush=True)
res["rows"] = rows; R = rows
def tie(a, b):
    dP = R[a]["P"] - R[b]["P"]; fl = R[a]["envelope"] + R[b]["envelope"]; v = "LIT" if dP > fl else ("DEAD" if -dP > fl else "TIE")
    print(f"   tie rule: {a} vs {b}: ΔP {dP:.2e} vs margin {fl:.2e} → {v}")
    from floor import TieVerdict; return TieVerdict(v, dP, fl, (R[a]["envelope"], R[b]["envelope"]))   # v0+26: carries ΔP and the floor
t = {b: tie("p3", b) for b in ("p1.5", "p2", "d3hann", "p4")}; res["ties"] = t
res["C1"] = scored("C1", all(t[b] == "LIT" for b in ("p1.5", "p2", "d3hann")), "p 3 over p 1.5 / p 2 / Hann: " + " · ".join(t[b] for b in ("p1.5", "p2", "d3hann")))
res["C2"] = scored("C2", t["p4"] == "TIE", f"p 3 vs p 4: {t['p4']}")
o = R["p2"]["envelope"] < R["p1.5"]["envelope"] < R["d3hann"]["envelope"] < R["p3"]["envelope"] < R["p4"]["envelope"]
res["C3"] = scored("C3", o, "converged envelopes: " + " < ".join(f"{k} {R[k]['envelope']:.1e}" for k in sorted(R, key=lambda k: R[k]["envelope"])))
res["C4"] = scored("C4", all(abs(R[k]["fold"] - R[k]["fold_1000"]) > .01 for k in R), "fold moves: " + " · ".join(f"{k} {R[k]['fold']-R[k]['fold_1000']:+.3f}" for k in R))
res["C9"] = scored("C9", [t[b] for b in ("p1.5", "p2", "d3hann", "p4")] == ["LIT", "LIT", "LIT", "TIE"], "verdicts at nper 8000: " + " · ".join(t[b] for b in ("p1.5", "p2", "d3hann", "p4")))
res["C10"] = scored("C10", abs(R["p4"]["fold"] - 8.813) <= .1, f"p 4 fold at nper 8000: {R['p4']['fold']:.3f} (nper 4000: 8.813)")
res["C5"] = scored("C5", all(.3 <= R[k]["envelope"] / R[k]["env_1000"] <= .8 for k in R), "envelope converged / nper 1000: " + " · ".join(f"{k} {R[k]['envelope']/R[k]['env_1000']:.2f}" for k in R))
use_shape(add_power(3.0))
def fold_at(n): return vertex(make_n(E, n))[0]
f8, f16 = R["p3"]["fold"], fold_at(16000); f1, f2 = fold_at(1000), fold_at(2000)
res["accuracy"] = dict(f8000=f8, f16000=f16, f1000=f1, f2000=f2)
res["C8"] = scored("C8", abs(f16 - f8) <= 1e-3, f"nper 8000 → 16000 moves the p 3 fold by {abs(f16-f8):.1e}")
say("C11", abs(f16 - f8) <= 1e-3, f"ACCURACY (the gate's check from v0+21 on): halving the step nper 8000 → 16000 moves the p 3 fold by {abs(f16-f8):.1e} (≤ 1e-3)")
say("C7", abs(f2 - f1) > 1e-3, f"KNOWN-BAD the old step nper 1000 → 2000 moves the fold by {abs(f2-f1):.1e} (must exceed 1e-3)")
json.dump(res, open(os.path.join(HERE, "..", "records", "results-v0p21.json"), "w"), indent=1)
print("ALL CALLS v0+21 (instrument):", "PASS" if ok else "FAIL"); sys.exit(0 if ok else 1)
