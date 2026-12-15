"""Analytical cubit: two electrons in a double quantum dot (CccC), 4 states = 3 + 1.
Ground 0: a spin-1/2 is 2 complex numbers; two of them are 4. hbar = 1.
Basis order: |uu>, |ud>, |du>, |dd>  (left electron first)."""
import numpy as np

sx = np.array([[0, 1], [1, 0]], complex) / 2
sy = np.array([[0, -1j], [1j, 0]], complex) / 2
sz = np.array([[1, 0], [0, -1]], complex) / 2
I2 = np.eye(2)
L = lambda s: np.kron(s, I2)          # acts on the left electron
R = lambda s: np.kron(I2, s)          # acts on the right electron
S1S2 = sum(L(s) @ R(s) for s in (sx, sy, sz)).real
SZT = (L(sz) + R(sz)).real            # total spin along the field
SZD = (L(sz) - R(sz)).real            # left minus right (gradient)
SWAP = np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, 1, 0, 0], [0, 0, 0, 1]], float)

r2 = np.sqrt(2)
TP = np.array([1, 0, 0, 0.]); TM = np.array([0, 0, 0, 1.])
T0 = np.array([0, 1, 1, 0.]) / r2; SG = np.array([0, 1, -1, 0.]) / r2
NAMES = {"r (T+)": TP, "g (T0)": T0, "b (T-)": TM, "singleton (S)": SG}


def ham(J, B, dB):
    """dB = B_left - B_right (Zeeman difference), so it enters as (dB/2)(S1z - S2z)."""
    return J * S1S2 + B * SZT + 0.5 * dB * SZD


def levels_formula(J, B):
    return sorted([J / 4 + B, J / 4, J / 4 - B, -3 * J / 4])


def st0_levels(J, dB):
    h = 0.5 * np.hypot(J, dB)
    return (-J / 4 - h, -J / 4 + h)


def p_s_to_t0(J, dB, t):
    w = np.hypot(J, dB)
    return 0.0 if w == 0 else (dB ** 2 / w ** 2) * np.sin(0.5 * w * t) ** 2


def evolve(H, psi, t):
    w, V = np.linalg.eigh(H)
    return V @ (np.exp(-1j * w * t) * (V.conj().T @ psi))


def coherence_uniform_noise(a, b, sigma, t, nodes=60):
    """|<avg over B~N(0,sigma) of the relative phase between states a and b>| after time t, J=0."""
    x, w = np.polynomial.hermite_e.hermegauss(nodes)
    w = w / w.sum()
    ma, mb = a @ SZT @ a, b @ SZT @ b
    return abs(np.sum(w * np.exp(-1j * (ma - mb) * sigma * x * t)))


def coherence_gradient_noise(sigma, t, nodes=60):
    """S-T0 coherence under jittering dB with J=0: phase between the |ud>,|du> eigenstates."""
    x, w = np.polynomial.hermite_e.hermegauss(nodes)
    w = w / w.sum()
    return abs(np.sum(w * np.exp(-1j * sigma * x * t)))   # ud and du differ by dB in energy


# ---- the dot's colour: particle in a sphere + Coulomb (Brus), CdSe ----
HB2_2M0 = 0.0380998       # eV nm^2  (hbar^2 / 2 m0)
KE2 = 1.439964            # eV nm    (e^2 / 4 pi eps0)
CDSE = dict(Eg=1.74, me=0.13, mh=0.45, eps=10.6)
HC = 1239.842             # eV nm


def brus_radius(lam_nm, Eg, me, mh, eps, confine=True):
    """Solve E(R) = Eg + a/R^2 - b/R for R. Returns radius in nm, or None if no positive root."""
    E = HC / lam_nm
    a = HB2_2M0 * np.pi ** 2 * (1 / me + 1 / mh) if confine else 0.0
    b = 1.786 * KE2 / eps
    c = Eg - E
    if a == 0:
        x = c / b                          # E = Eg - b x  ->  x = (Eg-E)/b
        return 1 / x if x > 0 else None
    disc = b * b - 4 * a * c
    if disc < 0: return None
    x = (b + np.sqrt(disc)) / (2 * a)
    return 1 / x if x > 0 else None
