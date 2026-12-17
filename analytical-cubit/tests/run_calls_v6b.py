"""v0+6 · H1b, H2b: hyperfine swap loss with 200 nuclear draws, against the exact Gaussian average."""
import json, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(__file__))
import importlib.util
spec = importlib.util.spec_from_file_location("v6", os.path.join(os.path.dirname(__file__), "run_calls_v6.py"))
N = int(sys.argv[1]) if len(sys.argv) > 1 else 200
src = open(os.path.join(os.path.dirname(__file__), "run_calls_v6.py")).read().split("# ---------- rec 1 ----------")[0]
src += open(os.path.join(os.path.dirname(__file__), "run_calls_v6.py")).read().split("# ---------- rec 2: hyperfine ----------")[1].split("# check:")[0]
g = {"__file__": os.path.join(os.path.dirname(__file__), "run_calls_v6.py")}; exec(src, g)
d, np_ = g["d"], np; DB = g["DB"]
base = float(abs(g["pulse"]("C6", g["HOLD"]["C6"], lambda e, t, dB: d.H5(e, t, dB, 0.5).astype(complex))[d.G]) ** 2)
out = {}; okall = True
def verdict(tag, cond, end="\n", msg=""):
    """v0+26: the same "TAG SCORED LIT/DEAD" line as before, through a call the margin instrument can see"""
    print(f"{tag} SCORED {'LIT' if cond else 'DEAD'}" + (f"  {msg}" if msg else ""), end=end); return bool(cond)
for tag, sig, seed in (("H1b", 0.001, 101), ("H2b", 0.003, 103)):
    rng = np.random.default_rng(seed); sw = []
    for _ in range(N):
        BL, BR = rng.normal(0, sig, 3), rng.normal(0, sig, 3); Hh = g["hf_block"](BL, BR)
        p = g["pulse"]("C6", g["HOLD"]["C6"], lambda e, t, dB, Hh=Hh: d.H5(e, t, dB, 0.5).astype(complex) + Hh); sw.append(abs(p[d.G]) ** 2)
    loss = base - float(np.mean(sw)); se = float(np.std(sw) / np.sqrt(N)); s = np.sqrt(2) * sig / DB
    pred = (1 - np.exp(-np.pi ** 2 * s * s / 2)) / 2
    lit = pred / 1.25 <= loss <= pred * 1.25; okall &= abs(loss - pred) < 0.5 * pred
    verdict(tag, pred / 1.25 <= loss <= pred * 1.25, msg=f"sigma_hf {sig}: loss {loss:.4f} +/- {se:.4f} over {N} draws; exact Gaussian average {pred:.4f}")   # v0+26
    out[f"{tag}_N{N}"] = [loss, se, pred]
v = json.load(open(os.path.join(os.path.dirname(__file__), "..", "records", "results-v0p6.json"))); v.update(out)
json.dump(v, open(os.path.join(os.path.dirname(__file__), "..", "records", "results-v0p6.json"), "w"), indent=1, default=float)
print("ALL CALLS v0+6b (instrument):", "PASS" if okall else "FAIL"); sys.exit(0 if okall else 1)
