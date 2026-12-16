"""v0+23: the five-level records' producer, committed (it lived in /tmp/five_tr9.py, five_gentle.py, five_p3.py, code unchanged).
usage: five_level.py {tr9|gentle|p3} OUT.json      step: CUBIT_DT (default 1e-3, as the records were made)"""
import sys, os, json, numpy as np
case, out = sys.argv[1], sys.argv[2]
_here = os.path.dirname(os.path.abspath(__file__)); sys.argv = ["x"]
if case == "tr9":
    __file__ = os.path.join(_here, "run_calls_v14.py"); src = open(__file__).read(); exec(src[:src.index("T_, DB = 1.0, 0.01")])
else:
    __file__ = os.path.join(_here, "run_calls_v15.py"); src = open(__file__).read(); exec(src[:src.index("\nok = True; res = {}")])
    if case == "p3": SHAPES["p3"] = ("((1 - np.sin(np.pi * xs / 2)) ** 3)", "((1 - np.sin(np.pi * np.clip(s, 0, TR) / (2 * TR))) ** 3)"); use_shape("p3")
    else: use_shape("gentle")
ns = build(-16000.0, 9.0); P, bb1f, nv = ns["P"], ns["bb1f"], ns["naive"]
fs = np.arange(-4, 40.01, 2.0); ps = [P(bb1f(nv, f)) for f in fs]
a = np.array([fs, ps]).T; f0 = a[np.argmax(a[:, 1]), 0]; w = a[np.abs(a[:, 0] - f0) <= 10]; c = np.polyfit(w[:, 0], w[:, 1], 2); v = -c[1] / (2 * c[0])
lk = ns["leak"](bb1f(nv, float(v)))
d = dict(scan=[[float(x), float(y)] for x, y in zip(fs, ps)], vertex=float(v), Pv=float(np.polyval(c, v)), leak=float(lk))
if case == "p3": d["p"] = 3
json.dump(d, open(out, "w"), indent=1); print(f"five-level {case} (dt {os.environ.get('CUBIT_DT', '0.001')}):", v, np.polyval(c, v), lk)
