# analytical cubit

`1x1x{[(CccC)]}x1x1 = {{r,g,b,singleton}}`, read as two electrons in a double quantum dot. The one-state
slots (`1`) change nothing. `CccC` is dot · electron · electron · dot. Their 4 spin states split 3 + 1: r, g, b
are the triplet T+, T0, T−, and the singleton is the singlet S, the one state a uniform magnetic field cannot see.
Everything here has a closed form, checked against brute numerics.

- `index.html` · live instrument (five windows; the closed forms are recomputed and integrated in the browser)
- `sim/dot.py` · the model · `tests/run_calls.py` · scores A1–A8 (2 known-bads)
- `lean/Dot.lean` · 11 theorems by `decide` · `lean/KnownBad1.lean` · 2 false claims that must fail
- `scripts/check.sh` · the gate · `records/` · calls and scores · `graveyard/` · tombstones

v0 2026-12-15. Frozen; new material is appended as v0+n.
