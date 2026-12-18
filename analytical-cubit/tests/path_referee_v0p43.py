"""v0+43: the 40-digit check along v0+5 S1's own path (design A, t_so 0.003, Bz 0, the smallest leak), at 1×.
Pass 1 counts the dot5 steps (N). Pass 2 reruns the path in double and, at 300 evenly spaced steps, re-does that step from the same input
at 40 digits (tests/referee_v0p42.ref): e_i = double − 40-digit. Pass 3 reruns the path with the long-double propagator: the total error
E = ψ_double − ψ_LD at the end (long double is ~180× closer per step, v0+42). Reports:
  coherence = |E| ÷ (N · mean|e_i|)   (1 = every step's error adds fully in line; ~1/√N = they add like coin flips)
  blind     = median over the samples of |e_i| on the leak components R, B ÷ what the relative nudge puts there, ε(1+‖H‖Δt)·|ψ_RB|
--self-test: a planted error of 1e-10 on one sampled step must show as a per-step error ≥ 1e5 units on that step."""
import os, sys, json, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "sim")); sys.path.insert(0, HERE)
V5 = open(os.path.join(HERE, "run_calls_v5.py")).read(); __file__ = os.path.join(HERE, "run_calls_v5.py")
exec(V5[:V5.index("# S1")])
from referee_v0p42 import ref
EPS = np.finfo(float).eps; orig = d.step; RB = [d.R, d.B]
def run(rec=None, plant=None):
    n = [0]
    def st(H, psi, dt):
        out = orig(H, psi, dt)
        if plant is not None and n[0] == plant: out = out + 1e-10
        if rec is not None and n[0] in rec: rec[n[0]] = (np.array(H), np.array(psi), dt, np.array(out))
        n[0] += 1; return out
    d.step = st
    leak, _ = swap_leak("A", 0.0, 0.003); d.step = orig
    return n[0], leak
def final_state(ld):
    box = {}
    def st(H, psi, dt):
        out = orig(H, psi, dt); box["psi"] = out; return out
    d.step = st; d._LD = ld; swap_leak("A", 0.0, 0.003); d.step = orig; d._LD = False
    return np.asarray(box["psi"], dtype=complex)
if __name__ == "__main__":
    N, leak = run(); idx = sorted(set(int(i) for i in np.linspace(0, N - 1, 300)))
    plant = idx[150] if "--self-test" in sys.argv else None
    rec = {i: None for i in idx}; run(rec, plant)
    rows = []
    for i in idx:
        H, psi, dt, out = rec[i]; r = ref(H, psi, dt); e = out - r
        unit = EPS * (1 + float(np.max(np.sum(np.abs(H), axis=1))) * abs(dt))
        rows.append(dict(i=i, e=float(np.linalg.norm(e)), eRB=float(np.linalg.norm(e[RB])), unit=unit, aRB=float(np.linalg.norm(out[RB]))))
    if plant is not None:
        r = next(x for x in rows if x["i"] == plant); ok = r["e"] / r["unit"] >= 1e5
        print("PATH REFEREE SELF-TEST:", "PASS" if ok else "FAIL", "(planted 1e-10 on step %d reads %.3g units, must be ≥ 1e5)" % (plant, r["e"] / r["unit"])); sys.exit(0 if ok else 1)
    E = final_state(False) - final_state(True)
    me = float(np.mean([x["e"] for x in rows])); coh = float(np.linalg.norm(E)) / (N * me)
    blind = float(np.median([x["eRB"] / (x["unit"] * x["aRB"]) for x in rows if x["aRB"] > 0]))
    out = dict(N=N, leak=leak, samples=len(rows), mean_e=me, mean_e_units=float(np.mean([x["e"] / x["unit"] for x in rows])),
               E=float(np.linalg.norm(E)), E_RB=float(np.linalg.norm(E[RB])), coherence=coh, random_level=1 / np.sqrt(N), blind=blind,
               aRB_end=float(np.linalg.norm(final_state(False)[RB])))
    json.dump(dict(summary=out, rows=rows), open(sys.argv[-1] if sys.argv[-1].endswith(".json") else "/tmp/path43.json", "w"))
    print(json.dumps(out))
