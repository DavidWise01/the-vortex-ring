# v0+85 calls · committed alone and pushed alone, before any run

## Flags first
- **CPU models CI has assigned, listed before these calls** (`tests/call_cpu_v0p74.py --list`): 7 models in 256 jobs · EPYC 9V74 66 · EPYC 7763 58 · Xeon 6975P-C 57 · EPYC 9V45 30 · Xeon 8573C 30 · Xeon 6973P-C 11 · Xeon 8370C 4. No call below names a machine.
- **A correction to v0+84 before anything runs.** v0+84 said this sandbox runs Ubuntu's Python. It doesn't: `python3` here is /usr/local/bin/python3 (3.13.18, prefix /usr/local). /usr/bin/python3 is also 3.13.18. Neither binary loads libpython (`ldd` finds none), and both import numpy 2.5.3, not CI's 2.5.5. So the difference between here and the runners is still "a Python that loads no libpython" against setup-python's, but the "Ubuntu's" part was wrong.
- **My doubt about the explanation, stated before the test.** As I understand numpy's check, before it reuses a temporary it walks the C stack and asks whether every frame between numpy and the interpreter's eval loop lies inside the Python binary or library. If it compares "same library as the interpreter's own functions", a Python built as a shared library should pass that test as well as a static one. Then the libpython split would not be the cause and H1 would break. The test decides.
- **The interpreter test** (new gate line **4dq**, tests/interp_v0p85.py) runs 4do's two programs (operator and nested, at N = 500 and 1,000, under `strace -f -c -e trace=mmap` with `MALLOC_MMAP_THRESHOLD_=4096`) under every Python it is given. For each it records, in one row: the path, version, whether `ldd` lists a libpython (and which), numpy's version, and fresh arrays per expression for both forms. In the gate it runs every Python on this machine that imports numpy. On CI a new step after the gate installs numpy into the runner's /usr/bin/python3 (`pip install --break-system-packages`, version recorded) and runs the test with both setup-python's Python and /usr/bin/python3. The step fails if the known-bad fails.
- **Every removed verdict line, beside check_clean, not inside it.** check_clean.py's verdict diff prints `unified_diff(...)[2:12]`, ten lines, which is why v0+83's H6 saw two hunks and neither retired verdict. Editing check_clean.py would move its line numbers and its source under every mutation record pinned to it (4bs's SCORE line, the KINDS carry lines, 4bw's "line 290" target). So the fix is a new script, tests/verdict_diff_v0p85.py (gate line **4dr**), that compares a log with records/verdicts.txt and prints every removed line and every added line with the counts. A new CI step runs it on the real gate log, and the post-gate kit runs it on the local log. Its known-bad removes three verdict lines far enough apart to sit in three separate hunks.
- **The Lean statements.** `scale_cancel`: for k ≥ 1 and B ≥ 1, `ceil (k*L) (k*B) = ceil L B`. `scale_le`: for B ≥ 1, `ceil (k*L) B ≤ k * ceil L B` (true for k = 0 too). Proofs go through `ceil_iff` both ways. `Nat.mul_assoc` and `Nat.mul_left_comm` rest on propext here, so the proof uses its own axiom-free reassociation. Python: both hold for L < 40 and 1 ≤ k, B < 9, 0 failures.

## Calls
| # | call |
|---|---|
| H1 | on every job: under the runner's /usr/bin/python3, the operator form maps 0.9 to 1.1 fresh arrays per expression |
| H2 | on every job, in the same step: under setup-python's Python, the operator form maps 2.9 to 3.1 |
| H3 | known-bad, on every job and here: the nested form maps at least 2.9 under every Python tried |
| H4 | on every job: the same row records `ldd` for both Pythons; setup-python's lists a libpython, /usr/bin/python3's lists none |
| H5 | here: under both /usr/local/bin/python3 and /usr/bin/python3, no libpython is listed and the operator form maps 0.9 to 1.1 |
| H6 | here: under uv's standalone CPython 3.13.14 (no libpython listed), with numpy in its own environment, the operator form maps 0.9 to 1.1 |
| V1 | known-bad, here and on every job: 4dr's self-test removes three verdict lines in three separate hunks; all three are printed, counted as "removed 3 · added 0", and check_clean's own `--verdicts-lines` output names exactly one of the three |
| V2 | here and on every job: 4dr's control, the unchanged fixture, prints "removed 0 · added 0" |
| V3 | here and on every job: the new step on the real gate log prints "removed 0 · added 0" |
| C1 | both jobs pass |
| L279 | `Ceil.scale_cancel`: for 0 < k and 0 < B, `ceil (k*L) (k*B) = ceil L B`; no axioms |
| L280 | `Ceil.scale_le`: for 0 < B, `ceil (k*L) B ≤ k * ceil L B`; no axioms |
| L281 | KnownBad86: scaling only L (`ceil (2*2) 2 = ceil 2 2`) and the upper bound as an equality (`ceil (2*1) 2 = 2 * ceil 1 2`), both rejected by decide |

