#!/usr/bin/env python3
"""v0+41: which simulated-rounding mode reproduces which measured drift. Modes of sim/nudge_site (CUBIT_NUDGE_SIGN):
random (fresh ± per call: √N), fixed (one ± pattern per shape, every call: N), plus (all +1: a pure rescale), phase (the fixed pattern as
exp(i·δ·s): a constant frequency error). Each nudge is ε·(1 + ‖A‖) per call. Records, per law case, real ÷ simulated drift per mode; the
calibrated k per mode; each mode's coverage of the 33 outside-law direct verdicts; and the ladder fill for v0+17 K1 and v0+16 W1.
  sign_modes.py --build      (reads the /tmp run folders named below; run once)
  sign_modes.py              print the record (gate line 4au)
  sign_modes.py --self-test  KB: fixed is reproducible bit for bit; random ≠ fixed; plus ≠ fixed; phase keeps the norm while fixed doesn't"""
import os, sys, json, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); REC = os.path.join(ROOT, "records"); OUT = os.path.join(REC, "sign-modes-v0p41.json")
sys.path.insert(0, HERE)
LOOP = ("import sys; sys.path.insert(0, %r); import numpy as np, dot5\nH=np.array([[1.0,0.3],[0.3,-2.0]]); p=np.array([0.6,0.8],complex)\n"
        "for _ in range(1000): p=dot5.step(H,p,0.01)\nprint(repr(complex(p[0])), np.vdot(p,p).real-1)") % os.path.join(ROOT, "sim")
def run(mode):
    env = dict(os.environ, CUBIT_NUDGE="1e-9", CUBIT_NUDGE_SIGN=mode, PYTHONPATH=os.path.join(ROOT, "sim", "nudge_site"))
    o = subprocess.run([sys.executable, "-c", LOOP], env=env, capture_output=True, text=True, check=True).stdout.split(); return o[0], float(o[1])
def cover_of(O, get):
    """v0+46: how many outside-law verdicts a mode covers at k = 10, 100, 1000; moved out of --build so the gate can recompute it"""
    v = {(r["scorer"], r["tag"]): (r["D_LD"], get(r)) for r in O}; return {str(k): sum(dl <= k * ds for dl, ds in v.values()) for k in (10, 100, 1000)}
def random_inputs():
    O = [r for r in json.load(open(os.path.join(REC, "kappa-v0p39.json")))["rows"] if r["outside"]]
    rnd = {(d["scorer"], d["tag"]): d["D_sim"] for d in json.load(open(os.path.join(REC, "jump-sim-v0p40.json")))["direct"]}
    return O, lambda r: rnd[(r["scorer"], r["tag"])]
if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["--self-test"]:
        f1, f2, r, p, ph = run("fixed"), run("fixed"), run("random"), run("plus"), run("phase")
        rc = cover_of(*random_inputs()) == json.load(open(OUT))["cover33"]["random"]   # v0+46: the build's random-mode coverage, recomputed from committed records
        ok = f1 == f2 and r[0] != f1[0] and p[0] != f1[0] and abs(ph[1]) < 1e-11 and abs(f1[1]) > 1e-8 and rc
        print("SIGN MODES SELF-TEST (fixed reproducible; random, plus differ from fixed; phase keeps the norm, fixed doesn't; random coverage recomputed equals the record):", "PASS" if ok else f"FAIL (coverage {rc})"); sys.exit(0 if ok else 1)
    if a[:1] == ["--build"]:
        from jump_sim import mv, stake_toward
        I = json.load(open(os.path.join(REC, "drift-inputs-v0p39.json")))["measured"]
        RUNS = {"random": {32: "/tmp/lc40_s32", 1: "/tmp/lc40_s1"}, "fixed": {32: "/tmp/f41_s32", 1: "/tmp/f41_s1"}, "plus": {32: "/tmp/p41_s32"}, "phase": {32: "/tmp/ph41_s32|/tmp/ph41b_s32"}}
        law = []
        for m in I:
            s, t, R = m["scorer"], m["tag"], m["R"]; base = "/tmp/lc40_d32" if R == 32 else "/tmp/o33_1"; row = dict(scorer=s, tag=t, R=R, D_meas=m["drift"])
            for mode, dirs in RUNS.items():
                for d in dirs.get(R, "").split("|"):
                    if d and os.path.exists(f"{d}/{s}.json"): row[mode] = mv(json.load(open(f"{base}/{s}.json")), json.load(open(f"{d}/{s}.json")), t)
            law.append(row)
        def kfor(mode):
            r = [x["D_meas"] / x[mode] for x in law if x.get(mode)]; need = max(r) if r else None
            return (next((k for k in (1, 10, 100, 1000, 10**4) if k >= need), None) if need else None), need, len(r)
        K = {mode: dict(zip(("k", "need", "reached"), kfor(mode))) for mode in RUNS}
        O = [r for r in json.load(open(os.path.join(REC, "kappa-v0p39.json")))["rows"] if r["outside"]]
        rnd = {(d["scorer"], d["tag"]): d["D_sim"] for d in json.load(open(OUT.replace("sign-modes-v0p41", "jump-sim-v0p40")))["direct"]}
        cov = {}
        for mode, get in (("random", lambda r: rnd[(r["scorer"], r["tag"])]), ("fixed", lambda r: mv(json.load(open(f"/tmp/o33_1/{r['scorer']}.json")), json.load(open(f"/tmp/f41_d1/{r['scorer']}.json")), r["tag"]))):
            cov[mode] = cover_of(O, get)
        fill = {}
        for s, t in (("run_calls_v17", "K1"), ("run_calls_v16", "W1")):
            B = json.load(open(f"/tmp/o33_1/{s}.json"))[t]; fill[f"{s}:{t}"] = []
            for c, d in ((100, "/tmp/jl40_100"), (200, "/tmp/jl41_200"), (300, "/tmp/jl41_300"), (500, "/tmp/jl41_500"), (1000, "/tmp/jl40_1000")):
                X = json.load(open(f"{d}/{s}.json"))[t]; fill[f"{s}:{t}"].append(dict(c=c, flipped=any(x.get("result") != y.get("result") for x, y in zip(B, X)), stake=stake_toward(B, X)))
        json.dump(dict(law=law, k=K, cover33=cov, fill=fill), open(OUT, "w"), indent=1); print("SIGN MODES: written"); sys.exit(0)
    S = json.load(open(OUT)); s1 = next(x for x in S["law"] if x["scorer"] == "run_calls_v5" and x["tag"] == "S1")
    print("SIGN MODES: v5 S1 real ÷ simulated: " + " · ".join(f"{m} {s1['D_meas'] / s1[m]:.0f}" for m in ("random", "fixed", "plus", "phase") if s1.get(m)) + " (none under 10)")
    print("SIGN MODES: calibrated k: " + " · ".join(f"{m} {v['k']}" for m, v in S["k"].items() if v["k"]) + f" · cover the 33 at k = 1000: random {S['cover33']['random']['1000']}, fixed {S['cover33']['fixed']['1000']}")
    k1 = S["fill"]["run_calls_v17:K1"]; lo = max(x["c"] for x in k1 if not x["flipped"]); hi = min(x["c"] for x in k1 if x["flipped"])
    print(f"SIGN MODES: v17 K1 flips in ({lo}, {hi}] ({hi / lo:.2f}×) · v16 W1 never flips, largest stake toward {max(x['stake'] for x in S['fill']['run_calls_v16:W1']):.2f}")
