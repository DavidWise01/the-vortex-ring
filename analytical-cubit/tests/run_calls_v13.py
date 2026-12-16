"""v0+13 · X1-X4 (the mixed term, directly) and Q1-Q5 (the ripple's source). Fast: ≈ 1 min."""
import json, os, sys
import numpy as np
from scipy.linalg import expm
from scipy.optimize import curve_fit
_here = os.path.dirname(os.path.abspath(__file__))
V12 = open(os.path.join(_here, "run_calls_v12.py")).read()
exec(V12[:V12.index("g0 = peak(seq3")]); exec(V12[V12.index("def theta(eps)"):V12.index("g2 = peak(seq2")])            # build(), the exact 3-level seq3, the 2x2 + non-adiabatic H2/segr (v0+12, unchanged)
ok = True; res = {}
def say(tag, good, msg):
    global ok; ok &= bool(good); print(f"{tag} {'PASS' if good else 'FAIL'}  {msg}")
def scored(tag, lit, msg): print(f"{tag} SCORED {'LIT' if lit else 'DEAD'}  {msg}"); return bool(lit)
def vertex(scan, win=10.0):
    a = np.array(scan); f0 = a[np.argmax(a[:, 1]), 0]; w = a[np.abs(a[:, 0] - f0) <= win]
    c2, c1, c0 = np.polyfit(w[:, 0], w[:, 1], 2); return float(-c1 / (2 * c2))
# ---------- 2x2: shift on/off × turn hum on/off × shift scale ----------
def seq2x(f, shift_scale=1.0, hum=True):
    key = ("Zx", shift_scale)
    if key not in _c2:
        SGN[0] = shift_scale; _c2[key] = [segr(dn, TR, DB) @ expm(-1j * H2(0.0, DB) * h) @ segr(up, TR, DB) for h in naive]; SGN[0] = 1.0
    Z = _c2[key]
    Hx = H2(EOFF, DB) if hum else np.array([[0, DB / 2], [DB / 2, 0]], complex)
    X = lambda th, cut: expm(-1j * Hx * (th / DB - cut))
    U = X(np.pi, f / 2); U = Z[0] @ U; U = X(np.pi, f) @ U; U = Z[1] @ U; U = X(2 * np.pi, f) @ U; U = Z[2] @ U; U = X(np.pi, f / 2) @ U
    return float(abs((U @ np.array([1, 0], complex))[1]) ** 2)
_c2 = globals().setdefault("_c2", {})
grid = np.arange(-6, 50.01, 2.0)
fold = lambda **kw: vertex([[f, seq2x(f, **kw)] for f in grid])
on_off, off_off = fold(shift_scale=1.0, hum=False), fold(shift_scale=0.0, hum=False)
on_on, off_on, ten_on = fold(shift_scale=1.0, hum=True), fold(shift_scale=0.0, hum=True), fold(shift_scale=10.0, hum=True)
res.update(X=dict(on_off=on_off, off_off=off_off, on_on=on_on, off_on=off_on, ten_on=ten_on))
res["X1_lit"] = scored("X1", abs(on_off - off_off) <= .3, f"hum OFF: shift on {on_off:.3f} vs shift off {off_off:.3f} (moved {on_off-off_off:+.3f})")
res["X2_lit"] = scored("X2", abs(on_off - 6.39) <= .5 and abs(off_off - 6.39) <= .5, f"both near the push-only 6.39: {on_off:.2f}, {off_off:.2f}")
res["X3_lit"] = scored("X3", on_on - off_on >= 1.5, f"hum ON: shift on {on_on:.2f} vs off {off_on:.2f} (moved {on_on-off_on:+.2f})")
say("X4", abs(ten_on - off_on) > 5, f"KNOWN-BAD shift ×10, hum on: fold {ten_on:.2f} vs {off_on:.2f} (must move > 5)")
# ---------- the ripple: micro-scans of the exact 3-level model ----------
def micro(eoff, f0, model="3"):
    g = globals(); ns2 = build(eoff); g.update(EOFF=ns2["EOFF"], up=ns2["up"], dn=ns2["dn"], naive=ns2["naive"]); g.pop("Z3", None)
    Dl = np.sqrt(eoff ** 2 + 8 * T_ ** 2); per = 2 * np.pi / Dl; fs = f0 + np.linspace(0, 6 * per, 200)
    if model == "3": ps = np.array([seq3(f) for f in fs])
    else:
        _c2.clear(); ps = np.array([seq2x(f, shift_scale=0.0) for f in fs])
    r = ps - np.polyval(np.polyfit(fs, ps, 2), fs)
    fr = np.fft.rfftfreq(len(fs), fs[1] - fs[0]); F = np.abs(np.fft.rfft(r)); k = int(np.argmax(F[1:]) + 1); p0 = 1 / fr[k]
    try:
        (A, P_, ph), _ = curve_fit(lambda x, A, P_, ph: A * np.sin(2 * np.pi * (x - f0) / P_ + ph), fs, r, p0=[r.std() * 1.4, p0, 0], maxfev=20000)
    except Exception: A, P_ = r.std() * np.sqrt(2), p0
    return dict(pred=per, period=abs(P_), amp=abs(A), rms=float(r.std()))
