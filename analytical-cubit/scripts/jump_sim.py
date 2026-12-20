#!/usr/bin/env python3
"""v0+40: (1) how far each JUMPING verdict sits from its jump, and (2) the simulated-rounding k, calibrated on the law class.
(1) Ladder of norm-weighted nudges c·ε·(1 + ‖A‖) per expm call / dot5 step (sim/nudge_site, CUBIT_NUDGE_NORM=1), c ∈ {1 … 1e5}.
    DECIDING RULE (v0+40, after the first rule died, tombstone 057): c_flip = the first c at which the VERDICT changes (any operand's
    result differs from the double record). Safe if c_flip ≥ 10 or never: rounding (c = 1) is at least a factor 10 short of flipping it.
    The stake toward the bar at each c is recorded too. The operand-shape rule (first c with a ≥ 20× superlinear move reaching half the
    largest move) is kept only as a description: it called early saturation "never crossed" (v0+18 E1 moves 13% of its plateau at c = 1).
(2) For each law-class measured drift, D_sim = |simulated − double| at the same R; k_sim = the smallest power of 10 with
    D_meas ≤ k_sim·D_sim for every reachable case (D_sim > 0). Then: does k_sim·D_sim cover the 33 outside-law direct verdicts?
Writes records/jump-sim-v0p40.json.
  jump_sim.py --build      (reads /tmp run folders named in BUILD below; run once)
  jump_sim.py              print the record (gate line 4at)
  jump_sim.py --self-test  KB: a jump at c = 1 is unsafe; a move that is 0 until c = 100 is safe with c* = 100; a law case 1e3× its D_sim makes k ≤ 100 refused"""
import os, sys, json, math
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); REC = os.path.join(ROOT, "records"); OUT = os.path.join(REC, "jump-sim-v0p40.json")
CS = [1, 10, 100, 1000, 10000, 100000]
def crossing(moves):
    top = max(moves)
    if top == 0: return None
    for i, (c, m) in enumerate(zip(CS, moves)):
        prev = moves[i - 1] if i else 0.0
        if m >= 0.5 * top and (prev == 0 and m > 0 or prev > 0 and m >= 20 * prev or i == 0): return c
    return None
def flip_c(flips):
    return next((c for c, f in zip(CS, flips) if f), None)
def stake_toward(B, X):
    st = [max(0.0, -((y["a"] - y["b"]) - (x["a"] - x["b"])) * (1 if x["a"] > x["b"] else -1)) / abs(x["a"] - x["b"]) for x, y in zip(B, X) if x.get("numeric") and x["a"] != x["b"]]
    return max(st, default=0.0)
def ksim(cases):
    need = max(c["D_meas"] / c["D_sim"] for c in cases if c["D_sim"] > 0)
    return next((k for k in (1, 10, 100, 1000, 10**4, 10**5, 10**6) if k >= need), None), need
def mv(B, X, t):
    return max((max(abs(x["a"] - y["a"]), abs(x["b"] - y["b"])) for x, y in zip(B[t], X.get(t, [])) if x.get("numeric")), default=0.0)
