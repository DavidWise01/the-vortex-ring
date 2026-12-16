"""v0+20: line heights. (1) continuous-ramp first-order adiabatic amplitude a = ∫ θ̇ e^{iΦ} dt by quadrature (no simulator);
(2) the simulator's 2π/Δ line vs its ramp step (nper), to test whether the ripple is a time-step artifact; (3) held-out biases."""
import os, sys, json, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
V17 = open(os.path.join(HERE, "run_calls_v17.py")).read()
exec(V17[:V17.index("\nok = True; res = {}")])
ok = True; res = {}
def scored(tag, lit, msg): print(f"{tag} SCORED {'LIT' if lit else 'DEAD'}  {msg}"); return bool(lit)
def say(tag, good, msg):
    global ok; ok &= bool(good); print(f"{tag} {'PASS' if good else 'FAIL'}  {msg}")
TR = 9.0; PW = 3.0
def quad_a(E, N=2_000_000):
    U0 = np.arctan(E / np.sqrt(8)); x = (np.arange(N) + .5) / N; g = (1 - np.sin(np.pi * x / 2)) ** PW; u = U0 * g
    dudx = np.gradient(u, 1 / N); D = np.sqrt(8) / np.cos(u); phi = np.cumsum(D * TR / N)
    w = 0.5 * dudx * np.exp(1j * phi) / N; a = complex(np.sum(w))
    half = float(np.abs(np.sum(w[x > .1])) / max(abs(a), 1e-300))
    return a, half
from scipy.linalg import expm
def make_n(eoff, nper):
    """make() from v0+14 with the ramp step as a parameter (everything else identical)"""
    ns = build(eoff, TR); up, dn, nv = ns["up"], ns["dn"], ns["naive"]; n = int(nper * TR)
    def segr(fn):
        U = np.eye(3, dtype=complex); dt = TR / n
        for k in range(n): U = expm(-1j * H3(fn((k + .5) * dt), DB) * dt) @ U
        return U
    Ru, Rd = segr(up), segr(dn); Z = [Rd @ expm(-1j * H3(0.0, DB) * h) @ Ru for h in nv]
    w, V = np.linalg.eigh(H3(eoff, 0.0)[:2, :2]); s0 = np.zeros(3, complex); s0[:2] = V[:, 0]
    def P(f):
        X = lambda th, cut: expm(-1j * H3(eoff, DB) * (th / DB - cut))
        U = X(np.pi, f / 2); U = Z[0] @ U; U = X(np.pi, f) @ U; U = Z[1] @ U; U = X(2 * np.pi, f) @ U; U = Z[2] @ U; U = X(np.pi, f / 2) @ U
        return float(abs((U @ s0)[2]) ** 2)
    return P
def line(P, C, Dl, half=4e-3, N=4000):
    fs = np.linspace(C - half, C + half, N); ps = np.array([P(f) for f in fs]); r = ps - np.polyval(np.polyfit(fs - C, ps, 2), fs - C)
    F = np.abs(np.fft.rfft(r * np.hanning(N))) * 4 / N; fr = np.fft.rfftfreq(N, fs[1] - fs[0]); f0 = Dl / (2 * np.pi)
    return float(F[np.abs(fr - f0) < .15 * f0].max())
use_shape(add_power(PW))
# (1) step refinement at -16000
E = -16000.0; Dl = np.sqrt(E ** 2 + 8); steps = {}; stepfp = {}
for nper in (250, 1000, 4000, 16000):
    P = make_n(E, nper); v, pv = vertex(P); steps[nper] = line(P, round(v, 3), Dl); stepfp[nper] = (v, pv); print(f"   nper {nper:6d}: fold {v:7.3f}  P {pv:.6f}  2π/Δ line {steps[nper]:.2e}", flush=True)
res["steps"] = {str(k): x for k, x in steps.items()}; res["step_fold_P"] = {str(k): list(x) for k, x in stepfp.items()}
r = max(steps[1000] / steps[16000], steps[16000] / steps[1000])
res["H6"] = scored("H6", r > 2, f"2π/Δ line nper 1000 → 16000: {steps[1000]:.2e} → {steps[16000]:.2e} (×{r:.1f})")
res["H8"] = scored("H8", steps[250] > steps[1000], f"(reclassified from known-bad) coarse ramp nper 250: {steps[250]:.2e} vs nper 1000 {steps[1000]:.2e}")
NREF = lambda E: max(4000, int(4000 * abs(E) / 16000))   # second round: Δ·dt ≤ 4 rad
# (2) quadrature at all biases, measured line at the reference step
rows = {}
for E in (-4000.0, -8000.0, -16000.0, -32000.0, -64000.0):
    Dl = np.sqrt(E ** 2 + 8); a, half = quad_a(E); Hp = 2 * abs(a) ** 2
    if E == -16000.0: Hm = steps[4000]
    else: P = make_n(E, NREF(E)); v, _ = vertex(P); Hm = line(P, round(v, 3), Dl)
    gl = (DB / 2 * np.sqrt(2) / Dl / Dl) ** 2
    rows[str(int(E))] = dict(H_pred=Hp, H_meas=Hm, ratio=Hm / Hp, half_from_mid=half, grad_leak=gl)
    print(f"   ε_off {E:7.0f}: 2|a|² {Hp:.2e}  measured (nper {NREF(E)}) {Hm:.2e}  ratio {Hm/Hp:.2f}  |a| from x>0.1: {half:.2f}  gradient (g/Δ)² {gl:.1e}", flush=True)
res["rows"] = rows; R = rows; K3 = ["-8000", "-16000", "-32000"]
# H1-H4 were scored on the first run (nper 1000) and are recorded in calls-v0p20.md; the instrument now runs the second round:
rr = [R[k]["ratio"] for k in R]
res["H9"] = scored("H9", all(.67 <= x <= 1.5 for x in rr), "converged measured / 2|a|²: " + " · ".join(f"{k} {R[k]['ratio']:.2f}" for k in R))
g = R["-64000"]["H_meas"] / R["-8000"]["H_meas"]; res["H10"] = scored("H10", 1 / 1.5 <= g <= 1.5, f"converged line −64000 / −8000 = {g:.2f}")
gmiss = min(R[k]["H_meas"] / R[k]["grad_leak"] for k in R)
say("H5", gmiss > 1e6, f"KNOWN-BAD gradient leak (g/Δ)²: measured line is ≥ {gmiss:.1e} × larger at every bias")
if True:
    q1000 = abs(np.log(steps[1000] / R["-16000"]["H_pred"])); qref = abs(np.log(steps[16000] / R["-16000"]["H_pred"]))
    res["H7"] = scored("H7", qref < q1000 and 1 / 3 <= steps[16000] / R["-16000"]["H_pred"] <= 3, f"converged line / 2|a|² = {steps[16000]/R['-16000']['H_pred']:.2f} (nper 1000: {steps[1000]/R['-16000']['H_pred']:.2f})")
json.dump(res, open(os.path.join(HERE, "..", "records", "results-v0p20.json"), "w"), indent=1)
print("ALL CALLS v0+20 (instrument):", "PASS" if ok else "FAIL"); sys.exit(0 if ok else 1)
