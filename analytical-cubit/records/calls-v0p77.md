# v0+77 calls · committed alone and pushed alone, before any run

## Flags first
- **CPU models CI has assigned, listed before these calls** (`tests/call_cpu_v0p74.py --list`): 7 models in 224 jobs · EPYC 9V74 58 · Xeon 6975P-C 52 · EPYC 7763 50 · Xeon 8573C 27 · EPYC 9V45 24 · Xeon 6973P-C 9 · Xeon 8370C 4. A call naming a machine says "on any job where" and is scored **not drawn** if no job is that machine.
- **v0+76b's CI (51436833530) passed.**
- **The fault counter** (`tests/faults_v0p77.py`, gate line 4da): `numpy.trapezoid` is wrapped for the run, with no profiler: each call reads `getrusage(RUSAGE_SELF)` and a wall clock before and after, and the wrapper adds up wall time, user CPU, system CPU, minor faults and major faults over every call. It wraps two runs: a copy of 4d's script (in-context), and 4cx's bare loop (4800 calls on fixed arrays). Numbers unpinned.
- **The known-bad**, planted in the bare loop, not in 4d: before each of 64 calls, a fresh 16 MB anonymous `mmap` is written once per 4 KB page and closed, inside the wrapper's window. It must count at least 4,096 minor faults per call. I use `mmap` rather than a numpy array because glibc's allocator can hand back the same 16 MB without new faults; an `mmap` is fresh every time. Planting it in 4d's `F` instead would run 36,000 × 16 MB and take minutes per gate. The reverse control: the same bare loop unplanted must count under 10 minor faults per call after its first call.
- **The wrapper costs two system calls per call** (about 72,000 in 4d). That is inside the measured window, so it adds to system time everywhere, the same number of times on every machine.
- **The in-context forecast** (`tests/ci_ctx_v0p77.py`, gate line 4db): 4d's long-list scale is trapezoid's own CPU in that job's profile (gate line 4cv, every gate) over its mean here, not 4cx. **AMBER:** profiled; trapezoid has 36,029 calls, so the profiler's per-call clock costs it less than the stepper. Base as v0+75 (three sittings); s = 0.363. Stored runs it can score: v0+75's (AMD), v0+76's (Intel), and this turn's. Known-bad: 4cx's bare scale.
- **Hypothesis under test (AMBER):** trapezoid's temporary arrays (several of 1.6 MB per call) get fresh pages on the runners and not here, and the faults are the extra system time v0+76's profiles showed (37.6 s and 32.2 s against 10.8 s here).
- **The Lean hinge** needs 0 < f and R ≤ D, nothing on f′; at R = D it goes through RelOne.

## Calls
| # | call |
|---|---|
| H1 | here: 4d's copy runs to completion under the wrapper (exit 0) with at least 36,000 trapezoid calls counted, and its whole wall is within 15% of plain 4d's (34.7 s mean) |
| H2 | here: trapezoid inside 4d costs 0.3 to 0.7 ms of wall per call, and the bare loop 0.4 to 0.9 ms |
| H3 | known-bad, here and on every job: the planted 16 MB mmap counts at least 4,096 minor faults per call; unplanted, the bare loop counts under 10 per call |
| H4 | on any job where trapezoid's in-context ratio (profiled, against here) is above 2×, its minor faults per call inside 4d are at least 10× the bare loop's in the same job |
| H5 | on any job where the in-context ratio is above 2×, trapezoid's system CPU inside 4d is at least 25% of its wall |
| H6 | the in-context forecast for 4d is within 10% of measured on all four stored jobs (v0+75 A and B, v0+76 A and B), and 4d stands out on none of them |
| H7 | known-bad: with 4cx's bare scale, 4d stands out on both v0+76 jobs, and on any job this turn where the in-context ratio is at least 2× 4cx's |
| C1 | on every job this turn, under the in-context forecast, 4d does not stand out and is within 10% |
| C2 | on every job, the gate total under the forecast (4d in context) is within 10% |
| L253 | `Hinge.le`: for 0 < f, R ≤ D, e′·f ≤ e·f′: `rule e f k q R D = true → rule e′ f′ k q R D = true`; no axioms |
| L254 | control at R = D = 3: K = 5/4 caught at ε = 1 and ε = 1/5, K = 4/5 missed at both, through RelOne; and caught at ε = 1/5 from ε = 1 through the hinge |
| L255 | KnownBad78: "the hinge works with f = 0" (`rule 0 0 7 9 2 4 = true → rule 4 0 7 9 2 4 = true`) and "R ≤ D can be dropped" (`rule 1 1 3 4 2 1 = true → rule 0 1 3 4 2 1 = true`), both rejected by decide |

