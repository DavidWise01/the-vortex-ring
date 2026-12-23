#!/usr/bin/env python3
"""v0+75 · where 4d's CPU goes, and whether any of it is subnormal arithmetic.

4d's script (tests/run_calls_v3.py) runs in-process, in a copy (its own tests/, records/results-v0p1.json, sim/ linked), under
cProfile with a CPU-time clock. Each function's own CPU ("tottime") is printed, unpinned: profiled times are longer than plain ones,
so here and there are compared profiled against profiled.
Subnormals, two ways: np.seterr(under="call") counts every numpy operation whose result underflowed; after the script, a census of
every array its module holds counts values that are nonzero and below the smallest normal float. LAPACK reports to neither.

  profile4d_v0p75.py                one profiled run: a pinned census self-test line, then PROFILE4D lines (not pinned)   (gate 4cv)
  profile4d_v0p75.py --self-test    known-bad: 1000 planted 1e-310 values counted as 1000, a planted underflow counted;
                                    a reverse control (1000 values of 1e-300, normal) counted as 0
  profile4d_v0p75.py --local N      N profiled runs here, each in a fresh process: records/profile4d-local-v0p75.json
  profile4d_v0p75.py --harvest RUN  every job's PROFILE4D lines: records/profile4d-ci-v0p75.json (reads records/ci-base-v0p75.json
                                    for each job's simulator scale)
  profile4d_v0p75.py --check        the records against the calls (H1–H4)
"""
import cProfile, json, os, pstats, re, shutil, subprocess, sys, tempfile, time
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); AC = os.path.dirname(HERE); sys.path.insert(0, HERE)
TINY = np.finfo(np.float64).tiny
LOCAL = os.path.join(AC, "records", "profile4d-local-v0p75.json"); CIREC = os.path.join(AC, "records", "profile4d-ci-v0p75.json")
BASE = os.path.join(AC, "records", "ci-base-v0p75.json")
STEPPER = {"eigh", "step", "H5", "run", "adiabatic_singlet", "U2", "two_level", "seg", "<lambda>", "_makearray", "_commonType", "isComplexType",
           "_assert_stacked_square", "_assert_stacked_2d", "_realType", "wrap", "transpose", "get_linalg_error_extobj", "conjugate"}
LINE = re.compile(r"PROFILE4D fn \(v0\+75, not pinned\): (\S+) cpu ([\d.]+) s · calls (\d+)")
HEAD = re.compile(r"PROFILE4D \(v0\+75, not pinned\): total cpu ([\d.]+) s \(user ([\d.]+), system ([\d.]+)\) · F cumulative ([\d.]+) s · underflowing numpy operations (\d+) · subnormal values in the script's arrays (\d+) \((\d+) arrays\)")


def census(ns):
    n_arr = n_sub = 0
    for v in list(ns.values()):
        for a in (v if isinstance(v, (list, tuple)) else [v]):
            if isinstance(a, np.ndarray) and a.dtype.kind in "fc":
                n_arr += 1; x = np.abs(a.real) if a.dtype.kind == "c" else np.abs(a)
                n_sub += int(np.count_nonzero((x > 0) & (x < TINY)))
                if a.dtype.kind == "c": y = np.abs(a.imag); n_sub += int(np.count_nonzero((y > 0) & (y < TINY)))
    return n_arr, n_sub


class Under:
    def __init__(self): self.n = 0
    def __call__(self, kind, flag): self.n += 1


