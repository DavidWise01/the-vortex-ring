#!/usr/bin/env python3
"""v0+82 · gate line 4dk: what glibc asks the kernel for, counted. 4d's own script runs behind v0+81's wrapper
(tests/heap_pre_v0p81.py: one array of S bytes allocated, written and freed first), from an environment with every MALLOC_*
removed, under `strace -f -c -e trace=brk,mmap,munmap,madvise`; the per-syscall counts are read from strace's summary table.
  S = 1.75 MB  the call: here (under 3,603 mmap and munmap) and on the runners (at least 36,029 of each, one fresh array a call)
  S = 1.55 MB  the known-bad: the trim-and-grow cycle needs at least 72,058 brk (two per trapezoid call) everywhere
If strace is not on the path the line fails; it never skips.
  strace_v0p82.py               the gate (writes nothing)
  strace_v0p82.py --local       the same, and records/strace-local-v0p82.json
  strace_v0p82.py --harvest RUN every job's counts: records/strace-ci-v0p82.json, then the scores"""
import json, os, re, shutil, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); AC = os.path.dirname(HERE)
CALLS = 36029; SIZES = [1750000, 1550000]; CALLS_TRACED = ("brk", "mmap", "munmap", "madvise")
CIREC = os.path.join(AC, "records", "strace-ci-v0p82.json"); LOCAL = os.path.join(AC, "records", "strace-local-v0p82.json")


def start(S, strace):
    fd, out = tempfile.mkstemp(); os.close(fd)
    env = {k: v for k, v in os.environ.items() if not k.startswith("MALLOC_")}
    p = subprocess.Popen([strace, "-f", "-c", "-o", out, "-e", "trace=" + ",".join(CALLS_TRACED), sys.executable,
                          os.path.join(HERE, "heap_pre_v0p81.py"), str(S), os.path.join(HERE, "run_calls_v3.py")],
                         stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, cwd=os.path.join(AC, "scripts"), env=env)
    return p, out


def counts(path):
    c = {}
    for l in open(path):
        t = l.split()
        if len(t) >= 5 and t[-1] in CALLS_TRACED and re.fullmatch(r"\d+", t[3]): c[t[-1]] = int(t[3])
    return {k: c.get(k, 0) for k in CALLS_TRACED}


def main(a):
    if a in ([], ["--local"]):
        strace = shutil.which("strace")
        if not strace:
            print("STRACE82: FAIL · strace is not on the path; the line does not skip"); return 1
        ps = {S: start(S, strace) for S in SIZES}; res = {}
        for S, (p, out) in ps.items():
            p.wait(); res[S] = (counts(out), p.returncode); os.unlink(out)
        ran = all(rc == 0 for _, rc in res.values()); kb = res[1550000][0]["brk"] >= 2 * CALLS
        print(f"STRACE82 KNOWN-BAD v0+82 (a 1.55 MB array freed before 4d's own script, on glibc's defaults: the heap top trimmed and regrown every trapezoid call): "
              f"{'PASS' if kb and ran else 'FAIL'} · at least {2 * CALLS:,} brk calls: {'yes' if kb else 'no'} · both traced copies ran to their end: {'yes' if ran else 'no'}")
        for S in SIZES:
            c, rc = res[S]
            print(f"STRACE82 S={S / 1e6:g} MB (v0+82, not pinned): " + " · ".join(f"{k} {c[k]:,}" for k in CALLS_TRACED) + f" · exit {rc}")
        if a: json.dump({str(S): res[S][0] for S in SIZES}, open(LOCAL, "w"), indent=1)   # only with --local: the gate must not touch tracked records
        return 0 if kb and ran else 1
    if a[:1] == ["--harvest"]:
        log = subprocess.run(["gh", "run", "view", a[1], "--log"], capture_output=True, text=True, cwd=AC).stdout.split("\n"); rec = dict(run=a[1], jobs={})
        for job in sorted({l.split("\t")[0] for l in log if "\t" in l}):
            mine = [l.split("\t", 2)[2] for l in log if l.startswith(job + "\t") and l.count("\t") >= 2]; per = {}
            for l in mine:
                m = re.search(r"STRACE82 S=([0-9.]+) MB \(v0\+82, not pinned\): (.*) · exit", l)
                if m: per[str(int(round(float(m.group(1)) * 1e6)))] = {k: int(v.replace(",", "")) for k, v in re.findall(r"(\w+) ([\d,]+)", m.group(2))}
            cpu = next((l.split("FINGERPRINT cpu: ")[1].split(" · ")[0] for l in mine if "FINGERPRINT cpu: " in l), "?")
            if per: rec["jobs"][job] = dict(cpu=cpu, per=per)
        json.dump(rec, open(CIREC, "w"), indent=1); a = ["--check"]
    if a == ["--check"]:
        sets = [("here", json.load(open(LOCAL)))] + ([(f"{j} ({v['cpu']})", v["per"]) for j, v in sorted(json.load(open(CIREC))["jobs"].items())] if os.path.exists(CIREC) else [])
        for name, p in sets:
            a175, a155 = p["1750000"], p["1550000"]; here = name == "here"
            h12 = (a175["mmap"] < CALLS // 10 and a175["munmap"] < CALLS // 10) if here else (a175["mmap"] >= CALLS and a175["munmap"] >= CALLS)
            print(f"{name}: 1.75 MB mmap {a175['mmap']:,} munmap {a175['munmap']:,} brk {a175['brk']:,} madvise {a175['madvise']:,} "
                  f"({'H1' if here else 'H2'} {'held' if h12 else 'broke'}) · 1.55 MB brk {a155['brk']:,} mmap {a155['mmap']:,} (H3 {'held' if a155['brk'] >= 2 * CALLS else 'broke'})")
        return 0
    print(__doc__); return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
