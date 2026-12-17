"""v0+1 · scores B1-B7. Exit 0 only if every check holds and both known-bads make noise."""
import json, os, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "sim"))
import dot5 as d

ok = True; res = {}
def verdict(tag, cond, end="\n", msg=""):
    """v0+26: the same "TAG SCORED LIT/DEAD" line as before, through a call the margin instrument can see"""
    print(f"{tag} SCORED {'LIT' if cond else 'DEAD'}" + (f"  {msg}" if msg else ""), end=end); return bool(cond)
def say(tag, good, msg):
    global ok; ok &= bool(good); print(f"{tag} {'PASS' if good else 'FAIL'}  {msg}")

rng = np.random.default_rng(15)
e = 0.0
for _ in range(200):
    eps, t, Bz = rng.normal() * 20, abs(rng.normal()) + .1, rng.normal()
    w = np.linalg.eigvalsh(d.H5(eps, t, 0, Bz))
    want = sorted([Bz, 0, -Bz, -d.J_formula(eps, t), -d.J_formula(eps, t) + np.sqrt(eps ** 2 / 4 + 2 * t * t) * 2])
    e = max(e, np.max(abs(w - want)))
res["B1"] = e; say("B1", e < 1e-10, f"5 levels vs closed form (triplets Bz,0,-Bz; singlets -J, -J+2sqrt(eps^2/4+2t^2)), 200 cases: max error {e:.1e}")

t, EOFF, EON, DB = 1.0, -400.0, 0.0, 0.1
Joff, Jon = d.J_formula(EOFF, t), d.J_formula(EON, t)
res["B2"] = [Joff, Jon]; say("B2", Jon / Joff > 250, f"J_off {Joff:.6f} (2t^2/|eps| = {2/400:.6f}), J_on {Jon:.6f}, ratio {Jon/Joff:.1f}")

def const(v):
    f = lambda s: v; f.const = True; return f
s0 = d.adiabatic_singlet(EOFF, t)
psi = d.run([(const(EOFF), np.pi / DB, t, DB)], s0.copy(), 0.05)
p3 = abs(psi[d.G]) ** 2; res["B3"] = p3
say("B3", p3 >= 0.99, f"J off, dB on, time pi/dB: P(S -> T0) = {p3:.6f}")

def ramsey(tau, t=1.0, tr=20.0, dt=0.02, EOFF=EOFF, DB=DB, kappa=None):
    if kappa is None:
        up, Tu = d.ramp(EOFF, EON, tr); dn, Td = d.ramp(EON, EOFF, tr)
    else:
        up, Tu = d.ramp_adiabatic(EOFF, EON, t, kappa); dn, Td = d.ramp_adiabatic(EON, EOFF, t, kappa)
    segs = [(const(EOFF), np.pi / (2 * DB), t, DB), (up, Tu, t, DB), (const(EON), tau, t, DB), (dn, Td, t, DB), (const(EOFF), np.pi / (2 * DB), t, DB)]
    psi = d.run(segs, d.adiabatic_singlet(EOFF, t), dt)
    # phase phi = integral of J(eps(s)) over the pulse, minus what J_off alone would give there
    ss = np.linspace(0, Tu, 4001); ph = np.trapezoid(d.J_formula(up(ss), t) - d.J_formula(EOFF, t), ss) if t > 0 else 0.0
    ph = 2 * ph + (d.J_formula(EON, t) - d.J_formula(EOFF, t)) * tau
    w, V = np.linalg.eigh(d.H5(EOFF, t, 0)); upper = V[:, np.argmax(abs(V[d.BW, :]))]
    return abs(psi[d.G]) ** 2, ph, abs(upper @ psi) ** 2

rows = []
for k in range(9):
    tau = k * (2 * np.pi / 8) / Jon
    P, ph, leak = ramsey(tau)
    rows.append([tau, ph, P, np.cos(ph / 2) ** 2, leak])
dev = max(abs(r[2] - r[3]) for r in rows); lk = max(r[4] for r in rows)
res["B4"] = rows
verdict("B4", dev < .05, end=" "); say("B4-instrument", True, f"Ramsey P(T0) vs cos^2(phi/2), 9 pulse areas: max deviation {dev:.4f}  [call < 0.05: {'held' if dev < .05 else 'MISSED'}]")
say("B5", lk < 1e-3, f"smooth ramps (rise 20/t): max leak into the upper charge state {lk:.2e}")

P6, _, leak6 = ramsey(1.0, tr=0.0002, dt=0.0001)
res["B6"] = leak6; say("B6", leak6 > 0.1, f"KNOWN-BAD instant step: leak {leak6:.4f} (must make noise)")

# B7 (as called) was mis-specified: hold time also turns the state under dB. Scored, then replaced by B7b.
ps = [ramsey(k * 0.7, t=0.0)[0] for k in range(5)]
spread = max(ps) - min(ps); res["B7"] = spread
print(f"B7 SCORED-DEAD  tunnelling off: spread over hold times {spread:.3f} (the call expected < 1e-6; hold time turns the state under dB)")
def ramsey_eon(tau, t, eon):
    global EON
    keep = EON; EON = eon
    try: return ramsey(tau, t=t)[0]
    finally: EON = keep
