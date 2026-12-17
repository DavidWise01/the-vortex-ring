"""v0+35: a precision ladder for v0's identity checks A1, A2, A4, A5, A6 (sim/dot.py: no time stepping, so CUBIT_LD can't reach them).
Each compared quantity is computed twice: in double exactly as tests/run_calls.py does, and in mpmath at 40 digits with the same random
draws and the same Gauss–Hermite nodes. Cleared if |double − 40-digit| < 1% of the verdict's bar.
  ladder_v0p35.py              compute, print, write records/ladder-v0p35.json, exit 1 if any is not cleared
  ladder_v0p35.py --self-test  a planted change of 2% of a bar must NOT be cleared; 0.5% must be"""
import json, os, sys
import numpy as np, mpmath as mp
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "sim")); import dot as d
mp.mp.dps = 40
def cleared(change, bar): return abs(change) < 0.01 * bar
if sys.argv[1:] == ["--self-test"]:
    ok = (not cleared(0.02e-12, 1e-12)) and cleared(0.005e-12, 1e-12)
    print("LADDER SELF-TEST (2% of the bar not cleared, 0.5% cleared):", "PASS" if ok else "FAIL"); sys.exit(0 if ok else 1)
M = lambda A: mp.matrix([[mp.mpf(float(x)) for x in row] for row in np.asarray(A)])
def eig_mp(A):   # real symmetric
    E, Q = mp.eigsy(M(A)); return [E[i] for i in range(E.rows)], Q
rng = np.random.default_rng(1512); out = {}
# A1: 3 + 1 split
eD = 0.0; eM = mp.mpf(0)
for _ in range(1000):
    J = rng.normal() * 3; ref = sorted([J / 4] * 3 + [-3 * J / 4])
    eD = max(eD, np.max(abs(np.linalg.eigvalsh(J * d.S1S2) - ref)))
    Jm = mp.mpf(J); refm = sorted([Jm / 4] * 3 + [-3 * Jm / 4]); E, _ = eig_mp(J * d.S1S2)   # J·S1S2 entries are exact products of J and ±1/4, ±1/2
    eM = max(eM, max(abs(a - b) for a, b in zip(sorted(E), refm)))
out["A1"] = dict(double=eD, digits40=float(eM), bar=1e-12)
# A2: mirror eigenvalues
sw = {k: float(v @ d.SWAP @ v) for k, v in d.NAMES.items()}
vD = max(abs(sw["singleton (S)"] + 1), max(abs(sw[k] - 1) for k in sw if "S)" not in k))
r2 = mp.sqrt(2); NM = {"r (T+)": [1, 0, 0, 0], "g (T0)": [0, 1 / r2, 1 / r2, 0], "b (T-)": [0, 0, 0, 1], "singleton (S)": [0, 1 / r2, -1 / r2, 0]}
SW = M(d.SWAP); swm = {k: (mp.matrix(v).T * SW * mp.matrix(v))[0] for k, v in NM.items()}
vM = max(abs(swm["singleton (S)"] + 1), max(abs(swm[k] - 1) for k in swm if "S)" not in k))
out["A2"] = dict(double=vD, digits40=float(vM), bar=1e-12)
# A3's draws (kept so A4 sees the same random numbers as the scorer)
for _ in range(1000): rng.normal(size=2)
# A4: singlet–T0 levels and oscillation vs the 4x4 propagator
eD = 0.0; eM = mp.mpf(0)
for _ in range(200):
    J, dB, t = rng.normal() * 2, rng.normal() * 2, abs(rng.normal()) * 5
    H = d.ham(J, 0, dB)
    lv = np.linalg.eigvalsh(H[1:3, 1:3]); eD = max(eD, np.max(abs(lv - np.array(d.st0_levels(J, dB)))))
    psi = d.evolve(H, d.SG.astype(complex), t); eD = max(eD, abs(abs(d.T0 @ psi) ** 2 - d.p_s_to_t0(J, dB, t)))
    Jm, dBm, tm = mp.mpf(J), mp.mpf(dB), mp.mpf(t)
    Hm = Jm * M(d.S1S2) + dBm / 2 * M(d.SZD); hm = mp.sqrt(Jm ** 2 + dBm ** 2) / 2
    E2 = sorted(mp.eigsy(Hm[1:3, 1:3])[0][i] for i in range(2)); eM = max(eM, max(abs(E2[0] - (-Jm / 4 - hm)), abs(E2[1] - (-Jm / 4 + hm))))
    E4, Q = mp.eigsy(Hm); sg = mp.matrix([0, 1 / r2, -1 / r2, 0]); t0 = mp.matrix([0, 1 / r2, 1 / r2, 0])
    c = Q.T * sg; ph = mp.matrix([mp.expj(-E4[i] * tm) * c[i] for i in range(4)]); ps = Q * ph
    amp = sum(t0[i] * ps[i] for i in range(4)); w = 2 * hm
    pf = mp.mpf(0) if w == 0 else (dBm ** 2 / w ** 2) * mp.sin(w * tm / 2) ** 2
    eM = max(eM, abs(abs(amp) ** 2 - pf))
