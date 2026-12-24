#!/usr/bin/env python3
"""v0+82 · gate line 4dl: the runners' own edge. v0+81's 4di found the runners refaulting at S = 1.75 MB (1,139.85 faults per
trapezoid call) where this sandbox stops (0.21). If 4 temporaries are live on the runners, their heap top is about
4 × 1,600,016 + 131,072 = 6,531,136 bytes and the edge about 3,265,568 bytes. This runs v0+81's copies (tests/heap_v0p81.py's
runner: one array of S bytes freed before 4d's own script, glibc's defaults, faults from the exit hook) at
S = 3.0 MB, 3.5 MB and 40 MB (the known-bad: over the 32 MiB cap, it raises nothing).
  heap_v0p82.py                 the gate (writes nothing)
  heap_v0p82.py --local         the same, and records/heap-local-v0p82.json
  heap_v0p82.py --harvest RUN   every job's lines: records/heap-ci-v0p82.json, then the scores"""
import json, os, re, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); AC = os.path.dirname(HERE); sys.path.insert(0, HERE)
import heap_v0p81 as H1, faults_v0p78 as F8
SIZES = [3000000, 3500000, 40000000]; FLOOR = 1.8
LOCAL = os.path.join(AC, "records", "heap-local-v0p82.json"); CIREC = os.path.join(AC, "records", "heap-ci-v0p82.json")


def main(a):
    if a in ([], ["--local"]):
        ps = {S: H1.start(S) for S in SIZES}; res = {S: H1.finish(*ps[S]) for S in SIZES}; probe = F8.probe()
        per = {S: (res[S][0] / H1.CALLS if res[S][0] is not None else None) for S in SIZES}
        ran = all(res[S][0] is not None and res[S][1] == 0 for S in SIZES); kb = per[40000000] is not None and per[40000000] >= FLOOR * probe
        print(f"HEAP82 KNOWN-BAD v0+82 (a 40 MB array freed before 4d's own script, on glibc's defaults, beside 3.0 and 3.5 MB): "
              f"{'PASS' if kb and ran else 'FAIL'} · at least {FLOOR} times one fresh 1.6 MB array's faults per trapezoid call: {'yes' if kb else 'no'} · "
              f"all copies ran to their end: {'yes' if ran else 'no'}")
        for S in SIZES:
            print(f"HEAP82 S={S / 1e6:g} MB (v0+82, not pinned): mapping {H1.mapping(S):,} B · "
                  + (f"{per[S]:.2f} faults per trapezoid call · {res[S][0]:,} faults" if per[S] is not None else "no hook record") + f" · exit {res[S][1]} · probe {probe:.0f}")
        if a: json.dump(dict(probe=probe, per={str(S): per[S] for S in SIZES}), open(LOCAL, "w"), indent=1)   # only with --local: the gate must not touch tracked records
        return 0 if kb and ran else 1
    if a[:1] == ["--harvest"]:
        log = subprocess.run(["gh", "run", "view", a[1], "--log"], capture_output=True, text=True, cwd=AC).stdout.split("\n"); rec = dict(run=a[1], jobs={})
        for job in sorted({l.split("\t")[0] for l in log if "\t" in l}):
            mine = [l.split("\t", 2)[2] for l in log if l.startswith(job + "\t") and l.count("\t") >= 2]; per = {}; probe = None
            for l in mine:
                m = re.search(r"HEAP82 S=([0-9.]+) MB .*?([0-9.]+) faults per trapezoid call.*probe (\d+)", l)
                if m: per[str(int(round(float(m.group(1)) * 1e6)))] = float(m.group(2)); probe = int(m.group(3))
            cpu = next((l.split("FINGERPRINT cpu: ")[1].split(" · ")[0] for l in mine if "FINGERPRINT cpu: " in l), "?")
            if per: rec["jobs"][job] = dict(cpu=cpu, probe=probe, per=per)
        json.dump(rec, open(CIREC, "w"), indent=1); a = ["--check"]
    if a == ["--check"]:
        sets = [("here", json.load(open(LOCAL)))] + ([(f"{j} ({v['cpu']})", v) for j, v in sorted(json.load(open(CIREC))["jobs"].items())] if os.path.exists(CIREC) else [])
        for name, v in sets:
            p, pb = v["per"], v["probe"]; here = name == "here"
            h = (p["3000000"] < 1 and p["3500000"] < 1) if here else (p["3500000"] < 1 and p["3000000"] >= FLOOR * pb)
            print(f"{name}: 3.0 MB {p['3000000']:.2f} · 3.5 MB {p['3500000']:.2f} ({'H5' if here else 'H4'} {'held' if h else 'broke'}) · 40 MB {p['40000000']:.2f} (H6 {'held' if p['40000000'] >= FLOOR * pb else 'broke'})")
        return 0
    print(__doc__); return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
