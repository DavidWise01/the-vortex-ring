#!/usr/bin/env python3
"""v0+79 · an A/B test inside one CI run: job A on glibc's defaults, job B with this sandbox's pair (MALLOC_TRIM_THRESHOLD_=268435456,
MALLOC_MMAP_THRESHOLD_=67108864) for its whole gate. The two jobs run on whatever machines CI picks, so each gate line's B/A time
ratio is divided by its kind's yardstick B/A ratio (python 4co, numeric 4cp, simulator 4cr; kinds as measured in v0+73):
  relative = (B/A of the line) / (B/A of its yardstick).  Below 1: the line sped up on B beyond the machine.
Only lines of at least 10 s on A are judged. "Faulting" lines are A's lines faulting more than 10× their rate here
(records/linefaults-ci-v0p78.json's method, this run's job A against records/linefaults-local-v0p78.json).
4d on B is also set against the bare-scale forecast: 34.7 s × ((1 − 0.363) × B's simulator scale + 0.363 × B's 4cx scale).
  ab_v0p79.py --harvest RUN   records/ab-v0p79.json, then the report (not in the gate)
  ab_v0p79.py                 the report from the record
"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); AC = os.path.dirname(HERE); sys.path.insert(0, HERE)
import ci_base_v0p75 as CB, ci_two_v0p76 as TW, linefaults_v0p78 as LF
OUT = os.path.join(AC, "records", "ab-v0p79.json"); MIN_A = 10.0


def main(a):
    if a[:1] == ["--harvest"]:
        times = CB.ci_times(a[1]); LF.main(["--harvest", a[1]]); lf = json.load(open(LF.CIREC))
        json.dump(dict(run=a[1], times=times, faults={j: v["lines"] for j, v in lf["jobs"].items()}), open(OUT, "w"), indent=1); a = []
    if a == []:
        r = json.load(open(OUT)); kinds = json.load(open(CB.KF))["kinds"]; loc = json.load(open(LF.LOCAL))["lines"]
        A, B = r["times"]["gate (A)"], r["times"]["gate (B)"]; ta, tb = A["lines"], B["lines"]
        ys = {k: tb[c] / ta[c] for k, c in CB.CAL.items()}
        fa = r["faults"]["gate (A)"]; fb = r["faults"]["gate (B)"]
        faulting = {l for l in fa if l in loc and fa[l]["cpu"] >= LF.MIN_CPU and loc[l]["cpu"] >= LF.MIN_CPU and fa[l]["fpc"] > 10 * max(loc[l]["fpc"], 1.0)}
        rel = {l: (tb[l] / ta[l]) / ys[kinds[l]] for l in ta if l in tb and ta[l] >= MIN_A and kinds.get(l) in ys}
        print(f"AB v0+79: run {r['run']} · A {A['cpu']} (glibc defaults) · B {B['cpu']} (the pair) · yardsticks B/A: " + ", ".join(f"{k} {v:.2f}" for k, v in ys.items()))
        print("   faulting on A (>10x here): " + ", ".join(sorted(faulting)))
        for l in ("4d", "4c", "4cv"):
            if l in rel: print(f"   {l}: A {ta[l]:.1f} s, B {tb[l]:.1f} s, relative {rel[l]:.2f} (H4 {'held' if rel[l] < 0.8 else 'broke'}) · faults per CPU-second A {fa.get(l, {}).get('fpc')}, B {fb.get(l, {}).get('fpc')}, here {loc.get(l, {}).get('fpc')}")
        quiet = sorted((x, l) for l, x in rel.items() if l not in faulting)
        low = [f"{l} {x:.2f}" for x, l in quiet if x < 0.75]
        print(f"   lines judged {len(rel)}, not faulting {len(quiet)} · relative among them: lowest {quiet[0][1]} {quiet[0][0]:.2f}, highest {quiet[-1][1]} {quiet[-1][0]:.2f} · below 0.75: {len(low)}{' (' + ', '.join(low) + ')' if low else ''} (H5 {'held' if not low else 'broke'})")
        x6 = json.load(open(TW.T6))["lines"]["4cx"]; base = json.load(open(CB.TF))["mean"]["4d"]; s = TW.share()
        f = base * ((1 - s) * ys["simulator"] + s * tb["4cx"] / x6)
        print(f"   4d on B {tb['4d']:.1f} s against the bare-scale forecast {f:.1f} s ({100 * (tb['4d'] - f) / f:+.1f}%: H6 {'held' if abs(tb['4d'] - f) <= 0.25 * f else 'broke'})")
        for l in ("4d", "4c"):
            if l in fb and l in loc: print(f"   {l} on B: {fb[l]['fpc']} faults per CPU-second against {loc[l]['fpc']} here ({fb[l]['fpc'] / max(loc[l]['fpc'], 1):.2f}x: H7 {'held' if fb[l]['fpc'] < 2 * loc[l]['fpc'] else 'broke'})")
        return 0
    print(__doc__); return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
