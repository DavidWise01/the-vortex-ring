#!/usr/bin/env python3
"""v0+39: each direct-class verdict's sensitivity κ and a simulated round-off, against the long-double drift it should predict.
Built from margins records: a double baseline and three nudged runs (sim/nudge_site): δ = 1e-9 and 1e-8 on every expm result, and
δᵢ = ε·(1 + ‖Aᵢ‖₁) per call (simulated round-off). Per verdict (largest operand move):
  κ = D(1e-9) / 1e-9 · linear if 5 ≤ D(1e-8)/D(1e-9) ≤ 20 · D_sim = the simulated round-off move · D_LD = the long-double move (v0+38)
Bounds against the 33 verdicts v0+38 left outside the two-term law, with k = 10:
  κ-bound   10·κ·ε·(1 + ‖A‖)        (κ already sums over the steps)
  rec form  10·κ·ε·(N + ‖A‖)        (rec 1 as worded: counts the steps twice; reported, not used)
  sim bound 10·D_sim                (simulated round-off, scaled like the law's k)
Writes records/kappa-v0p39.json.
  kappa_sweep.py --build DIR_BASE DIR_1e-9 DIR_1e-8 DIR_EPS
  kappa_sweep.py               print the record (gate line 4as)
  kappa_sweep.py --self-test   KB: a δ = 0 run must give κ = 0; a drift 1e3 × the sim bound must not count as covered"""
import os, sys, json, glob, math
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); REC = os.path.join(ROOT, "records"); OUT = os.path.join(REC, "kappa-v0p39.json")
EPS = 2.220446049250313e-16; T_STEP = 2e-6; K = 10
def moves(B, X):
    return {t: max((max(abs(x["a"] - y["a"]), abs(x["b"] - y["b"])) for x, y in zip(B[t], X.get(t, [])) if x.get("numeric")), default=0.0) for t in B}
def judge(row):
    return dict(kappa_cov=row["D_LD"] <= K * row["kappa"] * EPS * (1 + row["norm"]), rec_cov=row["D_LD"] <= K * row["kappa"] * EPS * (row["N"] + row["norm"]),
                sim_cov=row["D_LD"] <= K * row["D_sim"])
if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["--self-test"]:
        B = {"T": [dict(a=1.0, b=2.0, numeric=True)]}; z = moves(B, B)["T"]
        r = dict(D_LD=1e3 * K * 1e-9, kappa=1e6, norm=0.0, N=1.0, D_sim=1e-9)
        ok = z == 0.0 and not judge(r)["sim_cov"] and judge(dict(r, D_LD=K * 1e-9))["sim_cov"]
        # v0+57: the bounds at their edges, with the constants written out here (the old edge used K itself, so a changed K moved both sides).
        # sim: 10·D_sim. kappa: 10·κ·ε·(1 + ‖A‖). rec: 10·κ·ε·(N + ‖A‖). Each just at the bound is covered, one float past it is not. And a
        # verdict with no numeric operand moves 0.0 exactly.
        e = 2.220446049250313e-16; up = lambda x: math.nextafter(x, math.inf); g = dict(kappa=2.0, norm=0.5, N=3.0, D_sim=1.0)
        bk, br = 10 * 2.0 * e * (1 + 0.5), 10 * 2.0 * e * (3.0 + 0.5)
        aimed = [judge(dict(g, D_LD=9.5))["sim_cov"], judge(dict(g, D_LD=10.0))["sim_cov"], not judge(dict(g, D_LD=10.5))["sim_cov"],
                 judge(dict(g, D_LD=bk))["kappa_cov"], not judge(dict(g, D_LD=up(bk)))["kappa_cov"],
                 judge(dict(g, D_LD=br))["rec_cov"], not judge(dict(g, D_LD=up(br)))["rec_cov"],
                 moves({"T": [dict(a=1.0, b=2.0, numeric=False)]}, {})["T"] == 0.0 and str(moves({"T": []}, {})["T"]) == "0.0"]
        ok = ok and all(aimed)
        print(f"KAPPA AIMED (v0+57): {sum(aimed)} of {len(aimed)} edge inputs land on the side they must")
        print("KAPPA SELF-TEST (δ = 0 gives κ = 0; a drift 1e3 × the sim bound is not covered, one at the bound is):", "PASS" if ok else "FAIL"); sys.exit(0 if ok else 1)
    if a[:1] == ["--build"]:
        base, d9, d8, de = a[1:5]
        NRM = json.load(open(os.path.join(REC, "norms-v0p38.json")))["scorers"]
        LD = {(r["scorer"], r["tag"]): r["drift"] for r in json.load(open(os.path.join(REC, "ldx-sweep-v0p38.json")))["rows"] if r["R"] == 1}
        SC = json.load(open(os.path.join(REC, "drift-screen-v0p38.json")))["rows"]; T1 = {r["scorer"]: r["t1"] for r in json.load(open(os.path.join(REC, "drift-inputs-v0p38.json")))["rows"]}
        outside = {(o["scorer"], o["tag"]) for o in SC if o.get("direct") and o.get("outside_law")}; live = {(o["scorer"], o["tag"]) for o in SC if o.get("direct")}
        rows = []
        for f in sorted(glob.glob(os.path.join(d9, "*.json"))):
            s = os.path.basename(f)[:-5]; B = json.load(open(os.path.join(base, s + ".json")))
            m9 = moves(B, json.load(open(f))); m8 = moves(B, json.load(open(os.path.join(d8, s + ".json")))); me = moves(B, json.load(open(os.path.join(de, s + ".json"))))
            for t in B:
                if (s, t) not in live or (s, t) not in LD: continue
                r = dict(scorer=s, tag=t, D9=m9[t], D8=m8[t], kappa=m9[t] / 1e-9, linear=(m9[t] > 0 and 5 <= m8[t] / m9[t] <= 20), D_sim=me[t], D_LD=LD[(s, t)],
                         norm=NRM[s]["norm"], N=T1[s] / T_STEP, outside=(s, t) in outside)
                rows.append(dict(r, **judge(r)))
        json.dump(dict(rows=rows), open(OUT, "w"), indent=1); print(f"KAPPA: {len(rows)} rows written"); sys.exit(0)
    R = json.load(open(OUT))["rows"]; O = [r for r in R if r["outside"]]; mv = [r for r in R if r["D9"] > 0]
    nz = [r for r in O if r["D_LD"] > 0]
    diff = [r for r in R if {k: r[k] for k in ("kappa_cov", "rec_cov", "sim_cov")} != judge(r)]   # v0+51: the flags were printed as stored; now each is recomputed from its row (K, EPS and the three bound formulas)
    print(f"KAPPA recheck: the three coverage flags recomputed on {len(R)} rows · {len(diff)} differ from the record" + "".join(f"\n   differs: {r['scorer']} {r['tag']}" for r in diff[:5]))
    if diff: sys.exit(1)
    print(f"KAPPA: {len(R)} direct verdicts · moving under δ: {len(mv)} · linear: {sum(r['linear'] for r in mv)} of {len(mv)}")
    print(f"KAPPA outside-law {len(O)}: κ-bound covers {sum(r['kappa_cov'] for r in O)} · rec form covers {sum(r['rec_cov'] for r in O)} · sim bound covers {sum(r['sim_cov'] for r in O)}"
          + (f" · sim/LD ratio range {min(r['D_sim']/r['D_LD'] for r in nz):.2g} to {max(r['D_sim']/r['D_LD'] for r in nz):.2g}" if nz else ""))
