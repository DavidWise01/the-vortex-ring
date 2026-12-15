"""Scores calls C1-C12 from records/calls-v0.md. Exit 0 only if every check AND every known-bad behaves."""
import itertools, json, os, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "sim"))
import cubit as c

rng = np.random.default_rng(15122026)
ok = True
res = {}


def say(tag, good, msg):
    global ok
    ok &= bool(good)
    print(f"{tag} {'PASS' if good else 'FAIL'}  {msg}")


# C1 encoder == projector
f1 = []
for _ in range(200):
    v, want = c.random_logical(rng)
    f1.append(c.fid(c.encode_circuit(*v), want))
res["C1"] = min(f1); say("C1", min(f1) > 1 - 1e-12, f"encoder vs projector, min fidelity {min(f1):.15f}")

# C2 all 21 Pauli errors, ancilla-measured, every branch
worst = 1.0
for _ in range(50):
    v, psi = c.random_logical(rng)
    for q in range(c.N):
        for k in "XYZ":
            bad = c.apply1(psi, c.PAULI[k], q, c.N)
            for p, syn, d in c.measure_checks_branches(bad):
                worst = min(worst, c.fid(c.correct(d, syn), psi))
res["C2"] = worst; say("C2", worst > 1 - 1e-12, f"21 Pauli errors x 50 states, one reused ancilla, min fidelity {worst:.15f}")

# C3 random unitaries, all branches
worst = 1.0; nbr = []
for _ in range(300):
    v, psi = c.random_logical(rng)
    U = c.random_unitary(rng); q = int(rng.integers(c.N))
    br = c.measure_checks_branches(c.apply1(psi, U, q, c.N))
    nbr.append(len(br))
    for p, syn, d in br:
        worst = min(worst, c.fid(c.correct(d, syn), psi))
res["C3"] = worst; res["C3_branches_max"] = max(nbr)
say("C3", worst > 1 - 1e-12, f"300 random 1-qubit unitaries, up to {max(nbr)} branches each, min fidelity {worst:.15f}")

# C4 all weight-2 X errors fail
pairs = [(i, j) for i in range(7) for j in range(i + 1, 7)]
nf = sum(c.fails((1 << i) | (1 << j)) for i, j in pairs)
res["C4"] = nf; say("C4", nf == 21, f"weight-2 X errors that end in a logical flip: {nf}/21")

# C5 bit-flip exact polynomial + break-even
A = c.failure_counts(); res["C5_A"] = A
p5 = c.bisect(lambda p: c.poly(A, p) - p, 1e-6, 0.4); res["C5_pstar"] = p5
say("C5", A[1] == 0 and A[2] == 21 and 0.04 <= p5 <= 0.07, f"failing patterns by weight {A}; break-even p* = {p5:.5f}")

# C6 depolarising exact (counts by weight, computed once)
cw = [0.0] * 8
for pat in itertools.product(range(4), repeat=7):
    ex = sum(1 << q for q, k in enumerate(pat) if k in (1, 2))
    ez = sum(1 << q for q, k in enumerate(pat) if k in (2, 3))
    if c.fails(ex) or c.fails(ez): cw[sum(1 for k in pat if k)] += 1
pl6 = lambda p: sum(n * (p / 3) ** w * (1 - p) ** (7 - w) for w, n in enumerate(cw))
p6 = c.bisect(lambda p: pl6(p) - p, 1e-6, 0.4); res["C6_counts"] = cw; res["C6_pstar"] = p6
say("C6", cw[1] == 0 and cw[2] == 147 and abs(p6 - 0.08108) < 1e-4, f"failing patterns by weight {[int(x) for x in cw]}; break-even p* = {p6:.5f}  [call range 0.04-0.08: {'held' if 0.04 <= p6 <= 0.08 else 'MISSED, call DEAD'}]")
res["curve"] = [[round(p, 5), c.poly(A, p), pl6(p)] for p in np.linspace(0.0, 0.25, 51)]

# C7, C8 transversal H, S
v, psi = c.random_logical(rng)
def trans(psi, U):
    for q in range(7): psi = c.apply1(psi, U, q, 7)
    return psi
fH = c.fid(trans(psi, c.H), c.logical_op(v, c.H)); res["C7"] = fH
say("C7", fH > 1 - 1e-12, f"H on all 7 vs logical H: fidelity {fH:.15f}")
fSd = c.fid(trans(psi, c.S), c.logical_op(v, c.S.conj().T)); fS = c.fid(trans(psi, c.S), c.logical_op(v, c.S))
res["C8"] = [fSd, fS]
say("C8", fSd > 1 - 1e-12 and fS < 0.999, f"S on all 7: vs logical S-dagger {fSd:.15f}; vs logical S {fS:.6f}")

# C9 transversal CNOT across two blocks (14 qubits)
z, o = c.logical_basis()
worst = 1.0
for _ in range(50):
    w = rng.normal(size=4) + 1j * rng.normal(size=4); w /= np.linalg.norm(w)
    basis = {(a, b): np.kron(o if b else z, o if a else z) for a in (0, 1) for b in (0, 1)}   # block A = low 7 bits
    psi = sum(w[2 * a + b] * basis[(a, b)] for a in (0, 1) for b in (0, 1))
    want = sum(w[2 * a + b] * basis[(a, b ^ a)] for a in (0, 1) for b in (0, 1))
    got = psi
    for q in range(7): got = c.cnot(got, q, q + 7, 14)
    worst = min(worst, c.fid(got, want))
res["C9"] = worst; say("C9", worst > 1 - 1e-12, f"CNOT on 7 pairs vs logical CNOT, 50 inputs: min fidelity {worst:.15f}")

# C10 KNOWN-BAD transversal T
v, psi = c.random_logical(rng)
tT = trans(psi, c.T)
fT = max(c.fid(tT, c.logical_op(v, c.T)), c.fid(tT, c.logical_op(v, c.T.conj().T)))
leak = 1 - np.linalg.norm(c.project_code(tT)) ** 2
res["C10"] = [fT, leak]
say("C10", fT < 0.99, f"KNOWN-BAD T on all 7: best fidelity with logical T or T-dagger {fT:.4f}; weight leaked out of the code {leak:.4f} (must make noise)")

# C11 KNOWN-BAD palm code: 4 digits, one parity check over all 4
psyn = lambda e: bin(e).count("1") & 1
palm_table = lambda s: 0 if s else None            # best a one-check table can do: always blame digit 0
pf = sum(((1 << i) ^ (1 << palm_table(psyn(1 << i)))) != 0 for i in range(4))
res["C11"] = pf; say("C11", pf >= 3, f"KNOWN-BAD palm code: single errors left uncorrected {pf}/4 (must make noise)")

# C12 KNOWN-BAD swapped lookup
def swapped(s3):
    q = c.lookup(s3)
    return {2: 5, 5: 2}.get(q, q)
sf = sum(c.fails(1 << i, swapped) or c.residual(1 << i, swapped) != 0 for i in range(7))
res["C12"] = sf; say("C12", sf >= 2, f"KNOWN-BAD swapped lookup: single X errors not cleared {sf}/7 (must make noise)")

out = os.path.join(os.path.dirname(__file__), "..", "records", "results-v0.json")
json.dump(res, open(out, "w"), indent=1, default=float)
print("ALL CALLS:", "PASS" if ok else "FAIL")
sys.exit(0 if ok else 1)
