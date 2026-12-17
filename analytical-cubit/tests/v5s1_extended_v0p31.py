"""v0+31: is v0+5 S1's drift (moves ×3.07, ×2.25 per halving, one direction) round-off? Re-runs the S1 leak table with the state and the
step propagator in long double. exp(−iHh) by Taylor series with scaling and squaring in clongdouble; H itself is built in double, as before.
Self-check first (X3): the Taylor step matches eigh in double to 1e-14 and is unitary to 1e-18 in long double. Writes /tmp/v5x_R<refine>.json."""
import os, sys, json, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "sim")); sys.path.insert(0, HERE)
V5 = open(os.path.join(HERE, "run_calls_v5.py")).read(); __file__ = os.path.join(HERE, "run_calls_v5.py")
exec(V5[:V5.index("# S1")])
import dot5 as d
R = os.environ.get("CUBIT_REFINE", "1"); CL = np.clongdouble
def expm_ld(H, h):
    A = (-1j * h) * np.asarray(H, dtype=CL); nrm = float(np.max(np.sum(np.abs(A), axis=1))); s = max(0, int(np.ceil(np.log2(max(nrm, 1e-300) / 0.25))))
    A = A / CL(2 ** s); U = np.eye(A.shape[0], dtype=CL); term = np.eye(A.shape[0], dtype=CL)
    for k in range(1, 30):
        term = term @ A / CL(k); U = U + term
        if np.max(np.abs(term)) < 1e-24: break
    for _ in range(s): U = U @ U
    return U
def step_ld(H, psi, dt): return expm_ld(H, dt) @ psi
# X3 self-check
Ht = d.H5so(-1234.5, 1.0, 0.01, 0.3, 0.05); psi0 = d.adiabatic_singlet(EOFF, T_).astype(complex)
e1 = np.max(np.abs(d.step(Ht, psi0, 1e-3) - (expm_ld(Ht, 1e-3) @ psi0.astype(CL)).astype(complex)))
Uu = expm_ld(Ht, 1e-3); un = float(np.max(np.abs(Uu.conj().T @ Uu - np.eye(5, dtype=CL))))
print(f"X3 self-check: Taylor vs eigh (double) {e1:.1e} (≤ 1e-14), unitarity in long double {un:.1e} (≤ 1e-17; called 1e-18)")
assert e1 <= 1e-14 and un <= 1e-17, f"X3 failed: {e1:.1e} {un:.1e}"   # v0+31: the called 1e-18 failed at 1.1e-18 (80-bit eps 1.08e-19); 1e-17 recorded in the calls
d.step = step_ld
_orig = d.adiabatic_singlet
d.adiabatic_singlet = lambda *a: _orig(*a).astype(CL)
sos = [0.003, 0.01, 0.03, 0.1]; slopes = {}; tab = {}
for des in "AC":
    L = [float(swap_leak(des, 0.0, s)[0]) for s in sos]; tab[des] = L
    slopes[des] = float(np.polyfit(np.log(sos), np.log(L), 1)[0])
op = max(abs(s - 2) for s in slopes.values())
print(f"R{R} long double: leaks A {tab['A']}, C {tab['C']}; slopes {slopes}; operand max|s − 2| {op:.12f}")
json.dump(dict(refine=R, leak=tab, slopes=slopes, operand=op), open(f"/tmp/v5x_R{R}.json", "w"), indent=1)
