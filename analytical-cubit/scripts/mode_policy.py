#!/usr/bin/env python3
"""v0+42: which simulated-rounding mode clears which verdict, plus the eigen-gap log and the 40-digit referee.
Policy: random signs (√N) for the direct class (scipy expm / one-shot verdicts, and the 19 that jump); fixed signs (N) as the bound
for the smooth law class; exact / variant-rule verdicts need no simulator. A verdict is cleared by a mode when its measured drift
≤ k·D_sim(mode) with k = 1000. The record names, per verdict, the policy mode, whether that mode clears it, and whether the other does.
  mode_policy.py --build      (reads /tmp/o33_1, /tmp/f41_d1, /tmp/gap42 and the v0+39..v0+41 records; run once)
  mode_policy.py              print (gate line 4av)
  mode_policy.py --self-test  KB: a planted verdict whose drift is 10× past k·D_sim under its named mode must be reported NOT cleared"""
import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); REC = os.path.join(ROOT, "records"); OUT = os.path.join(REC, "mode-policy-v0p42.json")
sys.path.insert(0, HERE); K = 1000
def clears(meas, sim): return sim is not None and meas <= K * sim
def judge(rows):   # rows: dicts with cls, meas, random, fixed → add policy, cleared, other
    for r in rows:
        if r["cls"] == "exact/variant": r.update(policy="none", cleared=True, other=None); continue
        p = "fixed" if r["cls"] == "law" else "random"; o = "random" if p == "fixed" else "fixed"
        r.update(policy=p, cleared=clears(r["meas"], r.get(p)), other=clears(r["meas"], r.get(o)) if r.get(o) is not None else None)
    return rows
if __name__ == "__main__":
    if "--self-test" in sys.argv:
        bad = judge([dict(scorer="planted", tag="X", cls="law", meas=1e-8, fixed=1e-12, random=1e-12),
                     dict(scorer="planted", tag="Y", cls="direct", meas=1e-8, random=1e-12, fixed=1e-6)])
        ok = (not bad[0]["cleared"]) and (not bad[1]["cleared"]) and bad[1]["other"] is True
        print("MODE POLICY SELF-TEST:", "PASS (planted law and direct verdicts NOT cleared by their named modes; the other mode's clearance reported apart)" if ok else "FAIL"); sys.exit(0 if ok else 1)
    if "--build" in sys.argv:
        from jump_sim import mv
        SM = json.load(open(os.path.join(REC, "sign-modes-v0p41.json"))); JS = json.load(open(os.path.join(REC, "jump-sim-v0p40.json")))
        rows = []
        for e in SM["law"]:
            rows.append(dict(scorer=e["scorer"], tag=e["tag"], R=e["R"], cls="law" if e.get("random") is not None else "exact/variant", meas=e["D_meas"], random=e.get("random"), fixed=e.get("fixed")))
        rnd = {(d["scorer"], d["tag"]): d["D_sim"] for d in JS["direct"]}
        O = [r for r in json.load(open(os.path.join(REC, "kappa-v0p39.json")))["rows"] if r["outside"]]
        for r in O:
            f = mv(json.load(open(f"/tmp/o33_1/{r['scorer']}.json")), json.load(open(f"/tmp/f41_d1/{r['scorer']}.json")), r["tag"])
            rows.append(dict(scorer=r["scorer"], tag=r["tag"], R=1, cls="direct", meas=r["D_LD"], random=rnd[(r["scorer"], r["tag"])], fixed=f))
        jumps = [dict(scorer=j["scorer"], tag=j["tag"], safe=j["safe"], c_flip=j["c_flip"]) for j in JS["jumps"]]
        gap = {}
        for s in ("run_calls_v5", "run_calls_v7"):
            x = json.loads(open(f"/tmp/gap42/{s}.jsonl").readline())
            gap[s] = dict(steps=x["dot5_n"], degenerate_steps=x["degen_steps"], gap_rel_min=x["gap_rel_min"], gapdt_min=x["gapdt_min"], big_leap=x["big_leap"])
        import subprocess
        ref = {s: subprocess.run([sys.executable, os.path.join(ROOT, "tests", "referee_v0p42.py"), f"/tmp/gap42/{s}.jsonl"], capture_output=True, text=True, cwd=ROOT).stdout.strip() for s in gap}
        json.dump(dict(k=K, rows=judge(rows), jumps=jumps, gap=gap, gap_ratio=gap["run_calls_v7"]["gap_rel_min"] / gap["run_calls_v5"]["gap_rel_min"], referee=ref), open(OUT, "w"), indent=1)
        print("MODE POLICY: written"); sys.exit(0)
    P = json.load(open(OUT))
    if P["k"] != K: print(f"MODE POLICY: FAIL (K = {K} here, k = {P['k']} in the record: the printed k would not be the k that judged)"); sys.exit(1)   # v0+51
    R = judge(P["rows"])
    by = {}
    for r in R: by.setdefault((r["cls"], r["policy"]), [0, 0, 0]); b = by[(r["cls"], r["policy"])]; b[0] += 1; b[1] += r["cleared"]; b[2] += (r["other"] is True)
    print("MODE POLICY (k = %d): " % P["k"] + " · ".join(f"{c} → {p}: {b[1]}/{b[0]} cleared (other mode would clear {b[2]})" for (c, p), b in sorted(by.items())))
    print("   not cleared by their named mode: " + (", ".join(f"{r["scorer"].replace("run_calls_", "")} {r['tag']} ({r['policy']}; other {'clears' if r['other'] else 'no'})" for r in R if not r["cleared"]) or "none"))
    print("   jumpers: %d, all named random via the jump ladder; safe %d/%d" % (len(P["jumps"]), sum(j["safe"] for j in P["jumps"]), len(P["jumps"])))
    print("   eigen-gap: smallest nonzero gap/‖H‖ v5 %.3g, v7 %.3g → ratio v7/v5 %.2f (the hypothesis needed 200–600)" % (P["gap"]["run_calls_v5"]["gap_rel_min"], P["gap"]["run_calls_v7"]["gap_rel_min"], P["gap_ratio"]))
    for s, l in P["referee"].items(): print("   referee %s: %s" % (s.replace("run_calls_", ""), l))
