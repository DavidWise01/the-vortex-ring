# logical cubit

One logical qubit held in seven physical ones, like one cubit held in seven palms. The seven are read by
three checks, each over four qubits; the same three checks serve for bit-flips (X) and phase-flips (Z).

- `index.html` · live instrument (five windows; every count recomputed in the browser)
- `sim/cubit.py` · state-vector simulator from Pauli matrices up
- `tests/run_calls.py` · scores calls C1–C12; `tests/known_bad_gate.py` · the gate's own known-bad
- `lean/Cubit.lean` · 11 theorems by `decide`; `lean/KnownBad1.lean` · 2 false claims that must fail
- `scripts/check.sh` · the gate (`export PATH=$HOME/.elan/bin:$PATH; bash scripts/check.sh`)
- `records/` · calls before runs, scores after, results JSON · `graveyard/` · one tombstone per death

v0 2026-12-15. Frozen; new material arrives appended as v0+n.
