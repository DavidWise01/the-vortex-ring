"""v0+14 · A1-A4 (longer ramps vs the ripple) and F1-F3 (the noise floor as a rule). Exact 3-level model."""
import json, os, sys, time
import numpy as np
from scipy.linalg import expm
from scipy.optimize import curve_fit
_here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, _here)
from floor import compare
V8 = open(os.path.join(_here, "run_calls_v8.py")).read().split("naive = [")[0]
V9 = open(os.path.join(_here, "run_calls_v9.py")).read(); BB1F = V9[V9.index("def bb1f"):V9.index("x8, w8 = np.polynomial")]
def build(eoff, tr):
    ns = {"__file__": os.path.join(_here, "run_calls_v8.py"), "__name__": "m"}
    src = V8.replace("T_, EOFF, DB, TR = 1.0, -4000.0, 0.01, 6.0", f"T_, EOFF, DB, TR = 1.0, {float(eoff)}, 0.01, {float(tr)}")
    assert "TR = 1.0" not in src or src != V8 or (eoff == -4000 and tr == 6)
    exec(src, ns); exec(BB1F, ns)
    ns["naive"] = [ns["hold_for"](-ns["PHI"]), ns["hold_for"](-2 * ns["PHI"]), ns["hold_for"](2 * ns["PHI"])]; return ns
T_, DB = 1.0, 0.01
def H3(eps, dB): return np.array([[0, np.sqrt(2) * T_, dB / 2], [np.sqrt(2) * T_, -eps, 0], [dB / 2, 0, 0]], complex)
def make(eoff, tr, nper=int(int(os.environ.get("CUBIT_NPER", "1000")) * float(__import__("os").environ.get("CUBIT_REFINE", "1")))):   # v0+22: the re-score sets CUBIT_NPER; default unchanged
    ns = build(eoff, tr); up, dn, nv = ns["up"], ns["dn"], ns["naive"]; n = int(nper * tr)
    def segr(fn):
        U = np.eye(3, dtype=complex); dt = tr / n
        for k in range(n): U = expm(-1j * H3(fn((k + .5) * dt), DB) * dt) @ U
        return U
    t0 = time.time(); Ru, Rd = None, None
    Z = []
    for h in nv:
        if Ru is None: Ru, Rd = segr(up), segr(dn)
        Z.append(Rd @ expm(-1j * H3(0.0, DB) * h) @ Ru)
    build_s = time.time() - t0
    w, V = np.linalg.eigh(H3(eoff, 0.0)[:2, :2]); s0 = np.zeros(3, complex); s0[:2] = V[:, 0]
    def P(f):
        X = lambda th, cut: expm(-1j * H3(eoff, DB) * (th / DB - cut))
        U = X(np.pi, f / 2); U = Z[0] @ U; U = X(np.pi, f) @ U; U = Z[1] @ U; U = X(2 * np.pi, f) @ U; U = Z[2] @ U; U = X(np.pi, f / 2) @ U
        return float(abs((U @ s0)[2]) ** 2)
    return P, build_s
def vertex(P, lo=-4, hi=40):
    a = np.array([[f, P(f)] for f in np.arange(lo, hi + .01, 2.0)]); f0 = a[np.argmax(a[:, 1]), 0]; w = a[np.abs(a[:, 0] - f0) <= 10]
    c = np.polyfit(w[:, 0], w[:, 1], 2); v = -c[1] / (2 * c[0]); return float(v), float(np.polyval(c, v))
def amp(P, f0, eoff):
    f0 = round(float(f0), 3)   # v0+17b: anchor the scan at the fold's DECLARED precision (1e-3), not its last bits (CI moved amps 2.4% via the window)
    per = np.pi / np.sqrt(eoff ** 2 + 8); fs = f0 + np.linspace(0, 6 * per, 200); ps = np.array([P(f) for f in fs])
    r = ps - np.polyval(np.polyfit(fs, ps, 2), fs)
    try: (A, Pp, ph), _ = curve_fit(lambda x, A, Pp, ph: A * np.sin(2 * np.pi * (x - f0) / Pp + ph), fs, r, p0=[r.std() * 1.4, per, 0], maxfev=20000)
    except Exception: A = r.std() * np.sqrt(2)
    return float(abs(A))
ok = True; res = {}
def say(tag, good, msg):
    global ok; ok &= bool(good); print(f"{tag} {'PASS' if good else 'FAIL'}  {msg}")
def scored(tag, lit, msg): print(f"{tag} SCORED {'LIT' if lit else 'DEAD'}  {msg}"); return bool(lit)
E = -16000.0; rows = {}; _timing = {}
for tr in (3, 6, 9, 12, 18):
    P, bs = make(E, tr); v, pv = vertex(P); t1 = time.time(); a = amp(P, v, E); rows[tr] = dict(fold=v, P=pv, amp=a, seq_len=float(5 * np.pi / DB + 6 * tr)); _timing[tr] = bs   # v0+16: wall-clock out of the record
    print(f"   T_R {tr:>2}: fold {v:6.2f}  P(vertex) {pv:.6f}  ripple amplitude {a:.2e}  ramp build {bs:.1f} s  sequence {5*np.pi/DB+6*tr:.0f} units")
