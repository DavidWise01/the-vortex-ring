"""v0+3 · scores R1-R4 (ramp shape), O1-O3 (the last 0.017 rad). Calls in records/calls-v0p3.md."""
import json, os, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "sim"))
sys.path.insert(0, os.path.dirname(__file__))
import dot5 as d

ok = True; res = {}
def say(tag, good, msg):
    global ok; ok &= bool(good); print(f"{tag} {'PASS' if good else 'FAIL'}  {msg}")
def scored(tag, lit, msg): print(f"{tag} SCORED {'LIT' if lit else 'DEAD'}  {msg}"); return bool(lit)

T_, EOFF, DB = 1.0, -4000.0, 0.01
A8 = np.sqrt(8) * T_; U0 = np.arctan(EOFF / A8)
Jp = lambda e: 0.5 + e / (4 * np.sqrt(e * e / 4 + 2 * T_ * T_))

# ---------- ramp designs, all as u(s) on [0, T] going u0 -> 0 ----------
def design_A(kappa=0.02):
    T = abs(U0) / (kappa * A8)
    return (lambda s: U0 * (1 - np.clip(s, 0, T) / T)), T
def design_B(kappa=0.02, uc=np.arctan(-3 / np.sqrt(8)), fast=10.0):
    T_far = (uc - U0) / (fast * kappa * A8); T_near = -uc / (kappa * A8); T = T_far + T_near
    def u(s):
        s = np.clip(s, 0, T)
        return np.where(s < T_far, U0 + (uc - U0) * s / T_far, uc - uc * (s - T_far) / T_near)
    return u, T
def design_C(T):
    return (lambda s: U0 * (1 - np.sin(np.pi * np.clip(s, 0, T) / (2 * T)))), T

def eps_of(u): return A8 * np.tan(u)
def S_of(design, n=40001):
    u, T = design; s = np.linspace(0, T, n)
    return np.trapezoid(Jp(eps_of(u(s))), s) * 2          # both ramps (the down ramp mirrors the up ramp)
def leak_of(design, dt=None):
    u, T = design
    dt = dt or min(0.002, T / 4000)
    up = lambda s: eps_of(u(s)); dn = lambda s: eps_of(u(T - s))
    psi = d.run([(up, T, T_, 0.0), (dn, T, T_, 0.0)], d.adiabatic_singlet(EOFF, T_), dt)
    w, V = np.linalg.eigh(d.H5(EOFF, T_, 0)); upper = V[:, np.argmax(abs(V[d.BW, :]))]
    return abs(upper @ psi) ** 2

A = design_A(); SA, LA = S_of(A), leak_of(A)
B = design_B(); SB, LB = S_of(B), leak_of(B)
res["A"] = [SA, LA, A[1]]; res["B"] = [SB, LB, B[1]]
say("A-instrument", True, f"design A (arctan, kappa 0.02): S {SA:.4f}, leak {LA:.2e}, ramp time {A[1]:.2f}")
say("B-instrument", True, f"design B (far 10x steeper): S {SB:.4f}, leak {LB:.2e}, ramp time {B[1]:.2f}")
res["R1"] = scored("R1", SB >= 0.88 * SA, f"S_B / S_A = {SB/SA:.4f} (call >= 0.88: the far part held at most 12%)")
res["R2"] = scored("R2", LB <= 2 * LA, f"leak_B / leak_A = {LB/LA:.2f} (call <= 2)")

scan = []
for T in (2, 3, 4, 6, 8, 12, 16, 24):
    C = design_C(float(T)); scan.append([T, S_of(C), leak_of(C)])
res["C_scan"] = scan
okC = [r for r in scan if r[2] <= LA]
say("C-instrument", True, "design C (zero-speed landing): " + "; ".join(f"T {r[0]}: S {r[1]:.3f}, leak {r[2]:.1e}" for r in scan))
if okC:
    best = min(okC, key=lambda r: r[1]); res["C_best"] = best
    res["R3"] = scored("R3", best[1] < 0.7 * SA, f"shortest-smear C at leak <= A's: T {best[0]}, S {best[1]:.3f} = {best[1]/SA:.3f} x S_A (call < 0.7)")
else:
    res["C_best"] = None; res["R3"] = scored("R3", False, "no C duration reached A's leak")

K = design_A(0.5); LK = leak_of(K); res["R4"] = LK
say("R4", LK > 10 * LA, f"KNOWN-BAD fast-everywhere ramp (kappa 0.5): leak {LK:.2e} = {LK/LA:.0f} x A (must make noise)")

