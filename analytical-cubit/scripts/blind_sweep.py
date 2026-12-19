#!/usr/bin/env python3
"""v0+43: why the simulator misses v0+5 S1: the relative nudge is blind to small components.
Records (records/blind-v0p43.json):
  path     the 40-digit check along S1's own path (tests/path_referee_v0p43.py, design A, t_so 0.003, 1×): per-step error in units,
           coherence |E| ÷ (N·mean|e|) against the coin-flip level 1/√N, and the blindness factor (real per-step error on the leak
           components ÷ what the relative nudge puts there)
  sweep    S1 alone at 1, 2, 4, 8, 16, 32× (tests/s1_only_v0p43.py): real drift |double − long double| and the drift of each simulator mode
           (rel_full = δ(1+‖H‖Δt)·x per element, rel_floor = δ·x, abs_full = δ(1+‖H‖Δt)·‖x‖, abs_floor = δ·‖x‖), each with its
           growth exponent p (drift ∝ refine^p) and real ÷ simulated at 32×
  loo      leave-one-out k on the six law cases (v0+41 record): which held-out case the k fitted on the other five misses
  mode_policy.py's printout is unchanged; this record is read beside it.
  blind_sweep.py --build      (reads /tmp/path43.json, /tmp/s43_sweepA.jsonl, /tmp/s43_sweepB.jsonl; run once)
  blind_sweep.py              print (gate line 4aw)
  blind_sweep.py --self-test  KB: (1) on x = (1, 1e-4) the relative nudge puts 1e-4 of the normwise one's error on the small element;
                              (2) the exponent fitter returns p = 1 ± 0.02 on an exactly linear sweep and p = 0.5 ± 0.02 on a √N one"""
import os, sys, json, math
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); REC = os.path.join(ROOT, "records"); OUT = os.path.join(REC, "blind-v0p43.json")
RS = [1, 2, 4, 8, 16, 32]; MODES = ["rel_full_fixed", "rel_full_random", "rel_floor_fixed", "abs_floor_fixed", "abs_full_fixed"]
def fit_p(rs, ys):
    xs = [math.log(r) for r in rs]; ls = [math.log(y) for y in ys]; mx = sum(xs) / len(xs); my = sum(ls) / len(ls)
    return sum((a - mx) * (b - my) for a, b in zip(xs, ls)) / sum((a - mx) ** 2 for a in xs)
def law_cases(): return [e for e in json.load(open(os.path.join(REC, "sign-modes-v0p41.json")))["law"] if e.get("fixed")]
def loo_of(L):
    """v0+46: leave-one-out, moved out of --build so the gate can recompute it from the committed record"""
    loo = {}
    for mode in ("fixed", "random"):
        res = []
        for h in L:
            need = max(e["D_meas"] / e[mode] for e in L if e is not h); k = next((k for k in (1, 10, 100, 1000, 10**4) if k >= need), None)
            res.append(dict(case=f"{h['scorer'].replace('run_calls_', '')} {h['tag']}", k=k, covered=bool(k and k * h[mode] >= h["D_meas"])))
        loo[mode] = res
    return loo
