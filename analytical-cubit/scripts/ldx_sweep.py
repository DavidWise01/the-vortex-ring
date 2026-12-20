#!/usr/bin/env python3
"""v0+37: the long-double sweep of the scorers that never reach sim/dot5.py (they step with scipy expm, or exec a scorer that does).
Built from margins.py records: a double run (DIR_D) and one or more CUBIT_LDX=1 runs (sim/ldx_site, a long-double expm). Per operand:
stake = |change in (a − b)| / |a − b|, so 1 would mean the long-double run could flip it. Per verdict: drift = largest operand change.
Writes records/ldx-sweep-v0p37.json. The finding it records: these drifts scale with the NORM of one long evolution (ε·‖A‖; a 4.7e6-norm
step matrix gives scipy double expm a 3.6e-10 error against 40-digit mpmath), not with step count, so k·ε·N misses them.
  ldx_sweep.py --build R DIR_D DIR_LDX [DIR_LDX ...]   (R = the refine the runs used)
  ldx_sweep.py --self-test                            KB: a planted flip and a planted stake ≥ 1 must be reported"""
import os, sys, json, glob
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); REC = os.path.join(ROOT, "records"); OUT = os.path.join(REC, os.environ.get("LDX_OUT", "ldx-sweep-v0p37.json"))   # v0+38: LDX_OUT names a new file so v0+37's stays frozen
def compare(D, L, s):
    rows = []
    for t in D:
        ops = [(x, y) for x, y in zip(D[t], L.get(t, [])) if x.get("numeric")]
        flips = [x.get("result") != y.get("result") for x, y in zip(D[t], L.get(t, []))]
        if not ops: continue
        st = [abs((y["a"] - y["b"]) - (x["a"] - x["b"])) / abs(x["a"] - x["b"]) for x, y in ops if x["a"] != x["b"]]
        # v0+38: only the part of the change that moves (a − b) TOWARD zero can flip a comparison (Lean L128/L131); movement away is reported, not counted
        tw = [max(0.0, -((y["a"] - y["b"]) - (x["a"] - x["b"])) * (1 if x["a"] > x["b"] else -1)) / abs(x["a"] - x["b"]) for x, y in ops if x["a"] != x["b"]]
        rows.append(dict(scorer=s, tag=t, drift=max(max(abs(x["a"] - y["a"]), abs(x["b"] - y["b"])) for x, y in ops), stake=max(st, default=0.0), stake_toward=max(tw, default=0.0), flipped=any(flips)))
    return rows
if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["--self-test"]:
        D = {"T": [dict(op="Lt", a=1.0, b=2.0, numeric=True, result=True)]}
        f = compare(D, {"T": [dict(op="Lt", a=2.5, b=2.0, numeric=True, result=False)]}, "x")[0]
        ok = f["flipped"] and f["stake"] >= 1 and f["stake_toward"] >= 1 and not compare(D, D, "x")[0]["flipped"] and compare(D, D, "x")[0]["stake"] == 0
        away = compare(D, {"T": [dict(op="Lt", a=0.0, b=2.0, numeric=True, result=True)]}, "x")[0]   # moved AWAY from the bar by the whole gap
        ok = ok and away["stake"] >= 1 and away["stake_toward"] == 0 and not away["flipped"]
        # v0+55 (mutation): a base gap of 0.5, not 1, so dividing by it and multiplying by it differ; the exact numbers, not only ≥ 1
        h = compare({"T": [dict(op="Lt", a=1.5, b=2.0, numeric=True, result=True)]}, {"T": [dict(op="Lt", a=2.6, b=2.0, numeric=True, result=False)]}, "x")[0]
        ok = ok and abs(h["drift"] - 1.1) < 1e-12 and abs(h["stake"] - 2.2) < 1e-12 and abs(h["stake_toward"] - 2.2) < 1e-12 and h["flipped"]
        print("LDX SWEEP SELF-TEST (planted flip and stake ≥ 1 reported; a move away counts 0 toward; identical run clean; a half-unit gap gives drift 1.1, stake 2.2 exactly):", "PASS" if ok else "FAIL"); sys.exit(0 if ok else 1)
    if a[:1] == ["--build"]:
        R, dd, ldirs = int(a[1]), a[2], a[3:]; rows = []
        for d in ldirs:
            for f in sorted(glob.glob(os.path.join(d, "*.json"))):
                s = os.path.basename(f)[:-5]; rows += [dict(r, R=R) for r in compare(json.load(open(os.path.join(dd, s + ".json"))), json.load(open(f)), s)]
        old = json.load(open(OUT))["rows"] if os.path.exists(OUT) else []
        keep = [r for r in old if (r["scorer"], r["tag"], r["R"]) not in {(x["scorer"], x["tag"], x["R"]) for x in rows}]
        json.dump(dict(rows=keep + rows), open(OUT, "w"), indent=1); print(f"LDX SWEEP: {len(keep + rows)} rows")
        sys.exit(0)
    S = json.load(open(OUT))["rows"]
    for R in sorted({r["R"] for r in S}):
        rr = [r for r in S if r["R"] == R]; top = max(rr, key=lambda r: r.get("stake_toward", r["stake"]))
        print(f"LDX SWEEP {R}x: {len(rr)} verdicts in {len({r['scorer'] for r in rr})} scorers · flipped {sum(r['flipped'] for r in rr)} · largest stake toward the bar {top.get('stake_toward', top['stake']):.3e} ({top['scorer']}:{top['tag']}) · largest either way {max(r['stake'] for r in rr):.3e}")
