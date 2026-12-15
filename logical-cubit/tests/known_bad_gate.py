"""Known-bad for the C2 path itself: feed the full ancilla-measure-correct loop a broken lookup
(qubit 2 and 5 swapped). The same fidelity test that passes C2 must now report failure.
Exit 0 means the instrument made noise, as it must."""
import os, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "sim"))
import cubit as c

def broken(s3):
    q = c.lookup(s3)
    return {2: 5, 5: 2}.get(q, q)

rng = np.random.default_rng(7)
v, psi = c.random_logical(rng)
worst = 1.0
for q in range(7):
    for k in "XYZ":
        for p, syn, d in c.measure_checks_branches(c.apply1(psi, c.PAULI[k], q, 7)):
            worst = min(worst, c.fid(c.correct(d, syn, broken), psi))
good = worst < 0.5
print(f"known-bad gate (C2 path with lookup 2<->5 swapped): min fidelity {worst:.4f} -> {'NOISE, as required' if good else 'SILENT: the C2 test cannot see a broken decoder'}")
sys.exit(0 if good else 1)
