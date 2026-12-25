#!/usr/bin/env python3
"""v0+85 · gate line 4dq: numpy's temporary elision under each Python. 4do's two programs (v0+84) run under every interpreter given,
each in one row with what might explain it: the interpreter's path and version, whether `ldd` lists a libpython, numpy's version.
  operator  c = (a + b) * 2.0 / 2.0: one fresh array per expression if numpy reuses the first intermediate, three if it can't
  nested    t = np.add(a, b); u = np.multiply(t, 2.0); c = np.divide(u, 2.0): every intermediate held, so three under any Python (known-bad)
Mappings per expression = (mmap count at N = 1000 − at N = 500) / 500, under strace with MALLOC_MMAP_THRESHOLD_=4096.
  interp_v0p85.py                   the gate: every Python on this machine that imports numpy (writes nothing)
  interp_v0p85.py --python P ...    those Pythons only (CI's step: setup-python's and /usr/bin/python3)
  interp_v0p85.py --local [--python P ...]   the gate's set plus any given, and records/interp-local-v0p85.json
  interp_v0p85.py --harvest RUN     every job's rows: records/interp-ci-v0p85.json, then --check
  interp_v0p85.py --check           the calls, scored from the two records"""
import json, os, re, shutil, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); AC = os.path.dirname(HERE)
PROG = {"operator": "c = (a + b) * 2.0 / 2.0", "nested": "t = np.add(a, b); u = np.multiply(t, 2.0); c = np.divide(u, 2.0)"}
LOCAL = os.path.join(AC, "records", "interp-local-v0p85.json"); CIREC = os.path.join(AC, "records", "interp-ci-v0p85.json")
CANDIDATES = [sys.executable, "/usr/local/bin/python3", "/usr/bin/python3"]


def count(strace, py, form, n):
    fd, out = tempfile.mkstemp(); os.close(fd)
    code = f"import numpy as np\na = np.ones(200001); b = np.ones(200001)\nfor _ in range({n}):\n    {PROG[form]}\n"
    env = {k: v for k, v in os.environ.items() if not k.startswith("MALLOC_")}; env["MALLOC_MMAP_THRESHOLD_"] = "4096"
    r = subprocess.run([strace, "-f", "-c", "-o", out, "-e", "trace=mmap", py, "-c", code], capture_output=True, text=True, env=env)
    m = 0
    for l in open(out):
        t = l.split()
        if len(t) >= 5 and t[-1] == "mmap" and re.fullmatch(r"\d+", t[3]): m = int(t[3])
    os.unlink(out); return m, r.returncode


def describe(py):
    real = os.path.realpath(py)
    ldd = subprocess.run(["ldd", real], capture_output=True, text=True).stdout
    lib = next((l.split()[0] for l in ldd.split("\n") if "libpython" in l), "none")
    q = subprocess.run([py, "-c", "import sys, numpy; print(sys.version.split()[0], numpy.__version__)"], capture_output=True, text=True)
    ver, npv = (q.stdout.split() + ["?", "?"])[:2] if q.returncode == 0 else ("?", None)
    return dict(path=py, real=real, version=ver, numpy=npv, libpython=lib)


def rows(pys):
    strace = shutil.which("strace")
    if not strace: return None
    out, seen = [], set()
    for py in pys:
        if not os.path.exists(py) or os.path.realpath(py) in seen: continue
        d = describe(py)
        if d["numpy"] is None: continue   # no numpy: not a row (the gate tries every candidate; CI installs numpy first)
        seen.add(d["real"])
        res = {f: {n: count(strace, py, f, n) for n in (500, 1000)} for f in PROG}
        d["per"] = {f: (res[f][1000][0] - res[f][500][0]) / 500 for f in PROG}
        d["counts"] = {f: {str(n): res[f][n][0] for n in res[f]} for f in PROG}
        d["ran"] = all(rc == 0 for f in PROG for _, rc in res[f].values()); out.append(d)
    return out


def report(rs):
    kb = bool(rs) and all(r["per"]["nested"] >= 2.9 for r in rs); ran = bool(rs) and all(r["ran"] for r in rs)
    print(f"INTERP85 KNOWN-BAD v0+85 (the nested form, every intermediate held, under every Python tried): {'PASS' if kb and ran else 'FAIL'} · "
          f"at least 2.9 fresh arrays per expression under each: {'yes' if kb else 'no'} · every traced run ran to its end: {'yes' if ran else 'no'}")
    for r in rs:
        print(f"INTERP85 row (v0+85, not pinned): {r['path']} → {r['real']} · Python {r['version']} · numpy {r['numpy']} · libpython {r['libpython']} · "
              f"operator {r['per']['operator']:.3f} · nested {r['per']['nested']:.3f} · mmap {r['counts']['operator']['500']}/{r['counts']['operator']['1000']}, "
              f"{r['counts']['nested']['500']}/{r['counts']['nested']['1000']}")
    return 0 if kb and ran else 1


def main(a):
    if a[:1] == ["--harvest"]:
        log = subprocess.run(["gh", "run", "view", a[1], "--log"], capture_output=True, text=True, cwd=AC).stdout.split("\n"); rec = dict(run=a[1], jobs={})
        pat = re.compile(r"INTERP85 row \(v0\+85, not pinned\): (\S+) → (\S+) · Python (\S+) · numpy (\S+) · libpython (\S+) · operator ([0-9.]+) · nested ([0-9.]+)")
        for job in sorted({l.split("\t")[0] for l in log if "\t" in l}):
            mine = [l.split("\t", 2)[2] for l in log if l.startswith(job + "\t") and l.count("\t") >= 2]
            got = {}
            for l in mine:
                m = pat.search(l)
                if m: got[m.group(1)] = dict(real=m.group(2), version=m.group(3), numpy=m.group(4), libpython=m.group(5), per=dict(operator=float(m.group(6)), nested=float(m.group(7))))
            cpu = next((l.split("FINGERPRINT cpu: ")[1].split(" · ")[0] for l in mine if "FINGERPRINT cpu: " in l), "?")
            if got: rec["jobs"][job] = dict(cpu=cpu, rows=got)
        json.dump(rec, open(CIREC, "w"), indent=1); a = ["--check"]
    if a == ["--check"]:
        loc = json.load(open(LOCAL)); print(f"here: {len(loc['rows'])} Pythons")
        for r in loc["rows"]:
            print(f"   {r['path']} ({r['version']}, numpy {r['numpy']}, libpython {r['libpython']}): operator {r['per']['operator']:.3f} · nested {r['per']['nested']:.3f}")
        for j, v in sorted(json.load(open(CIREC))["jobs"].items()) if os.path.exists(CIREC) else []:
            print(f"{j} ({v['cpu']}):")
            for p, r in sorted(v["rows"].items()):
                print(f"   {p} ({r['version']}, numpy {r['numpy']}, libpython {r['libpython']}): operator {r['per']['operator']:.3f} · nested {r['per']['nested']:.3f}")
        return 0
    given = [a[i + 1] for i, x in enumerate(a) if x == "--python" and i + 1 < len(a)]
    if any(x not in ("--python", "--local") for x in a if x not in given): print(__doc__); return 2
    pys = given if given and "--local" not in a else CANDIDATES + given
    rs = rows(pys)
    if rs is None: print("INTERP85: FAIL · strace is not on the path; the line does not skip"); return 1
    rc = report(rs)
    if "--local" in a: json.dump(dict(rows=rs), open(LOCAL, "w"), indent=1)   # only with --local
    return rc


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
