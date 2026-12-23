#!/usr/bin/env python3
"""v0+75 · a forecast base that holds still.

The base for each gate line is the mean of its local times over several full gate sittings, not one sitting. A CI line stands out
only if it runs past its scaled base by more than 20 s, by more than 10%, AND by more than its own local spread (max − min over the
sittings) × the job's scale. Each job's three scales (python 4co, numeric 4cp, simulator 4cr) divide CI time by the yardstick's
own mean. Kinds as measured in v0+73 (records/gate-kinds-v0p73.json).
  ci_base_v0p75.py --times TS...      writes records/gate-times-v0p75.json from ts_tee logs of full sittings (not in the gate)
  ci_base_v0p75.py --harvest RUN...   each run's CI line times, both jobs: records/ci-base-v0p75.json (not in the gate)
  ci_base_v0p75.py                    every stored run scored, and the known-bad: 4ai's base set back to v0+73's 395 s (gate 4cw)
"""
import json, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); AC = os.path.dirname(HERE); sys.path.insert(0, HERE)
import ci_time_v0p71 as CT
KF = os.path.join(AC, "records", "gate-kinds-v0p73.json"); TF = os.path.join(AC, "records", "gate-times-v0p75.json"); OUT = os.path.join(AC, "records", "ci-base-v0p75.json")
LIMIT, REL = 20.0, 0.10; CAL = dict(python="4co", numeric="4cp", simulator="4cr"); OLD4AI = 395.218599   # v0+73's one-sitting base for 4ai


def stands(base, spread, kinds, ci):
    sc = {k: ci[c] / base[c] for k, c in CAL.items() if c in ci and c in base}
    exp = {i: base[i] * sc[kinds[i]] for i in base if i in ci and kinds.get(i) in sc}
    st = sorted(i for i in exp if ci[i] - exp[i] > max(LIMIT, REL * exp[i], spread.get(i, 0.0) * sc[kinds[i]]))
    return sc, exp, st


def ci_times(run):
    log = subprocess.run(["gh", "run", "view", run, "--log"], capture_output=True, text=True, cwd=AC).stdout.split("\n"); jobs = {}
    for job in sorted({l.split("\t")[0] for l in log if "\t" in l}):
        pairs = []
        for l in log:
            p = l.split("\t")
            if len(p) >= 3 and p[0] == job: s = p[2].lstrip("\ufeff"); pairs.append((CT.ts(s[:28].rstrip("Z")[:26] + "Z"), s[29:]))
        i0 = next((k for k, (_, x) in enumerate(pairs) if x.startswith("1 compile:")), None)
        i1 = next((k for k, (_, x) in enumerate(pairs) if i0 is not None and k > i0 and x in ("GATE: PASS", "GATE: FAIL")), None)
        if i0 is None or i1 is None: continue
        cpu = next((x.split("FINGERPRINT cpu: ")[1].split(" · ")[0] for _, x in pairs if "FINGERPRINT cpu: " in x), "?")
        jobs[job] = dict(cpu=cpu, lines={i: round(v, 2) for i, v in CT.times(pairs[i0:i1 + 1]).items()})
    return jobs


def main(a):
    if a[:1] == ["--times"]:
        sit = []
        for f in a[1:]:
            pairs = [(CT.ts(l[:27]), l[28:].rstrip("\n")) for l in open(f) if len(l) > 28]
            sit.append(dict(source=os.path.basename(f), lines={i: round(v, 3) for i, v in CT.times(pairs).items()}))
        ids = sorted(set().union(*[s["lines"] for s in sit]))
        vals = {i: [s["lines"][i] for s in sit if i in s["lines"]] for i in ids}
        json.dump(dict(rule="v0+75: each gate line's local time over full gate sittings: mean, min, max, n", sittings=[s["source"] for s in sit],
                       mean={i: round(sum(v) / len(v), 3) for i, v in vals.items()}, min={i: min(v) for i, v in vals.items()}, max={i: max(v) for i, v in vals.items()},
                       n={i: len(v) for i, v in vals.items()}, each=sit), open(TF, "w"), indent=1)
        print(f"wrote {TF}: {len(sit)} sittings, {len(ids)} lines"); return 0
    if a[:1] == ["--harvest"]:
        rec = json.load(open(OUT)) if os.path.exists(OUT) else dict(runs={})
        for run in a[1:]: rec["runs"][run] = ci_times(run)
        json.dump(rec, open(OUT, "w"), indent=1); a = []
    if a == []:
        T = json.load(open(TF)); kinds = json.load(open(KF))["kinds"]; base = T["mean"]; spread = {i: T["max"][i] - T["min"][i] for i in base}
        rec = json.load(open(OUT)); ok = True
        print(f"CI BASE v0+75: the base is the mean of {len(T['sittings'])} sittings · 4ai {base['4ai']:.1f} s (spread {spread['4ai']:.1f}) · 4d {base['4d']:.1f} s (spread {spread['4d']:.1f})")
        for run, jobs in sorted(rec["runs"].items()):
            for job, j in sorted(jobs.items()):
                ci = j["lines"]; sc, exp, st = stands(base, spread, kinds, ci)
                b2 = dict(base, **{"4ai": OLD4AI}); _, _, st2 = stands(b2, spread, kinds, ci)
                pred, act = sum(exp.values()), sum(ci[i] for i in exp)
                print(f"   run {run} {job} ({j['cpu']}): scales python {sc['python']:.2f}, numeric {sc['numeric']:.2f}, simulator {sc['simulator']:.2f} · predicted {pred:.0f} s, "
                      f"measured {act:.0f} s ({100 * (act - pred) / pred:+.1f}%) · standing out {len(st)}{' (' + ', '.join(st) + ')' if st else ''} · "
                      f"known-bad, 4ai's base back to 395 s: 4ai {'stands out' if '4ai' in st2 else 'does NOT stand out'}")
                ok &= "4ai" in st2
        print(f"CI BASE KNOWN-BAD v0+75: {'PASS' if ok else 'FAIL'} · with 4ai's base back to v0+73's 395 s, 4ai stands out on every stored job")
        return 0 if ok else 1
    print(__doc__); return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
