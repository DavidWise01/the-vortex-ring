#!/usr/bin/env python3
"""v0+76 · what else used the CPU while 4ai ran.

4ai's gate line reads the first line of /proc/stat (bash `head`, no Python) at its start and end. Busy CPU on all cores =
user + nice + system + irq + softirq ticks. The line's own CPU = its Python processes' CPU, from the exit hook (scripts/kindhook).
Other load = busy − the line's own. Steal (time the hypervisor gave to someone else) is printed beside it, not inside it.
/proc/stat is whatever this machine shows: on a CI runner, its VM; in this sandbox, the sandbox.

  otherload_v0p76.py --summary ID T0 T1 HOOK "STAT0" "STAT1"   one OTHERLOAD line, not pinned (gate 4ai); leaves HOOK in place
  otherload_v0p76.py --self-test                            known-bad: a 3 s spinner beside a 3 s line, not part of it, must count as
                                                            2.5 to 3.5 s of other load; control: alone, under 0.5 s (gate 4cz)
  otherload_v0p76.py --local N [--plant]                    4ai N times here, with the hook and /proc/stat; --plant runs a busy loop
                                                            beside it for the whole run: records/otherload-local-v0p76.json
  otherload_v0p76.py --harvest RUN                          every job's OTHERLOAD lines: records/otherload-ci-v0p76.json
  otherload_v0p76.py --check                                both records against the calls (H5–H7, C1)
"""
import json, os, re, signal, subprocess, sys, tempfile, time
HERE = os.path.dirname(os.path.abspath(__file__)); AC = os.path.dirname(HERE); sys.path.insert(0, HERE)
import proctime_v0p74 as PT
TCK = os.sysconf("SC_CLK_TCK")
LOCAL = os.path.join(AC, "records", "otherload-local-v0p76.json"); CIREC = os.path.join(AC, "records", "otherload-ci-v0p76.json")
OL = re.compile(r"OTHERLOAD (\w+) \(v0\+76, not pinned\): line ([\d.]+) s · busy on all cores ([\d.]+) s · the line's own processes ([\d.]+) s · "
                r"other ([-\d.]+) s \(([-\d.]+)% of the line's own\) · steal ([\d.]+) s · cores (\d+)")
SPIN = "import time\nt=time.time()+{s}\nwhile time.time()<t: pass\n"


def stat():
    return open("/proc/stat").readline()


def parse_stat(line):
    v = list(map(int, line.split()[1:]))
    v += [0] * (8 - len(v))
    return sum(v[i] for i in (0, 1, 2, 5, 6)), v[7]


def account(t0, t1, ps, s0, s1):
    b0, st0 = parse_stat(s0); b1, st1 = parse_stat(s1)
    busy = (b1 - b0) / TCK; own = sum(p["cpu"] for p in ps)
    return dict(line=t1 - t0, busy=busy, own=own, other=busy - own, steal=(st1 - st0) / TCK)


def text(i, a):
    return (f"OTHERLOAD {i} (v0+76, not pinned): line {a['line']:.2f} s · busy on all cores {a['busy']:.2f} s · the line's own processes {a['own']:.2f} s · "
            f"other {a['other']:.2f} s ({100 * a['other'] / max(a['own'], 1e-9):.1f}% of the line's own) · steal {a['steal']:.2f} s · cores {os.cpu_count()}")


def run_hooked(cmds, cwd, beside=None):
    """run the line's commands with the hook; optionally a spinner beside them, not hooked, for the line's whole length"""
    hf = tempfile.mktemp(prefix="ol76_"); env = PT.hooked_env(hf)
    plain = {k: v for k, v in env.items() if k != "KIND72_OUT"}
    s0 = stat(); t0 = time.time(); sp = None
    if beside: sp = subprocess.Popen([sys.executable, "-c", beside], env=plain)
    rc = max(subprocess.run(c, cwd=cwd, env=env, capture_output=True, text=True).returncode for c in cmds)
    spcpu = None
    if sp:
        try: os.kill(sp.pid, signal.SIGTERM)   # no poll(): it would reap the child and lose its rusage
        except ProcessLookupError: pass
        _, status, ru = os.wait4(sp.pid, 0); sp.returncode = 0; spcpu = ru.ru_utime + ru.ru_stime
    t1 = time.time(); s1 = stat()
    ps = PT.procs(hf) if os.path.exists(hf) else []
    if os.path.exists(hf): os.remove(hf)
    a = account(t0, t1, ps, s0, s1); a["rc"] = rc
    if spcpu is not None: a["planted_cpu"] = spcpu
    return a


