# v0+75 calls · committed alone and pushed alone, before any run

## Flags first
- **CPU models CI has assigned, listed before these calls** (`tests/call_cpu_v0p74.py --list`): 7 models in 216 jobs · EPYC 9V74 57 · EPYC 7763 50 · Xeon 6975P-C 49 · EPYC 9V45 24 · Xeon 8573C 24 · Xeon 6973P-C 8 · Xeon 8370C 4. A call naming a machine says "on any job where" and is scored **not drawn** if no job is that machine.
- **What 4d does, read before profiling.** Three kinds of work: (a) the five-level stepper (`d.run`: a Python loop of 5×5 `eigh` calls, the same as the 4cr yardstick); (b) `two_level`: a Python loop of 2×2 `eigh` calls, nine times; (c) `implied_offset`: 4001 offsets × 9 calls of `F`, and each `F` recomputes `np.trapezoid(JJ, ss)` over 200001 points: about 36,000 passes over arrays of 1.6 MB each. (c) is large-array work, unlike anything in the yardstick. My guess (AMBER) is that the extra CPU is there.
- **The profile.** `tests/profile4d_v0p75.py` runs 4d's script in-process under cProfile with a CPU-time clock, and prints each function's own CPU, unpinned. cProfile adds overhead to every Python call, so profiled times are longer than 4d's plain times; the comparison is profiled here against profiled there. "Extra" for a function is its CPU in CI minus its CPU here × that job's simulator yardstick scale: the CPU beyond what the stepper predicts.
- **The subnormal count**, two ways: numpy's floating-point error handler set to count every numpy operation whose result underflowed (`np.seterr(under="call")`); and after the script ends, a census of every array the script's module holds, counting values that are nonzero and smaller than the smallest normal float (2.2e-308). LAPACK inside `eigh` reports to neither. Known-bad: a planted array of 1000 values of 1e-310, and one operation that underflows, must be counted.
- **My v0+74 guess was subnormals.** If both counts are 0, that guess dies.
- **The forecast's base becomes three sittings.** v0+74's two gate sittings (the failed one ran every line) and this turn's gate give three local times per gate line. The base is their mean, and a line stands out only past 20 s, past 10%, and past its own local spread (max − min) × the job's scale. The yardsticks' scales use their own means. Known-bad: 4ai's base set back to v0+73's 395 s.
- **Process note.** Last turn the gate failed because I pushed the calls and didn't harvest the witness. This turn the witness harvest and its three repins come straight after the calls push, before any run.
- **The Lean hypotheses are D < R and 0 < f′.** With f′ = 0 the rule at the smaller ε reads 0 ≤ 0 (KnownBad76).

## Calls
| # | call |
|---|---|
| H1 | here: the profile puts at least 40% of 4d's CPU in `implied_offset`'s calls of `F` (with the `np.trapezoid` inside them) |
| H2 | on every job, the extra CPU (beyond the simulator scale) is concentrated: the two functions with the most extra hold at least 80% of the positive extra |
| H3 | on every job, the function with the most extra is `F` or `np.trapezoid` (large-array work), not the stepper's `eigh` |
| H4 | here and on every job: 0 numpy operations underflow and 0 subnormal values sit in 4d's arrays; the planted 1000 × 1e-310 array is counted as 1000, and the planted underflow as at least 1 |
| H5 | the three-sitting base on run 51357030768 (v0+74's CI): 4ai stands out on neither job; with 4ai's base set back to 395 s it stands out on both |
| H6 | the three-sitting base on this turn's CI: 4ai stands out on no job, and at most 2 lines stand out on any job |
| C1 | on any job where the CPU is an EPYC 9V74, 4d stands out under the three-sitting base |
| C2 | on every job, the three-sitting forecast's gate total is within 10% |
| L247 | `MonoRev.larger_catches`: for 0 < f′, D < R and e′·f ≤ e·f′, `rule e′ f′ k q R D = true → rule e f k q R D = true`; no axioms |
| L248 | control: rel = 2, K = 3/4 is caught at ε = 1 and missed at ε = 0 (both by decide), and caught at ε = 2 through the theorem from ε = 1 (1·1 ≤ 2·1) |
| L249 | KnownBad76: "at rel = 1, ε changes the verdict" (`rule 1 1 3 4 1 1 ≠ rule 0 1 3 4 1 1`) and "f′ = 0 is fine" (`rule 0 0 3 9 11 4 = true → rule 4 4 3 9 11 4 = true`), both rejected by decide |

# GATE · appended
The witness for the calls push was harvested straight after it (219 pushes read, v0p75 held) and 4bg/4bm/4bn repinned and run alone, before any run · GATE: PASS · 1225 lines · 1377 s, through scripts/ts_tee.py · verdicts 589 → 594 (added 5, removed 0) · VERDICTS, FRAME, UNTRACKED, TABLE self-tests PASS · fixture log 594 lines, REPORT no number moved · LABELS 84 · VERDICT NAMES PASS · CI EXPECT PASS in a clean worktree · this gate is the third sitting: records/gate-times-v0p75.json was rewritten from all three after it, and gate line 4cw (which had read two sittings during the gate) repinned and run alone · an environment restart came after the gate finished; nothing was lost
