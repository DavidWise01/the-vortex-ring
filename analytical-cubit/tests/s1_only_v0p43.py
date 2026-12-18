"""v0+43: v0+5's S1 alone (8 swap runs: designs A, C × t_so 0.003, 0.01, 0.03, 0.1), under whatever the environment sets: CUBIT_REFINE,
CUBIT_LD=1 (long-double propagator), or a nudge (PYTHONPATH=sim/nudge_site with CUBIT_NUDGE*). Prints one JSON line: leaks, slopes and the
operand max|slope − 2|, which is what v0+5 S1's drift is measured on."""
import os, sys, json, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "sim")); sys.path.insert(0, HERE)
V5 = open(os.path.join(HERE, "run_calls_v5.py")).read(); __file__ = os.path.join(HERE, "run_calls_v5.py")
exec(V5[:V5.index("# S1")])
sos = [0.003, 0.01, 0.03, 0.1]; tab = {des: [swap_leak(des, 0.0, s)[0] for s in sos] for des in "AC"}
sl = {k: float(np.polyfit(np.log(sos), np.log(v), 1)[0]) for k, v in tab.items()}
print(json.dumps(dict(tag=os.environ.get("CUBIT_TAG", ""), R=os.environ.get("CUBIT_REFINE", "1"), ld=os.environ.get("CUBIT_LD", "0"), leak=tab, slopes=sl, operand=max(abs(s - 2) for s in sl.values()))))
