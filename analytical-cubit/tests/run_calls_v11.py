"""v0+11 · P0-P4 (projected 2x2) and H0-H4 (the hum at its source).
Usage: run_calls_v11.py [scan]   scan runs the five-level fold scans at three ε_off and records (≈ 3 × 40 s); default scores."""
import json, os, sys
import numpy as np
from scipy.linalg import expm
from scipy.optimize import minimize_scalar
_here = os.path.dirname(os.path.abspath(__file__))
V8 = open(os.path.join(_here, "run_calls_v8.py")).read().split("naive = [")[0]
V9 = open(os.path.join(_here, "run_calls_v9.py")).read()
BB1F = V9[V9.index("def bb1f"):V9.index("x8, w8 = np.polynomial")]
def build(eoff):
    """the v0+8 model and v0+9 bb1f with ε_off replaced; returns its namespace"""
    ns = {"__file__": os.path.join(_here, "run_calls_v8.py"), "__name__": "m"}
    src = V8.replace("T_, EOFF, DB, TR = 1.0, -4000.0, 0.01, 6.0", f"T_, EOFF, DB, TR = 1.0, {float(eoff)}, 0.01, 6.0")
    assert src != V8 or eoff == -4000
    exec(src, ns); exec(BB1F, ns)
    ns["naive"] = [ns["hold_for"](-ns["PHI"]), ns["hold_for"](-2 * ns["PHI"]), ns["hold_for"](2 * ns["PHI"])]
    return ns
mode = sys.argv[1] if len(sys.argv) > 1 else "score"
R11 = os.path.join(_here, "..", "records", "results-v0p11.json")
rec = json.load(open(R11)) if os.path.exists(R11) else {}
r8 = json.load(open(os.path.join(_here, "..", "records", "results-v0p8.json")))
r9 = json.load(open(os.path.join(_here, "..", "records", "results-v0p9.json")))
r10 = json.load(open(os.path.join(_here, "..", "records", "results-v0p10.json")))
FB = r9["fold_best_wide"][0]
if mode == "scan":
    eoff = float(sys.argv[2]); ns = build(eoff); P, bb1f, nv = ns["P"], ns["bb1f"], ns["naive"]
    fs = np.arange(0, 70.01, 2.0); ps = [P(bb1f(nv, f)) for f in fs]; i = int(np.argmax(ps))
    m = minimize_scalar(lambda f: -P(bb1f(nv, f)), bounds=(fs[max(i-1,0)], fs[min(i+1,len(fs)-1)]), method="bounded", options={"xatol": 1e-3})
    lk = ns["leak"](bb1f(nv, float(m.x)))
    out = {f"scan_{int(eoff)}": [[float(a), float(b)] for a, b in zip(fs, ps)], f"peak_{int(eoff)}": [float(m.x), float(-m.fun), float(lk)]}
    old = json.load(open(R11)) if os.path.exists(R11) else {}; old.update(out); json.dump(old, open(R11, "w"), indent=1); print("recorded", out[f"peak_{int(eoff)}"]); sys.exit(0)
ok = True; res = {}
def say(tag, good, msg):
    global ok; ok &= bool(good); print(f"{tag} {'PASS' if good else 'FAIL'}  {msg}")
def scored(tag, lit, msg): print(f"{tag} SCORED {'LIT' if lit else 'DEAD'}  {msg}"); return bool(lit)
# ---------- projected 2x2 ----------
ns = build(-4000.0); d, J_ = ns["d"], ns["d"].J_formula
T_, EOFF, DB, TR, up, dn, naive = ns["T_"], ns["EOFF"], ns["DB"], ns["TR"], ns["up"], ns["dn"], ns["naive"]
def alpha(eps):
    w, V = np.linalg.eigh(np.array([[0, np.sqrt(2) * T_], [np.sqrt(2) * T_, -eps]])); return abs(V[0, 0])
PROJ = [True]; HUM = [True]
def H2(eps, dB):
    a = alpha(eps) if PROJ[0] else 1.0
    return np.array([[-J_(eps, T_), a * dB / 2], [a * dB / 2, 0]], complex)
def segc(eps, T, dB): return expm(-1j * H2(eps, dB) * T)
def segr(fn, T, dB, n=int(3000 * float(__import__("os").environ.get("CUBIT_REFINE", "1")))):   # v0+24 refine
    U = np.eye(2, dtype=complex); dt = T / n
    for k in range(n): U = expm(-1j * H2(fn((k + .5) * dt), dB) * dt) @ U
    return U
