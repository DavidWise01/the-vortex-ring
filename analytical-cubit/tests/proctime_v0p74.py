#!/usr/bin/env python3
"""v0+74 · is 4ai's and 4d's CI offset inside their processes, and is it work?

scripts/kindhook, with KIND72_OUT set, makes every Python process write, as it exits: its exit time, when it was exec'd, when the hook
loaded, its own CPU (user + system), and the bytes it read and wrote. For one gate line, from its start T0 to its end T1:
  alive    the union of the processes' [exec, exit] intervals, inside [T0, T1]: the time some Python process of the line was running
  outside  line − alive: shell, start-up before exec, anything not Python
  cpu      the processes' own CPU, summed (two workers at once can sum past the line's wall)
  startup  exec → hook, summed: the interpreter's start before site-packages
Gap ≈ alive ⇒ the time is inside the processes. cpu ≈ alive (one process) ⇒ work, not waiting.

  proctime_v0p74.py --summary ID T0 T1 HOOK   one PROCTIME line, not pinned (gate lines 4ai and 4d)
  proctime_v0p74.py --self-test               known-bad: 30 s of sleep planted in a copy of 4d's script, which then stops; and the
                                              copy unplanted. One pinned verdict line, one line of numbers not pinned (gate line 4ct)
  proctime_v0p74.py --full-plant              once, as a record: the sleep planted, then the whole of 4d's script
  proctime_v0p74.py --local N                 4ai and 4d, N times each here, with the hook: records/proctime-local-v0p74.json
  proctime_v0p74.py --harvest RUN             every job: log gap, PROCTIME fields: records/proctime-ci-v0p74.json
  proctime_v0p74.py --check                   both records against the calls (H1–H3, C1, C3)
"""
import json, os, re, shutil, subprocess, sys, tempfile, time

