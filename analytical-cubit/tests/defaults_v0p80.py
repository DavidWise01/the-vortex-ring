#!/usr/bin/env python3
"""v0+80 · gate line 4dg: glibc's defaults make 4d itself refault, as a verdict. From v0+80 both CI jobs run their gate with the pair
(MALLOC_TRIM_THRESHOLD_=268435456, MALLOC_MMAP_THRESHOLD_=67108864). This line runs 4d's own script (tests/run_calls_v3.py, the
gate line 4d) once more, in a fresh process whose environment has every MALLOC_* variable removed, with the exit hook counting its
minor faults, and requires at least 1.8 times the probe's count (one fresh 1.6 MB array on the same machine) per trapezoid call
(36,029 calls: two fresh 1.6 MB temporaries every call).
Why 4d itself and not 4df's copy: in this turn's first local gate on glibc's defaults, 4df's "default" copy (v0+77's counter
around trapezoid) gave 0.06 faults per call while 4d's own run gave 749. Whether glibc hands the temporaries back depends on the
heap the process has built before them, and the copy builds a different one (tombstone 145).
Its own known-bad: the same judgment on a reading of 0.01 faults per call (as if the pair had leaked in) must FAIL.
  defaults_v0p80.py           the verdict (about one 4d run; exit 1 on FAIL)"""
import os, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); AC = os.path.dirname(HERE); sys.path.insert(0, HERE)
import faults_v0p78 as F8
FLOOR, CALLS = 1.8, 36029


def run4d():
    """4d's script on glibc's defaults; returns (minor faults, process CPU seconds, exit code) from the exit hook"""
    fd, out = tempfile.mkstemp(); os.close(fd)
    env = {k: v for k, v in os.environ.items() if not k.startswith("MALLOC_")}
    env.update(KIND72_OUT=out, PYTHONPATH=os.path.join(AC, "scripts", "kindhook") + (":" + env["PYTHONPATH"] if env.get("PYTHONPATH") else ""))
    r = subprocess.run([sys.executable, os.path.join(HERE, "run_calls_v3.py")], capture_output=True, text=True, cwd=os.path.join(AC, "scripts"), env=env)
    rows = [l.split() for l in open(out) if l.strip()]; os.unlink(out)
    me = [x for x in rows if x[3].endswith("run_calls_v3.py")]
    if not me: return None, None, r.returncode
    return int(me[-1][13]), float(me[-1][7]), r.returncode


def judge(per, probe): return per >= FLOOR * probe


def main():
    minflt, cpu, rc = run4d(); probe = F8.probe()
    if minflt is None:
        print(f"DEFAULTS80: FAIL · the exit hook recorded no run of 4d's script (exit {rc})"); return 1
    per = minflt / CALLS; ok = judge(per, probe) and rc == 0; st = judge(0.01, probe)
    good = ok and st is False
    print(f"DEFAULTS80 KNOWN-BAD v0+80 (glibc's defaults under 4d's own script, from an environment with every MALLOC_* removed): "
          f"{'PASS' if good else 'FAIL'} · at least {FLOOR} times one fresh 1.6 MB array's faults per trapezoid call: {'yes' if ok else 'no'} · "
          f"self-test with a reading of 0.01 per call: {'FAIL, as it must' if st is False else 'passed, which it must not'}")
    v = {k: os.environ[k] for k in sorted(os.environ) if k == "GLIBC_TUNABLES" or k.startswith("MALLOC_")}
    print(f"DEFAULTS80 reading (v0+80, not pinned): 4d's script {minflt} minor faults, {per:.2f} per trapezoid call · {cpu:.1f} s CPU · "
          f"probe {probe:.0f} · {per / probe:.2f} arrays · exit {rc} · this gate's own environment: "
          + (" · ".join(f"{k}={x}" for k, x in v.items()) if v else "no GLIBC_TUNABLES, no MALLOC_* variable"))
    return 0 if good else 1


if __name__ == "__main__":
    sys.exit(main())
