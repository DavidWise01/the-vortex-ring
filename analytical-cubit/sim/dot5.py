"""v0+1 · five levels, four around one. Basis order:
0 r = T+ (uu, one per dot) · 1 g = T0 · 2 b = T- · 3 centre = S(1,1), the singleton · 4 black/white = S(0,2).
hbar = 1. The singlet pair is coupled by tunnelling sqrt(2) t; S(0,2) sits at energy -eps.
The field difference dB couples S(1,1) and T0 with element dB/2 (B_left - B_right = dB)."""
import numpy as np

R, G, B, S, BW = range(5)


def H5(eps, t, dB, Bz=0.0):
    H = np.zeros((5, 5))
    H[R, R], H[B, B] = Bz, -Bz
    H[S, BW] = H[BW, S] = np.sqrt(2) * t
    H[BW, BW] = -eps
    H[S, G] = H[G, S] = dB / 2
    return H


def J_formula(eps, t):
    return eps / 2 + np.sqrt(eps ** 2 / 4 + 2 * t ** 2)


def step(H, psi, dt):
    if _LD: return _step_ld(H, psi, dt)                     # v0+32: CUBIT_LD=1 only (default off: this line does nothing)
    w, V = np.linalg.eigh(H)
    return V @ (np.exp(-1j * w * dt) * (V.conj().T @ psi))


# v0+32: the long-double propagator from v0+31 (tests/v5s1_extended_v0p31.py), behind CUBIT_LD=1. The state stays in clongdouble
# from the first step on; H is still built in double. Used only to split step error from round-off; never by the gate.
_LD = __import__("os").environ.get("CUBIT_LD", "0") == "1"
def _step_ld(H, psi, dt):
    CL = np.clongdouble; A = (-1j * dt) * np.asarray(H, dtype=CL)
    nrm = float(np.max(np.sum(np.abs(A), axis=1))); s = max(0, int(np.ceil(np.log2(max(nrm, 1e-300) / 0.25))))
    A = A / CL(2 ** s); U = np.eye(A.shape[0], dtype=CL); term = np.eye(A.shape[0], dtype=CL)
    for k in range(1, 30):
        term = term @ A / CL(k); U = U + term
        if np.max(np.abs(term)) < 1e-24: break
    for _ in range(s): U = U @ U
    return U @ np.asarray(psi, dtype=CL)
if _LD:   # records written under CUBIT_LD hold numpy long doubles; let json write them as floats (CUBIT_LD runs never touch the repo)
    import json as _json
    _d0 = _json.JSONEncoder.default
    def _d(self, o):
        if isinstance(o, (np.floating, np.complexfloating)): return float(o.real) if isinstance(o, np.complexfloating) else float(o)
        if isinstance(o, np.ndarray): return o.astype(complex if np.iscomplexobj(o) else float).tolist()
        return _d0(self, o)
    _json.JSONEncoder.default = _d


def ramp(e0, e1, tr):
    """cosine ramp from e0 to e1 over 6*tr, landing EXACTLY on both ends with zero slope.
    (v0+1 first run used a tanh that stopped ~1 short of e1 and then jumped: see graveyard/002.)"""
    T = 6 * tr
    return (lambda s: e0 + (e1 - e0) * 0.5 * (1 - np.cos(np.pi * np.clip(s, 0, T) / T))), T


def run(segments, psi, dt):
    """segments: list of (eps_of_s, duration, t, dB). Piecewise-constant steps of size dt."""
    dt = dt / float(__import__("os").environ.get("CUBIT_REFINE", "1"))   # v0+24: the re-score switch; default 1 changes nothing
    for f, T, t, dB in segments:
        n = 1 if getattr(f, "const", False) else max(1, int(round(T / dt)))
        h = T / n
        for k in range(n):
            psi = step(H5(f((k + 0.5) * h), t, dB), psi, h)
    return psi


def adiabatic_singlet(eps, t):
    """the lower singlet eigenvector at this eps (what S(1,1) becomes, dressed)"""
    w, V = np.linalg.eigh(np.array([[0, np.sqrt(2) * t], [np.sqrt(2) * t, -eps]]))
    v = np.zeros(5, complex); v[S], v[BW] = V[0, 0], V[1, 0]
    if v[S].real < 0: v = -v
    return v


def ramp_adiabatic(e0, e1, t, kappa):
    """constant-adiabaticity ramp: d eps/ds = kappa (eps^2 + 8 t^2). Fast where the singlet gap is wide,
    slow where it is narrow. Returns eps(s) and the duration."""
    a = np.sqrt(8) * t
    u0, u1 = np.arctan(e0 / a), np.arctan(e1 / a)
    T = abs(u1 - u0) / (kappa * a)
    return (lambda s: a * np.tan(u0 + (u1 - u0) * np.clip(s, 0, T) / T)), T


# ---- v0+5 · 2026-12-15 · appended: spin-orbit (spin-flip tunnelling) and a uniform field ----
def H5so(eps, t, dB, Bz, so):
    """H5 plus spin-flip tunnelling so: S(0,2) <-> r (T+) and S(0,2) <-> b (T-). Uniform field Bz on r and b."""
    H = H5(eps, t, dB, Bz)
    H[R, BW] = H[BW, R] = so
    H[B, BW] = H[BW, B] = so
    return H


def run_H(Hf, segments, psi, dt):
    """like run(), but with a Hamiltonian factory Hf(eps, t, dB)"""
    dt = dt / float(__import__("os").environ.get("CUBIT_REFINE", "1"))   # v0+24
    for f, T, t, dB in segments:
        n = 1 if getattr(f, "const", False) else max(1, int(round(T / dt)))
        h = T / n
        for k in range(n):
            psi = step(Hf(f((k + 0.5) * h), t, dB), psi, h)
    return psi
