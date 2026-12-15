"""Scores A1-A8. Exit 0 only if every check holds and every known-bad makes noise."""
import json, os, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "sim"))
import dot as d

rng = np.random.default_rng(1512)
ok = True; res = {}
def say(tag, good, msg):
    global ok; ok &= bool(good); print(f"{tag} {'PASS' if good else 'FAIL'}  {msg}")

e = 0.0
for _ in range(1000):
    J = rng.normal() * 3
    e = max(e, np.max(abs(np.linalg.eigvalsh(J * d.S1S2) - sorted([J / 4] * 3 + [-3 * J / 4]))))
res["A1"] = e; say("A1", e < 1e-12, f"3 + 1 split, 1000 random J: max error {e:.1e}")

sw = {k: float(v @ d.SWAP @ v) for k, v in d.NAMES.items()}
res["A2"] = sw; say("A2", abs(sw["singleton (S)"] + 1) < 1e-12 and all(abs(sw[k] - 1) < 1e-12 for k in sw if "S)" not in k), f"mirror eigenvalues {sw}")

e = 0.0
for _ in range(1000):
    J, B = rng.normal(size=2) * 3
    e = max(e, np.max(abs(np.linalg.eigvalsh(d.ham(J, B, 0)) - d.levels_formula(J, B))))
blind = [float(abs(v @ d.SZT @ v)) for v in (d.T0, d.SG)]
res["A3"] = e; say("A3", e < 1e-12 and max(blind) == 0, f"levels J/4+mB and -3J/4: max error {e:.1e}; field shift of T0, singlet = {blind}")

e = 0.0
for _ in range(200):
    J, dB, t = rng.normal() * 2, rng.normal() * 2, abs(rng.normal()) * 5
    H = d.ham(J, 0, dB)
    lv = np.linalg.eigvalsh(H[1:3, 1:3]); e = max(e, np.max(abs(lv - np.array(d.st0_levels(J, dB)))))
    psi = d.evolve(H, d.SG.astype(complex), t)
    e = max(e, abs(abs(d.T0 @ psi) ** 2 - d.p_s_to_t0(J, dB, t)))
res["A4"] = e; say("A4", e < 1e-10, f"singlet-T0 levels and oscillation vs matrix exponential, 200 cases: max error {e:.1e}")

s = 0.7; ts = np.linspace(0, 4, 9)
cst = [d.coherence_uniform_noise(d.SG, d.T0, s, t) for t in ts]
cpm = [d.coherence_uniform_noise(d.TP, d.TM, s, t) for t in ts]
e = max(abs(np.array(cpm) - np.exp(-2 * s * s * ts ** 2)))
res["A5"] = {"st0": cst, "tpm": cpm}
say("A5", min(cst) > 1 - 1e-12 and e < 1e-10, f"uniform noise: singlet-T0 coherence min {min(cst):.15f}; T+/T- vs exp(-2 s^2 t^2) max error {e:.1e}")

g = d.coherence_gradient_noise(1.0, 2.0); res["A6"] = g
say("A6", g < 0.5 and abs(g - np.exp(-2)) < 1e-10, f"KNOWN-BAD gradient noise, sigma t = 2: singlet-T0 coherence {g:.6f} (formula {np.exp(-2):.6f}, must make noise)")

rad = {k: d.brus_radius(l, **d.CDSE) for k, l in (("r", 620), ("g", 530), ("b", 460))}
dia = {k: 2 * v for k, v in rad.items()}; res["A7"] = dia
inb = 5 <= dia["r"] <= 8 and 3.5 <= dia["g"] <= 5.5 and 2.5 <= dia["b"] <= 4.5 and dia["b"] < dia["g"] < dia["r"]
say("A7", dia["b"] < dia["g"] < dia["r"], "CdSe diameters (nm) " + ", ".join(f"{k} {v:.3f}" for k, v in dia.items()) + f"  [call ranges {'held' if inb else 'MISSED'}]")
res["A7_in_range"] = inb

bulk = {k: d.brus_radius(l, **d.CDSE, confine=False) for k, l in (("r", 620), ("g", 530), ("b", 460))}
res["A8"] = bulk; say("A8", all(v is None for v in bulk.values()), f"KNOWN-BAD no confinement: radii {bulk} (all None = no size reaches any colour; must make noise)")

res["curve_nm"] = [[round(2 * R, 3), round(d.HC / (d.CDSE['Eg'] + d.HB2_2M0 * np.pi ** 2 * (1 / .13 + 1 / .45) / R ** 2 - 1.786 * d.KE2 / 10.6 / R), 2)] for R in np.linspace(1.0, 4.5, 36)]
json.dump(res, open(os.path.join(os.path.dirname(__file__), "..", "records", "results-v0.json"), "w"), indent=1, default=float)
print("ALL CALLS:", "PASS" if ok else "FAIL"); sys.exit(0 if ok else 1)
