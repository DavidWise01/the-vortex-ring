"""The logical cubit: 7 physical qubits -> 1 logical qubit, simulated as a plain state vector.

Ground 0: a qubit is 2 complex numbers; n qubits are 2^n. Qubit q is bit q of the index.
Checks: row a of the parity table touches qubit j when bit a of (j+1) is 1.
"""
import itertools
import numpy as np

N = 7
ROWS = [[j for j in range(N) if ((j + 1) >> a) & 1] for a in range(3)]   # [[0,2,4,6],[1,2,5,6],[3,4,5,6]]

I2 = np.eye(2, dtype=complex)
X = np.array([[0, 1], [1, 0]], dtype=complex)
Z = np.array([[1, 0], [0, -1]], dtype=complex)
Y = 1j * X @ Z
H = np.array([[1, 1], [1, -1]], dtype=complex) / np.sqrt(2)
S = np.diag([1, 1j])
T = np.diag([1, np.exp(1j * np.pi / 4)])
PAULI = {"X": X, "Y": Y, "Z": Z}


def apply1(psi, U, q, n):
    """Apply a 2x2 gate U to qubit q of an n-qubit state."""
    t = psi.reshape([2] * n)                 # axis k <-> qubit n-1-k
    ax = n - 1 - q
    t = np.tensordot(U, t, axes=([1], [ax]))
    t = np.moveaxis(t, 0, ax)
    return t.reshape(-1)


def cnot(psi, c, t, n):
    idx = np.arange(1 << n)
    src = np.where((idx >> c) & 1, idx ^ (1 << t), idx)
    return psi[src]


def pauli_string(psi, kind, qubits, n):
    for q in qubits:
        psi = apply1(psi, PAULI[kind], q, n)
    return psi


def stabilizers():
    return [("X", r) for r in ROWS] + [("Z", r) for r in ROWS]


def project_code(psi, n=N):
    """Project onto the code space: product of (1+g)/2 over the 6 checks."""
    for kind, r in stabilizers():
        psi = 0.5 * (psi + pauli_string(psi, kind, r, n))
    return psi


def zero_bar():
    psi = np.zeros(1 << N, complex); psi[0] = 1
    psi = project_code(psi)
    return psi / np.linalg.norm(psi)


def logical_basis():
    z = zero_bar()
    o = pauli_string(z, "X", range(N), N)     # X-bar = X on all 7
    return z, o


def encode_circuit(a, b):
    """a|0>+b|1> on qubit 2, then fan out. Logical X rep {2,4,5}; pivots 0,1,3 each sit in one row only."""
    psi = np.zeros(1 << N, complex); psi[0] = a; psi[1 << 2] = b
    psi = cnot(psi, 2, 4, N); psi = cnot(psi, 2, 5, N)
    for p in (0, 1, 3):
        psi = apply1(psi, H, p, N)
    for p, row in ((0, ROWS[0]), (1, ROWS[1]), (3, ROWS[2])):
        for t in row:
            if t != p:
                psi = cnot(psi, p, t, N)
    return psi


def lookup(s3):
    """syndrome bits (b0,b1,b2) -> qubit to fix, or None. Column of qubit j is j+1."""
    v = s3[0] | (s3[1] << 1) | (s3[2] << 2)
    return None if v == 0 else v - 1


def measure_checks_branches(psi):
    """Measure all 6 checks with ONE ancilla (qubit 7), reset between checks.
    Returns every branch: list of (probability, syndrome tuple, post-measurement data state)."""
    n = N + 1
    full = np.kron(np.array([1, 0], complex), psi)   # ancilla = top bit 7, starts |0>
    branches = [(1.0, (), full)]
    for kind, r in stabilizers():
        nxt = []
        for p, syn, st in branches:
            if kind == "Z":
                for q in r: st = cnot(st, q, 7, n)
            else:
                st = apply1(st, H, 7, n)
                for q in r: st = cnot(st, 7, q, n)
                st = apply1(st, H, 7, n)
            for outcome in (0, 1):
                mask = ((np.arange(1 << n) >> 7) & 1) == outcome
                part = np.where(mask, st, 0)
                pr = np.vdot(part, part).real
                if pr < 1e-14: continue
                part = part / np.sqrt(pr)
                if outcome: part = apply1(part, X, 7, n)          # reset ancilla to |0>
                nxt.append((p * pr, syn + (outcome,), part))
        branches = nxt
    out = []
    for p, syn, st in branches:
        data = st.reshape(2, -1)[0]                               # ancilla is |0> now
        out.append((p, syn, data))
    return out


def correct(data, syn, table=lookup):
    sx, sz = syn[:3], syn[3:]
    qz = table(sx)      # X-checks flag Z errors
    qx = table(sz)      # Z-checks flag X errors
    if qx is not None: data = apply1(data, X, qx, N)
    if qz is not None: data = apply1(data, Z, qz, N)
    return data


def fid(a, b):
    return abs(np.vdot(a, b)) ** 2 / (np.vdot(a, a).real * np.vdot(b, b).real)


def random_logical(rng):
    v = rng.normal(size=2) + 1j * rng.normal(size=2); v /= np.linalg.norm(v)
    z, o = logical_basis()
    return v, v[0] * z + v[1] * o


def random_unitary(rng):
    m = rng.normal(size=(2, 2)) + 1j * rng.normal(size=(2, 2))
    q, r = np.linalg.qr(m)
    return q * (np.diag(r) / abs(np.diag(r)))


# ---------- classical side (bit-flip channel), exact enumeration ----------
def syndrome_bits(e):
    return tuple(sum((e >> q) & 1 for q in r) & 1 for r in ROWS)


def residual(e, table=lookup):
    q = table(syndrome_bits(e))
    return e if q is None else e ^ (1 << q)


def fails(e, table=lookup):
    r = residual(e, table)
    return bin(r).count("1") & 1 == 1          # zero-syndrome odd-weight word = logical flip


def failure_counts(table=lookup):
    A = [0] * (N + 1)
    for e in range(1 << N):
        if fails(e, table): A[bin(e).count("1")] += 1
    return A


def poly(A, p):
    return sum(a * p ** k * (1 - p) ** (N - k) for k, a in enumerate(A))


def bisect(f, lo, hi, it=200):
    for _ in range(it):
        mid = 0.5 * (lo + hi)
        if f(lo) * f(mid) <= 0: hi = mid
        else: lo = mid
    return 0.5 * (lo + hi)


def depolarising_pl(p):
    """Exact over all 4^7 patterns; each qubit: I (1-p), X/Y/Z (p/3). Fail if X part or Z part fails."""
    tot = 0.0
    for pat in itertools.product(range(4), repeat=N):      # 0=I 1=X 2=Y 3=Z
        ex = sum(1 << q for q, k in enumerate(pat) if k in (1, 2))
        ez = sum(1 << q for q, k in enumerate(pat) if k in (2, 3))
        w = sum(1 for k in pat if k)
        if fails(ex) or fails(ez):
            tot += (p / 3) ** w * (1 - p) ** (N - w)
    return tot


def logical_op(psi_coeffs, U):
    z, o = logical_basis()
    v = U @ psi_coeffs
    return v[0] * z + v[1] * o
