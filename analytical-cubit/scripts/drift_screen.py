#!/usr/bin/env python3
"""v0+34: a drift-bound screen over every live numeric verdict, without long double.
  B(R) = k · ε · N(R) · scale;  N(R) = R · (1× run time ÷ 2 µs) (an upper bound: no step costs less);  scale = max(|value|, |bar|, 1).
  k = the smallest power of ten that covers every MEASURED drift (records: v0+5 S1, v0+7 P1 at 32×).
  At risk at R if B(R) ≥ slack. A zero check: value under its bar, bar ≤ 1e-6. Measured clearances (long double at 1×, v0+33) are listed.
  --build DIR   build records/drift-inputs-v0p34.json from 1× margin records in DIR (one-off; needs /tmp records)
  --check       recompute the screen from the stored inputs and compare with records/drift-screen-v0p34.json (gate line 4an)
  --self-test   an uncovered measured drift must FAIL the calibration; a planted at-risk row must be flagged"""
import json, math, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); REC = os.path.join(ROOT, "records")
VER = "v0p35"   # v0+35: the exact class and new clearances write new files; v0+34's stay as they were
T_STEP, EPS, EPS_LD = 2e-6, 1.11e-16, 1.08e-19
def bound(row, R, k):
    N = R * row["t1"] / T_STEP; e = EPS_LD if row.get("long_double") else EPS
    return k * e * N * max(abs(row["value"]), abs(row["bar"]), 1.0)
def exact(row):
    """v0+35: exact by construction. Slack exactly 0 (an input or integer on its bar), both value and bar integers, or a value that is an
    integer to within 4 ulp with a bar within 1e-6 of that integer (a check against 1 or 0 from the other side). Listed, not flagged."""
    v, b = row["value"], row["bar"]; n = round(v)
    if row["slack"] == 0 or (float(v).is_integer() and float(b).is_integer()): return True
    return n != 0 and abs(v - n) <= 4 * 2.22e-16 * abs(n) and abs(b - n) <= 1e-6
def calibrate(rows, measured):
    by = {(r["scorer"], r["tag"]): r for r in rows}
    for k in (1, 10, 100, 1000):
        if all(bound(by[(m["scorer"], m["tag"])], m["R"], k) >= m["drift"] for m in measured): return k
    return None
def screen(inp):
    rows, measured = inp["rows"], inp["measured"]; k = calibrate(rows + inp.get("measured_rows", []), measured)
    out = []
    for r in rows:
        b1, b32 = bound(r, 1, k), bound(r, 32, k); zero = abs(r["value"]) <= r["bar"] <= 1e-6; ex = exact(r)
        out.append(dict(scorer=r["scorer"], tag=r["tag"], slack=r["slack"], B1=b1, B32=b32, risk1=(not ex) and b1 >= r["slack"], risk32=(not ex) and b32 >= r["slack"],
                        zero_check=zero, exact=ex, cleared_by=inp["cleared"].get(f"{r['scorer']}:{r['tag']}")))
    return k, out
def summary(k, out):
    r1 = [o for o in out if o["risk1"]]; r32 = [o for o in out if o["risk32"]]
    return dict(k=k, verdicts=len(out), exact=[f"{o['scorer']}:{o['tag']}" for o in out if o["exact"]], risk1=len(r1), risk1_zero=sum(o["zero_check"] for o in r1), risk1_cleared=sum(bool(o["cleared_by"]) for o in r1),
                risk1_open=[f"{o['scorer']}:{o['tag']}" for o in r1 if not o["cleared_by"]], risk32=len(r32), risk32_zero=sum(o["zero_check"] for o in r32))