HERE = os.path.dirname(os.path.abspath(__file__)); AC = os.path.dirname(HERE); sys.path.insert(0, HERE)
HOOK = os.path.join(AC, "scripts", "kindhook")
LOCAL = os.path.join(AC, "records", "proctime-local-v0p74.json"); CIREC = os.path.join(AC, "records", "proctime-ci-v0p74.json")
LINES = {"4d": [["../tests/run_calls_v3.py"]], "4ai": [["../scripts/known_bad_steps.py", "--self-test"], ["../scripts/known_bad_steps.py"]]}
GATE_ENV = dict(OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1", OPENBLAS_CORETYPE="Haswell")
PT = re.compile(r"PROCTIME (\w+) \(v0\+74, not pinned\): line ([\d.]+) s · alive ([\d.]+) s \([\d.]+%\) · cpu ([\d.]+) s · startup ([\d.]+) s · "
                r"read ([\d.-]+) MB · written ([\d.-]+) MB · procs (\d+) · cpus (\d+) · threads/core (\d+)")


def topo():
    try: tpc = len(open("/sys/devices/system/cpu/cpu0/topology/thread_siblings_list").read().strip().replace("-", ",").split(","))
    except Exception: tpc = 0
    try:
        sib = open("/sys/devices/system/cpu/cpu0/topology/thread_siblings_list").read().strip()
        if "-" in sib: a, b = map(int, sib.split("-")); tpc = b - a + 1
    except Exception: pass
    return os.cpu_count() or 0, tpc


def procs(hookfile):
    out = []
    for l in open(hookfile):
        p = l.split()
        if len(p) < 13: continue   # the v0+74 hook writes 13 fields
        out.append(dict(exit=float(p[0]), exec=float(p[5]), hook=float(p[6]), cpu=float(p[7]), rb=int(p[9]), wb=int(p[10]), script=os.path.basename(p[3])))
    return out


def summarize(t0, t1, ps):
    iv = sorted((max(t0, p["exec"]), min(t1, p["exit"])) for p in ps if p["exec"] > 0)
    alive, cur = 0.0, None
    for a, b in iv:
        if b <= a: continue
        if cur and a <= cur[1]: cur[1] = max(cur[1], b)
        else:
            if cur: alive += cur[1] - cur[0]
            cur = [a, b]
    if cur: alive += cur[1] - cur[0]
    rb = sum(p["rb"] for p in ps if p["rb"] >= 0); wb = sum(p["wb"] for p in ps if p["wb"] >= 0)
    return dict(line=t1 - t0, alive=alive, cpu=sum(p["cpu"] for p in ps), startup=sum(max(0.0, p["hook"] - p["exec"]) for p in ps if p["exec"] > 0),
                read_mb=rb / 1e6, written_mb=wb / 1e6, procs=len(ps))


def line_text(i, s):
    n, tpc = topo()
    return (f"PROCTIME {i} (v0+74, not pinned): line {s['line']:.2f} s · alive {s['alive']:.2f} s ({100 * s['alive'] / max(s['line'], 1e-9):.1f}%) · cpu {s['cpu']:.2f} s · "
            f"startup {s['startup']:.2f} s · read {s['read_mb']:.1f} MB · written {s['written_mb']:.1f} MB · procs {s['procs']} · cpus {n} · threads/core {tpc}")


def hooked_env(hookfile):
    pp = os.environ.get("PYTHONPATH")
    return dict(os.environ, **GATE_ENV, KIND72_OUT=hookfile, PYTHONPATH=HOOK + (":" + pp if pp else ""))


def run_line(cmds, cwd):
    hf = tempfile.mktemp(prefix="pt74_"); env = hooked_env(hf); t0 = time.time()
    rc = max(subprocess.run([sys.executable] + c, cwd=cwd, env=env, capture_output=True, text=True).returncode for c in cmds)
    t1 = time.time(); ps = procs(hf) if os.path.exists(hf) else []
    if os.path.exists(hf): os.remove(hf)
    return dict(summarize(t0, t1, ps), rc=rc)


def planted(sleep, stop=True):
    tmp = tempfile.mkdtemp(prefix="pt74p_"); os.makedirs(os.path.join(tmp, "tests"))
    os.symlink(os.path.join(AC, "sim"), os.path.join(tmp, "sim")); os.makedirs(os.path.join(tmp, "records"))
    shutil.copy(os.path.join(AC, "records", "results-v0p1.json"), os.path.join(tmp, "records"))   # the script reads it, and writes results-v0p3.json beside it
    src = open(os.path.join(HERE, "run_calls_v3.py")).read(); anchor = "import dot5 as d\n"
    assert src.count(anchor) == 1
    plant = (f"import time as _pt; _pt.sleep({sleep})\n" if sleep else "") + ("raise SystemExit(0)\n" if stop else "")
    open(os.path.join(tmp, "tests", "run_calls_v3.py"), "w").write(src.replace(anchor, anchor + plant))
    s = run_line([[os.path.join(tmp, "tests", "run_calls_v3.py")]], os.path.join(AC, "scripts"))
    shutil.rmtree(tmp, ignore_errors=True)
    return s


def harvest(run):
    import ci_time_v0p71 as CT
    log = subprocess.run(["gh", "run", "view", run, "--log"], capture_output=True, text=True, cwd=AC).stdout.split("\n"); rec = dict(run=run, jobs={})
    for job in sorted({l.split("\t")[0] for l in log if "\t" in l}):
        pairs = []
        for l in log:
            p = l.split("\t")
            if len(p) >= 3 and p[0] == job: s = p[2].lstrip("\ufeff"); pairs.append((CT.ts(s[:28].rstrip("Z")[:26] + "Z"), s[29:]))
        i0 = next((k for k, (_, x) in enumerate(pairs) if x.startswith("1 compile:")), None)
        i1 = next((k for k, (_, x) in enumerate(pairs) if i0 is not None and k > i0 and x in ("GATE: PASS", "GATE: FAIL")), None)
        if i0 is None or i1 is None: continue
        seg = pairs[i0:i1 + 1]; gaps = CT.times(seg)
        cpu = next((x.split("FINGERPRINT cpu: ")[1].split(" · ")[0] for _, x in pairs if "FINGERPRINT cpu: " in x), "?")
        j = dict(cpu=cpu, lines={})
        for _, x in seg:
            m = PT.search(x)
            if m:
                i = m.group(1); j["lines"][i] = dict(gap=round(gaps.get(i, 0), 2), line=float(m.group(2)), alive=float(m.group(3)), cpu=float(m.group(4)), startup=float(m.group(5)),
                                                     read_mb=float(m.group(6)), written_mb=float(m.group(7)), procs=int(m.group(8)), cpus=int(m.group(9)), tpc=int(m.group(10)))
        sm = next((x for _, x in seg if "PROCTIME SELF-TEST numbers" in x), None)
        if sm: j["selftest"] = sm.strip()
        rec["jobs"][job] = j
    json.dump(rec, open(CIREC, "w"), indent=1)


def check():
    loc = json.load(open(LOCAL)); ci = json.load(open(CIREC)) if os.path.exists(CIREC) else None; ok = True; out = []
    for i in ("4ai", "4d"):
        rs = loc["runs"][i]; walls = [r["line"] for r in rs]
        al = min(r["alive"] / r["line"] for r in rs); spread = (max(walls) - min(walls)) / min(walls)
        cpu = min(r["cpu"] / r["alive"] for r in rs) if i == "4d" else min(r["cpu"] / r["line"] for r in rs)
        h1 = al >= 0.97 and spread <= 0.05 and (cpu >= 0.90 if i == "4d" else cpu >= 1.6)
        out.append(f"H1 {i} here: alive ≥ {100 * al:.1f}% of the line, line walls within {100 * spread:.1f}%, " + (f"cpu/alive ≥ {cpu:.2f}" if i == "4d" else f"cpu/line ≥ {cpu:.2f}") + f": {'held' if h1 else 'broke'}")
    if ci:
        for job, j in sorted(ci["jobs"].items()):
            for i in ("4ai", "4d"):
                L = j["lines"].get(i)
                if not L: out.append(f"{job} {i}: no PROCTIME line"); ok = False; continue
                h2 = L["alive"] >= 0.95 * L["gap"]
                loc4 = sum(r["cpu"] for r in loc["runs"][i]) / len(loc["runs"][i])
                extra = f" · cpu/alive {L['cpu'] / L['alive']:.2f}" + (f" (H3 {'held' if L['cpu'] >= 0.9 * L['alive'] else 'broke'})" if i == "4d" else "")
                out.append(f"{job} ({j['cpu']}, {L['cpus']} cpus, {L['tpc']} threads/core) {i}: gap {L['gap']:.1f} s · line {L['line']:.1f} · alive {L['alive']:.1f} ({100 * L['alive'] / L['gap']:.1f}% of the gap: H2 {'held' if h2 else 'broke'}){extra} · cpu here {loc4:.1f} → CI {L['cpu']:.1f} ({L['cpu'] / loc4:.2f}×)")
    print("PROCTIME CHECK v0+74:"); [print("   " + o) for o in out]
    return ok


def main(a):
    if a[:1] == ["--summary"]:
        i, t0, t1, hf = a[1], float(a[2]), float(a[3]), a[4]
        ps = procs(hf) if os.path.exists(hf) else []
        print(line_text(i, summarize(t0, t1, ps)))
        if os.path.exists(hf) and os.environ.get("KIND78_ALL"):   # v0+78: keep the line's records in the whole-gate file
            open(os.environ["KIND78_ALL"], "a").write(open(hf).read())
        if os.path.exists(hf): os.remove(hf)
        return 0
    if a == ["--self-test"]:
        p = planted(30); u = planted(0)
        ok = p["rc"] == 0 and u["rc"] == 0 and p["alive"] >= 30 and p["cpu"] < 2 and p["line"] - p["alive"] < 1 and u["alive"] < 2
        print(f"PROCTIME SELF-TEST v0+74 (30 s of sleep planted in a copy of 4d's script, which then stops; and the copy unplanted): {'PASS' if ok else 'FAIL'} · "
              f"the sleep inside the process: {'yes' if p['alive'] >= 30 else 'NO'} · in its CPU: {'no' if p['cpu'] < 2 else 'YES'} · outside the process under 1 s: {'yes' if p['line'] - p['alive'] < 1 else 'NO'} · "
              f"unplanted alive under 2 s: {'yes' if u['alive'] < 2 else 'NO'}")
        print(f"PROCTIME SELF-TEST numbers (not pinned): planted: line {p['line']:.2f} s, alive {p['alive']:.2f} s, cpu {p['cpu']:.2f} s · unplanted: line {u['line']:.2f} s, alive {u['alive']:.2f} s, cpu {u['cpu']:.2f} s")
        return 0 if ok else 1
    if a == ["--full-plant"]:
        p = planted(30, stop=False); print(line_text("4d+sleep30", p) + f" · exit {p['rc']}"); return 0
    if a[:1] == ["--local"]:
        n = int(a[1]); rec = dict(about="v0+74: 4ai and 4d run alone here with scripts/kindhook, gate environment, from scripts/", host=topo(), runs={i: [] for i in LINES})
        for k in range(n):
            for i, cmds in LINES.items():
                s = run_line(cmds, os.path.join(AC, "scripts")); rec["runs"][i].append({x: round(v, 3) for x, v in s.items()}); print(line_text(i, s), flush=True)
        json.dump(rec, open(LOCAL, "w"), indent=1); return 0
    if a[:1] == ["--harvest"]:
        harvest(a[1]); a = ["--check"]
    if a == ["--check"]:
        return 0 if check() else 1
    print(__doc__); return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
