#!/usr/bin/env python3
"""v0+77 · page faults around np.trapezoid, inside 4d and alone, with no profiler.

numpy.trapezoid is wrapped for the run: each call reads getrusage(RUSAGE_SELF) and a wall clock before and after, and the wrapper
adds up wall time, user CPU, system CPU, minor faults and major faults. Three parts, each in a fresh process:
  ctx    a copy of 4d's script (its own tests/, records/results-v0p1.json, sim/ linked), run to its end
  bare   4cx's loop: 4800 calls on fixed 200,001-point arrays; faults counted after its first call too
  plant  known-bad: the bare call 64 times, each first writing one byte per 4 KB page of a fresh 16 MB anonymous mmap, inside the
         wrapper's window: at least 4,096 minor faults per call. (An mmap, because glibc can hand a freed numpy array's memory back
         without new faults.)
The wrapper's two getrusage calls per call are inside the window: system time it adds is the same count on every machine.

  faults_v0p77.py                  the three parts: one pinned verdict line, three FAULTS lines not pinned (gate 4da)
  faults_v0p77.py --part P         one part, as JSON (used by the above)
  faults_v0p77.py --local N        N times here: records/faults-local-v0p77.json
  faults_v0p77.py --harvest RUN    every job's FAULTS lines: records/faults-ci-v0p77.json
  faults_v0p77.py --check          the records against the calls (H1–H5)
"""
import json, mmap, os, re, resource, shutil, subprocess, sys, tempfile, time
HERE = os.path.dirname(os.path.abspath(__file__)); AC = os.path.dirname(HERE)
LOCAL = os.path.join(AC, "records", "faults-local-v0p77.json"); CIREC = os.path.join(AC, "records", "faults-ci-v0p77.json")
GATE_ENV = dict(OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1", OPENBLAS_CORETYPE="Haswell")
FL = re.compile(r"FAULTS (inside 4d|bare loop|planted) \(v0\+77, not pinned\): calls (\d+) · wall ([\d.]+) ms/call · user ([\d.]+) ms/call · system ([\d.]+) ms/call · "
                r"minor faults ([\d.]+)/call(?: \(after the first call ([\d.]+)/call\))? · major (\d+)(?: · the whole script: wall ([\d.]+) s, user ([\d.]+) s, system ([\d.]+) s, minor faults (\d+), exit (-?\d+))?")


def acc_wrap(fn, acc, plant=None):
    def w(*a, **k):
        r0 = resource.getrusage(resource.RUSAGE_SELF); t0 = time.perf_counter()
        if plant: plant()
        out = fn(*a, **k)
        t1 = time.perf_counter(); r1 = resource.getrusage(resource.RUSAGE_SELF)
        mf = r1.ru_minflt - r0.ru_minflt
        if acc["n"] == 0: acc["first_minor"] = mf
        acc["n"] += 1; acc["wall"] += t1 - t0; acc["user"] += r1.ru_utime - r0.ru_utime; acc["system"] += r1.ru_stime - r0.ru_stime
        acc["minor"] += mf; acc["major"] += r1.ru_majflt - r0.ru_majflt
        return out
    return w


def fresh16():
    m = mmap.mmap(-1, 16 << 20)
    for off in range(0, 16 << 20, 4096): m[off] = 1
    m.close()


def part(which):
    import numpy as np
    acc = dict(n=0, wall=0.0, user=0.0, system=0.0, minor=0, major=0, first_minor=0); orig = np.trapezoid
    if which in ("bare", "plant"):
        ss = np.linspace(0.0, 1.0, 200001); JJ = np.cos(3.0 * ss)
        f = acc_wrap(orig, acc, fresh16 if which == "plant" else None)
        for _ in range(4800 if which == "bare" else 64): f(JJ, ss)
        return acc
    tmp = tempfile.mkdtemp(prefix="fl77_"); os.makedirs(os.path.join(tmp, "tests")); os.makedirs(os.path.join(tmp, "records"))
    os.symlink(os.path.join(AC, "sim"), os.path.join(tmp, "sim")); shutil.copy(os.path.join(AC, "records", "results-v0p1.json"), os.path.join(tmp, "records"))
    path = os.path.join(tmp, "tests", "run_calls_v3.py"); shutil.copy(os.path.join(HERE, "run_calls_v3.py"), path)
    ns = {"__name__": "__main__", "__file__": path}; rc = 0; out = sys.stdout; sys.stdout = open(os.devnull, "w")
    if os.environ.get("FAULTS78_NOHUGE") == "1": np._core.multiarray._set_madvise_hugepage(False)   # v0+78: numpy's huge-page advice off
    np.trapezoid = acc_wrap(orig, acc); r0 = resource.getrusage(resource.RUSAGE_SELF); t0 = time.perf_counter()
    try:
        try: exec(compile(open(path).read(), path, "exec"), ns)
        except SystemExit as e: rc = e.code or 0
    finally:
        t1 = time.perf_counter(); r1 = resource.getrusage(resource.RUSAGE_SELF); np.trapezoid = orig; sys.stdout.close(); sys.stdout = out
        shutil.rmtree(tmp, ignore_errors=True)
    acc.update(script_wall=t1 - t0, script_user=r1.ru_utime - r0.ru_utime, script_system=r1.ru_stime - r0.ru_stime, script_minor=r1.ru_minflt - r0.ru_minflt, rc=rc)
    return acc


def run_part(p):
    r = subprocess.run([sys.executable, __file__, "--part", p], capture_output=True, text=True, cwd=os.path.join(AC, "scripts"), env=dict(os.environ, **GATE_ENV))
    return json.loads(r.stdout)


def line(name, a):
    n = max(a["n"], 1); s = (f"FAULTS {name} (v0+77, not pinned): calls {a['n']} · wall {1e3 * a['wall'] / n:.3f} ms/call · user {1e3 * a['user'] / n:.3f} ms/call · "
                            f"system {1e3 * a['system'] / n:.3f} ms/call · minor faults {a['minor'] / n:.2f}/call")
    if name == "bare loop": s += f" (after the first call {(a['minor'] - a['first_minor']) / max(n - 1, 1):.2f}/call)"
    s += f" · major {a['major']}"
    if name == "inside 4d": s += f" · the whole script: wall {a['script_wall']:.2f} s, user {a['script_user']:.2f} s, system {a['script_system']:.2f} s, minor faults {a['script_minor']}, exit {a['rc']}"
    return s


def parse(txt):
    out = {}
    for m in FL.finditer(txt):
        g = m.groups(); d = dict(n=int(g[1]), wall_ms=float(g[2]), user_ms=float(g[3]), system_ms=float(g[4]), minor_per=float(g[5]), major=int(g[7]))
        if g[6]: d["minor_after_first"] = float(g[6])
        if g[8]: d.update(script_wall=float(g[8]), script_user=float(g[9]), script_system=float(g[10]), script_minor=int(g[11]), rc=int(g[12]))
        out[g[0]] = d
    return out


def main(a):
    if a[:1] == ["--part"]: print(json.dumps(part(a[1]))); return 0
    if a == []:
        c, b, p = run_part("ctx"), run_part("bare"), run_part("plant")
        planted_ok = p["minor"] / p["n"] >= 4096; bare_ok = (b["minor"] - b["first_minor"]) / (b["n"] - 1) < 10; ran = c["rc"] == 0 and c["n"] >= 36000
        ok = planted_ok and bare_ok and ran
        print(f"FAULTS SELF-TEST v0+77 (a fresh 16 MB mmap written page by page before each of 64 bare calls; the bare loop unplanted; 4d's copy under the wrapper): "
              f"{'PASS' if ok else 'FAIL'} · planted at least 4096 minor faults per call: {'yes' if planted_ok else 'NO'} · unplanted under 10 per call after its first: "
              f"{'yes' if bare_ok else 'NO'} · 4d's copy ran to its end with at least 36000 calls counted: {'yes' if ran else 'NO'}")
        print(line("inside 4d", c)); print(line("bare loop", b)); print(line("planted", p))
        return 0 if ok else 1
    if a[:1] == ["--local"]:
        runs = []
        for _ in range(int(a[1])):
            r = subprocess.run([sys.executable, __file__], capture_output=True, text=True, cwd=os.path.join(AC, "scripts"), env=dict(os.environ, **GATE_ENV))
            runs.append(parse(r.stdout)); print("\n".join(r.stdout.split("\n")[1:3]), flush=True)
        json.dump(dict(about="v0+77: the fault counter here, each run three fresh processes", runs=runs), open(LOCAL, "w"), indent=1); return 0
    if a[:1] == ["--harvest"]:
        log = subprocess.run(["gh", "run", "view", a[1], "--log"], capture_output=True, text=True, cwd=AC).stdout.split("\n"); rec = dict(run=a[1], jobs={})
        for job in sorted({l.split("\t")[0] for l in log if "\t" in l}):
            txt = "\n".join(l.split("\t", 2)[2][29:] for l in log if l.startswith(job + "\t") and l.count("\t") >= 2 and "FAULTS" in l)
            cpu = next((l.split("FINGERPRINT cpu: ")[1].split(" · ")[0] for l in log if l.startswith(job + "\t") and "FINGERPRINT cpu: " in l), "?")
            if txt: rec["jobs"][job] = dict(cpu=cpu, parts=parse(txt))
        json.dump(rec, open(CIREC, "w"), indent=1); a = ["--check"]
    if a == ["--check"]:
        out = []
        for r in json.load(open(LOCAL))["runs"]:
            c, b = r["inside 4d"], r["bare loop"]
            out.append(f"here: inside 4d {c['wall_ms']:.3f} ms/call, {c['minor_per']:.2f} minor/call, system {c['system_ms']:.3f} ms/call · bare {b['wall_ms']:.3f} ms/call, "
                       f"{b['minor_after_first']:.2f} minor/call after the first · script wall {c['script_wall']:.1f} s, exit {c['rc']}")
        if os.path.exists(CIREC):
            for job, j in sorted(json.load(open(CIREC))["jobs"].items()):
                c, b, p = j["parts"]["inside 4d"], j["parts"]["bare loop"], j["parts"]["planted"]
                out.append(f"{job} ({j['cpu']}): inside 4d {c['wall_ms']:.3f} ms/call, {c['minor_per']:.2f} minor/call, system {c['system_ms']:.3f} ms/call "
                           f"({100 * c['system_ms'] / c['wall_ms']:.0f}% of its wall) · bare {b['wall_ms']:.3f} ms/call, {b['minor_after_first']:.2f} minor/call after the first · "
                           f"planted {p['minor_per']:.0f} minor/call")
        print("FAULTS CHECK v0+77:"); [print("   " + o) for o in out]; return 0
    print(__doc__); return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
