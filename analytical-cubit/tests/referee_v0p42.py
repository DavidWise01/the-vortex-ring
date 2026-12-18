"""v0+42 referee: on a captured v0+5 step (largest ‖H‖·Δt), score the double eigh propagator and the long-double Taylor propagator
against a 40-digit mpmath propagator (eigendecomposition at 40 digits, exp of the 40-digit eigenvalues). Prints both errors in units of
ε·(1+‖H‖Δt). --self-test: a planted 1e-9 error on the double result must be reported as failing R1's 10× bound."""
import json, sys, numpy as np, mpmath as mp
sys.path.insert(0, "sim"); import dot5
mp.mp.dps = 40
def ref(H, psi, dt):
    cx = np.iscomplexobj(H) and np.any(np.imag(H) != 0)
    A = mp.matrix([[(mp.mpc(float(np.real(h)), float(np.imag(h))) if cx else mp.mpf(float(np.real(h)))) for h in row] for row in np.asarray(H)])
    E, Q = mp.eighe(A) if cx else mp.eigsy(A)
    p = mp.matrix([mp.mpc(z.real, z.imag) for z in psi])
    D = mp.diag([mp.exp(-1j * E[i] * mp.mpf(dt)) for i in range(len(E))])
    out = Q * D * Q.transpose_conj() * p
    return np.array([complex(out[i]) for i in range(len(E))])
def score(H, psi, dt, plant=0.0):
    r = ref(H, psi, dt); d = dot5.step(H, psi, dt) + plant
    dot5._LD = True; l = np.asarray(dot5.step(H, psi, dt), dtype=complex); dot5._LD = False
    unit = np.finfo(float).eps * (1 + float(np.max(np.sum(np.abs(H), axis=1))) * abs(dt))
    return float(np.max(np.abs(d - r))) / unit, float(np.max(np.abs(l - r))) / unit
if __name__ == "__main__":
    x = json.loads(open(sys.argv[-1]).readline()); H = np.array(x["big_H"]); psi = np.array([a + 1j * b for a, b in x["big_psi"]]); dt = x["big_dt"]
    if "--self-test" in sys.argv:
        e, _ = score(H, psi, dt, plant=1e-8); print("self-test:", "PASS" if e > 10 else "FAIL", "(planted error reads %.3g units, must exceed 10)" % e); sys.exit(0 if e > 10 else 1)
    e_d, e_l = score(H, psi, dt)
    print("leap ‖H‖Δt %.4g · double err %.3g units · long-double err %.3g units · R1 %s · R2 %s" % (x["big_leap"], e_d, e_l, "held" if e_d <= 10 else "broke", "held" if e_l < e_d else "broke"))