def self_test():
    u = Under(); old = np.seterrcall(u); olde = np.seterr(under="call")
    try:
        _ = np.array([1e-300]) * 1e-10            # underflows
        ns_bad = {"planted": np.full(1000, 1e-310)}
        ns_ok = {"normal": np.full(1000, 1e-300)}
    finally: np.seterr(**olde); np.seterrcall(old)
    _, nb = census(ns_bad); _, no = census(ns_ok)
    ok = 0 < 1e-310 < TINY and nb == 1000 and no == 0 and u.n >= 1
    print(f"PROFILE4D SELF-TEST v0+75 (1000 planted values of 1e-310, below the smallest normal 2.2e-308; one planted underflow; 1000 values of 1e-300 as the reverse control): "
          f"{'PASS' if ok else 'FAIL'} · planted counted {nb} · underflow counted {'yes' if u.n >= 1 else 'NO'} · reverse control counted {no}")
    return ok


def profiled():
    tmp = tempfile.mkdtemp(prefix="pf75_"); os.makedirs(os.path.join(tmp, "tests")); os.makedirs(os.path.join(tmp, "records"))
    os.symlink(os.path.join(AC, "sim"), os.path.join(tmp, "sim")); shutil.copy(os.path.join(AC, "records", "results-v0p1.json"), os.path.join(tmp, "records"))
    path = os.path.join(tmp, "tests", "run_calls_v3.py"); shutil.copy(os.path.join(HERE, "run_calls_v3.py"), path)
    ns = {"__name__": "__main__", "__file__": path}; u = Under(); old = np.seterrcall(u); olde = np.seterr(under="call")
    pr = cProfile.Profile(time.process_time); out = sys.stdout; sys.stdout = open(os.devnull, "w"); rc = 0; t0 = os.times()
    try:
        pr.enable()
        try: exec(compile(open(path).read(), path, "exec"), ns)
        except SystemExit as e: rc = e.code or 0
        finally: pr.disable()
    finally:
        sys.stdout.close(); sys.stdout = out; np.seterr(**olde); np.seterrcall(old)
    t1 = os.times(); user, system = t1.user - t0.user, t1.system - t0.system
    n_arr, n_sub = census(ns); shutil.rmtree(tmp, ignore_errors=True)
    st = pstats.Stats(pr).stats; fn = {}; Fcum = 0.0
    for (f, ln, name), (cc, nc, tt, ct, _) in st.items():
        lab = name if f == "~" else f"{os.path.basename(f)}:{name}"
        lab = lab.replace(" ", "_")
        a = fn.setdefault(lab, [0.0, 0]); a[0] += tt; a[1] += nc
        if name == "F" and f.endswith("run_calls_v3.py"): Fcum += ct
    total = sum(v[0] for v in fn.values())
    return dict(rc=rc, total=total, user=user, system=system, Fcum=Fcum, under=u.n, subnormal=n_sub, arrays=n_arr, fn=fn)


def short(lab):
    """a function's family name: the part after ':' or the method name inside <...>"""
    m = re.search(r"<(?:built-in_method|method)_'?([\w.]+)", lab)
    return m.group(1).split(".")[-1] if m else lab.split(":")[-1]


