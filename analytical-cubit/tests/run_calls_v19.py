"""v0+19: why the ripple's strongest line is 2π/Δ (first-order leak per turn) and π/Δ is second order; A1 refit on envelopes."""
import os, sys, json, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
V17 = open(os.path.join(HERE, "run_calls_v17.py")).read()
exec(V17[:V17.index("\nok = True; res = {}")])
ok = True; res = {}
def scored(tag, lit, msg): print(f"{tag} SCORED {'LIT' if lit else 'DEAD'}  {msg}"); return bool(lit)
def say(tag, good, msg):
    global ok; ok &= bool(good); print(f"{tag} {'PASS' if good else 'FAIL'}  {msg}")
def lines(P, C, Dl, half=4e-3, N=8000):
    fs = np.linspace(C - half, C + half, N); ps = np.array([P(f) for f in fs]); r = ps - np.polyval(np.polyfit(fs - C, ps, 2), fs - C)
    F = np.abs(np.fft.rfft(r * np.hanning(N))) * 4 / N; fr = np.fft.rfftfreq(N, fs[1] - fs[0]); i = int(np.argmax(F[1:])) + 1
    a, b, c = np.log(F[i - 1:i + 2]); d = 0.5 * (a - c) / (a - 2 * b + c); fpk = float(fr[i] + d * (fr[1] - fr[0]))
    band = lambda f0: float(F[np.abs(fr - f0) < 0.15 * f0].max())
    return fpk, band(Dl / (2 * np.pi)), band(Dl / np.pi), float(np.max(np.abs(r[np.abs(fs - C) <= 1e-3])))
use_shape(add_power(3.0)); rows = {}
for E in (-8000.0, -16000.0, -32000.0):
    Dl = np.sqrt(E ** 2 + 8); P, _ = make(E, 9); v, pv = vertex(P); C = round(v, 3); fpk, l1, l2, env = lines(P, C, Dl)
    rows[str(int(E))] = dict(fold=v, peak_freq=fpk, predicted_2pi=float(Dl / (2 * np.pi)), line_2pi=l1, line_pi=l2, envelope=env)
    print(f"   ε_off {E:7.0f}: fold {v:6.3f}  peak {fpk:7.1f}  Δ/2π {Dl/(2*np.pi):7.1f} ({fpk*2*np.pi/Dl:.3f})  2π/Δ line {l1:.2e}  π/Δ line {l2:.2e}")
res["lines"] = rows; R = rows; K = list(R)
d1 = [abs(R[k]["peak_freq"] / R[k]["predicted_2pi"] - 1) for k in K]
res["D1"] = scored("D1", all(x < .03 for x in d1), "peak / (Δ/2π): " + " · ".join(f"{k} {R[k]['peak_freq']/R[k]['predicted_2pi']:.3f}" for k in K))
sl = float(np.polyfit(np.log([R[k]["line_2pi"] for k in K]), np.log([R[k]["line_pi"] for k in K]), 1)[0]); res["D2_slope"] = sl
res["D2"] = scored("D2", abs(sl - 2) <= .5, f"log(π/Δ line) vs log(2π/Δ line): slope {sl:.2f} (call 2 ± 0.5)")
d3 = [abs(R[k]["peak_freq"] / (2 * R[k]["predicted_2pi"]) - 1) for k in K]
say("D3", all(x > .30 for x in d3), "KNOWN-BAD the v0+14 period π/Δ as the strongest line: misses by " + " · ".join(f"{100*x:.0f}%" for x in d3))
use_shape("soft"); E = -16000.0; Dl = np.sqrt(E ** 2 + 8); env = {}
for tr in (3, 6, 9, 12, 18):
    P, _ = make(E, tr); v, _ = vertex(P); env[tr] = lines(P, round(v, 3), Dl, half=1e-3, N=2000)[3]
res["A_env"] = {str(k): x for k, x in env.items()}
slope = float(np.polyfit(np.log(list(env)), np.log(list(env.values())), 1)[0]); res["A_slope"] = slope
print("   envelopes vs T_R: " + " · ".join(f"{k} {x:.2e}" for k, x in env.items()))
res["A2"] = scored("A2", abs(slope - (-4.12)) > .3, f"envelope power law slope {slope:.2f} vs A1 on fits −4.12")
res["A3"] = scored("A3", slope < -2, f"slope {slope:.2f} (call < −2)")
json.dump(res, open(os.path.join(HERE, "..", "records", "results-v0p19.json"), "w"), indent=1)
print("ALL CALLS v0+19 (instrument):", "PASS" if ok else "FAIL"); sys.exit(0 if ok else 1)