out["A4"] = dict(double=float(eD), digits40=float(eM), bar=1e-10)
# A5 and A6: Gauss–Hermite sums with numpy's 60 nodes, summed in 40 digits
x, wt = np.polynomial.hermite_e.hermegauss(60); wn = wt / wt.sum()
xm = [mp.mpf(float(v)) for v in x]; wm = [mp.mpf(float(v)) for v in wt]; S = sum(wm); wm = [v / S for v in wm]
s = 0.7; ts = np.linspace(0, 4, 9)
cst = [d.coherence_uniform_noise(d.SG, d.T0, s, t) for t in ts]; cpm = [d.coherence_uniform_noise(d.TP, d.TM, s, t) for t in ts]
cstM = [abs(sum(wm)) for _ in ts]                                         # S and T0 have the same S_z: zero phase
cpmM = [abs(sum(w * mp.expj(-2 * mp.mpf(s) * xi * mp.mpf(float(t))) for w, xi in zip(wm, xm))) for t in ts]   # T+ and T− differ by 2 in S_z
out["A5"] = dict(double=1 - min(cst), digits40=float(1 - min(cstM)), bar=1e-12, note="binding: min coherence > 1 − 1e-12; value shown as 1 − min")
out["A5_tpm"] = dict(double=float(max(abs(np.array(cpm) - np.exp(-2 * s * s * ts ** 2)))), digits40=float(max(abs(a - mp.exp(-2 * mp.mpf(s) ** 2 * mp.mpf(float(t)) ** 2)) for a, t in zip(cpmM, ts))), bar=1e-10)
g = d.coherence_gradient_noise(1.0, 2.0); gM = abs(sum(w * mp.expj(-2 * xi) for w, xi in zip(wm, xm)))
out["A6"] = dict(double=float(abs(g - np.exp(-2))), digits40=float(abs(gM - mp.exp(-2))), bar=1e-10)
ok = True
for k, v in out.items():
    v["double"] = float(v["double"]); v["change"] = abs(v["double"] - v["digits40"]); v["cleared"] = bool(cleared(v["change"], v["bar"])); ok &= v["cleared"]
    print(f"   {k:7s} double {v['double']:.2e}  40 digits {v['digits40']:.2e}  change {v['change']:.2e}  vs 1% of bar {0.01*v['bar']:.0e}  {'cleared' if v['cleared'] else 'NOT CLEARED'}")
json.dump(out, open(os.path.join(HERE, "..", "records", "ladder-v0p35.json"), "w"), indent=1)
print(f"LADDER v0: {'PASS' if ok else 'FAIL'} ({sum(v['cleared'] for v in out.values())} of {len(out)} quantities cleared)"); sys.exit(0 if ok else 1)
