# Calls · logical cubit · v0 · 2026-12-15

Written BEFORE any run. Scored afterwards: LIT (held), AMBER (held but loose or partly), DEAD (failed).
The code: 7 physical qubits carry 1 logical qubit (the 7-palm cubit). Its checks are the 3 rows of the
7-column parity table whose column j is the number j+1 written in binary. The same 3 rows serve as
X-checks and as Z-checks.

| id | call | how it is scored |
|----|------|------------------|
| C1 | The encoding circuit (3 Hadamards, 9+2 CNOTs) gives the same state as projecting onto the code, for random logical inputs | fidelity ≥ 1 − 1e-12 on 200 random inputs |
| C2 | All 21 single-qubit Pauli errors (7 qubits × X, Y, Z) are fully undone by: measure 6 checks with ONE reused ancilla, look up, correct | fidelity ≥ 1 − 1e-12, every error, every one of 50 random logical states |
| C3 | Any single-qubit error, not just Paulis (random unitaries), is fully undone, on EVERY measurement branch, not a sample | min fidelity over all branches ≥ 1 − 1e-12, 300 random unitaries |
| C4 | Every 2-qubit X error (21 pairs) defeats the lookup: it leaves a logical flip, never a fix | 21 / 21 fail |
| C5 | Bit-flip noise only (each qubit flips with prob p): exact failure polynomial starts 21 p². The break-even p\* (where 1 logical is as bad as 1 bare qubit) lies in [0.04, 0.07] | exact enumeration of all 128 patterns |
| C6 | Depolarising noise (X, Y, Z each p/3): break-even p\* in [0.04, 0.08] | exact enumeration of all 16,384 patterns |
| C7 | Hadamard on all 7 = logical Hadamard | fidelity ≥ 1 − 1e-12 |
| C8 | S on all 7 = logical S-DAGGER, not logical S (my bet on the twist) | fidelity with S̄†ψ ≥ 1 − 1e-12, and with S̄ψ visibly < 1 |
| C9 | CNOT on all 7 pairs of two blocks (14 qubits) = logical CNOT | fidelity ≥ 1 − 1e-12 on 50 random two-logical inputs |
| C10 | KNOWN-BAD: T on all 7 is NOT logical T | fidelity < 0.99 on a random input (must make noise) |
| C11 | KNOWN-BAD: a 4-digit "palm" code (one parity check) cannot fix a single error | fails on ≥ 3 of 4 single X errors |
| C12 | KNOWN-BAD: swap two lookup entries and single errors start failing | ≥ 2 of 7 single X errors fail |
| L1 | Lean: the 3 rows are mutually orthogonal mod 2, so X-checks and Z-checks commute | `decide`, axioms propext/Quot.sound at most |
| L2 | Lean: the lookup decodes every one of the 7 single errors back to its own qubit, and every 2-qubit error ends in an odd-weight codeword (a logical flip) | `decide` |
| L3 | Lean known-bad: 2 false claims (palm decodes all singles; some pair is fixed) are each rejected | exactly 2 errors |

## Scores (after the runs, appended)

| id | score | measured |
|----|-------|----------|
| C1 | LIT | min fidelity 1.000000000000000 over 200 inputs |
| C2 | LIT | min fidelity 1.000000000000000, 21 errors × 50 states, one reused ancilla |
| C3 | LIT | min 0.999999999999999 over every branch (up to 4 per error) of 300 random unitaries |
| C4 | LIT | 21 / 21 two-qubit X errors end in a logical flip |
| C5 | LIT | failing patterns by weight [0,0,21,7,28,0,7,1] (exactly 64 of 128); p\* = 0.06460, inside [0.04, 0.07] |
| C6 | **DEAD** | p\* = 0.08108, just past the 0.08 edge. Leading count 147 (p/3)² = 16.3 p², milder than the 2·21·(2/3)² ≈ 18.7 p² I reasoned from, because a Y error counts once, not twice |
| C7 | LIT | 1.000000000000000 |
| C8 | LIT | S on all 7 = logical S-dagger (1.000000000000000); vs logical S only 0.342960 |
| C9 | LIT | 1.000000000000000 over 50 two-logical inputs, 14 qubits |
| C10 | LIT (made noise) | best 0.5625; 0.4375 of the weight leaves the code |
| C11 | LIT (made noise) | palm leaves 3 / 4 single errors in place |
| C12 | LIT (made noise) | swapped lookup leaves 2 / 7 single errors in place; gate check 5 shows the full C2 path drops to fidelity 0 |
| L1 | LIT | `rows_orthogonal`, `logical_commutes`, `logical_anticommutes` by decide |
| L2 | LIT | `decodes_every_single`, `single_cleared`, `every_pair_flips`, `every_pair_is_logical` |
| L3 | LIT | KnownBad1: 2 errors, both `decide` proving the claim false |

Tally: 14 LIT, 0 AMBER, 1 DEAD.
