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
VER = "v0p39"   # v0+39: the κ term (kappa-v0p39.json) for the direct class; v0+38's files stay as they were
T_STEP, EPS, EPS_LD = 2e-6, 1.11e-16, 1.08e-19
def bound(row, R, k):
    """v0+38: two error laws. ε·N for N steps (N from run time) plus ε·‖A‖ for the largest single leap (row["norm"], measured once at 1x and
    used unchanged at every R: refinement can only shrink a leap, so this overstates B at 32x, which errs toward covering, not flagging)."""
    N = R * row["t1"] / T_STEP; e = EPS_LD if row.get("long_double") else EPS
    return k * e * (N + row.get("norm", 0.0)) * max(abs(row["value"]), abs(row["bar"]), 1.0)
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
STAKE_MAX = 0.1   # v0+37: a directly measured verdict is cleared when every operand's |change in (a − b)| / |a − b| is under this
def screen(inp):
    rows, measured = inp["rows"], inp["measured"]; k = calibrate(rows + inp.get("measured_rows", []), measured)
    D = {(d["scorer"], d["tag"], d["R"]): d for d in inp.get("direct", [])}; DS = {d["scorer"] for d in inp.get("direct", [])}
    KC = {(x["scorer"], x["tag"]): x["cov"] for x in inp.get("kappa", [])}   # v0+39: covered by 10·κ·ε·(1 + ‖A‖)
    out = []
    for r in rows:
        b1, b32 = bound(r, 1, k), bound(r, 32, k); zero = abs(r["value"]) <= r["bar"] <= 1e-6; ex = exact(r)
        if r["scorer"] in DS:   # v0+37: the bound law does not apply (norm-scaled expm error); the verdict is measured instead
            d1, d32 = D.get((r["scorer"], r["tag"], 1)), D.get((r["scorer"], r["tag"], 32))
            ok = lambda d: d is not None and not d["flipped"] and d.get("stake_toward", d["stake"]) < STAKE_MAX   # v0+38: toward the bar only
            out.append(dict(scorer=r["scorer"], tag=r["tag"], value=r["value"], bar=r["bar"], slack=r["slack"], B1=b1, B32=b32, risk1=False, risk32=False, zero_check=zero, exact=ex,
                            cleared_by=None, direct=True, d1=d1, d32=d32, direct_ok1=ex or ok(d1), direct_ok32=ex or ok(d32), outside_law=bool(d1 and d1["drift"] > b1),
                            kappa_cov=KC.get((r["scorer"], r["tag"]))))
            continue
        out.append(dict(scorer=r["scorer"], tag=r["tag"], value=r["value"], bar=r["bar"], slack=r["slack"], B1=b1, B32=b32, risk1=(not ex) and b1 >= r["slack"], risk32=(not ex) and b32 >= r["slack"],
                        zero_check=zero, exact=ex, cleared_by=inp["cleared"].get(f"{r['scorer']}:{r['tag']}"), direct=False))
    by = {(r["scorer"], r["tag"]): r for r in rows + inp.get("measured_rows", [])}
    ratios = [dict(m, ratio=m["drift"] / bound(by[(m["scorer"], m["tag"])], m["R"], k)) for m in measured] if k else []
    return k, out, ratios
def g1(out):
    """v0+36 G1: a verdict cleared by a "< 1% of the bar" change is safe only if its slack is at least 1% of its bar (Lean L128/L129)."""
    return [f"{o['scorer']}:{o['tag']}" for o in out if o["cleared_by"] and not o["exact"] and o["slack"] < 0.01 * abs(o["bar"])]
