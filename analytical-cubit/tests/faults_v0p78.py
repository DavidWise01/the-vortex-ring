#!/usr/bin/env python3
"""v0+78 · the allocator's own switch: is it glibc handing trapezoid's temporaries fresh pages?

v0+77's fault counter (tests/faults_v0p77.py) on 4d's copy, each in a fresh process, under:
  mmap64    MALLOC_MMAP_THRESHOLD_=67108864: blocks under 64 MB come from glibc's reused heap, never a fresh mmap
  nohuge    numpy's huge-page advice off (numpy._core.multiarray._set_madvise_hugepage(False) before the script)
  mmap4k    known-bad: MALLOC_MMAP_THRESHOLD_=4096: every block of 4 KB or more is a fresh mmap, so trapezoid's two
            1.6 MB temporaries are fresh every call. It must count at least 1.8 × the faults of one fresh 1.6 MB array on the
            same machine (the probe: np.empty(200001) filled, same setting, median of 5). (Not "700" any more: v0+78 found this
            sandbox's kernel maps anonymous memory 16 KB per fault (mTHP), so one fresh array is 103 faults here, 391 at 4 KB.)
  bare      the bare loop, default environment, as the reference
and one line of versions: Python, numpy, glibc, kernel, transparent huge pages, NPY_ENABLE_CPU_FEATURES.
  faults_v0p78.py               one pinned verdict line, five lines not pinned (gate 4dc)
  faults_v0p78.py --harvest RUN every job's lines: records/faults78-ci-v0p78.json, then --check
  faults_v0p78.py --local       once here: records/faults78-local-v0p78.json
  faults_v0p78.py --check       the records against the calls (H1–H5)
"""
import json, os, platform, re, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); AC = os.path.dirname(HERE); sys.path.insert(0, HERE)
import faults_v0p77 as F7
LOCAL = os.path.join(AC, "records", "faults78-local-v0p78.json"); CIREC = os.path.join(AC, "records", "faults78-ci-v0p78.json")
VAR = {"mmap64": dict(MALLOC_MMAP_THRESHOLD_="67108864"), "nohuge": dict(FAULTS78_NOHUGE="1"), "mmap4k": dict(MALLOC_MMAP_THRESHOLD_="4096")}
VL = re.compile(r"FAULTS78 (mmap64|nohuge|mmap4k|bare) \(v0\+78, not pinned\): calls (\d+) · wall ([\d.]+) ms/call · user ([\d.]+) ms/call · system ([\d.]+) ms/call · minor faults ([\d.]+)/call")
VV = re.compile(r"FAULTS78 versions \(v0\+78, not pinned\): (.*)")


def run(part, extra):
    r = subprocess.run([sys.executable, F7.__file__, "--part", part], capture_output=True, text=True, cwd=os.path.join(AC, "scripts"),
                       env=dict(os.environ, **F7.GATE_ENV, **extra))
    return json.loads(r.stdout)


PROBE = """import numpy as np, resource, statistics
def f():
    r0 = resource.getrusage(resource.RUSAGE_SELF).ru_minflt; a = np.empty(200001); a[:] = 1.0
    return resource.getrusage(resource.RUSAGE_SELF).ru_minflt - r0
print(statistics.median([f() for _ in range(5)]))"""


def probe():
    r = subprocess.run([sys.executable, "-c", PROBE], capture_output=True, text=True, env=dict(os.environ, MALLOC_MMAP_THRESHOLD_="4096"))
    return float(r.stdout.strip())


def mthp():
    out = []
    for kb in (16, 32, 64, 128):
        try: s = open(f"/sys/kernel/mm/transparent_hugepage/hugepages-{kb}kB/enabled").read(); out.append(f"{kb}kB {s[s.index('[') + 1:s.index(']')]}")
        except Exception: pass
    return ", ".join(out) or "none listed"


def versions():
    import numpy
    try: thp = open("/sys/kernel/mm/transparent_hugepage/enabled").read().strip()
    except Exception: thp = "?"
    return (f"python {platform.python_version()} · numpy {numpy.__version__} · {os.confstr('CS_GNU_LIBC_VERSION')} · kernel {platform.release()} · "
            f"transparent huge pages {thp} · small anonymous folios {mthp()} · NPY_ENABLE_CPU_FEATURES {os.environ.get('NPY_ENABLE_CPU_FEATURES', '(unset)')}")


def text(name, a):
    n = max(a["n"], 1)
    return (f"FAULTS78 {name} (v0+78, not pinned): calls {a['n']} · wall {1e3 * a['wall'] / n:.3f} ms/call · user {1e3 * a['user'] / n:.3f} ms/call · "
            f"system {1e3 * a['system'] / n:.3f} ms/call · minor faults {a['minor'] / n:.2f}/call" + (f" · exit {a['rc']}" if "rc" in a else ""))


