#!/usr/bin/env python3
"""v0+38: the largest single-leap norm per scorer (records/norms-v0p38.json, built by scripts/norm_sweep.sh + sim/norm_site).
  norms.py              print the record's top and bottom (gate line 4ar)
  norms.py --self-test  KB: the logger, run in a child on known inputs, must report expm 1-norm 3.0 and dot5 ‖H‖·dt 0.5;
                        with the log path set but the hook NOT on PYTHONPATH it must write nothing (silence is only good news if a known input makes noise)"""
import os, sys, json, subprocess, tempfile
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CODE = "import sys; sys.path.insert(0, %r); import numpy as np, scipy.linalg as sl, dot5\nsl.expm(np.array([[0,3],[1,0]])); dot5.step(np.diag([2.0,-5.0]), np.array([1,0],complex), 0.1)" % os.path.join(ROOT, "sim")
def summary(S):
    """v0+49: the NORMS line, as a function so the self-test can feed it a known record (the real record's smallest nonzero norm is 6.29,
    so a nonzero threshold anywhere below that printed the same line: a `> 0` → `> 1` mutant was equivalent on the record alone)"""
    o = sorted(S.items(), key=lambda kv: -kv[1]["norm"])
    return f"NORMS: {len(o)} scorers · largest {o[0][0]} {o[0][1]['norm']:.3e} · dot5 largest {max((v['dot5_max'], s) for s, v in S.items())[1]} {max(v['dot5_max'] for v in S.values()):.3e} · smallest nonzero {min((v['norm'], s) for s, v in S.items() if v['norm'] > 0)[1]} {min(v['norm'] for v in S.values() if v['norm'] > 0):.3e}"
if __name__ == "__main__":
    if sys.argv[1:2] == ["--self-test"]:
        f = tempfile.mktemp(suffix=".jsonl"); env = dict(os.environ, PYTHONPATH=os.path.join(ROOT, "sim", "norm_site"))
        subprocess.run([sys.executable, "-c", CODE], env=dict(env, CUBIT_NORMLOG=f), check=True)
        v = json.loads(open(f).read().splitlines()[-1]); os.remove(f)
        g = tempfile.mktemp(suffix=".jsonl"); e2 = {k: x for k, x in os.environ.items() if k != "PYTHONPATH"}; e2["CUBIT_NORMLOG"] = g
        subprocess.run([sys.executable, "-c", CODE], env=e2, check=True); off_silent = not os.path.exists(g)   # log path set, hook not on the path
        ok = abs(v["expm_max"] - 3.0) < 1e-12 and abs(v["dot5_max"] - 0.5) < 1e-12 and v["expm_n"] == 1 and v["dot5_n"] == 1 and off_silent \
             and summary({"a": dict(norm=0.0, dot5_max=1.0), "b": dict(norm=0.5, dot5_max=2.0), "c": dict(norm=3.0, dot5_max=0.0)}) == \
                 "NORMS: 3 scorers · largest c 3.000e+00 · dot5 largest b 2.000e+00 · smallest nonzero b 5.000e-01"   # v0+49 KB: a known record with a norm below 1
        print("NORMS SELF-TEST (known expm 3.0 and dot5 0.5 reported; hook absent writes nothing):", "PASS" if ok else "FAIL"); sys.exit(0 if ok else 1)
    print(summary(json.load(open(os.path.join(ROOT, "records", "norms-v0p38.json")))["scorers"]))