res["ramps"] = rows
trs = np.array([6, 9, 12, 18]); amps = np.array([rows[t]["amp"] for t in trs]); slope = float(np.polyfit(np.log(trs), np.log(amps), 1)[0]); res["A1"] = slope
res["A1_lit"] = scored("A1", -2.5 <= slope <= -1.5, f"log-log slope of the ripple amplitude, T_R 6 → 18: {slope:.2f} (called T_R⁻²)")
res["A2_lit"] = scored("A2", rows[12]["amp"] < 1e-5, f"T_R 12: amplitude {rows[12]['amp']:.2e} (T_R 6: {rows[6]['amp']:.2e})")
res["A3_lit"] = scored("A3", rows[12]["P"] >= rows[6]["P"] - (rows[6]["amp"] + rows[12]["amp"]), f"P at the vertex: T_R 12 {rows[12]['P']:.6f} vs T_R 6 {rows[6]['P']:.6f} (floor {rows[6]['amp']+rows[12]['amp']:.1e})")
say("A4", rows[3]["amp"] > 2 * rows[6]["amp"], f"KNOWN-BAD T_R 3: amplitude {rows[3]['amp']:.2e} must exceed {2*rows[6]['amp']:.2e}")
# ---------- the floor as a rule ----------
r12 = json.load(open(os.path.join(_here, "..", "records", "results-v0p11.json")))
A = {}
for e in (-4000.0, -8000.0, -16000.0, -32000.0):
    P, _ = make(e, 6); f0 = {-4000.0: 27.52, -8000.0: 17.41, -16000.0: 12.15, -32000.0: 9.43}[e]; A[int(e)] = amp(P, f0, e)
res["floor_amps"] = A; print("   ripple amplitudes at T_R 6: " + ", ".join(f"{k}: {v:.2e}" for k, v in A.items()))
d3 = compare(r12["peak_-16000"][1], r12["peak_-32000"][1], A[-16000], A[-32000]); res["F1"] = d3
res["F1_lit"] = scored("F1", d3 == "TIE", f"v0+12 D3: ΔP {r12['peak_-32000'][1]-r12['peak_-16000'][1]:+.1e} vs floor {A[-16000]+A[-32000]:.1e} → {d3}")
h2 = compare(r12["peak_-4000"][1], r12["peak_-8000"][1], A[-4000], A[-8000]); res["F2"] = h2
res["F2_lit"] = scored("F2", h2 == "LIT", f"v0+11 H2: ΔP {r12['peak_-8000'][1]-r12['peak_-4000'][1]:+.1e} vs floor {A[-4000]+A[-8000]:.1e} → {h2}")
z, big = compare(.9997, .9997, 2e-5, 2e-5), compare(.9990, .9990 + 10 * 4e-5, 2e-5, 2e-5)
say("F3", z == "TIE" and big == "LIT", f"KNOWN-BAD the rule can say both: ΔP 0 → {z}; ΔP 10×floor → {big}")
f9p = os.path.join(_here, "..", "records", "results-v0p14-five9.json")
if os.path.exists(f9p):
    f9 = json.load(open(f9p)); res["A5_lit"] = scored("A5", abs(f9["vertex"] - rows[9]["fold"]) <= .3, f"five-level T_R 9 fold {f9['vertex']:.3f} vs 3-level {rows[9]['fold']:.3f}")
    a6 = compare(0.999673, f9["Pv"], A[-16000], rows[9]["amp"]); res["A6"] = a6
    res["A6_lit"] = scored("A6", a6 == "LIT", f"five-level P at the vertex {f9['Pv']:.6f} vs T_R 6 0.999673, floor {A[-16000]+rows[9]['amp']:.1e} → {a6}")
    res["A7_lit"] = scored("A7", f9["leak"] <= 2e-4, f"leak at the T_R 9 vertex {f9['leak']:.1e}")
    if res["A5_lit"] and res["A6_lit"] and res["A7_lit"]: res["default"] = dict(eps_off=-16000, T_R=9); print("   DEFAULT → ε_off −16000, T_R 9")
json.dump(res, open(os.path.join(_here, "..", "records", "results-v0p14.json"), "w"), indent=1, default=float)
os.makedirs(os.path.join(_here, ".timing"), exist_ok=True); json.dump(_timing, open(os.path.join(_here, ".timing", "v0p14-build-s.json"), "w"))   # git-ignored
print("ALL CALLS v0+14 (instrument):", "PASS" if ok else "FAIL"); sys.exit(0 if ok else 1)