def parse(txt):
    out = {m.group(1): dict(n=int(m.group(2)), wall_ms=float(m.group(3)), user_ms=float(m.group(4)), system_ms=float(m.group(5)), minor_per=float(m.group(6))) for m in VL.finditer(txt)}
    v = VV.search(txt)
    if v: out["versions"] = v.group(1)
    p = re.search(r"FAULTS78 probe \(v0\+78, not pinned\): one fresh 1.6 MB array, filled, with the same setting: (\d+) faults", txt)
    if p: out["probe"] = int(p.group(1))
    return out


def main(a):
    if a == [] or a == ["--local"]:
        r = {k: run("ctx", e) for k, e in VAR.items()}; r["bare"] = run("bare", {}); pb = probe()
        per = r["mmap4k"]["minor"] / r["mmap4k"]["n"]; kb = pb >= 50 and per >= 1.8 * pb
        ran = all(r[k]["rc"] == 0 and r[k]["n"] >= 36000 for k in VAR); ok = kb and ran
        lines = [f"FAULTS78 KNOWN-BAD v0+78 (MALLOC_MMAP_THRESHOLD_=4096 inside 4d's copy: every block of 4 KB or more a fresh mmap): {'PASS' if ok else 'FAIL'} · "
                 f"at least 1.8 times one fresh 1.6 MB array's faults per trapezoid call (two fresh temporaries): {'yes' if kb else 'NO'} · all three copies of 4d ran to their end: {'yes' if ran else 'NO'}",
                 f"FAULTS78 probe (v0+78, not pinned): one fresh 1.6 MB array, filled, with the same setting: {pb:.0f} faults · trapezoid inside 4d with it: {per:.2f} per call ({per / max(pb, 1):.2f} arrays)"]
        lines += [text(k, r[k]) for k in ("mmap64", "nohuge", "mmap4k", "bare")] + [f"FAULTS78 versions (v0+78, not pinned): {versions()}"]
        print("\n".join(lines))
        if a == ["--local"]: json.dump(dict(about="v0+78: the allocator variants here, once", parts=parse("\n".join(lines))), open(LOCAL, "w"), indent=1)
        return 0 if ok else 1
    if a[:1] == ["--harvest"]:
        log = subprocess.run(["gh", "run", "view", a[1], "--log"], capture_output=True, text=True, cwd=AC).stdout.split("\n"); rec = dict(run=a[1], jobs={})
        for job in sorted({l.split("\t")[0] for l in log if "\t" in l}):
            txt = "\n".join(l.split("\t", 2)[2][29:] for l in log if l.startswith(job + "\t") and l.count("\t") >= 2 and "FAULTS" in l)
            cpu = next((l.split("FINGERPRINT cpu: ")[1].split(" · ")[0] for l in log if l.startswith(job + "\t") and "FINGERPRINT cpu: " in l), "?")
            if "FAULTS78" in txt: rec["jobs"][job] = dict(cpu=cpu, parts=parse(txt), v77=F7.parse(txt))
        json.dump(rec, open(CIREC, "w"), indent=1); a = ["--check"]
    if a == ["--check"]:
        out = []; L = json.load(open(LOCAL))["parts"]
        out.append(f"here: one fresh array {L.get('probe', '?')} faults · " + L["versions"] + " · " + " · ".join(f"{k} {L[k]['minor_per']:.2f} faults/call, {L[k]['wall_ms']:.3f} ms" for k in ("mmap64", "nohuge", "mmap4k", "bare")))
        if os.path.exists(CIREC):
            for job, j in sorted(json.load(open(CIREC))["jobs"].items()):
                p = j["parts"]; d7 = j["v77"].get("inside 4d", {})
                h3 = p["mmap64"]["minor_per"] < 1 and abs(p["mmap64"]["wall_ms"] - p["bare"]["wall_ms"]) <= 0.25 * p["bare"]["wall_ms"]
                h4 = d7 and abs(p["nohuge"]["minor_per"] - d7["minor_per"]) <= 0.05 * d7["minor_per"]
                out.append(f"{job} ({j['cpu']}): {p.get('versions', '?')} · default {d7.get('minor_per', -1):.2f} faults/call, {d7.get('wall_ms', -1):.3f} ms · "
                           f"mmap64 {p['mmap64']['minor_per']:.2f}, {p['mmap64']['wall_ms']:.3f} ms (bare {p['bare']['wall_ms']:.3f}; H3 {'held' if h3 else 'broke'}) · "
                           f"nohuge {p['nohuge']['minor_per']:.2f} (H4 {'held' if h4 else 'broke'}) · mmap4k {p['mmap4k']['minor_per']:.2f} (one fresh array {p.get('probe', '?')})")
        print("FAULTS78 CHECK v0+78:"); [print("   " + o) for o in out]; return 0
    print(__doc__); return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