if __name__ == "__main__":
    if "--self-test" in sys.argv:
        x = [1.0, 1e-4]; dl = 1e-6; rel = abs(x[1] * dl); nrm = dl * math.hypot(*x); t1 = abs(rel / nrm - 1e-4) < 1e-8
        p1 = fit_p(RS, [3e-10 * r for r in RS]); p2 = fit_p(RS, [3e-10 * math.sqrt(r) for r in RS]); t2 = abs(p1 - 1) < .02 and abs(p2 - .5) < .02
        t3 = loo_of(law_cases()) == json.load(open(OUT))["loo"]   # v0+46: the build's leave-one-out, recomputed from the committed record
        ok = t1 and t2 and t3
        print("BLIND SWEEP SELF-TEST:", "PASS (relative nudge on the 1e-4 element = 1e-4 of the normwise one; fitter p 1.00 and 0.50; leave-one-out recomputed equals the record)" if ok else f"FAIL ({t1} {p1:.3f} {p2:.3f} loo {t3})"); sys.exit(0 if ok else 1)
    if "--build" in sys.argv:
        P = json.load(open("/tmp/path43.json"))["summary"]
        rows = [json.loads(l) for f in ("/tmp/s43_sweepA.jsonl", "/tmp/s43_sweepB.jsonl") for l in open(f)]
        op = {(r["tag"], int(r["R"])): r["operand"] for r in rows}
        real = [abs(op[("base", R)] - op[("ld", R)]) for R in RS]
        sw = dict(R=RS, real=real, p_real=fit_p(RS, real), modes={})
        for m in MODES:
            dd = [abs(op[(m, R)] - op[("base", R)]) for R in RS]
            sw["modes"][m] = dict(drift=dd, p=fit_p(RS, dd), ratio32=real[-1] / dd[-1])
        loo = loo_of(law_cases())
        E = {int(r["R"]): r["operand"] for r in map(json.loads, open("/tmp/s43_eig.jsonl"))}
        eig = {str(R): dict(drift=abs(E[R] - op[("base", R)]), ratio=real[RS.index(R)] / abs(E[R] - op[("base", R)])) for R in sorted(E)}
        eig["p_1_32"] = math.log(eig["32"]["drift"] / eig["1"]["drift"]) / math.log(32)
        PR = json.load(open("/tmp/path43.json"))["rows"]; N = P["N"]; mRB = sum(r["eRB"] for r in PR) / len(PR); rRB = math.sqrt(sum(r["eRB"] ** 2 for r in PR) / len(PR))
        P["coherence_RB"] = P["E_RB"] / (N * mRB); P["random_level_RB"] = math.sqrt(N) * rRB / (N * mRB)
        xs = [math.log(v) for v in (0.003, 0.01, 0.03, 0.1)]; xm = sum(xs) / 4; c0 = (xs[0] - xm) / sum((v - xm) ** 2 for v in xs)
        clos = dict(c0=c0, rel_leak_bound=2 * P["E_RB"] / P["aRB_end"], predicted=abs(c0) * 2 * P["E_RB"] / P["aRB_end"], real_1x=real[0])
        json.dump(dict(path=P, sweep=sw, loo=loo, eig=eig, closure=clos), open(OUT, "w"), indent=1); print("BLIND SWEEP: written"); sys.exit(0)
    B = json.load(open(OUT)); P = B["path"]; S = B["sweep"]
    print("BLIND SWEEP: path N %d · per-step error %.2f units · coherence %.4f (coin flips %.4f) · relative nudge blind by %.0f× on the leak components" % (P["N"], P["mean_e_units"], P["coherence"], P["random_level"], P["blind"]))
    print("   real S1 drift |double − LD|: " + " · ".join(f"{r}× {d:.2e}" for r, d in zip(S["R"], S["real"])) + f" · p {S['p_real']:.2f}")
    for m, v in S["modes"].items(): print(f"   {m:16s} p {v['p']:.2f} · real ÷ sim at 32× {v['ratio32']:.3g}")
    print("   leak components only: coherence %.3f (coin flips %.3f)" % (P["coherence_RB"], P["random_level_RB"]))
    e = B["eig"]; print("   eigenvalue nudge (fixed): real ÷ sim 1× %.3g · 4× %.3g · 32× %.3g · p %.2f" % (e["1"]["ratio"], e["4"]["ratio"], e["32"]["ratio"], e["p_1_32"]))
    c = B["closure"]; print("   closure: measured leak error → |Δslope| ≤ %.2e; real 1× drift %.2e (%.2f of the bound)" % (c["predicted"], c["real_1x"], c["real_1x"] / c["predicted"]))
    for mode, res in B["loo"].items(): print(f"   leave-one-out ({mode}): covered {sum(r['covered'] for r in res)}/{len(res)} · missed: " + (", ".join(r["case"] for r in res if not r["covered"]) or "none"))