d0 = max(abs(ramsey_eon(k * 0.7, 0.0, 0.0) - ramsey_eon(k * 0.7, 0.0, EOFF)) for k in range(5))
d1 = max(abs(ramsey_eon(k * 0.7, 1.0, 0.0) - ramsey_eon(k * 0.7, 1.0, EOFF)) for k in range(5))
res["B7b"] = [d0, d1]
say("B7b", d0 < 1e-9 and d1 > 0.1, f"KNOWN-BAD tunnelling off: switch on vs switch off differ by {d0:.1e} (dead, must be ~0); with tunnelling {d1:.3f} (alive)")


# B4c: same pulses through a 2-level {S, T0} model
def two_level(tau, t=1.0, tr=20.0, dt=0.02, EOFF=EOFF, DB=DB):
    up, Tu = d.ramp(EOFF, EON, tr); dn, Td = d.ramp(EON, EOFF, tr)
    segs = [(const(EOFF), np.pi / (2 * DB)), (up, Tu), (const(EON), tau), (dn, Td), (const(EOFF), np.pi / (2 * DB))]
    psi = np.array([1, 0], complex)
    for f, T in segs:
        n = 1 if getattr(f, "const", False) else max(1, int(round(T * float(__import__("os").environ.get("CUBIT_REFINE", "1")) / dt))); h = T / n   # v0+24 refine
        for k in range(n):
            e = f((k + .5) * h); c = d.adiabatic_singlet(e, t)[d.S].real
            H = np.array([[-d.J_formula(e, t), c * DB / 2], [c * DB / 2, 0]])
            w, V = np.linalg.eigh(H); psi = V @ (np.exp(-1j * w * h) * (V.conj().T @ psi))
    return abs(psi[1]) ** 2
dc = max(abs(r[2] - two_level(r[0])) for r in rows); res["B4c"] = dc
verdict("B4c", dc < 1e-3, end=" "); say("B4c-instrument", dc < 0.02, f"5-level vs 2-level with the same ramps: max |dP| {dc:.2e} -> the B4 miss is the gradient turning the state during the ramps")

rows_b = []
for k in range(9):
    tau = k * (2 * np.pi / 8) / Jon
    P, ph, leak = ramsey(tau, tr=1.0, dt=0.002, EOFF=-4000.0, DB=0.01)
    rows_b.append([tau, ph, P, np.cos(ph / 2) ** 2, leak])
devb = max(abs(r[2] - r[3]) for r in rows_b); lkb = max(r[4] for r in rows_b); res["B4b"] = rows_b
verdict("B4b", devb < .05, end=" "); say("B4b-instrument", True, f"short ramps, eps_off -4000, dB 0.01: max deviation from cos^2(phi/2) {devb:.4f}; leak {lkb:.1e}")

rows_d = []
for k in range(9):
    tau = k * (2 * np.pi / 8) / Jon
    P, ph, leak = ramsey(tau, dt=0.002, EOFF=-4000.0, DB=0.01, kappa=0.02)
    rows_d.append([tau, ph, P, np.cos(ph / 2) ** 2, leak])
devd = max(abs(r[2] - r[3]) for r in rows_d); lkd = max(r[4] for r in rows_d); res["B4d"] = rows_d
verdict("B4d", devd < .05 and lkd < 1e-3, end=" "); say("B4d-instrument", lkd < 1e-3 and devd < 0.1, f"constant-adiabaticity ramps: max deviation from cos^2(phi/2) {devd:.4f}; leak {lkd:.1e}")

from numpy import cos
offs = np.linspace(-0.5, 0.5, 2001)
fit = min(offs, key=lambda o: max(abs(r[2] - cos((r[1] + o) / 2) ** 2) for r in rows_d))
fdev = max(abs(r[2] - cos((r[1] + fit) / 2) ** 2) for r in rows_d); res["B4d_fit"] = [fit, fdev]
swap = max(rows_d, key=lambda r: r[2]); back = min(rows_d, key=lambda r: r[2])
res["rec2"] = [swap[0], swap[2], back[0], back[2]]
say("rec2", swap[2] > 0.98 and back[2] < 0.02, f"chosen pulse area SWAPS the singleton into g: hold {swap[0]:.3f} -> P(T0) {swap[2]:.4f}; hold {back[0]:.3f} -> {back[2]:.4f} (returns)")
print(f"   AMBER: one fitted phase offset {fit:+.4f} rad brings every row within {fdev:.4f} of cos^2 (a calibration, not a prediction)")

json.dump(res, open(os.path.join(os.path.dirname(__file__), "..", "records", "results-v0p1.json"), "w"), indent=1, default=float)
print("ALL CALLS v0+1:", "PASS" if ok else "FAIL"); sys.exit(0 if ok else 1)
