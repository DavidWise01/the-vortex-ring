#!/usr/bin/env python3
"""v0+83 · gate line 4dm: the third temporary. With nothing freed first (S = 0) the runners give 749 faults per trapezoid call;
with 1.75 MB freed first they give 1,139.85 and four brk a call (v0+82), so one more allocation joins the heap when glibc's mmap
threshold is raised past it. If it lies between 1,601,536 and 1,753,088 bytes it is mapped fresh on every call under the
defaults: at least 36,029 mmap, with few of its pages touched (faults stay near 749). 4d's own script runs behind v0+81's wrapper
with S = 0, every MALLOC_* removed, under `strace -f -c -e trace=brk,mmap,munmap,madvise`, with the exit hook counting its faults
in the same run.
Known-bad: the same copy with MALLOC_MMAP_THRESHOLD_=4096 maps every temporary fresh, so it must show at least 72,058 mmap.
  strace_v0p83.py               the gate (writes nothing)
  strace_v0p83.py --local       the same, and records/strace-local-v0p83.json
  strace_v0p83.py --harvest RUN every job's counts: records/strace-ci-v0p83.json, then the scores"""
import json, os, re, shutil, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); AC = os.path.dirname(HERE); sys.path.insert(0, HERE)
import strace_v0p82 as S2, faults_v0p78 as F8
CALLS = 36029; CASES = {"defaults": {}, "mmap4096": {"MALLOC_MMAP_THRESHOLD_": "4096"}}
LOCAL = os.path.join(AC, "records", "strace-local-v0p83.json"); CIREC = os.path.join(AC, "records", "strace-ci-v0p83.json")


def start(extra, strace):
    fd, out = tempfile.mkstemp(); os.close(fd); fd, hook = tempfile.mkstemp(); os.close(fd)
    env = {k: v for k, v in os.environ.items() if not k.startswith("MALLOC_")}; env.update(extra)
    env.update(KIND72_OUT=hook, PYTHONPATH=os.path.join(AC, "scripts", "kindhook") + (":" + env["PYTHONPATH"] if env.get("PYTHONPATH") else ""))
    p = subprocess.Popen([strace, "-f", "-c", "-o", out, "-e", "trace=" + ",".join(S2.CALLS_TRACED), sys.executable,
                          os.path.join(HERE, "heap_pre_v0p81.py"), "0", os.path.join(HERE, "run_calls_v3.py")],
                         stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, cwd=os.path.join(AC, "scripts"), env=env)
    return p, out, hook


def finish(p, out, hook):
    p.wait(); c = S2.counts(out); rows = [l.split() for l in open(hook) if l.strip()]; os.unlink(out); os.unlink(hook)
    me = [r for r in rows if r[3].endswith("run_calls_v3.py")]
    return c, (int(me[-1][13]) / CALLS if me else None), p.returncode


def main(a):
    if a in ([], ["--local"]):
        strace = shutil.which("strace")
        if not strace:
            print("STRACE83: FAIL · strace is not on the path; the line does not skip"); return 1
        ps = {k: start(v, strace) for k, v in CASES.items()}; res = {k: finish(*ps[k]) for k in CASES}; probe = F8.probe()
        ran = all(r[2] == 0 and r[1] is not None for r in res.values()); kb = res["mmap4096"][0]["mmap"] >= 2 * CALLS
        print(f"STRACE83 KNOWN-BAD v0+83 (MALLOC_MMAP_THRESHOLD_=4096 under 4d's own script, nothing freed first: every temporary mapped fresh): "
              f"{'PASS' if kb and ran else 'FAIL'} · at least {2 * CALLS:,} mmap calls: {'yes' if kb else 'no'} · both traced copies ran to their end: {'yes' if ran else 'no'}")
        for k in CASES:
            c, per, rc = res[k]
            print(f"STRACE83 {k} (v0+83, not pinned): " + " · ".join(f"{n} {c[n]:,}" for n in S2.CALLS_TRACED)
                  + (f" · {per:.2f} faults per trapezoid call" if per is not None else " · no hook record") + f" · probe {probe:.0f} · exit {rc}")
        if a: json.dump({k: dict(res[k][0], per=res[k][1]) for k in CASES} | {"probe": probe}, open(LOCAL, "w"), indent=1)   # only with --local
        return 0 if kb and ran else 1
    if a[:1] == ["--harvest"]:
        log = subprocess.run(["gh", "run", "view", a[1], "--log"], capture_output=True, text=True, cwd=AC).stdout.split("\n"); rec = dict(run=a[1], jobs={})
        for job in sorted({l.split("\t")[0] for l in log if "\t" in l}):
            mine = [l.split("\t", 2)[2] for l in log if l.startswith(job + "\t") and l.count("\t") >= 2]; per = {}; probe = None
            for l in mine:
                m = re.search(r"STRACE83 (\w+) \(v0\+83, not pinned\): (.*?) · ([0-9.]+) faults per trapezoid call · probe (\d+)", l)
                if m:
                    per[m.group(1)] = {k: int(v.replace(",", "")) for k, v in re.findall(r"(\w+) ([\d,]+)", m.group(2))} | {"per": float(m.group(3))}; probe = int(m.group(4))
            cpu = next((l.split("FINGERPRINT cpu: ")[1].split(" · ")[0] for l in mine if "FINGERPRINT cpu: " in l), "?")
            if per: rec["jobs"][job] = dict(cpu=cpu, probe=probe, **per)
        json.dump(rec, open(CIREC, "w"), indent=1); a = ["--check"]
    if a == ["--check"]:
        sets = [("here", json.load(open(LOCAL)))] + ([(f"{j} ({v['cpu']})", v) for j, v in sorted(json.load(open(CIREC))["jobs"].items())] if os.path.exists(CIREC) else [])
        for name, v in sets:
            d, m = v["defaults"], v["mmap4096"]; here = name == "here"
            h = d["mmap"] < CALLS // 10 if here else d["mmap"] >= CALLS
            s = (f"{name}: nothing freed: mmap {d['mmap']:,} munmap {d['munmap']:,} brk {d['brk']:,}, {d['per']:.2f} faults per call "
                 f"({'H3' if here else 'H1'} {'held' if h else 'broke'}" + ("" if here else f"; H2 {'held' if abs(d['per'] - 749.15) <= 74.9 else 'broke'}")
                 + f") · threshold 4096: mmap {m['mmap']:,} (H4 {'held' if m['mmap'] >= 2 * CALLS else 'broke'}) · probe {v['probe']}")
            print(s)
        return 0
    print(__doc__); return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
