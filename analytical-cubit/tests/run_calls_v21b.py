"""v0+21 Rec 2 scorer: the same P values under four forced kernels; spread vs the derived conditioning bound ε_mach·|ε_off|·T_hold."""
import os, sys, json, subprocess, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ok = True; res = {}
def scored(tag, lit, msg): print(f"{tag} SCORED {'LIT' if lit else 'DEAD'}  {msg}"); return bool(lit)
def say(tag, good, msg):
    global ok; ok &= bool(good); print(f"{tag} {'PASS' if good else 'FAIL'}  {msg}")
def run(core):
    env = dict(os.environ, OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1"); env.pop("OPENBLAS_CORETYPE", None)
    if core: env["OPENBLAS_CORETYPE"] = core
    return json.loads(subprocess.run([sys.executable, os.path.join(HERE, "kernel_probe.py")], env=env, capture_output=True, text=True, check=True).stdout)
cores = ["Haswell", "Sandybridge", "Prescott"]   # SkylakeX dropped: it needs AVX-512, which some CI runners lack (AMD EPYC, v0+18)
runs = {c: run(c) for c in cores}; again = run("Haswell")
EPS, DB = 2.220446049250313e-16, 0.01; T_HOLD = 4 * np.pi / DB
spread = {E: {f: float(np.ptp([runs[c][E][f] for c in cores])) for f in runs[cores[0]][E]} for E in runs[cores[0]]}
bound = {E: EPS * abs(float(E)) * T_HOLD for E in spread}
for E in spread: print(f"   ε_off {E}: bound ε·|ε|·T = {bound[E]:.1e}  spreads " + " · ".join(f"f {f}: {s:.1e}" for f, s in spread[E].items()))
res.update(spread=spread, bound=bound)
s1 = spread["-16000"]["25.75"]; res["S1"] = scored("S1", s1 <= bound["-16000"], f"f 25.75 at −16000: spread {s1:.1e} vs bound {bound['-16000']:.1e}")
others = [spread["-16000"][f] for f in ("12.0", "20.0", "26.0")]
res["S2"] = scored("S2", all(s1 / 10 <= o <= s1 * 10 for o in others), "f 12 / 20 / 26 at −16000: " + " · ".join(f"{o:.1e}" for o in others) + f" (f 25.75: {s1:.1e})")
m4, m16 = np.median(list(spread["-4000"].values())), np.median(list(spread["-16000"].values()))
res["S3"] = scored("S3", m16 >= 2 * m4, f"median spread −4000 {m4:.1e} vs −16000 {m16:.1e} (×{m16/max(m4,1e-300):.1f})")
z = max(abs(again[E][f] - runs["Haswell"][E][f]) for E in again for f in again[E])
say("S4", z == 0.0, f"KNOWN-BAD Haswell run twice: largest difference {z:.1e} (must be exactly 0)")
json.dump(res, open(os.path.join(HERE, "..", "records", "results-v0p21b.json"), "w"), indent=1)
print("ALL CALLS v0+21b (instrument):", "PASS" if ok else "FAIL"); sys.exit(0 if ok else 1)