def main(a):
    if a[:1] == ["--summary"]:
        i, t0, t1, hf, s0, s1 = a[1], float(a[2]), float(a[3]), a[4], a[5], a[6]
        ps = PT.procs(hf) if os.path.exists(hf) else []
        print(text(i, account(t0, t1, ps, s0, s1))); return 0
    if a == ["--self-test"]:
        line = [[sys.executable, "-c", SPIN.format(s=3)]]
        p = run_hooked(line, AC, beside=SPIN.format(s=3)); c = run_hooked(line, AC)
        ok = p["rc"] == 0 and c["rc"] == 0 and 2.5 <= p["other"] <= 3.5 and c["other"] < 0.5
        print(f"OTHERLOAD SELF-TEST v0+76 (a 3 s spinner beside a 3 s line, not part of it; and the line alone): {'PASS' if ok else 'FAIL'} · "
              f"the spinner counted as 2.5 to 3.5 s of other load: {'yes' if 2.5 <= p['other'] <= 3.5 else 'NO'} · alone, under 0.5 s: {'yes' if c['other'] < 0.5 else 'NO'}")
        print(f"OTHERLOAD SELF-TEST numbers (not pinned): beside: line {p['line']:.2f} s, own {p['own']:.2f} s, other {p['other']:.2f} s, steal {p['steal']:.2f} s · "
              f"alone: line {c['line']:.2f} s, own {c['own']:.2f} s, other {c['other']:.2f} s, steal {c['steal']:.2f} s")
        return 0 if ok else 1
    if a[:1] == ["--local"]:
        n = int(a[1]); plant = "--plant" in a; rec = json.load(open(LOCAL)) if os.path.exists(LOCAL) else dict(about="v0+76: 4ai here with the hook and /proc/stat", plain=[], planted=[])
        cmds = [[sys.executable] + c for c in PT.LINES["4ai"]]
        for _ in range(n):
            r = run_hooked(cmds, os.path.join(AC, "scripts"), beside=SPIN.format(s=100000) if plant else None)
            rec["planted" if plant else "plain"].append({k: round(v, 3) for k, v in r.items()})
            print(text("4ai" + ("+loop" if plant else ""), r) + (f" · the loop's own CPU {r['planted_cpu']:.2f} s" if plant else ""), flush=True)
        json.dump(rec, open(LOCAL, "w"), indent=1); return 0
    if a[:1] == ["--harvest"]:
        log = subprocess.run(["gh", "run", "view", a[1], "--log"], capture_output=True, text=True, cwd=AC).stdout.split("\n"); rec = dict(run=a[1], jobs={})
        for l in log:
            p = l.split("\t", 2)
            if len(p) < 3: continue
            m = OL.search(p[2]); j = rec["jobs"].setdefault(p[0], {})
            if "FINGERPRINT cpu: " in p[2]: j["cpu"] = p[2].split("FINGERPRINT cpu: ")[1].split(" · ")[0]
            if m: j[m.group(1)] = dict(line=float(m.group(2)), busy=float(m.group(3)), own=float(m.group(4)), other=float(m.group(5)), steal=float(m.group(7)), cores=int(m.group(8)))
            if "OTHERLOAD SELF-TEST numbers" in p[2]: j["selftest"] = p[2][29:].strip()
        rec["jobs"] = {k: v for k, v in rec["jobs"].items() if "4ai" in v}
        json.dump(rec, open(CIREC, "w"), indent=1); a = ["--check"]
    if a == ["--check"]:
        loc = json.load(open(LOCAL)); out = []
        pl = loc["plain"]; slow = max(pl, key=lambda r: r["line"]); most = max(pl, key=lambda r: r["other"])
        out.append(f"H5 here, {len(pl)} plain runs: lines {', '.join(f'{r['line']:.0f}' for r in pl)} s · other {', '.join(f'{r['other']:.1f}' for r in pl)} s · the slowest has the most: {'held' if slow is most else 'broke'}")
        for r in loc["planted"]:
            near = abs(r["other"] - r["planted_cpu"]) <= 0.15 * r["planted_cpu"]; longer = all(r["line"] > q["line"] for q in pl)
            out.append(f"H6 planted: other {r['other']:.1f} s against the loop's own {r['planted_cpu']:.1f} s ({'within' if near else 'NOT within'} 15%) · line {r['line']:.0f} s ({'longer than' if longer else 'NOT longer than'} every plain run): {'held' if near and longer else 'broke'}")
        if os.path.exists(CIREC):
            for job, j in sorted(json.load(open(CIREC))["jobs"].items()):
                x = j["4ai"]; out.append(f"{job} ({j.get('cpu', '?')}): 4ai line {x['line']:.0f} s · own {x['own']:.0f} s · other {x['other']:.1f} s ({100 * x['other'] / x['own']:.1f}%: C1 {'held' if x['other'] < 0.1 * x['own'] else 'broke'}) · steal {x['steal']:.1f} s · {j.get('selftest', '')}")
        print("OTHERLOAD CHECK v0+76:"); [print("   " + o) for o in out]; return 0
    print(__doc__); return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