def summary(k, out, ratios=(), reopened=None):
    r1 = [o for o in out if o["risk1"]]; r32 = [o for o in out if o["risk32"]]
    return dict(k=k, verdicts=len(out), exact=[f"{o['scorer']}:{o['tag']}" for o in out if o["exact"]], risk1=len(r1), risk1_zero=sum(o["zero_check"] for o in r1), risk1_cleared=sum(bool(o["cleared_by"]) for o in r1),
                risk1_open=[f"{o['scorer']}:{o['tag']}" for o in r1 if not o["cleared_by"]], risk32=len(r32), risk32_zero=sum(o["zero_check"] for o in r32),
                measured=len(ratios), max_ratio=max((m["ratio"] for m in ratios), default=None), max_ratio_by=max(ratios, key=lambda m: m["ratio"])["scorer"] + ":" + max(ratios, key=lambda m: m["ratio"])["tag"] if ratios else None,
                g1_fail=g1(out), reopened=sorted(reopened or {}),
                direct=sum(o["direct"] for o in out), direct_open1=[f"{o['scorer']}:{o['tag']}" for o in out if o["direct"] and not o["direct_ok1"]],
                direct_measured32=sum(o["direct"] and o["d32"] is not None for o in out), direct_unscreened32=sum(o["direct"] and not o["direct_ok32"] for o in out),
                outside_law=sum(o["direct"] and o["outside_law"] for o in out),
                outside_after_kappa=sum(o["direct"] and o["outside_law"] and not o.get("kappa_cov") for o in out), direct_flipped=[f"{o['scorer']}:{o['tag']}" for o in out if o["direct"] and o["d1"] and o["d1"]["flipped"]])
def agrees_s(S):
    """v0+49: what --check requires of the recomputed summary alone"""
    return not S["g1_fail"] and S["max_ratio"] is not None and S["max_ratio"] <= 1 and not S["direct_flipped"]
