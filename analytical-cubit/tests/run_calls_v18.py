"""v0+18: the ripple as an ENVELOPE over the fold's whole declared class (±1e-3 around round(fold, 3)), beside the 3-period fit's anchor spread."""
import os, sys, json, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
V17 = open(os.path.join(HERE, "run_calls_v17.py")).read()
exec(V17[:V17.index("\nok = True; res = {}")])                  # v0+17 framework: SHAPES, use_shape, add_power, sched, make, vertex, amp (rounded anchor)
ok = True; res = {}
def scored(tag, lit, msg): print(f"{tag} SCORED {'LIT' if lit else 'DEAD'}  {msg}"); return bool(lit)
def say(tag, good, msg):
    global ok; ok &= bool(good); print(f"{tag} {'PASS' if good else 'FAIL'}  {msg}")
E = -16000.0; HALF = 1e-3; PER = np.pi / np.sqrt(E ** 2 + 8)
def envelope(P, C):
    fs = np.linspace(C - HALF, C + HALF, 2000); ps = np.array([P(f) for f in fs]); r = ps - np.polyval(np.polyfit(fs - C, ps, 2), fs - C)
    return float(np.max(np.abs(r))), float(np.sqrt(2) * np.std(r))
from scipy.optimize import curve_fit
def sinefit(P, a0):
    """the v0+14..17 instrument exactly: 200 points over 6·(π/Δ) from anchor a0, quadratic removed, sinusoid fitted at period ≈ π/Δ"""
    fs = a0 + np.linspace(0, 6 * PER, 200); ps = np.array([P(f) for f in fs]); r = ps - np.polyval(np.polyfit(fs, ps, 2), fs)
    try: (A, Pp, ph), _ = curve_fit(lambda x, A, Pp, ph: A * np.sin(2 * np.pi * (x - a0) / Pp + ph), fs, r, p0=[r.std() * 1.4, PER, 0], maxfev=20000)
    except Exception: A = r.std() * np.sqrt(2)
    return float(abs(A))
def spectrum(P, C, N=4000):
    fs = np.linspace(C - 2e-3, C + 2e-3, N); ps = np.array([P(f) for f in fs]); r = ps - np.polyval(np.polyfit(fs - C, ps, 2), fs - C)
    F = np.abs(np.fft.rfft(r * np.hanning(N))) * 4 / N; fr = np.fft.rfftfreq(N, fs[1] - fs[0])
    band = lambda f0: float(F[np.abs(fr - f0) < 300].max())
    return float(fr[np.argmax(F)]), dict(fund=band(1 / (2 * PER)), harm2=band(1 / PER))
rows = {}
for name in ("p1.5", "p2", "p3", "p4", "d3hann"):
    use_shape(add_power(float(name[1:])) if name[0] == "p" else name); P, _ = make(E, 9); v, pv = vertex(P); C = round(v, 3)
    env, rms = envelope(P, C); envs = [envelope(P, C + d)[0] for d in (-5e-4, 5e-4)]
    fits = [sinefit(P, C + k * 1e-4) for k in range(-5, 6)]          # the v0+14 instrument itself, at 11 anchors
    fq, lines = spectrum(P, C)
    rows[name] = dict(fold=v, centre=C, P=pv, envelope=env, rms_amp=rms, envelope_shifted=envs, fit3_min=min(fits), fit3_max=max(fits), peak_freq=fq, line_2pi_over_D=lines["fund"], line_pi_over_D=lines["harm2"])
    print(f"   {name:7s} fold {v:6.3f}  envelope {env:.2e}  rms·√2 {rms:.2e}  shifted ±5e-4: {envs[0]:.2e} {envs[1]:.2e}  3-period: {min(fits):.2e}..{max(fits):.2e}  peak line at {fq:.0f} (2π/Δ ↔ {1/(2*PER):.0f})")
res["rows"] = rows
R = rows
s = {k: max(abs(R[k]["envelope_shifted"][i] / R[k]["envelope"] - 1) for i in (0, 1)) for k in ("p2", "p3")}
res["E1"] = scored("E1", all(x < .10 for x in s.values()), "envelope moved by ±5e-4 of centre: " + " · ".join(f"{k} {100*x:.1f}%" for k, x in s.items()))
e2 = all(R[k]["fit3_max"] <= R[k]["envelope"] * (1 + 1e-9) for k in R)
res["E2"] = scored("E2", e2, "3-period values ≤ envelope: " + " · ".join(f"{k} {R[k]['fit3_max']/R[k]['envelope']:.2f}" for k in R))
o = R["p2"]["envelope"] < R["p1.5"]["envelope"] < R["p3"]["envelope"] < R["p4"]["envelope"] and R["d3hann"]["envelope"] > R["p2"]["envelope"]
res["E3"] = scored("E3", o, "envelopes: " + " < ".join(f"{k} {R[k]['envelope']:.1e}" for k in sorted(R, key=lambda k: R[k]["envelope"])))
res["E4"] = scored("E4", all(R[k]["envelope"] <= 3 * R[k]["fit3_max"] for k in R), "envelope / largest 3-period: " + " · ".join(f"{k} {R[k]['envelope']/R[k]['fit3_max']:.2f}" for k in R))
use_shape(add_power(3.0)); P, _ = make(E, 9); v, _ = vertex(P); one = sinefit(P, v)
e6 = all(abs(R[k]["peak_freq"] * 2 * PER - 1) < .10 and R[k]["line_2pi_over_D"] >= 5 * R[k]["line_pi_over_D"] for k in ("p2", "p3"))
res["E6"] = scored("E6", e6, "strongest line / (1/(2π/Δ)): " + " · ".join(f"{k} {R[k]['peak_freq']*2*PER:.2f}, 2π/Δ line {R[k]['line_2pi_over_D']:.1e} vs π/Δ line {R[k]['line_pi_over_D']:.1e}" for k in ("p2", "p3")))
res["E7"] = scored("E7", R["p3"]["fit3_max"] < R["p3"]["envelope"] / 3, f"p 3: sinusoid fit at π/Δ ≤ {R['p3']['fit3_max']:.1e} vs envelope {R['p3']['envelope']:.1e}")
TIES = [("p3", "p1.5", "v0+16 X2: p 3 beats the old default"), ("p3", "p2", "v0+16: best P is p 3"), ("p3", "d3hann", "v0+17 K4: Hann loses"), ("p3", "p4", "v0+16: p 4 turned")]
e8 = []
for a, b, why in TIES:
    dP = R[a]["P"] - R[b]["P"]; fl = R[a]["envelope"] + R[b]["envelope"]; e8.append(dP > fl); print(f"   tie rule, envelope floor: {why}: ΔP {dP:.2e} vs floor {fl:.2e} → {'LIT' if dP > fl else 'TIE'}")
res["E8"] = scored("E8", all(e8), f"{sum(e8)}/{len(e8)} tie-rule verdicts survive the envelope floor")
d = abs(one / R["p3"]["envelope"] - 1); res["E5"] = dict(single=one, rel_diff=d)
say("E5", d > .20, f"KNOWN-BAD one unrounded 3-period window called 'the amplitude': {one:.2e} vs envelope {R['p3']['envelope']:.2e} ({100*d:.0f}% off)")
json.dump(res, open(os.path.join(HERE, "..", "records", "results-v0p18.json"), "w"), indent=1)
print("ALL CALLS v0+18 (instrument):", "PASS" if ok else "FAIL"); sys.exit(0 if ok else 1)
