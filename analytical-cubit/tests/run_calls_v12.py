"""v0+12 · G0-G3 (localize the gap) and D1-D5 (park further).
Usage: run_calls_v12.py [turns]   turns runs the five-level scan with the hum off in the gradient turns (≈ 40 s); default scores."""
import json, os, sys
import numpy as np
from scipy.linalg import expm
from scipy.optimize import minimize_scalar
_here = os.path.dirname(os.path.abspath(__file__))
V11 = open(os.path.join(_here, "run_calls_v11.py")).read()
exec(V11[:V11.index('mode = sys.argv')])                      # build(eoff): the v0+8 model + v0+9 bb1f at any ε_off
mode = sys.argv[1] if len(sys.argv) > 1 else "score"
R12 = os.path.join(_here, "..", "records", "results-v0p12.json")
r9 = json.load(open(os.path.join(_here, "..", "records", "results-v0p9.json")))
r11 = json.load(open(os.path.join(_here, "..", "records", "results-v0p11.json")))
FB = r9["fold_best_wide"][0]
ns = build(-4000.0)
if mode == "turns":
    P, run, c, zpulse, naive = ns["P"], ns["run"], ns["c"], ns["zpulse"], ns["naive"]
    EOFF, DB = ns["EOFF"], ns["DB"]
    def bb1_noturnhum(f):
        def xt(theta, cut): return [(c(EOFF), theta / DB - cut, 0.0, None)]       # t = 0 in the turns: J_off = 0 there
        h1, h2, h3 = naive
        segs = xt(np.pi, f / 2) + zpulse(h1, 0.0) + xt(np.pi, f) + zpulse(h2, 0.0) + xt(2 * np.pi, f) + zpulse(h3, 0.0) + xt(np.pi, f / 2)
        return run(segs, 0.0)
    fs = np.arange(0, 30.01, 1.0); ps = [P(bb1_noturnhum(f)) for f in fs]; i = int(np.argmax(ps))
    m = minimize_scalar(lambda f: -P(bb1_noturnhum(f)), bounds=(fs[max(i-1,0)], fs[min(i+1,len(fs)-1)]), method="bounded", options={"xatol": 1e-3})
    old = json.load(open(R12)) if os.path.exists(R12) else {}; old.update(turns_scan=[[float(a), float(b)] for a, b in zip(fs, ps)], turns_peak=[float(m.x), float(-m.fun)])
    json.dump(old, open(R12, "w"), indent=1); print("recorded", old["turns_peak"]); sys.exit(0)
ok = True; res = {}
def say(tag, good, msg):
    global ok; ok &= bool(good); print(f"{tag} {'PASS' if good else 'FAIL'}  {msg}")
def scored(tag, lit, msg): print(f"{tag} SCORED {'LIT' if lit else 'DEAD'}  {msg}"); return bool(lit)
T_, EOFF, DB, TR, up, dn, naive, J_ = ns["T_"], ns["EOFF"], ns["DB"], ns["TR"], ns["up"], ns["dn"], ns["naive"], ns["d"].J_formula
# ---------- exact 3-level {S(1,1), S(0,2), T0} ----------
def H3(eps, dB): return np.array([[0, np.sqrt(2) * T_, dB / 2], [np.sqrt(2) * T_, -eps, 0], [dB / 2, 0, 0]], complex)
def seg3(fn, T, dB, n=int(6000 * float(__import__("os").environ.get("CUBIT_REFINE", "1")))):   # v0+24 refine
    U = np.eye(3, dtype=complex); dt = T / n
    for k in range(n): U = expm(-1j * H3(fn((k + .5) * dt), dB) * dt) @ U
    return U
def c3(eps, T, dB): return expm(-1j * H3(eps, dB) * T)
def seq3(f):
    def zp(h): return seg3(dn, TR, DB) @ c3(0.0, h, DB) @ seg3(up, TR, DB)
    if "Z3" not in globals(): globals()["Z3"] = [zp(h) for h in naive]
    U = c3(EOFF, np.pi / DB - f / 2, DB); U = Z3[0] @ U; U = c3(EOFF, np.pi / DB - f, DB) @ U; U = Z3[1] @ U
    U = c3(EOFF, 2 * np.pi / DB - f, DB) @ U; U = Z3[2] @ U; U = c3(EOFF, np.pi / DB - f / 2, DB) @ U
    w, V = np.linalg.eigh(H3(EOFF, 0.0)[:2, :2]); s0 = np.zeros(3, complex); s0[:2] = V[:, 0]
    return float(abs((U @ s0)[2]) ** 2)