if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["--self-test"]:
        ok = crossing([1e-3, 1e-3, 1e-3, 1e-3, 1e-3, 1e-3]) == 1 and crossing([0, 0, 5e-4, 5e-4, 5e-4, 5e-4]) == 100 and crossing([0] * 6) is None
        ok = ok and flip_c([True, True, True, True, True, True]) == 1 and flip_c([False, False, True, True, True, True]) == 100 and flip_c([False] * 6) is None
        ok = ok and ksim([dict(D_meas=1e3, D_sim=1.0)])[0] not in (1, 10, 100) and ksim([dict(D_meas=5.0, D_sim=1.0)])[0] == 10
        # v0+55 (mutation): the build's numbers recomputed from the committed record, so the ladder CS, crossing() and ksim() meet real data, not only fixtures where 5 / 1 = 5 × 1
        S = json.load(open(OUT)); rc = all(flip_c(j["flips"]) == j["c_flip"] and crossing(j["moves"]) == j["c_shape"] for j in S["jumps"]) and ksim(S["law"]) == (S["k_sim"], S["k_need"])
        ok = ok and rc
        # v0+57: inputs aimed at the v0+55 survivors. crossing(): a deciding move exactly at half the top, one float under it, a 20× rise exactly at 20×,
        # a negative previous move (data no build makes, but crossing() accepts). ksim(): a need on and just past every rung of the ladder.
        u = math.nextafter(5.0, 0.0)
        aimed = [crossing([0, 5, 0, 0, 0, 10]) == 10, crossing([0, u, 0, 0, 0, 10]) == 100000, crossing([0.1, 1, 20, 0, 0, 0]) == 100,
                 crossing([0.1, -0.5, 0.6, 0, 0, 0]) is None]
        rungs = [(0.5, 1), (1, 1), (1.5, 10), (10, 10), (10.5, 100), (100, 100), (100.5, 1000), (1000, 1000), (5000, 10**4), (10**4, 10**4),
                 (10**4 + 1, 10**5), (10**5, 10**5), (10**5 + 1, 10**6), (10**6, 10**6), (10**6 + 1, None)]
        aimed += [ksim([dict(D_meas=nd, D_sim=1.0)])[0] == k for nd, k in rungs]
        ok = ok and all(aimed)
        print(f"JUMP/SIM AIMED (v0+57): {sum(aimed)} of {len(aimed)} inputs give the expected crossing or rung")
        print("JUMP/SIM SELF-TEST (jump at c = 1 unsafe; 0 until c = 100 gives c* = 100; a 1e3× law case refuses k ≤ 100; every flip point, crossing and k_sim recomputed equals the record):", "PASS" if ok else "FAIL"); sys.exit(0 if ok else 1)
    if a[:1] == ["--build"]:
        base = "/tmp/o33_1"; LAD = {c: f"/tmp/jl40_{c}" for c in CS}
        K = json.load(open(os.path.join(REC, "kappa-v0p39.json")))["rows"]; NRM = json.load(open(os.path.join(REC, "norms-v0p38.json")))["scorers"]
        jumps = [r for r in K if r["D9"] > 0 and not r["linear"]]; J = []
        for r in jumps:
            B = json.load(open(f"{base}/{r['scorer']}.json")); X = {c: json.load(open(f"{LAD[c]}/{r['scorer']}.json")) for c in CS}
            m = [mv(B, X[c], r["tag"]) for c in CS]; fl = [any(x.get("result") != y.get("result") for x, y in zip(B[r["tag"]], X[c][r["tag"]])) for c in CS]
            cf = flip_c(fl); J.append(dict(scorer=r["scorer"], tag=r["tag"], moves=m, stake=[stake_toward(B[r["tag"]], X[c][r["tag"]]) for c in CS], flips=fl,
                                           c_flip=cf, safe=(cf is None or cf >= 10), c_shape=crossing(m), outside=r["outside"], D_LD=r["D_LD"]))
        I = json.load(open(os.path.join(REC, "drift-inputs-v0p39.json"))); L = []
        for m in I["measured"]:
            s, t, R = m["scorer"], m["tag"], m["R"]
            dd, sd = (base, "/tmp/lc40_s1") if R == 1 else ("/tmp/lc40_d32", "/tmp/lc40_s32")
            f = f"{sd}/{s}.json"
            if not os.path.exists(f): L.append(dict(scorer=s, tag=t, R=R, D_meas=m["drift"], D_sim=0.0, reach="not run (closed form or not in the run)")); continue
            ds = mv(json.load(open(f"{dd}/{s}.json")), json.load(open(f)), t)
            L.append(dict(scorer=s, tag=t, R=R, D_meas=m["drift"], D_sim=ds, reach="reached" if ds > 0 else "not reached (0)"))
        k, need = ksim(L) if any(c["D_sim"] > 0 for c in L) else (None, None)
        lad1 = {(j["scorer"], j["tag"]): j["moves"][0] for j in J}
        D = [dict(scorer=r["scorer"], tag=r["tag"], D_LD=r["D_LD"], D_sim=lad1.get((r["scorer"], r["tag"]), r["D_sim"])) for r in K if r["outside"]]
        for d in D: d["covered_ksim"] = k is not None and d["D_LD"] <= k * d["D_sim"]; d["covered_100"] = d["D_LD"] <= 100 * d["D_sim"]
        json.dump(dict(jumps=J, law=L, k_sim=k, k_need=need, direct=D), open(OUT, "w"), indent=1); print("JUMP/SIM: written"); sys.exit(0)
    S = json.load(open(OUT)); J = S["jumps"]
    first = min((j["c_flip"] for j in J if j["c_flip"]), default=None); top10 = max(J, key=lambda j: j["stake"][1])
    print(f"JUMP: {len(J)} jumping verdicts · safe (no flip below c = 10) {sum(j['safe'] for j in J)} · flipped at c = 1: {[j['scorer'].replace('run_calls_', '') + ':' + j['tag'] for j in J if j['c_flip'] == 1] or 'none'} · earliest flip at c = {first} · never flipped {sum(j['c_flip'] is None for j in J)} · largest stake toward at c = 10: {top10['stake'][1]:.2f} ({top10['scorer'].replace('run_calls_', '')}:{top10['tag']})")
    r = [c for c in S["law"] if c["D_sim"] > 0]
    print(f"SIM: law cases reached {len(r)} of {len(S['law'])} [{','.join(c['scorer'].replace('run_calls_', '') + ':' + c['tag'] for c in r)}] · k_sim = {S['k_sim']} (need {S['k_need']:.3g}) · covers {sum(d['covered_ksim'] for d in S['direct'])} of {len(S['direct'])} outside-law · k = 100 covers {sum(d['covered_100'] for d in S['direct'])}")