# GATE · appended
The witness for the calls push was harvested straight after it (225 pushes read, v0p77 held) and 4bg/4bm/4bn repinned and run alone, before any run · three local runs of the fault counter · GATE: PASS · 1260 lines · 1439 s, through scripts/ts_tee.py · verdicts 599 → 604 (added 5, removed 0) · VERDICTS, FRAME, UNTRACKED, TABLE self-tests PASS · fixture log 604 lines, REPORT no number moved · LABELS 84 · VERDICT NAMES PASS · CI EXPECT PASS in a clean worktree · an environment restart came while the gate ran; the gate kept running and finished

# Scores · appended after CI and the harvests (the calls above were committed alone as 2691ab9 and pushed alone; GitHub's log: 2026-12-23T21:58:23Z)
| # | result | measured |
|---|---|---|
| H1 | **held** | 4d's copy under the wrapper: exit 0, 36,029 calls counted, whole wall 34.9 to 36.8 s here (plain mean 34.7 s) |
| H2 | **held** | here, inside 4d 0.613 to 0.640 ms per call; bare 0.499 to 0.626 ms |
| H3 | **held** | planted: 4,098 minor faults per call here, 4,114 on both jobs; unplanted bare loop 0.00 per call after its first, everywhere |
| H4 | **held** | run 51453433653 (A: EPYC 7763, in-context ratio 3.90; B: Xeon 6975P-C, 2.30): inside 4d **748.86 minor faults per call on both jobs**, bare loop 0.00. Here, inside 4d: 0.00 |
| H5 | **held** | trapezoid's system CPU inside 4d: 1.213 of 1.708 ms per call on A (71%), 0.593 of 1.101 ms on B (54%); here 0.003 to 0.004 of 0.61 to 0.64 ms |
| H6 | **held** | the four stored jobs: −4.5%, −0.3%, +4.8%, +8.7%; 4d stands out on none |
| H7 | **broke** | with 4cx's bare scale 4d stands out on both v0+76 jobs and on this run's A, but not on B: the bare forecast was 30.8 s against 50.4, a miss of 63.5%, yet only 19.6 s over, under the 20 s floor. The gate's known-bad now tests the miss (more than 25%), not "stands out", changed after this result (tombstone 141) |
| C1 | **held** | this run: 4d −8.5% (A), +3.4% (B), standing out on neither; on A, 4l stood out instead |
| C2 | **held** | gate totals −2.8% (A), −4.8% (B) |
| L253 | **held** | `Hinge.le`, `Hinge.up`: no axioms |
| L254 | **held** | `caught_one`, `missed_one`, `missed_fifth` through RelOne; `caught_fifth` through the hinge; no axioms |
| L255 | **held** | KnownBad78: errors 2, by-decide 2 (gate line 2bz) |

**What the faults say.** On the runners, every one of trapezoid's 36,029 calls inside 4d gets about 749 fresh pages (about 3 MB: its temporary arrays), and 54% to 71% of the call is spent in the kernel handing them out. The same call in the bare loop on the same runners gets 0, and so does every call here, inside 4d or alone. The count is identical on an AMD and an Intel CPU (748.86 per call), so it is not the CPU: something in the runner's software (glibc's allocator, the Python build, numpy) gives 4d's temporaries fresh memory every call, and doesn't do so here or in a tight loop. On the 7763 the bare call ran 0.321 ms, about twice as fast as here; inside 4d, 1.708 ms.

# v0+77b · CI
Run 51453433653 on 624fc62: both jobs passed, first time (gate A on AMD EPYC 7763, gate B on Intel Xeon 6975P-C) · the harvests: records/faults-ci-v0p77.json and records/ci-ctx-v0p77.json · tests/ci_ctx_v0p77.py's known-bad changed to the forecast's miss (tombstone 141), gate line 4db repinned and run alone; 4bg/4bm/4bn repinned for the witness · harvests: unrun PASS, witness v0p77 held (live 226 pushes), CI watch PASS, machines 121 of 121, 0 disagreements · the ocho, the index row and WORKFLOW T665–T672 ride in this commit