# ---------- rec 2: the last 0.017 ----------
rec = json.load(open(os.path.join(os.path.dirname(__file__), "..", "records", "results-v0p1.json")))["B4d"]
JON = d.J_formula(0.0, T_); taus = [k * (2 * np.pi / 8) / JON for k in range(9)]; phis = [r[1] for r in rec]
up, Tu = d.ramp_adiabatic(EOFF, 0.0, T_, 0.02)
ss = np.linspace(0, Tu, 200001); ee = up(ss); JJ = d.J_formula(ee, T_)
cc = np.array([d.adiabatic_singlet(e, T_)[d.S].real for e in ee[::200]]); cc = np.interp(ss, ss[::200], cc)
mask = JJ >= 10 * cc * DB
delta2 = 2 * np.trapezoid(np.where(mask, np.sqrt(JJ ** 2 + (cc * DB) ** 2) - JJ, 0.0), ss)
c0 = d.adiabatic_singlet(0.0, T_)[d.S].real
res["O1"] = delta2; res["O1_lit"] = scored("O1", 0.002 <= delta2 <= 0.008, f"second-order gradient shift over both ramps: {delta2:.5f} rad (call 0.002-0.008)")

def U2(Hd, Ho, h):
    w, V = np.linalg.eigh(np.array([[Hd, Ho], [Ho, 0.0]])); return V @ np.diag(np.exp(-1j * w * h)) @ V.conj().T
def F(tau, extra=0.0):
    joff = d.J_formula(EOFF, T_); c = d.adiabatic_singlet(EOFF, T_)[d.S].real
    Uh = U2(-joff, c * DB / 2, np.pi / (2 * DB))
    Phi = 2 * np.trapezoid(JJ, ss) + JON * tau + extra + (np.sqrt(JON ** 2 + (c0 * DB) ** 2) - JON) * tau
    psi = Uh @ np.diag([np.exp(1j * Phi), 1.0]) @ Uh @ np.array([1, 0], complex)
    return abs(psi[1]) ** 2
def implied_offset(f):
    offs = np.linspace(-0.5, 0.5, 4001)
    return min(offs, key=lambda o: max(abs(f(tau) - np.cos((p + o) / 2) ** 2) for tau, p in zip(taus, phis)))
o_F2 = implied_offset(lambda tau: F(tau, delta2)); dF2 = max(abs(F(tau, delta2) - r[2]) for tau, r in zip(taus, rec))
res["O2"] = [o_F2, dF2]; res["O2_lit"] = scored("O2", 0.130 <= o_F2 <= 0.140, f"F + second order implies {o_F2:+.4f} rad; vs runs max |dP| {dF2:.2e} (call: stays in 0.130-0.140, does not close)")

# exact 2-level dressed integration, same pulses (as v0+1's two_level, on the arctan ramps)
def two_level(tau, dt=0.002):
    dn, Td = d.ramp_adiabatic(0.0, EOFF, T_, 0.02)
    psi = np.array([1, 0], complex)
    def seg(f, T, const=False):
        nonlocal psi
        n = 1 if const else max(1, int(round(T / dt))); h = T / n
        for k in range(n):
            e = f((k + .5) * h); c = d.adiabatic_singlet(e, T_)[d.S].real
            psi = U2(-d.J_formula(e, T_), c * DB / 2, h) @ psi
    seg(lambda s: EOFF, np.pi / (2 * DB), True); seg(up, Tu); seg(lambda s: 0.0, tau, True); seg(dn, Td); seg(lambda s: EOFF, np.pi / (2 * DB), True)
    return abs(psi[1]) ** 2
p2 = [two_level(tau) for tau in taus]
o_2 = implied_offset(lambda tau: p2[taus.index(tau)]); d2 = max(abs(a - r[2]) for a, r in zip(p2, rec))
res["O3"] = [o_2, d2]; res["O3_lit"] = scored("O3", abs(o_2 - 0.146) <= 0.003, f"exact 2-level dressed run implies {o_2:+.4f} rad; vs five-level rows max |dP| {d2:.2e}")
say("O-instrument", d2 < 0.01, "2-level dressed integration tracks the five-level rows")

json.dump(res, open(os.path.join(os.path.dirname(__file__), "..", "records", "results-v0p3.json"), "w"), indent=1, default=float)
print("ALL CALLS v0+3 (instrument):", "PASS" if ok else "FAIL"); sys.exit(0 if ok else 1)
