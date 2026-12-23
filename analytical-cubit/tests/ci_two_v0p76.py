#!/usr/bin/env python3
"""v0+76 · 4d forecast in two parts, with a fourth yardstick for long lists.

v0+75's profile split 4d's CPU into the stepper (which the simulator yardstick 4cr measures) and long-list work (np.trapezoid over
200,001 points, which nothing measured until gate line 4cx). The long-list share s is the mean over v0+75's three local profiles of
(trapezoid + diff + ufunc reduce + F's own time) / total: measured under the profiler, AMBER as 4d's plain share.
  4d's forecast = 4d's base × ((1 − s) × the simulator scale + s × the long-list scale)
Every other line: v0+75's rule (records/gate-times-v0p75.json: three-sitting mean, and spread). 4cx's base: records/gate-times-v0p76.json.
Known-bad: s = 0 (4d forecast from the stepper alone).
For v0+75's run (no 4cx yet) the long-list scale is a stand-in: the profile's own trapezoid ratio on that job (CI over here).
  ci_two_v0p76.py --times TS      4cx's local time from a ts_tee log: records/gate-times-v0p76.json (not in the gate)
  ci_two_v0p76.py --harvest RUN   that run's CI line times: records/ci-two-v0p76.json (not in the gate)
  ci_two_v0p76.py                 every stored run scored, and the known-bad (gate 4cy)
"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); AC = os.path.dirname(HERE); sys.path.insert(0, HERE)
import ci_base_v0p75 as CB, ci_time_v0p71 as CT, profile4d_v0p75 as PF
T6 = os.path.join(AC, "records", "gate-times-v0p76.json"); OUT = os.path.join(AC, "records", "ci-two-v0p76.json")
FAM = ("trapezoid", "diff", "'reduce'")


def share():
    rs = json.load(open(PF.LOCAL))["runs"]
    return sum(sum(v for l, v in r["fn"].items() if any(f in l for f in FAM) or l.endswith(":F")) / r["total"] for r in rs) / len(rs)


def score(base, spread, kinds, ci, s, long_scale):
    sc, exp, st = CB.stands(base, spread, kinds, ci)
    if "4d" in exp and long_scale:
        f = (1 - s) * sc["simulator"] + s * long_scale; exp["4d"] = base["4d"] * f
        lim = max(CB.LIMIT, CB.REL * exp["4d"], spread.get("4d", 0.0) * f)
        st = sorted(set(st) - {"4d"} | ({"4d"} if ci["4d"] - exp["4d"] > lim else set()))
    return sc, exp, st


def main(a):
    if a[:1] == ["--times"]:
        pairs = [(CT.ts(l[:27]), l[28:].rstrip("\n")) for l in open(a[1]) if len(l) > 28]; t = CT.times(pairs)
        json.dump(dict(rule="v0+76: 4cx's local time, one sitting (spread 0)", source=os.path.basename(a[1]), lines={"4cx": round(t["4cx"], 3)}), open(T6, "w"), indent=1)
        print(f"wrote {T6}: 4cx {t['4cx']:.2f} s"); return 0
    if a[:1] == ["--harvest"]:
        rec = json.load(open(OUT)) if os.path.exists(OUT) else dict(runs={})
        rec["runs"][a[1]] = CB.ci_times(a[1]); json.dump(rec, open(OUT, "w"), indent=1); a = []
    if a == []:
        T = json.load(open(CB.TF)); kinds = json.load(open(CB.KF))["kinds"]; base = dict(T["mean"]); spread = {i: T["max"][i] - T["min"][i] for i in base}
        s = share(); ok = True; lines = []
        x6 = json.load(open(T6))["lines"]["4cx"] if os.path.exists(T6) else None
        print(f"CI TWO v0+76: 4d = {base['4d']:.1f} s × ((1 − {s:.3f}) × simulator + {s:.3f} × long list) · 4cx's base here: " + (f"{x6:.2f} s" if x6 else "not yet measured"))
        # v0+75's run, with the profile's trapezoid ratio as the stand-in long-list scale
        b5 = json.load(open(CB.OUT))["runs"]; pc = json.load(open(PF.CIREC)); here = json.load(open(PF.LOCAL))["runs"]
        tr = lambda fn: next(v for l, v in fn.items() if l.endswith(":trapezoid"))
        th = sum(tr(r["fn"]) for r in here) / len(here)
        runs = [(pc["run"], b5[pc["run"]], {j: tr(v["fn"]) / th for j, v in pc["jobs"].items()}, "the profile's trapezoid ratio, a stand-in")]
        if os.path.exists(OUT) and x6:
            for run, jobs in sorted(json.load(open(OUT))["runs"].items()): runs.append((run, jobs, {j: v["lines"]["4cx"] / x6 for j, v in jobs.items() if "4cx" in v["lines"]}, "4cx"))
        for run, jobs, ls, how in runs:
            for job, j in sorted(jobs.items()):
                ci = j["lines"]; L = ls.get(job)
                sc, exp, st = score(base, spread, kinds, ci, s, L); _, exp0, st0 = score(base, spread, kinds, ci, 0.0, L)
                pred, act = sum(exp.values()), sum(ci[i] for i in exp)
                print(f"   run {run} {job} ({j['cpu']}): long-list scale {L:.2f} ({how}), simulator {sc['simulator']:.2f} · 4d forecast {exp['4d']:.1f} s, measured {ci['4d']:.1f} s "
                      f"({100 * (ci['4d'] - exp['4d']) / exp['4d']:+.1f}%) · standing out {len(st)}{' (' + ', '.join(st) + ')' if st else ''} · gate {100 * (act - pred) / pred:+.1f}% · "
                      f"known-bad, s = 0: 4d {'stands out' if '4d' in st0 else 'does NOT stand out'}")
                if L >= 2 * sc["simulator"]: ok &= "4d" in st0
        print(f"CI TWO KNOWN-BAD v0+76: {'PASS' if ok else 'FAIL'} · with s = 0, 4d stands out on every stored job whose long-list scale is at least twice its simulator scale")
        return 0 if ok else 1
    print(__doc__); return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