def agrees(stored, S, out):
    """v0+49: --check's comparison, as a function the self-test can feed tampered records (it had no known-bad of its own)"""
    return stored["summary"] == S and len(stored["rows"]) == len(out) and all(
        x["scorer"] == y["scorer"] and x["tag"] == y["tag"] and x["risk1"] == y["risk1"] and x["risk32"] == y["risk32"] and math.isclose(x["B1"], y["B1"], rel_tol=1e-12)
        for x, y in zip(stored["rows"], out)) and agrees_s(S)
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
        # v0+36: the third family of measured drifts, and the real second way for S2/S3 (numpy SIMD dispatch unpinned)
        measured += [dict(scorer="run_calls", tag=tg, R=1, drift=LAD[tg]["change"]) for tg in ("A1", "A2", "A4", "A6")]
        measured.append(dict(scorer="run_calls_v9", tag="instrument", R=1, drift=3.205213872092827e-12))
        reopened = {}
        if os.path.exists(os.path.join(REC, "kernel-variants-v0p36.json")):
            KV = json.load(open(os.path.join(REC, "kernel-variants-v0p36.json")))
            for tg in ("S2", "S3"):
                c = KV["V2"][tg]; measured.append(dict(scorer="run_calls_v21b", tag=tg, R=1, drift=c["change"]))
                if c["cleared"]: cleared[f"run_calls_v21b:{tg}"] = cleared.get(f"run_calls_v21b:{tg}", "") + f"; numpy SIMD unpinned (v0+36): change {c['change']:.1e} < 1% of bar"
                else:
                    cleared.pop(f"run_calls_v21b:{tg}", None)
                    reopened[f"run_calls_v21b:{tg}"] = f"numpy SIMD unpinned (v0+36): change {c['change']:.2e} vs 1% of bar {0.01*c['bar']:.1e}"
        # v0+37: the variant-verdict rule replaces the 1% rule for the verdicts that measure rounding (v0+21b S1 S2 S3)
        VV = json.load(open(os.path.join(REC, "variant-verdict-v0p37.json")))
        for tg, v in VV.items():
            key = f"run_calls_v21b:{tg}"
            if v["cleared"]: cleared[key] = "variant-verdict rule (v0+37): every variant kept the recorded result and its slack did not shrink"; reopened.pop(key, None)
            else: cleared.pop(key, None); reopened[key] = "variant-verdict rule (v0+37): " + "; ".join(f"{x['variant']} slack {x['slack']:.3e} vs {v['slack0']:.3e}" for x in v["variants"] if not (x["kept"] and x["grew"]))
        # v0+37: v0+32's survey (tests/ld_gap_v0p32.py, long double at 32x) left three nonzero gaps the screen never used; two new families
        measured += [dict(scorer="run_calls_v3", tag="R2", R=32, drift=2.030e-15), dict(scorer="run_calls_v3", tag="R4", R=32, drift=1.554e-14), dict(scorer="run_calls_v4", tag="F4", R=32, drift=7.390e-16)]
        direct = json.load(open(os.path.join(REC, "ldx-sweep-v0p37.json")))["rows"]
        NRM = json.load(open(os.path.join(REC, "norms-v0p38.json")))["scorers"]
        for r in rows + extra: r["norm"] = NRM.get(r["scorer"], {}).get("norm", 0.0)
        if os.path.exists(os.path.join(REC, "ldx-sweep-v0p38.json")): direct = direct + json.load(open(os.path.join(REC, "ldx-sweep-v0p38.json")))["rows"]
        if os.path.exists(os.path.join(REC, "ldx-sweep-v0p39.json")): direct = direct + json.load(open(os.path.join(REC, "ldx-sweep-v0p39.json")))["rows"]
        KAP = {(r["scorer"], r["tag"]): r["kappa_cov"] for r in json.load(open(os.path.join(REC, "kappa-v0p39.json")))["rows"]} if os.path.exists(os.path.join(REC, "kappa-v0p39.json")) else {}
        json.dump(dict(rows=rows, direct=direct, measured_rows=[r for r in extra if (r["scorer"], r["tag"]) in {(m["scorer"], m["tag"]) for m in measured}], measured=measured, cleared=cleared, reopened=reopened, kappa=[dict(scorer=s, tag=tg, cov=c) for (s, tg), c in sorted(KAP.items())]),
                  open(os.path.join(REC, f"drift-inputs-{VER}.json"), "w"), indent=1)
        I = json.load(open(os.path.join(REC, f"drift-inputs-{VER}.json"))); k, out, ratios = screen(I)
        json.dump(dict(summary=summary(k, out, ratios, I.get("reopened")), rows=out, ratios=ratios), open(os.path.join(REC, f"drift-screen-{VER}.json"), "w"), indent=1)
        print(json.dumps(summary(k, out, ratios, I.get("reopened")), indent=1)); sys.exit(0)
    if a[:1] == ["--self-test"]:
        # v0+49: a counted list (the old `ok = ok and …` chain could lose a check under and → or, 082), and known inputs at every edge
        # the real data never reaches (each one was mutation-found: v0+49 kinds), and the --check comparison fed tampered records
        r = dict(scorer="x", tag="t", value=0.2, bar=0.2156, slack=0.0156, t1=6, long_double=False); M0 = [dict(scorer="x", tag="t", R=32, drift=0.0)]
        k, out, _ = screen(dict(rows=[dict(r, slack=1e-12, value=0.0, bar=1e-12)], measured=[dict(scorer="x", tag="t", R=1, drift=0.0)], cleared={}))
        r2 = dict(r, tag="u"); b1 = bound(r, 32, 1); b2 = bound(r2, 32, 1)
        lr = dict(r, scorer="x", tag="leap", t1=T_STEP, value=0.0, bar=1.0, slack=1.0, norm=0.0); d = 0.5 * EPS * 1e6
        dk, dout, _ = screen(dict(rows=[dict(r, scorer="y", tag="d", slack=1.0, value=0.5, bar=1.5)], measured=M0, measured_rows=[r], cleared={},
                                  direct=[dict(scorer="y", tag="d", R=1, drift=0.1, stake=0.2, flipped=False)]))
        fk, fout, _ = screen(dict(rows=[dict(r, scorer="y", tag="d", slack=1.0, value=0.5, bar=1.5)], measured=M0, measured_rows=[r], cleared={},
                                  direct=[dict(scorer="y", tag="d", R=1, drift=0.01, stake=0.01, flipped=True)]))
        direct_at = lambda st: screen(dict(rows=[dict(r, scorer="y", tag="d", slack=1.0, value=0.5, bar=1.5)], measured=M0, measured_rows=[r], cleared={},
                                           direct=[dict(scorer="y", tag="d", R=1, drift=0.01, stake=st, flipped=False)]))[1][0]["direct_ok1"]
        row_at = lambda **kw: screen(dict(rows=[dict(r, **kw)], measured=M0, cleared={}))[1][0]
        u = 2.0 ** -52; v3, v4 = 1 + 3 * u, 1 + 4 * u
        I = json.load(open(os.path.join(REC, f"drift-inputs-{VER}.json"))); K, OUT, RAT = screen(I); SS = summary(K, OUT, RAT, I.get("reopened"))
        ST = json.load(open(os.path.join(REC, f"drift-screen-{VER}.json"))); rows2 = lambda f: [f(dict(x)) if n == 0 else dict(x) for n, x in enumerate(ST["rows"])]
        checks = [calibrate([r], [dict(scorer="x", tag="t", R=32, drift=1.5e-8)]) == 10,              # raw (k = 1) bound 1.06e-8 doesn't cover 1.5e-8
                  calibrate([r], [dict(scorer="x", tag="t", R=32, drift=1.0)]) is None,                # nothing covers an absurd drift: the screen refuses
                  out[0]["risk1"] and out[0]["zero_check"],                                            # a planted at-risk zero check
                  calibrate([r, r2], [dict(scorer="x", tag="t", R=32, drift=0.1 * b1), dict(scorer="x", tag="u", R=32, drift=1.9 * b2)]) == 10,   # v0+36 D3
                  bound(lr, 1, 1) < d and bound(dict(lr, norm=1e6), 1, 1) >= d,                        # v0+38 N6: steps alone vs one leap
                  calibrate([dict(lr, norm=1e6)], [dict(scorer="x", tag="leap", R=1, drift=1e4 * bound(dict(lr, norm=1e6), 1, 1))]) is None,
                  dout[0]["direct"] and not dout[0]["direct_ok1"] and summary(dk, dout)["direct_open1"] == ["y:d"],   # v0+37: direct stake 0.2 stays open
                  summary(fk, fout)["direct_flipped"] == ["y:d"] and not fout[0]["direct_ok1"],         # a direct flip is reported
                  g1([dict(scorer="x", tag="t", slack=0.005, bar=1.0, cleared_by="planted", exact=False)]) == ["x:t"],
                  g1([dict(scorer="x", tag="t", slack=0.02, bar=1.0, cleared_by="ok", exact=False)]) == [],
                  not exact(dict(value=1.0, bar=0.9, slack=0.1)) and exact(dict(value=1.0, bar=1 - 1e-12, slack=1e-12)) and exact(dict(value=6.0, bar=6.0, slack=0.0)),   # v0+35 E3
                  not exact(dict(value=4.4e-16, bar=1e-12, slack=1e-12)),                              # a zero check is not exact
                  # v0+49 edges
                  exact(dict(value=0.3, bar=0.3, slack=0)),                                            # slack exactly 0 alone is exact
                  exact(dict(value=v3, bar=1 + 5e-7, slack=abs(v3 - 1 - 5e-7))),                       # 3 ulp from an integer: exact
                  not exact(dict(value=v4, bar=1 + 5e-7, slack=abs(v4 - 1 - 5e-7))),                   # 4 ulp: not (4 · 2.22e-16 < 4 ulp)
                  not exact(dict(value=v3, bar=1 + 2e-6, slack=1e-6)),                                 # bar 2e-6 from the integer: not
                  exact(dict(value=2 + 3 * 2.0 ** -51, bar=2 + 5e-7, slack=abs(2 + 3 * 2.0 ** -51 - 2 - 5e-7))),   # 3 ulp from 2: the ulp test scales with |n|
                  calibrate([r], [dict(scorer="x", tag="t", R=32, drift=50 * b1)]) == 100,             # the ladder's third rung
                  calibrate([r], [dict(scorer="x", tag="t", R=32, drift=500 * b1)]) == 1000,           # and its fourth
                  not direct_at(0.1) and direct_at(math.nextafter(0.1, 0)),                            # STAKE_MAX: exactly 0.1 stays open, the float below clears
                  row_at(slack=b1)["risk32"] and not row_at(slack=math.nextafter(b1, 1))["risk32"],    # the 32x bound: at the slack is at risk, one float above is not
                  row_at(value=0.0, bar=1e-6, slack=1e-6)["zero_check"] and not row_at(value=0.0, bar=math.nextafter(1e-6, 1), slack=1e-6)["zero_check"],
                  g1([dict(scorer="x", tag="t", slack=0.01, bar=1.0, cleared_by="c", exact=False)]) == [] and
                      g1([dict(scorer="x", tag="t", slack=math.nextafter(0.01, 0), bar=1.0, cleared_by="c", exact=False)]) == ["x:t"],   # G1's 1% edge
                  # v0+49: --check's comparison, fed the real stored record and tampered copies
                  agrees(ST, SS, OUT),
                  not agrees(dict(ST, summary=dict(ST["summary"], verdicts=-1)), SS, OUT),
                  not agrees(dict(ST, rows=ST["rows"][:-1]), SS, OUT),                                     # one stored row short
                  not agrees(dict(ST, rows=rows2(lambda x: dict(x, risk1=not x["risk1"]))), SS, OUT),
                  not agrees(dict(ST, rows=rows2(lambda x: dict(x, B1=x["B1"] * (1 + 5e-12)))), SS, OUT),     # B1 moved by 5e-12: outside rel_tol 1e-12
                  agrees(dict(ST, rows=rows2(lambda x: dict(x, B1=x["B1"] * (1 + 5e-13)))), SS, OUT),         # 5e-13: inside it
                  agrees_s(dict(SS, max_ratio=1.0)) and not agrees_s(dict(SS, max_ratio=1.5)) and not agrees_s(dict(SS, max_ratio=None)),
                  not agrees_s(dict(SS, g1_fail=["x:t"])) and not agrees_s(dict(SS, direct_flipped=["x:t"]))]
        ok = all(checks)
        print("DRIFT SCREEN SELF-TEST (uncovered drift, absurd drift, planted at-risk zero check, exact class, average-covered set, slack under 1% of bar, direct stake 0.2, direct flip, steps-alone vs one leap, drift above the two-term bound):", ("PASS (all caught)" if ok else "FAIL") + f" · {sum(checks)} of {len(checks)} checks"); sys.exit(0 if ok else 1)
    if a[:1] == ["--check"]:
        I = json.load(open(os.path.join(REC, f"drift-inputs-{VER}.json"))); k, out, ratios = screen(I); S = summary(k, out, ratios, I.get("reopened"))
        stored = json.load(open(os.path.join(REC, f"drift-screen-{VER}.json")))
        same = agrees(stored, S, out)
        print(f"DRIFT SCREEN direct class (v0+37, long double, the bound law does not apply): {S['direct']} verdicts · flipped: {', '.join(S['direct_flipped']) or 'none'} · open at 1x (stake ≥ {STAKE_MAX}): {', '.join(S['direct_open1']) or 'none'} · measured at 32x: {S['direct_measured32']} · unscreened at 32x: {S['direct_unscreened32']} · drift above k's bound: {S['outside_law']} · still above once κ is in: {S.get('outside_after_kappa')}")
        print(f"DRIFT SCREEN k: covers each of {S['measured']} measured drifts one by one (largest drift/bound {S['max_ratio']:.3f}, {S['max_ratio_by']}); G1 slack ≥ 1% of bar on every cleared verdict: {'yes' if not S['g1_fail'] else 'NO: ' + ', '.join(S['g1_fail'])}; reopened: {', '.join(S['reopened']) or 'none'}")
        print(f"DRIFT SCREEN: {'PASS' if same and k else 'FAIL'} (k = {k}; {S['verdicts']} live numeric verdicts; exact by construction: {', '.join(S['exact']) or 'none'}; at risk at 1x: {S['risk1']} ({S['risk1_zero']} zero checks, {S['risk1_cleared']} cleared by measurement, open: {', '.join(S['risk1_open']) or 'none'}); at risk at 32x: {S['risk32']})")
        sys.exit(0 if same and k else 1)