_cache = {}
def zp(h, dB):
    key = (round(h, 9), dB, PROJ[0])
    if key not in _cache: _cache[key] = segr(dn, TR, dB) @ segc(0.0, h, dB) @ segr(up, TR, dB)
    return _cache[key]
def xt(theta, cut, dB):
    if HUM[0]: return segc(EOFF, theta / DB - cut, dB)
    return expm(-1j * np.array([[0, dB / 2], [dB / 2, 0]], complex) * (theta / DB - cut))
def seq(f, dpulse=None):
    dp = DB if dpulse is None else dpulse; h1, h2, h3 = naive
    U = xt(np.pi, f / 2, DB); U = zp(h1, dp) @ U; U = xt(np.pi, f, DB) @ U; U = zp(h2, dp) @ U
    U = xt(2 * np.pi, f, DB) @ U; U = zp(h3, dp) @ U; U = xt(np.pi, f / 2, DB) @ U
    return float(abs((U @ np.array([1, 0], complex))[1]) ** 2)
def peak(**kw):
    ps = [seq(f, **kw) for f in np.arange(-10, 60.01, 1.0)]; f0 = -10 + int(np.argmax(ps))
    m = minimize_scalar(lambda f: -seq(f, **kw), bounds=(f0 - 1, f0 + 1), method="bounded"); return float(m.x), float(-m.fun)
p0 = seq(0.0); res["P0"] = p0
res["P0_lit"] = scored("P0", abs(p0 - r8["B2"]) < abs(r10["M0"][0] - r8["B2"]), f"projected 2x2 at f=0: {p0:.5f} vs five-level {r8['B2']:.5f} (off {abs(p0-r8['B2']):.1e}; plain 2x2 off {abs(r10['M0'][0]-r8['B2']):.1e})")
both = peak(); res["P1"] = both
res["P1_lit"] = scored("P1", abs(both[0] - FB) <= .05 * FB, f"projected peak f = {both[0]:.2f} (P {both[1]:.5f}) vs five-level {FB:.2f}")
hum = peak(dpulse=0.0); HUM[0] = False; push = peak(); none = peak(dpulse=0.0); HUM[0] = True
res.update(P2=[hum[0], push[0], both[0]], none=none)
res["P2_lit"] = scored("P2", abs(hum[0] + push[0] - both[0]) <= .05 * both[0], f"shares: hum {hum[0]:.2f} + push {push[0]:.2f} = {hum[0]+push[0]:.2f} vs both {both[0]:.2f} (none: {none[0]:.2f})")
res["P3_lit"] = scored("P3", push[0] < 6.50 and abs(hum[0] - 19.13) <= .5, f"push share {push[0]:.2f} (plain 6.50), hum share {hum[0]:.2f} (plain 19.13)")
PROJ[0] = False; plain = peak(); PROJ[0] = True; res["P4"] = plain
say("P4", abs(plain[0] - 25.42) <= .05 and abs(plain[0] - FB) > 2, f"KNOWN-BAD α = 1: peak {plain[0]:.2f} (plain 2x2 25.42), misses {FB:.2f} by {abs(plain[0]-FB):.2f}")
# ---------- the hum at its source (five-level, from the record) ----------
if all(f"peak_{e}" in rec for e in (-2000, -4000, -8000)):
    a, b, c_ = rec["peak_-4000"], rec["peak_-8000"], rec["peak_-2000"]
    say("H0", abs(a[0] - FB) <= .1, f"new code path at -4000: peak {a[0]:.3f} vs v0+9 {FB:.3f}")
    drop = a[0] - b[0]; res["H1"] = drop
    res["H1_lit"] = scored("H1", 7 <= drop <= 12, f"ε_off -8000: fold {b[0]:.2f} (from {a[0]:.2f}): drop {drop:.2f} vs predicted 9.5 ± 2.5")
    res["H2_lit"] = scored("H2", b[1] >= 0.9993, f"peak P at -8000: {b[1]:.5f} (at -4000: {a[1]:.5f})")
    res["H3_lit"] = scored("H3", b[2] <= 1e-3, f"leak at -8000: {b[2]:.2e} (at -4000: {a[2]:.2e})")
    say("H4", c_[0] > FB + 5, f"KNOWN-BAD ε_off -2000 (hum doubled): fold {c_[0]:.2f} must exceed {FB+5:.2f}")
    # the same three ε_off in the projected 2x2 (cheap cross-check, recorded not called)
    res["H_scan_present"] = True
old = json.load(open(R11)) if os.path.exists(R11) else {}; old.update(res); json.dump(old, open(R11, "w"), indent=1, default=float)
print("ALL CALLS v0+11 (instrument):", "PASS" if ok else "FAIL"); sys.exit(0 if ok else 1)