def main(a):
    if a == ["--self-test"]: return 0 if self_test() else 1
    if a == []:
        ok = self_test(); r = profiled()
        print(f"PROFILE4D (v0+75, not pinned): total cpu {r['total']:.2f} s (user {r['user']:.2f}, system {r['system']:.2f}) · F cumulative {r['Fcum']:.2f} s · underflowing numpy operations {r['under']} · "
              f"subnormal values in the script's arrays {r['subnormal']} ({r['arrays']} arrays)")
        for lab, (tt, nc) in sorted(r["fn"].items(), key=lambda kv: -kv[1][0])[:12]:
            print(f"PROFILE4D fn (v0+75, not pinned): {lab} cpu {tt:.3f} s · calls {nc}")
        return 0 if ok and r["rc"] == 0 else 1
    if a[:1] == ["--local"]:
        runs = []
        for _ in range(int(a[1])):
            p = subprocess.run([sys.executable, __file__], capture_output=True, text=True, cwd=os.path.join(AC, "scripts"),
                               env=dict(os.environ, OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1", OPENBLAS_CORETYPE="Haswell"))   # the gate's environment
            runs.append(parse(p.stdout)); print(p.stdout.split("\n")[1], flush=True)
        json.dump(dict(about="v0+75: 4d profiled here, each run a fresh process", runs=runs), open(LOCAL, "w"), indent=1); return 0
    if a[:1] == ["--harvest"]:
        log = subprocess.run(["gh", "run", "view", a[1], "--log"], capture_output=True, text=True, cwd=AC).stdout.split("\n"); rec = dict(run=a[1], jobs={})
        for job in sorted({l.split("\t")[0] for l in log if "\t" in l}):
            txt = "\n".join(l.split("\t", 2)[2][29:] for l in log if l.startswith(job + "\t") and l.count("\t") >= 2 and "PROFILE4D" in l)
            cpu = next((l.split("FINGERPRINT cpu: ")[1].split(" · ")[0] for l in log if l.startswith(job + "\t") and "FINGERPRINT cpu: " in l), "?")
            if txt: rec["jobs"][job] = dict(cpu=cpu, **parse(txt))
        json.dump(rec, open(CIREC, "w"), indent=1); a = ["--check"]
    if a == ["--check"]: return check()
    print(__doc__); return 2


def parse(txt):
    m = HEAD.search(txt)
    r = dict(total=float(m.group(1)), user=float(m.group(2)), system=float(m.group(3)), Fcum=float(m.group(4)), under=int(m.group(5)), subnormal=int(m.group(6)), arrays=int(m.group(7))) if m else {}
    r["fn"] = {x.group(1): float(x.group(2)) for x in LINE.finditer(txt)}
    return r


def check():
    loc = json.load(open(LOCAL))["runs"]; n = len(loc); out = []
    mean = lambda k: sum(r[k] for r in loc) / n
    tot, Fc = mean("total"), mean("Fcum")
    h1 = Fc >= 0.40 * tot
    out.append(f"H1 here ({n} runs): F's cumulative CPU {Fc:.1f} s of {tot:.1f} s ({100 * Fc / tot:.0f}%): {'held' if h1 else 'broke'}")
    labs = set().union(*[r["fn"] for r in loc]); here = {l: sum(r["fn"].get(l, 0.0) for r in loc) / n for l in labs}
    sub_here = all(r["under"] == 0 and r["subnormal"] == 0 for r in loc)
    out.append(f"H4 here: underflowing operations {[r['under'] for r in loc]} · subnormal values {[r['subnormal'] for r in loc]}: {'0 everywhere' if sub_here else 'NOT 0'}")
    if os.path.exists(CIREC):
        ci = json.load(open(CIREC)); sc = json.load(open(BASE))["runs"].get(ci["run"], {}) if os.path.exists(BASE) else {}
        for job, j in sorted(ci["jobs"].items()):
            s = sc.get(job, {}).get("scales", {}).get("simulator")
            if not s: out.append(f"{job}: no simulator scale"); continue
            ex = {l: j["fn"][l] - here.get(l, 0.0) * s for l in j["fn"]}; pos = sorted(((v, l) for l, v in ex.items() if v > 0), reverse=True); P = sum(v for v, _ in pos)
            top2 = sum(v for v, _ in pos[:2]) / P if P else 0
            t1 = short(pos[0][1]) if pos else "-"
            out.append(f"{job} ({j['cpu']}): total {j['total']:.1f} s ({j['total'] / tot:.2f}× here, the stepper's scale {s:.2f}×) · extra beyond the scale {P:.1f} s · top two "
                       f"{', '.join(f'{short(l)} {v:.1f}' for v, l in pos[:2])} hold {100 * top2:.0f}% (H2 {'held' if top2 >= 0.8 else 'broke'}) · the most: {t1} "
                       f"(H3 {'held' if t1 not in STEPPER else 'broke'}) · underflows {j['under']}, subnormals {j['subnormal']}")
    print("PROFILE4D CHECK v0+75:"); [print("   " + o) for o in out]
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