if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["--build"]:
        sys.path.insert(0, os.path.join(ROOT, "tests")); from margins import classify
        sys.path.insert(0, os.path.join(ROOT, "scripts")); from superseded import superseded_keys
        SUP = superseded_keys(); D = a[1]
        T1 = {"run_calls": 0.5, "run_calls_v1": 14, "run_calls_v2": 23, "run_calls_v3": 32, "run_calls_v3c": 16, "run_calls_v4": 18, "run_calls_v4b": 15,
              "run_calls_v5": 6, "run_calls_v6": 45, "run_calls_v6b": 93, "run_calls_v7": 7, "run_calls_v8": 76, "run_calls_v9": 43, "run_calls_v10": 28,
              "run_calls_v11": 2, "run_calls_v12": 6, "run_calls_v13": 12, "run_calls_v14": 2, "run_calls_v15": 2, "run_calls_v16": 1, "run_calls_v17": 2,
              "precision_probe": 1, "run_calls_v18": 5, "run_calls_v19": 4, "run_calls_v20": 15, "run_calls_v21": 14, "run_calls_v21b": 3,
              "run_calls_v30": 2, "run_calls_v31": 1, "run_calls_v33": 7}
        rows, extra = [], []
        for f in sorted(os.listdir(D)):
            if not f.endswith(".json"): continue
            s = f[:-5]; J = json.load(open(os.path.join(D, f)))
            for tag, c in J.items():
                if classify(c) != "numeric": continue
                num = [x for x in c if x["numeric"]]; x = min(num, key=lambda x: abs(x["a"] - x["b"]))
                row = dict(scorer=s, tag=tag, value=x["a"], bar=x["b"], slack=abs(x["a"] - x["b"]), t1=T1[s], long_double=(s == "run_calls_v33"))
                (extra if (s, tag) in SUP else rows).append(row)
        measured = [dict(scorer="run_calls_v5", tag="S1", R=32, drift=1.533e-8), dict(scorer="run_calls_v7", tag="P1", R=32, drift=2.18e-12)]
        cleared = {"run_calls_v6:H4": "long double 1x: 1.5e-28 → 0", "run_calls_v6:H-instrument": "long double 1x: unchanged", "run_calls_v2:N7": "long double 1x: 0 → 0",
                   "run_calls_v1:B1": "long double 1x: unchanged", "run_calls_v1:B7b": "long double 1x: 0 → 9.0e-15",
                   "run_calls_v4:F5": "long double 1x (v0+34): unchanged; its binding comparison is between input parameters, not computed values",
                   "run_calls_v5:S4": "long double 1x (v0+34): 7.3e-37 → 0", "run_calls_v5:T1": "long double 1x (v0+34): unchanged; an integer (6 vs 6)",
                   "run_calls_v7:E1": "long double 1x (v0+34): unchanged", "run_calls_v7:E4": "long double 1x (v0+34): unchanged"}
        LAD = json.load(open(os.path.join(REC, "ladder-v0p35.json")))
        for tg in ("A1", "A2", "A4", "A5", "A6"): cleared[f"run_calls:{tg}"] = f"40-digit ladder (v0+35): change {LAD[tg]['change']:.1e} < 1% of bar {LAD[tg]['bar']:.0e}"
        cleared["run_calls_v9:instrument"] = "long double 1x (v0+35): 0 → 3.2e-12 < 1% of bar 1e-9"
        if os.path.exists(os.path.join(REC, "kernel-spreads-v0p35.json")):
            KS = json.load(open(os.path.join(REC, "kernel-spreads-v0p35.json")))
            for tg in ("S2", "S3"):
                if KS.get(tg, {}).get("cleared"): cleared[f"run_calls_v21b:{tg}"] = KS[tg]["why"]
        json.dump(dict(rows=rows, measured_rows=[r for r in extra if (r["scorer"], r["tag"]) in {(m["scorer"], m["tag"]) for m in measured}], measured=measured, cleared=cleared),
                  open(os.path.join(REC, f"drift-inputs-{VER}.json"), "w"), indent=1)
        k, out = screen(json.load(open(os.path.join(REC, f"drift-inputs-{VER}.json"))))
        json.dump(dict(summary=summary(k, out), rows=out), open(os.path.join(REC, f"drift-screen-{VER}.json"), "w"), indent=1)
        print(json.dumps(summary(k, out), indent=1)); sys.exit(0)
    if a[:1] == ["--self-test"]:
        r = dict(scorer="x", tag="t", value=0.2, bar=0.2156, slack=0.0156, t1=6, long_double=False)
        ok = calibrate([r], [dict(scorer="x", tag="t", R=32, drift=1.5e-8)]) == 10              # raw (k = 1) bound 1.06e-8 doesn't cover 1.5e-8
        ok = ok and calibrate([r], [dict(scorer="x", tag="t", R=32, drift=1.0)]) is None        # nothing covers an absurd drift: the screen refuses
        k, out = screen(dict(rows=[dict(r, slack=1e-12, value=0.0, bar=1e-12)], measured=[dict(scorer="x", tag="t", R=1, drift=0.0)], cleared={}))
        ok = ok and out[0]["risk1"] and out[0]["zero_check"]
        ok = ok and not exact(dict(value=1.0, bar=0.9, slack=0.1)) and exact(dict(value=1.0, bar=1 - 1e-12, slack=1e-12)) and exact(dict(value=6.0, bar=6.0, slack=0.0))   # v0+35 E3
        ok = ok and not exact(dict(value=4.4e-16, bar=1e-12, slack=1e-12))   # a zero check is not exact
        print("DRIFT SCREEN SELF-TEST (uncovered drift, absurd drift, planted at-risk zero check, exact class):", "PASS (all caught)" if ok else "FAIL"); sys.exit(0 if ok else 1)
    if a[:1] == ["--check"]:
        k, out = screen(json.load(open(os.path.join(REC, f"drift-inputs-{VER}.json")))); S = summary(k, out)
        stored = json.load(open(os.path.join(REC, f"drift-screen-{VER}.json")))
        same = stored["summary"] == S and len(stored["rows"]) == len(out) and all(
            x["scorer"] == y["scorer"] and x["tag"] == y["tag"] and x["risk1"] == y["risk1"] and x["risk32"] == y["risk32"] and math.isclose(x["B1"], y["B1"], rel_tol=1e-12) for x, y in zip(stored["rows"], out))
        print(f"DRIFT SCREEN: {'PASS' if same and k else 'FAIL'} (k = {k}; {S['verdicts']} live numeric verdicts; exact by construction: {', '.join(S['exact']) or 'none'}; at risk at 1x: {S['risk1']} ({S['risk1_zero']} zero checks, {S['risk1_cleared']} cleared by measurement, open: {', '.join(S['risk1_open']) or 'none'}); at risk at 32x: {S['risk32']})")
        sys.exit(0 if same and k else 1)
