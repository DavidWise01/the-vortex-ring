#!/usr/bin/env python3
"""v0+84 · gate line 4do: numpy's temporary elision, counted. Two 1.6 MB arrays (200,001 float64) and one expression evaluated N
times, under `strace -f -c -e trace=mmap` with MALLOC_MMAP_THRESHOLD_=4096 (every fresh array is one mmap). Mappings per expression
= (count at N = 1000 − count at N = 500) / 500, which cancels startup.
  operator  c = (a + b) * 2.0 / 2.0: one fresh array if numpy reuses the first intermediate in place, three if it can't
  nested    t = np.add(a, b); u = np.multiply(t, 2.0); c = np.divide(u, 2.0): every intermediate held, so three everywhere (the known-bad)
  elide_v0p84.py                the gate (writes nothing)
  elide_v0p84.py --local        the same, and records/elide-local-v0p84.json
  elide_v0p84.py --harvest RUN  every job's counts: records/elide-ci-v0p84.json, then the scores"""
import json, os, re, shutil, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); AC = os.path.dirname(HERE)
PROG = {"operator": "c = (a + b) * 2.0 / 2.0", "nested": "t = np.add(a, b); u = np.multiply(t, 2.0); c = np.divide(u, 2.0)"}
LOCAL = os.path.join(AC, "records", "elide-local-v0p84.json"); CIREC = os.path.join(AC, "records", "elide-ci-v0p84.json")


def count(strace, form, n):
    fd, out = tempfile.mkstemp(); os.close(fd)
    code = f"import numpy as np\na = np.ones(200001); b = np.ones(200001)\nfor _ in range({n}):\n    {PROG[form]}\n"
    env = {k: v for k, v in os.environ.items() if not k.startswith("MALLOC_")}; env["MALLOC_MMAP_THRESHOLD_"] = "4096"
    r = subprocess.run([strace, "-f", "-c", "-o", out, "-e", "trace=mmap", sys.executable, "-c", code], capture_output=True, text=True, env=env)
    m = 0
    for l in open(out):
        t = l.split()
        if len(t) >= 5 and t[-1] == "mmap" and re.fullmatch(r"\d+", t[3]): m = int(t[3])
    os.unlink(out); return m, r.returncode


def main(a):
    if a in ([], ["--local"]):
        strace = shutil.which("strace")
        if not strace:
            print("ELIDE84: FAIL · strace is not on the path; the line does not skip"); return 1
        res = {f: {n: count(strace, f, n) for n in (500, 1000)} for f in PROG}
        per = {f: (res[f][1000][0] - res[f][500][0]) / 500 for f in PROG}; ran = all(rc == 0 for f in PROG for _, rc in res[f].values())
        kb = per["nested"] >= 2.9
        print(f"ELIDE84 KNOWN-BAD v0+84 (np.add, np.multiply, np.divide with every intermediate held: nothing can be reused): "
              f"{'PASS' if kb and ran else 'FAIL'} · at least 2.9 fresh arrays per expression: {'yes' if kb else 'no'} · all four traced runs ran to their end: {'yes' if ran else 'no'}")
        for f in PROG:
            print(f"ELIDE84 {f} (v0+84, not pinned): {per[f]:.3f} fresh arrays per expression · mmap {res[f][500][0]:,} at 500, {res[f][1000][0]:,} at 1000")
        if a: json.dump(dict(per=per, counts={f: {str(n): res[f][n][0] for n in res[f]} for f in PROG}), open(LOCAL, "w"), indent=1)   # only with --local
        return 0 if kb and ran else 1
    if a[:1] == ["--harvest"]:
        log = subprocess.run(["gh", "run", "view", a[1], "--log"], capture_output=True, text=True, cwd=AC).stdout.split("\n"); rec = dict(run=a[1], jobs={})
        for job in sorted({l.split("\t")[0] for l in log if "\t" in l}):
            mine = [l.split("\t", 2)[2] for l in log if l.startswith(job + "\t") and l.count("\t") >= 2]; per = {}
            for l in mine:
                m = re.search(r"ELIDE84 (\w+) \(v0\+84, not pinned\): ([0-9.]+) fresh arrays per expression", l)
                if m: per[m.group(1)] = float(m.group(2))
            cpu = next((l.split("FINGERPRINT cpu: ")[1].split(" · ")[0] for l in mine if "FINGERPRINT cpu: " in l), "?")
            if per: rec["jobs"][job] = dict(cpu=cpu, per=per)
        json.dump(rec, open(CIREC, "w"), indent=1); a = ["--check"]
    if a == ["--check"]:
        sets = [("here", json.load(open(LOCAL)))] + ([(f"{j} ({v['cpu']})", v) for j, v in sorted(json.load(open(CIREC))["jobs"].items())] if os.path.exists(CIREC) else [])
        for name, v in sets:
            p = v["per"]; here = name == "here"
            h = 0.9 <= p["operator"] <= 1.1 if here else 2.9 <= p["operator"] <= 3.1
            print(f"{name}: operator {p['operator']:.3f} ({'H1' if here else 'H2'} {'held' if h else 'broke'}) · nested {p['nested']:.3f} (H3 {'held' if p['nested'] >= 2.9 else 'broke'})")
        return 0
    print(__doc__); return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