# Before the gate · appended (the calls above are unchanged)
- **4dq here, `--local`, with uv's standalone CPython added** (records/interp-local-v0p85.json): /usr/local/bin/python3 (3.13.18, numpy 2.5.3, libpython none): operator **1.012**, nested 3.000 · /usr/bin/python3 (3.13.18, Ubuntu's build, numpy 2.5.3 from /usr/local/lib/python3.13/dist-packages, libpython none): operator **3.030**, nested 3.000 · uv's CPython 3.13.14 (numpy 2.5.5 in its own environment, libpython none): operator **1.020**, nested 3.000. Known-bad PASS. **H5 measured: broke** (Ubuntu's Python here loads no libpython and still makes three). **H6 measured: held.**
- **What that does to the explanation, before CI runs:** loading libpython is not what turns elision off. Ubuntu's own Python, with no libpython, doesn't elide here; the two python-build-standalone builds (/usr/local's carries its `--with-openssl=/tools/deps` signature) do. So H1 (Ubuntu's Python on the runners elides) now looks likely to break. Not edited: the calls stand as committed.
- **4dr here:** self-test PASS · check_clean's own `--verdicts-lines` on the planted log: exit 1, 2 hunks shown, 1 of the 3 removed lines named (V1 measured: held) · v0+84's gate log: removed 0 · added 0 (637 and 637).
- **Lean:** `Ceil.assoc`, `Ceil.swap`, `scale_cancel`, `scale_le` and both controls: no axioms. KnownBad86: 2 errors, both by decide.

# GATE · appended
The witness for the calls push was harvested straight after it (WITNESS: 249 pushes read, v0p85 held) and 4bg/4bm/4bn repinned and run alone, before any run · GATE: PASS, run with `env -u MALLOC_TRIM_THRESHOLD_ -u MALLOC_MMAP_THRESHOLD_` · 1355 lines · 3023 s through scripts/ts_tee.py · 4dq (13 s): /usr/local/bin/python3 operator 1.024, /usr/bin/python3 operator **2.990**, nested 3.000 under both; known-bad PASS · 4dr: self-test PASS, check_clean's own diff named 1 of the 3 · 2ch: KnownBad86 2 and 2 · verdicts 637 → 642 (added 5, removed 0) · VERDICTS, FRAME, UNTRACKED, TABLE self-tests PASS · the new verdict diff on this log: removed 0 · added 0 · fixture log 642 lines, REPORT no number moved · VERDICT NAMES PASS · CI EXPECT PASS in a clean worktree

# Scores · appended after CI and the harvests (the calls above were committed alone as 8ecb19a and pushed alone; GitHub's log: 2026-12-25T02:35:37Z)
| # | result | measured |
|---|---|---|
| H1 | **held** | the runner's /usr/bin/python3 (3.12.3, numpy 2.5.5): operator 0.988 and 1.000 |
| H2 | **held** | setup-python's Python (3.13.18, numpy 2.5.5): operator 3.026 on both jobs |
| H3 | **held** | nested 3.000 under every Python, here (three) and on both jobs (two each) |
| H4 | **held** | setup-python's lists libpython3.13.so.1.0; /usr/bin/python3's lists none, both jobs |
| H5 | **broke** | /usr/local/bin/python3 1.012 held, but Ubuntu's /usr/bin/python3 here (no libpython) made 3.030 before the gate and 2.990 in it |
| H6 | **held** | uv's standalone CPython 3.13.14: 1.020 |
| V1 | **held** | three removed, all printed, "removed 3 · added 0"; check_clean's diff: 2 hunks, 1 of 3 named, here and on both jobs |
| V2 | **held** | control: removed 0 · added 0, here and on both jobs |
| V3 | **held** | the real gate log: removed 0 · added 0 (642 and 642), here and on both jobs |
| C1 | **held** | run 51718265119 on 5cb5d7b: both jobs passed, first time |
| L279 | **held** | `Ceil.scale_cancel`: no axioms |
| L280 | **held** | `Ceil.scale_le`: no axioms |
| L281 | **held** | KnownBad86: errors 2, by-decide 2 (gate line 2ch) |

**[nobody asked] The swap that rules numpy out.** The two numpy copies here (/usr/local/lib/python3.13/site-packages and dist-packages, both 2.5.3) carry byte-identical `_multiarray_umath` binaries. Swapped between the two Pythons with PYTHONPATH: /usr/local/bin/python3 makes 0.982 with either copy; Ubuntu's /usr/bin/python3 makes 3.018 and 2.994. The interpreter build decides, not the numpy copy (not recorded by a gate line; /tmp/swap85.py, run once).
**[nobody asked] The scoreboard of explanations.** libpython loaded → no elision: 2 of 2 rows (setup-python's Python on both jobs; none against). No libpython → elision: 4 of 5 (the runners' Ubuntu 3.12 twice, /usr/local, uv's), and Ubuntu's 3.13 here is the one against. So libpython is enough to stop elision wherever it has been tried, but its absence doesn't guarantee it. Tombstone 153 kills the explanation as a cause; the correlation on the runners stays on record.

# v0+85b · CI
Run 51718265119 on 5cb5d7b: both jobs passed, first time (gate A on Intel Xeon 6975P-C, 29 min 57 s; gate B on AMD EPYC 9V45, 26 min 21 s) · the new steps ran on both: /usr/bin/python3 got numpy 2.5.5 from pip; INTERP85 known-bad PASS; VERDICT DIFF removed 0 · added 0 · the harvests: records/interp-ci-v0p85.json, records/ci-ctx-v0p77.json, records/machines.json (137 of 137 runs, then the miscommit pass: 2 miscommits, 0 disagreements) · 4db repinned and run alone, with 4bg, 4bm, 4bn, 4bo · UNRUN PASS, WITNESS LIVE 250 pushes, CI WATCH PASS (2 runs checked), MACHINES CHECK PASS
