#!/usr/bin/env python3
"""v0+81 · gate line 4di: glibc's heap rule, tested on 4d itself. On glibc's defaults, freeing a mapped block raises the mmap
threshold to that block's size and the trim threshold to twice it, unless the block is over 32 MiB. 4d's two 1.6 MB temporaries
(1,600,016-byte heap chunks; 1,601,536 bytes as mappings) plus the 128 KB pad leave about 3,331,104 bytes at the heap top, so a
freed mapping larger than about 1,665,552 bytes should stop the trimming, and with it the 749 fresh pages per call.
Each copy runs 4d's own script (tests/run_calls_v3.py) behind tests/heap_pre_v0p81.py, which frees one array of S bytes first,
from an environment with every MALLOC_* removed; the exit hook counts the copy's faults; per call = faults / 36,029. The copies
run at once: a fault count doesn't depend on contention.
  heap_v0p81.py                 the gate: S = 1.75 MB, 1.55 MB, 40 MB (the known-bad: over the cap, it raises nothing)
  heap_v0p81.py --local         also 1.70 MB and 1.64 MB, either side of the edge: records/heap-local-v0p81.json
  heap_v0p81.py --harvest RUN   every job's lines: records/heap-ci-v0p81.json, then --check
  heap_v0p81.py --check         the records, scored"""
import json, os, re, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); AC = os.path.dirname(HERE); sys.path.insert(0, HERE)
import faults_v0p78 as F8
CALLS, FLOOR, PAGE = 36029, 1.8, 4096
GATE = [1750000, 1550000, 40000000]; EDGE = [1700000, 1640000]
LOCAL = os.path.join(AC, "records", "heap-local-v0p81.json"); CIREC = os.path.join(AC, "records", "heap-ci-v0p81.json")


def mapping(S):
    n = S // 8 * 8; return ((n + 8 + 15) // 16 * 16 + 8 + PAGE - 1) // PAGE * PAGE


def start(S):
    fd, out = tempfile.mkstemp(); os.close(fd)
    env = {k: v for k, v in os.environ.items() if not k.startswith("MALLOC_")}
    env.update(KIND72_OUT=out, PYTHONPATH=os.path.join(AC, "scripts", "kindhook") + (":" + env["PYTHONPATH"] if env.get("PYTHONPATH") else ""))
    p = subprocess.Popen([sys.executable, os.path.join(HERE, "heap_pre_v0p81.py"), str(S), os.path.join(HERE, "run_calls_v3.py")],
                         stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True, cwd=os.path.join(AC, "scripts"), env=env)
    return p, out


def finish(p, out):
    p.wait(); rows = [l.split() for l in open(out) if l.strip()]; os.unlink(out)
    return (int(rows[-1][13]) if rows else None), p.returncode


def mb(S): return f"{S / 1e6:g} MB"


def main(a):
    if a in ([], ["--local"]):
        sizes = GATE + (EDGE if a else []); ps = {S: start(S) for S in sizes}; res = {S: finish(*ps[S]) for S in sizes}; probe = F8.probe()
        per = {S: (res[S][0] / CALLS if res[S][0] is not None else None) for S in sizes}
        ran = all(res[S][0] is not None and res[S][1] == 0 for S in sizes)
        kb = per[40000000] is not None and per[40000000] >= FLOOR * probe
        print(f"HEAP81 KNOWN-BAD v0+81 (a 40 MB array freed before 4d's own script, on glibc's defaults: over the 32 MiB cap, it raises nothing): "
              f"{'PASS' if kb and ran else 'FAIL'} · at least {FLOOR} times one fresh 1.6 MB array's faults per trapezoid call: {'yes' if kb else 'no'} · "
              f"all copies ran to their end: {'yes' if ran else 'no'}")
        for S in sizes:
            print(f"HEAP81 S={mb(S)} (v0+81, not pinned): mapping {mapping(S):,} B · {'over the 32 MiB cap' if mapping(S) > 32 * 2**20 else 'over the edge' if mapping(S) > 1665552 else 'under the edge'} · "
                  + (f"{per[S]:.2f} faults per trapezoid call · {res[S][0]:,} faults" if per[S] is not None else "no hook record") + f" · exit {res[S][1]}")
        r175 = per[1750000] is not None and per[1750000] < 1; r155 = per[1550000] is not None and abs(per[1550000] - 749) <= 74.9
        print(f"HEAP81 rule (v0+81, not pinned): probe {probe:.0f} · 1.75 MB under 1 per call: {'yes' if r175 else 'no'} · 1.55 MB within 10% of 749: {'yes' if r155 else 'no'}")
        if a: json.dump(dict(about="v0+81: the heap rule here, once", probe=probe, per={str(S): per[S] for S in sizes}, faults={str(S): res[S][0] for S in sizes}), open(LOCAL, "w"), indent=1)
        return 0 if kb and ran else 1
    if a[:1] == ["--harvest"]:
        log = subprocess.run(["gh", "run", "view", a[1], "--log"], capture_output=True, text=True, cwd=AC).stdout.split("\n"); rec = dict(run=a[1], jobs={})
        for job in sorted({l.split("\t")[0] for l in log if "\t" in l}):
            mine = [l.split("\t", 2)[2] for l in log if l.startswith(job + "\t") and l.count("\t") >= 2]
            per = {}; probe = None
            for l in mine:
                m = re.search(r"HEAP81 S=([0-9.]+) MB .*?([0-9.]+) faults per trapezoid call", l)
                if m: per[str(int(round(float(m.group(1)) * 1e6)))] = float(m.group(2))
                m = re.search(r"HEAP81 rule .*?probe (\d+)", l)
                if m: probe = int(m.group(1))
            cpu = next((l.split("FINGERPRINT cpu: ")[1].split(" · ")[0] for l in mine if "FINGERPRINT cpu: " in l), "?")
            if per: rec["jobs"][job] = dict(cpu=cpu, probe=probe, per=per)
        json.dump(rec, open(CIREC, "w"), indent=1); a = ["--check"]
    if a == ["--check"]:
        sets = [("here", json.load(open(LOCAL)))] + ([(f"{j} ({v['cpu']})", v) for j, v in sorted(json.load(open(CIREC))["jobs"].items())] if os.path.exists(CIREC) else [])
        for name, v in sets:
            p, pb = v["per"], v["probe"]
            s = [f"1.75 MB {p['1750000']:.2f} (H1 {'held' if p['1750000'] < 1 else 'broke'})", f"1.55 MB {p['1550000']:.2f} (H2 {'held' if abs(p['1550000'] - 749) <= 74.9 else 'broke'})",
                 f"40 MB {p['40000000']:.2f} (H3 {'held' if p['40000000'] >= FLOOR * pb else 'broke'})"]
            if "1700000" in p: s.append(f"1.70 MB {p['1700000']:.2f}, 1.64 MB {p['1640000']:.2f} (H4 {'held' if p['1700000'] < 1 and p['1640000'] >= FLOOR * pb else 'broke'})")
            print(f"{name}: probe {pb} · " + " · ".join(s))
        return 0
    print(__doc__); return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