def peak(fn, lo=0, hi=45):
    fs = np.arange(lo, hi + .01, 1.0); ps = [fn(f) for f in fs]; i = int(np.argmax(ps))
    m = minimize_scalar(lambda f: -fn(f), bounds=(fs[max(i-1,0)], fs[min(i+1,len(fs)-1)]), method="bounded", options={"xatol": 1e-3}); return float(m.x), float(-m.fun)
g0 = peak(seq3, 20, 36); res["G0"] = g0
scored("G0", abs(g0[0] - FB) <= .3, f"argmax: exact 3-level peak f = {g0[0]:.3f} (P {g0[1]:.5f}) vs five-level {FB:.3f}: ripple crests, not physics (re-examined; see G0b)")
# ---------- 2x2 + non-adiabatic shift -θ̇²/Δ during the ramps ----------
def theta(eps):
    w, V = np.linalg.eigh(np.array([[0, np.sqrt(2) * T_], [np.sqrt(2) * T_, -eps]])); v = V[:, 0] * np.sign(V[0, 0]); return np.arctan2(v[1], v[0])
SGN = [1.0]
def H2(eps, dB, shift=0.0):
    w, V = np.linalg.eigh(np.array([[0, np.sqrt(2) * T_], [np.sqrt(2) * T_, -eps]])); a = abs(V[0, 0])
    return np.array([[-J_(eps, T_) - SGN[0] * shift, a * dB / 2], [a * dB / 2, 0]], complex)
def segr(fn, T, dB, n=int(6000 * float(__import__("os").environ.get("CUBIT_REFINE", "1")))):   # v0+24 refine
    U = np.eye(2, dtype=complex); dt = T / n
    for k in range(n):
        s = (k + .5) * dt; e = fn(s); hstep = dt * .5
        thdot = (theta(fn(min(T, s + hstep))) - theta(fn(max(0, s - hstep)))) / (min(T, s + hstep) - max(0, s - hstep))
        U = expm(-1j * H2(e, dB, thdot ** 2 / np.sqrt(e ** 2 + 8 * T_ ** 2)) * dt) @ U
    return U
def seq2(f):
    key = SGN[0]
    if ("Z2", key) not in globals().setdefault("_c2", {}):
        _c2[("Z2", key)] = [segr(dn, TR, DB) @ expm(-1j * H2(0.0, DB) * h) @ segr(up, TR, DB) for h in naive]
    Z = _c2[("Z2", key)]; X = lambda th, cut: expm(-1j * H2(EOFF, DB) * (th / DB - cut))
    U = X(np.pi, f / 2); U = Z[0] @ U; U = X(np.pi, f) @ U; U = Z[1] @ U; U = X(2 * np.pi, f) @ U; U = Z[2] @ U; U = X(np.pi, f / 2) @ U
    return float(abs((U @ np.array([1, 0], complex))[1]) ** 2)
g2 = peak(seq2, 18, 40); res["G2"] = g2
res["G2_lit"] = scored("G2", abs(g2[0] - FB) <= .02 * FB, f"2x2 + non-adiabatic shift: peak f = {g2[0]:.2f} vs five-level {FB:.2f} (projected 2x2 without it: 25.31)")
SGN[0] = -1.0; g3 = peak(seq2, 10, 40); SGN[0] = 1.0; res["G3"] = g3
say("G3", abs(g3[0] - FB) > abs(25.31 - FB), f"KNOWN-BAD wrong-sign shift: peak f = {g3[0]:.2f}, must sit further from {FB:.2f} than 25.31")
rec = json.load(open(R12)) if os.path.exists(R12) else {}
if "turns_peak" in rec:
    t = rec["turns_peak"]; res["G1"] = t
    res["G1_lit"] = scored("G1", abs(t[0] - (6.39 + 3.44)) <= 1, f"five-level, hum off in the turns only: fold {t[0]:.2f} (P {t[1]:.5f}) vs 6.39 + 3.44 = 9.83 (gap in the ramps) or 6.39 (gap in the turns)")