m4 = micro(-4000.0, 27.5); m16 = micro(-16000.0, 12.15)
res.update(Q_m4=m4, Q_m16=m16)
for tag, m, e in (("Q1", m4, -4000), ("Q2", m16, -16000)):
    res[f"{tag}_lit"] = scored(tag, abs(m["period"] / m["pred"] - 1) <= .1, f"ε_off {e}: micro-scan period {m['period']:.4e} vs 2π/Δ {m['pred']:.4e} (ratio {m['period']/m['pred']:.3f}); amplitude {m['amp']:.2e}")
fine = json.load(open(os.path.join(_here, "..", "records", "results-v0p12-fine.json"))); fa = np.array([fine["fs"], fine["ps"]]).T
rip4 = float((fa[:, 1] - np.polyval(np.polyfit(fa[:, 0], fa[:, 1], 2), fa[:, 0])).std())
res["Q3_lit"] = scored("Q3", abs(rip4 / (m4["amp"] / np.sqrt(2)) - 1) <= .4, f"0.25-grid ripple rms {rip4:.2e} vs micro amplitude/√2 {m4['amp']/np.sqrt(2):.2e} (ratio {rip4/(m4['amp']/np.sqrt(2)):.2f})")
g = globals(); ns2 = build(-16000.0); g.update(EOFF=ns2["EOFF"], up=ns2["up"], dn=ns2["dn"], naive=ns2["naive"]); g.pop("Z3", None)
fs16 = np.arange(-2, 26.01, .25); ps16 = np.array([seq3(f) for f in fs16]); rip16 = float((ps16 - np.polyval(np.polyfit(fs16, ps16, 2), fs16)).std())
res["Q4"] = [rip4, rip16]; res["Q4_lit"] = scored("Q4", .5 <= rip16 / rip4 <= 2, f"ripple rms: -4000 {rip4:.2e}, -16000 {rip16:.2e} (ratio {rip16/rip4:.2f})")
res["fine16"] = [[float(a), float(b)] for a, b in zip(fs16, ps16)]
kb = micro(-4000.0, 27.5, model="2"); res["Q5"] = {k: v for k, v in kb.items() if k != "period" or kb["rms"] >= 1e-12}   # v0+16 C3: no period recorded when there is no signal to fit
say("Q5", kb["rms"] < 1e-7, f"KNOWN-BAD plain 2x2 (no upper singlet) micro-scan: residual rms {kb['rms']:.1e} (must show no oscillation)")
def seq3c(f, cuts):
    a, b, c_, d_ = cuts
    U = c3(EOFF, np.pi / DB - a * f, DB); U = Z3[0] @ U; U = c3(EOFF, np.pi / DB - b * f, DB) @ U; U = Z3[1] @ U
    U = c3(EOFF, 2 * np.pi / DB - c_ * f, DB) @ U; U = Z3[2] @ U; U = c3(EOFF, np.pi / DB - d_ * f, DB) @ U
    w, V = np.linalg.eigh(H3(EOFF, 0.0)[:2, :2]); s0 = np.zeros(3, complex); s0[:2] = V[:, 0]
    return float(abs((U @ s0)[2]) ** 2)
def micro_c(cuts, f0=27.5):
    g = globals(); ns2 = build(-4000.0); g.update(EOFF=ns2["EOFF"], up=ns2["up"], dn=ns2["dn"], naive=ns2["naive"]); g.pop("Z3", None); seq3(f0)
    Dl = np.sqrt(4000.0 ** 2 + 8); per = 2 * np.pi / Dl; fs = f0 + np.linspace(0, 12 * per, 400); ps = np.array([seq3c(f, cuts) for f in fs])
    r = ps - np.polyval(np.polyfit(fs, ps, 2), fs); fr = np.fft.rfftfreq(len(fs), fs[1] - fs[0]); F = np.abs(np.fft.rfft(r)) * 2 / len(fs)
    k = int(np.argmax(F[1:]) + 1); return dict(pred=per, period=float(1 / fr[k]), amp_peak=float(F[k]), amp_at=lambda P: float(F[int(np.argmin(abs(fr - 1 / P)))]), rms=float(r.std()))
q6 = micro_c((0, 1, 0, 0)); res["Q6"] = {k: v for k, v in q6.items() if k != "amp_at"}
res["Q6_lit"] = scored("Q6", abs(q6["period"] / q6["pred"] - 1) <= .1, f"only the π-turn cut: period {q6['period']:.4e} vs 2π/Δ {q6['pred']:.4e} (ratio {q6['period']/q6['pred']:.3f}), amplitude {q6['amp_peak']:.2e}")
q7 = micro_c((.5, 0, 0, .5)); a1, a2 = q7["amp_at"](q7["pred"]), q7["amp_at"](q7["pred"] / 2); res["Q7"] = dict(rms=q7["rms"], amp_2pi=a1, amp_pi=a2)
res["Q7_lit"] = scored("Q7", max(a1, a2) < .1 * m4["amp"], f"only the outer turns cut: amplitude at 2π/Δ {a1:.1e}, at π/Δ {a2:.1e} (10% of Q1 = {.1*m4['amp']:.1e}); residual rms {q7['rms']:.1e}")
R13 = os.path.join(_here, "..", "records", "results-v0p13.json"); json.dump(res, open(R13, "w"), indent=1, default=float)
print("ALL CALLS v0+13 (instrument):", "PASS" if ok else "FAIL"); sys.exit(0 if ok else 1)
