#!/usr/bin/env python3
"""v0+29: every known-bad must make noise at 1x AND at 16x. A known-bad calibrated at one step size can go silent at another (tombstone 040).
Finds every verdict whose message literal says KNOWN-BAD, runs the cheap scorers that hold one at CUBIT_REFINE 1 and 16 in a clean copy,
and fails if any known-bad line's answer differs between the two.
  known_bad_steps.py               run the check (gate line 4ai)
  known_bad_steps.py --self-test   a planted flip must make it FAIL; a planted match must PASS"""
import os, re, sys, subprocess, shutil, tempfile
from concurrent.futures import ThreadPoolExecutor
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# expensive scorers (≈ 80% of a full run's cost, v0+28 ledger) are named, not run
CHEAP = ["run_calls", "precision_probe", "run_calls_v3", "run_calls_v4", "run_calls_v5", "run_calls_v7", "run_calls_v11", "run_calls_v12",
         "run_calls_v14", "run_calls_v15", "run_calls_v16", "run_calls_v17", "run_calls_v18", "run_calls_v19", "run_calls_v20", "run_calls_v21", "run_calls_v21b", "run_calls_v30", "run_calls_v31"]
NOT_RUN = ["run_calls_v1", "run_calls_v2", "run_calls_v3c", "run_calls_v6", "run_calls_v6b", "run_calls_v8", "run_calls_v9", "run_calls_v10", "run_calls_v13"]
EXCEPT = {("precision_probe", "Z2"): "retired at 16x: its 1e-6 shift falls under its own bar (tombstone 040); Z2b replaces it"}
PAT = re.compile(r'\b(?:say|scored|verdict)\(\s*"([A-Za-z0-9-]+)"[^\n]*KNOWN-BAD')
def known_bads(name):
    return sorted(set(PAT.findall(open(os.path.join(ROOT, "tests", name + ".py")).read())))
def answers(text, tags):
    got = {}
    for line in text.splitlines():
        m = re.match(r'\s*([A-Za-z0-9-]+) (SCORED LIT|SCORED DEAD|PASS|FAIL)\b', line)
        if m and m.group(1) in tags: got.setdefault(m.group(1), m.group(2))
    return got
def compare(per):   # per: {scorer: (tags, ans1, ans16)} → (rows, failures)
    rows, bad = [], []
    for s, (tags, a1, a16) in per.items():
        for t in tags:
            r = (s, t, a1.get(t), a16.get(t)); rows.append(r)
            if (s, t) in EXCEPT: continue
            if r[2] is None or r[3] is None or r[2] != r[3]: bad.append(r)
    return rows, bad
def run_all():
    tmp = tempfile.mkdtemp(prefix="kb16_"); src = os.path.join(tmp, "ac"); shutil.copytree(ROOT, src, ignore=shutil.ignore_patterns("navier-stokes", "__pycache__", ".git"))
    env0 = dict(os.environ, OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1", OPENBLAS_CORETYPE="Haswell", NPY_ENABLE_CPU_FEATURES="X86_V3")
    jobs = [(s, R) for s in CHEAP for R in ("1", "16") if known_bads(s)]
    def go(job):
        s, R = job; d = os.path.join(tmp, f"R{R}_{s}"); shutil.copytree(src, d)
        p = subprocess.run([sys.executable, os.path.join(d, "tests", s + ".py")], cwd=os.path.join(d, "scripts"), env=dict(env0, CUBIT_REFINE=R), capture_output=True, text=True)
        shutil.rmtree(d, ignore_errors=True); return job, p.stdout
    with ThreadPoolExecutor(2) as ex: outs = dict(ex.map(go, jobs))
    shutil.rmtree(tmp, ignore_errors=True)
    return {s: (known_bads(s), answers(outs[(s, "1")], known_bads(s)), answers(outs[(s, "16")], known_bads(s))) for s in CHEAP if known_bads(s)}
if __name__ == "__main__":
    if sys.argv[1:] == ["--self-test"]:
        good = {"x": (["K1"], {"K1": "PASS"}, {"K1": "PASS"})}; flip = {"x": (["K1"], {"K1": "PASS"}, {"K1": "FAIL"})}; gone = {"x": (["K1"], {"K1": "PASS"}, {})}
        ex = {"precision_probe": (["Z2"], {"Z2": "PASS"}, {"Z2": "FAIL"})}
        ok = not compare(good)[1] and compare(flip)[1] and compare(gone)[1] and not compare(ex)[1] and answers("  K1 PASS  m\nK2 SCORED DEAD x", ["K1", "K2"]) == {"K1": "PASS", "K2": "SCORED DEAD"}
        print("KNOWN-BAD STEPS SELF-TEST (planted flip, missing line, the named exception):", "PASS (flip and missing caught)" if ok else "FAIL"); sys.exit(0 if ok else 1)
    rows, bad = compare(run_all())
    for s, t, a, b in rows: print(f"   {s:16s} {t:5s} 1x {a}  16x {b}" + (f"   (excepted: {EXCEPT[(s, t)]})" if (s, t) in EXCEPT else ("   <-- DIFFERS" if a != b or a is None else "")))
    print(f"KNOWN-BAD STEPS: {'PASS' if not bad else 'FAIL'} ({len(rows)} known-bads in {len({r[0] for r in rows})} scorers at 1x and 16x; {len(bad)} differ; not run: {', '.join(NOT_RUN)})")
    sys.exit(0 if not bad else 1)