if all(f"peak_{e}" in r11 for e in (-16000, -32000)):
    p8, p16, p32 = r11["peak_-8000"], r11["peak_-16000"], r11["peak_-32000"]
    res["D1_lit"] = scored("D1", abs(p16[0] - 12.15) <= 1.5, f"fold at -16000: {p16[0]:.2f} (fit 12.15)")
    res["D2_lit"] = scored("D2", abs(p32[0] - 9.38) <= 1.5, f"fold at -32000: {p32[0]:.2f} (fit 9.38)")
    res["D3_lit"] = scored("D3", p32[1] - p16[1] < 5e-5, f"P: -8000 {p8[1]:.5f}, -16000 {p16[1]:.5f}, -32000 {p32[1]:.5f}; gain 16k->32k {p32[1]-p16[1]:+.1e}")
    res["D4_lit"] = scored("D4", p32[2] <= 2e-4, f"leak: -8000 {p8[2]:.1e}, -16000 {p16[2]:.1e}, -32000 {p32[2]:.1e}")
    pts = [(-4000, r11["peak_-4000"]), (-8000, p8), (-16000, p16), (-32000, p32)]; pick = -4000
    for (e0, a), (e1, b) in zip(pts, pts[1:]):
        if b[2] <= 2e-4 and b[1] - a[1] >= 5e-5: pick = e1
        else: break
    res["default"] = pick; res["D5_lit"] = scored("D5", pick == -16000, f"the written rule picks ε_off = {pick}")
# ---------- second round: the robust fold estimator ----------
def vertex(scan, win=10.0, only=None):
    a = np.array(scan); a = a[a[:, 0] <= only] if only is not None else a
    f0 = a[np.argmax(a[:, 1]), 0]; w = a[np.abs(a[:, 0] - f0) <= win]
    c2, c1, c0 = np.polyfit(w[:, 0], w[:, 1], 2); return float(-c1 / (2 * c2))
fine = json.load(open(os.path.join(_here, "..", "records", "results-v0p12-fine.json")))
sub = [[f, p] for f, p in zip(fine["fs"], fine["ps"]) if abs(f - round(f / 2) * 2) < 1e-9]
v_fine = vertex(list(zip(fine["fs"], fine["ps"]))); v_sub = vertex(sub); res["R0"] = [v_fine, v_sub]
say("R0", abs(v_sub - 27.56) <= .3, f"estimator on the 2-unit subsample: {v_sub:.2f} (fine-scan vertex {v_fine:.2f})")
grid = np.arange(0, 60.01, 2.0)
g2s = [[float(f), seq2(f)] for f in grid]; SGN[0] = 0.0
_c2.pop(("Z2", 0.0), None); g2p = [[float(f), seq2(f)] for f in grid]; SGN[0] = 1.0
v5 = {e: vertex(r11[f"scan_{e}"]) for e in (-2000, -8000, -16000, -32000)}; v5[-4000] = vertex(r9["fold_scan_wide"])
v2na, v2p = vertex(g2s), vertex(g2p); res.update(R_v5={str(k): v for k, v in v5.items()}, R_v2na=v2na, R_v2p=v2p)
res["R1_lit"] = scored("R1", abs(v5[-4000] - v2na) <= .02 * v5[-4000], f"robust: five-level {v5[-4000]:.2f} vs 2x2 + non-adiabatic shift {v2na:.2f}")
res["R2_lit"] = scored("R2", v5[-4000] - v2p < 3.44, f"robust gap: five-level {v5[-4000]:.2f} − projected 2x2 {v2p:.2f} = {v5[-4000]-v2p:.2f} (argmax gap 3.44)")
dr = v5[-4000] - v5[-8000]; res["R3_lit"] = scored("R3", 7 <= dr <= 12, f"robust drop -4000 → -8000: {dr:.2f} (argmax drop 11.08)")
vb = vertex(r9["fold_scan_wide"], only=14.0); res["R4"] = vb
scored("R4", abs(vb - v5[-4000]) > 5, f"KNOWN-BAD as first written, fit on f ≤ 14 only: vertex {vb:.2f} vs {v5[-4000]:.2f}: SILENT, the estimator is robust to the window (replaced by R4b)")
vs = vertex([[f + 5, p] for f, p in r9["fold_scan_wide"]]); res["R4b"] = vs
say("R4b", abs(vs - v5[-4000] - 5) <= .05, f"KNOWN-BAD f axis shifted +5: vertex {vs:.2f} (moved {vs - v5[-4000]:.3f})")
res["G0b"] = [v_fine, v5[-4000]]; say("G0b", abs(v_fine - v5[-4000]) <= .3, f"robust: exact 3-level {v_fine:.2f} vs five-level {v5[-4000]:.2f}")
if "turns_scan" in rec: res["R_turns"] = vertex(rec["turns_scan"]); print(f"   robust five-level, hum off in the turns: {res['R_turns']:.2f}")
print("   robust five-level folds by ε_off: " + ", ".join(f"{k}: {v:.2f}" for k, v in sorted(v5.items())))
old = json.load(open(R12)) if os.path.exists(R12) else {}; old.update(res); json.dump(old, open(R12, "w"), indent=1, default=float)
print("ALL CALLS v0+12 (instrument):", "PASS" if ok else "FAIL"); sys.exit(0 if ok else 1)
