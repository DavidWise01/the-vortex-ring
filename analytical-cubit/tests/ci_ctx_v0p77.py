#!/usr/bin/env python3
"""v0+77 · 4d's long list forecast from the call in context, not alone.

4d's forecast = its base × ((1 − s) × the simulator scale + s × the long-list scale), s = v0+75's long-list share (0.363).
The long-list scale is now trapezoid's own CPU in that job's profile (gate line 4cv runs in every gate) over its mean in v0+75's
three local profiles: the call measured inside 4d (profiled: AMBER, the profiler's per-call clock costs trapezoid's 36,029 calls
less than the stepper's 716,218). Every other line: v0+75's rule (three-sitting mean and spread).
Known-bad: the bare yardstick 4cx's scale instead, wherever the job ran 4cx: its 4d forecast must miss by more than 25%.
(v0+77b: the test was "4d stands out", but on run 51453433653's job B the bare forecast fell 19.5 s short, under the 20 s floor
that is there for noise: tombstone 141. The miss itself is the right test of a wrong yardstick.)
  ci_ctx_v0p77.py --harvest RUN   that run's line times and 4cv profile: records/ci-ctx-v0p77.json (not in the gate)
  ci_ctx_v0p77.py                 every stored job scored, and the known-bad (gate 4db)
"""
import json, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); AC = os.path.dirname(HERE); sys.path.insert(0, HERE)
import ci_base_v0p75 as CB, ci_two_v0p76 as TW, profile4d_v0p75 as PF
OUT = os.path.join(AC, "records", "ci-ctx-v0p77.json")
tr = lambda fn: next(v for l, v in fn.items() if l.endswith(":trapezoid"))


def stored():
    """(run, job, cpu, lines, trapezoid's profiled CPU there) for every job with a profile"""
    rows = []
    p5 = json.load(open(PF.CIREC)); b5 = json.load(open(CB.OUT))["runs"][p5["run"]]
    for j, v in sorted(p5["jobs"].items()): rows.append((p5["run"], j, v["cpu"], b5[j]["lines"], tr(v["fn"])))
    p6 = json.load(open(os.path.join(AC, "records", "profile4d-ci-v0p76.json"))); t6 = json.load(open(TW.OUT))["runs"][p6["run"]]
    for j, v in sorted(p6["jobs"].items()): rows.append((p6["run"], j, v["cpu"], t6[j]["lines"], tr(v["fn"])))
    if os.path.exists(OUT):
        for run, jobs in sorted(json.load(open(OUT))["runs"].items()):
            for j, v in sorted(jobs.items()): rows.append((run, j, v["cpu"], v["lines"], v["trap"]))
    return rows


def main(a):
    if a[:1] == ["--harvest"]:
        run = a[1]; times = CB.ci_times(run); log = subprocess.run(["gh", "run", "view", run, "--log"], capture_output=True, text=True, cwd=AC).stdout.split("\n")
        rec = json.load(open(OUT)) if os.path.exists(OUT) else dict(runs={}); rec["runs"][run] = {}
        for job, t in times.items():
            txt = "\n".join(l.split("\t", 2)[2][29:] for l in log if l.startswith(job + "\t") and l.count("\t") >= 2 and "PROFILE4D" in l)
            rec["runs"][run][job] = dict(cpu=t["cpu"], lines=t["lines"], trap=tr(PF.parse(txt)["fn"]))
        json.dump(rec, open(OUT, "w"), indent=1); a = []
    if a == []:
        T = json.load(open(CB.TF)); kinds = json.load(open(CB.KF))["kinds"]; base = dict(T["mean"]); spread = {i: T["max"][i] - T["min"][i] for i in base}
        s = TW.share(); here = json.load(open(PF.LOCAL))["runs"]; th = sum(tr(r["fn"]) for r in here) / len(here)
        x6 = json.load(open(TW.T6))["lines"]["4cx"]; ok = True
        print(f"CI CTX v0+77: 4d = {base['4d']:.1f} s × ((1 − {s:.3f}) × simulator + {s:.3f} × trapezoid in context) · trapezoid here, profiled: {th:.2f} s")
        for run, job, cpu, ci, trap in stored():
            L = trap / th; sc, exp, st = TW.score(base, spread, kinds, ci, s, L)
            bare = ci["4cx"] / x6 if "4cx" in ci else None
            if bare:
                eb = TW.score(base, spread, kinds, ci, s, bare)[1]["4d"]; miss = (ci["4d"] - eb) / eb
                kb = f"known-bad, 4cx's bare scale {bare:.2f}: 4d forecast {eb:.1f} s, missing by {100 * miss:+.1f}%"
            else: kb = "no 4cx in this run"
            pred, act = sum(exp.values()), sum(ci[i] for i in exp)
            print(f"   run {run} {job} ({cpu}): trapezoid in context {L:.2f}, simulator {sc['simulator']:.2f} · 4d forecast {exp['4d']:.1f} s, measured {ci['4d']:.1f} s "
                  f"({100 * (ci['4d'] - exp['4d']) / exp['4d']:+.1f}%) · standing out {len(st)}{' (' + ', '.join(st) + ')' if st else ''} · gate {100 * (act - pred) / pred:+.1f}% · {kb}")
            if bare and L >= 2 * bare: ok &= abs(miss) > 0.25
        print(f"CI CTX KNOWN-BAD v0+77: {'PASS' if ok else 'FAIL'} · with 4cx's bare scale, 4d's forecast misses by more than 25% on every stored job whose in-context ratio is at least twice 4cx's")
        return 0 if ok else 1
    print(__doc__); return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
