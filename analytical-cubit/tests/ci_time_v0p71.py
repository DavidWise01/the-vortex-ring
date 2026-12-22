#!/usr/bin/env python3
"""v0+71: CI's time per gate line, read against its runner (calls H3, H4, C1, C2). A gate line's time is the gap between its header and
the next one, from the log's timestamps: GitHub's in CI, scripts/ts_tee.py's here. Gate line 4cm is a fixed workload; its time on each
machine gives the scale, and a line's expected CI time is its local time × CI(4cm) / local(4cm). A line stands out when its CI time
exceeds that by more than 20 s.
  ci_time_v0p71.py --record TSLOG    writes records/gate-times-v0p71.json from this machine's timestamped gate log (not in the gate)
  ci_time_v0p71.py --self-test       known-bad on a synthetic CI log built from the local times: scale 1.58, each line jittered ±10%
                                     (seed 71); a 30 s sleep in each line in turn must stand out, and with none, no line may (gate line 4cm)
  ci_time_v0p71.py --harvest RUN     the real comparison, both jobs of a CI run; writes records/ci-time-v0p71.json (after CI)
  ci_time_v0p71.py --check           reads that record (pinned by the gate from v0+72)"""
import datetime, json, os, random, re, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); AC = os.path.dirname(HERE)
LOC = os.path.join(AC, "records", "gate-times-v0p71.json"); OUT = os.path.join(AC, "records", "ci-time-v0p71.json"); LIMIT, CAL = 20.0, "4cm"
HEAD = re.compile(r"^(\d+[a-z]*) ")
def times(pairs):
    """[(t, text)] → {id: seconds}, header to next header; the last gate line runs to the GATE line"""
    hs = [(t, m.group(1)) for t, x in pairs if (m := HEAD.match(x))]; end = next((t for t, x in pairs if x.startswith("GATE: ")), None)
    out = {}
    for k, (t, i) in enumerate(hs):
        nxt = hs[k + 1][0] if k + 1 < len(hs) else end
        if nxt is not None: out[i] = out.get(i, 0) + (nxt - t).total_seconds()
    return out
def ts(s): return datetime.datetime.fromisoformat(s.replace("Z", "+00:00")[:26] + "+00:00" if "." in s else s.replace("Z", "+00:00"))
def stands(local, ci):
    sc = ci[CAL] / local[CAL]; exp = {i: local[i] * sc for i in local if i in ci}
    return sc, exp, sorted(i for i in exp if ci[i] - exp[i] > LIMIT)
if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["--record"]:
        pairs = [(ts(l[:27]), l[28:].rstrip("\n")) for l in open(a[1]) if len(l) > 28]
        t = times(pairs); json.dump(dict(rule="v0+71: seconds per gate line on this machine, header to header, from scripts/ts_tee.py", lines=t), open(LOC, "w"), indent=1)
        print("wrote", LOC, len(t), "lines"); sys.exit(0)
    loc = json.load(open(LOC))["lines"]
    if a == ["--self-test"]:
        rng = random.Random(71); jit = {i: 1 + rng.uniform(-0.1, 0.1) for i in loc}; base = {i: loc[i] * 1.58 * (jit[i] if i != CAL else 1) for i in loc}
        _, _, quiet = stands(loc, base); hit = 0; miss = []
        for j in loc:
            if j == CAL: continue
            ci = dict(base); ci[j] += 30; _, _, st = stands(loc, ci)
            if j in st: hit += 1
            else: miss.append(j)
        n = len(loc) - 1; ok = not quiet and hit >= 0.95 * n
        print(f"CI TIME SELF-TEST (a 30 s sleep in each gate line in turn, synthetic CI at scale 1.58, ±10% jitter): {'PASS' if ok else 'FAIL'} · with no sleep, lines standing out: "
              f"{len(quiet)} · the sleep stands out in {hit} of {n} placements ({100 * hit / n:.0f}%; call: at least 95%)" + (f" · missed: {', '.join(miss)}" if miss else "")); sys.exit(0 if ok else 1)
    if a[:1] == ["--harvest"]:
        log = subprocess.run(["gh", "run", "view", a[1], "--log"], capture_output=True, text=True, cwd=AC).stdout.split("\n"); rec = dict(run=a[1], jobs={})
        for job in sorted({l.split("\t")[0] for l in log if "\t" in l}):
            pairs = []
            for l in log:
                p = l.split("\t")
                if len(p) >= 3 and p[0] == job and p[1].startswith("run the gate"):
                    s = p[2].lstrip("\ufeff"); pairs.append((ts(s[:28].rstrip("Z") [:26] + "Z"), s[29:]))
            ci = times(pairs)
            if not ci: continue
            sc, exp, st = stands(loc, ci); pt, at = sum(exp.values()), sum(ci[i] for i in exp)
            rec["jobs"][job] = dict(scale=round(sc, 3), lines=len(exp), predicted=round(pt, 1), actual=round(at, 1), stand=[dict(line=i, ci=round(ci[i], 1), expected=round(exp[i], 1)) for i in st])
        json.dump(rec, open(OUT, "w"), indent=1); a = ["--check"]
    if a == ["--check"]:
        rec = json.load(open(OUT)); ok = True
        for job, j in sorted(rec["jobs"].items()):
            off = j["actual"] / j["predicted"] - 1; ok &= len(j["stand"]) <= 3
            print(f"CI TIME {rec['run']} {job}: scale {j['scale']:.2f} from {CAL} · {j['lines']} gate lines · predicted {j['predicted']:.0f} s, measured {j['actual']:.0f} s ({100 * off:+.1f}%) · "
                  f"standing out (over the scaled local time by more than {LIMIT:.0f} s): {len(j['stand'])}" + (" · " + ", ".join(f"{x['line']} {x['ci']:.0f} s against {x['expected']:.0f}" for x in j["stand"]) if j["stand"] else ""))
        sys.exit(0 if ok else 1)
