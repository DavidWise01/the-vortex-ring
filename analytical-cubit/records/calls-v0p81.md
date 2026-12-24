# v0+81 calls · committed alone and pushed alone, before any run

## Flags first
- **CPU models CI has assigned, listed before these calls** (`tests/call_cpu_v0p74.py --list`): 7 models in 240 jobs · EPYC 9V74 62 · Xeon 6975P-C 54 · EPYC 7763 53 · Xeon 8573C 30 · EPYC 9V45 28 · Xeon 6973P-C 9 · Xeon 8370C 4. No call below names a machine.
- **This sandbox moved again** during the pause: it now reports "Intel(R) Xeon(R) Processor @ 2.60GHz" (v0+80's passing gate ran on "@ 2.10GHz"). It still sets `MALLOC_TRIM_THRESHOLD_=268435456` and `MALLOC_MMAP_THRESHOLD_=67108864` for every process. No call below depends on time.
- **The heap rule, as derived in v0+80** (glibc's rules assumed, arithmetic run in Python): a temporary is a 1,600,016-byte heap chunk or a 1,601,536-byte mapping. Freeing a mapping raises glibc's mmap threshold to its size and the trim threshold to twice that, unless the mapping is over 32 MiB. Two freed temporaries plus the 128 KB pad leave about 3,331,104 bytes at the heap top, so a freed mapping larger than about 1,665,552 bytes lifts the trim threshold over it and the trimming stops. Trimmed back to the pad, each call refetches (3,200,032 − 131,072) / 4,096 = 749.26 pages.
- **How it's tested** (new gate line **4di**, tests/heap_v0p81.py): 4d's own script (tests/run_calls_v3.py) on glibc's defaults (every `MALLOC_*` removed), behind a short wrapper that allocates one numpy array of S bytes, writes it, frees it, then runs the script unchanged. Faults are counted by the exit hook and divided by 36,029 trapezoid calls. The three S run at once, since fault counts don't depend on contention. Two more points close to the edge (1.64 MB and 1.70 MB) run only with `--local`.
- **The declared memory environment** (new gate line **4dj**, tests/memenv_v0p81.py): the gate declares what it expects in `GATE_MEMORY` (the workflow sets `pair`; unset means `defaults`). The line compares that with the `MALLOC_*` variables and `GLIBC_TUNABLES` it finds, and fails on any mismatch. Its known-bad is the opposite declaration judged against the same environment.
- **The Lean ceiling.** With B = k·R − q·D > 0 and k ≤ q: caught exactly when e ≥ ⌈f·(q − k)·D / B⌉ = (f·(q − k)·D + B − 1) / B. Python: 15,484 rule cases in 0..6 with B > 0 and k ≤ q, 0 mismatches.

## Calls
| # | call |
|---|---|
| H1 | here and on every job: with S = 1.75 MB freed first, 4d's own script on glibc's defaults gives under 1 fault per trapezoid call |
| H2 | here and on every job: with S = 1.55 MB freed first, it gives within 10% of 749 per call (674 to 824) |
| H3 | known-bad, here and on every job: with S = 40 MB freed first (over the 32 MiB cap), it gives at least 1.8 × the probe's faults per call |
| H4 | here (`--local`): S = 1.70 MB (a 1,703,936-byte mapping, over the edge) gives under 1 per call, and S = 1.64 MB (1,642,496, under it) gives at least 1.8 × the probe |
| H5 | 4dj passes here (declared defaults, gate run with `env -u` on both variables) and on every job (declared pair) |
| H6 | known-bad, here and on every job: 4dj's opposite declaration is rejected |
| H7 | known-bad, here, before the gate: 4dj run in this sandbox's own environment (the pair present) with nothing declared fails |
| C1 | both jobs pass |
| L265 | `Ceiling.ceil_iff`: for B > 0, `L ≤ e * B ↔ (L + B - 1) / B ≤ e`; no axioms |
| L266 | `Ceiling.catch`: under k ≤ q and q·D < k·R, `Near.rule e f k q R D = decide ((f * ((q - k) * D) + (k * R - q * D) - 1) / (k * R - q * D) ≤ e)`; no axioms |
| L267 | controls through the theorem at f = 2, K = 4/5, R = 5, D = 3 (B = 5, L = 6, ceiling 2): `rule 2 2 4 5 5 3 = true`, `rule 1 2 4 5 5 3 = false` |
| L268 | KnownBad82: the floor instead of the ceiling (at `rule 1 1 1 2 8 3`) and the ceiling without B > 0 (at `rule 5 1 1 2 6 3`, where B = 0), both rejected by decide |

# Before the gate · appended (the calls above are unchanged)
- **H7 measured before the gate:** 4dj run in this sandbox's own environment, nothing declared: FAIL ("declared defaults (GATE_MEMORY unset) · found MALLOC_MMAP_THRESHOLD_=67108864 · MALLOC_TRIM_THRESHOLD_=268435456"), exit 1. With both variables removed: PASS. Declared pair in the sandbox's environment: PASS. Declared pair with one of the two variables dropped: FAIL.
- **4di here, `--local`, before the gate** (records/heap-local-v0p81.json; the five copies at once took 145 s wall): S = 1.75 MB 0.21 faults per call · 1.55 MB 749.02 · 40 MB 750.13 · 1.70 MB 0.21 · 1.64 MB 749.00 · probe 391.
- **The Lean calls L265 and L266 said "no axioms"; they can't be met as written.** In this Lean (4.34) Nat division's own equation, `Nat.div_eq`, rests on propext, and so does every core lemma about `/`. The proofs avoid omega (which brought in Classical.choice) and rest on propext alone, which the gate's line 3b allows. Threshold, which has no division, stays axiom-free.
- **`catch` is a Lean keyword**, so the theorem called `Ceiling.catch` is named `Ceiling.catches`. It also drops k ≤ q: when q < k the floored q − k reads 0 and the ceiling is 0, caught at every e, as Threshold says.

# GATE · appended
The witness for the calls push was harvested straight after it (236 pushes read, v0p81 held) and 4bg/4bm/4bn repinned and run alone, before any run · **the first gate passed but its log failed the post-gate checks:** 4dj printed before the "1 compile:" line, and check_clean's frame checks require that line first (VERDICTS, FRAME, UNTRACKED, TABLE: FAIL, "not a gate run"). 4dj was moved to the second line, after the compile; its log is not kept · the second gate: GATE: PASS, run with `env -u MALLOC_TRIM_THRESHOLD_ -u MALLOC_MMAP_THRESHOLD_` · 1320 lines · 3039 s through scripts/ts_tee.py · 4dj: declared defaults (GATE_MEMORY unset), found no GLIBC_TUNABLES and no MALLOC_* variable, PASS · 4di: 1.75 MB 0.21 faults per call, 1.55 MB 749.02, 40 MB 750.14, PASS (96.1 s; three copies at once) · 2cd: KnownBad82 2 and 2 · verdicts 617 → 622 (added 5, removed 0) · VERDICTS, FRAME, UNTRACKED, TABLE self-tests PASS · fixture log 622 lines, REPORT no number moved · VERDICT NAMES PASS after one cut name was listed · CI EXPECT PASS in a clean worktree, workflow included

# Scores · appended after CI and the harvests (the calls above were committed alone as 74081d8 and pushed alone; GitHub's log: 2026-12-24T13:40:02Z)
| # | result | measured |
|---|---|---|
| H1 | **broke** | here 0.21 faults per call; on both jobs (Xeon 6973P-C, 6975P-C) **1,139.85**, about one fresh 1.6 MB array per call more than with nothing freed first (tombstone 147) |
| H2 | **held** | 749.02 here, 749.03 on both jobs |
| H3 | **held** | 40 MB: 750.14 here, 749.16 on both jobs; the floor is 703.8 |
| H4 | **held** | here: 1.70 MB 0.21, 1.64 MB 749.00 |
| H5 | **held** | here: declared defaults, found none · both jobs: declared pair, found the pair |
| H6 | **held** | the opposite declaration rejected here and on both jobs |
| H7 | **held** | before the gate, in this sandbox's own environment with nothing declared: FAIL, exit 1 |
| C1 | **held** | both jobs passed, first time |
| L265 | **broke** | `Ceiling.ceil_iff` rests on propext (tombstone 146) |
| L266 | **broke** | `Ceiling.catches` (renamed: `catch` is a keyword) rests on propext; it drops k ≤ q |
| L267 | **held** | `control_at`, `control_below` |
| L268 | **held** | KnownBad82: errors 2, by-decide 2 (gate line 2cd) |

**[nobody asked] Not numpy.** numpy 2.5.5 (the runners' version) in a scratch environment beside this sandbox's 2.5.3: 4d's own script with S = 1.75 MB freed first gave 0.21 faults per call, and with nothing freed 749.13. So the runners' 1,139.85 comes from something else; the kernel (7.0 there, 6.18 here) is the difference I can name.
**[nobody asked] Deterministic there.** Both runners, on different CPU models, gave the same counts to the hundredth: 1,139.85, 749.03, 749.16.
**[nobody asked] The forecast with the pair on both jobs.** 4db's in-context forecast missed 4d by +0.0% on A and −2.6% on B.

# v0+81b · CI
Run 51614798891 on e04aab7: both jobs passed, first time (gate A on Intel Xeon 6973P-C, gate B on Intel Xeon 6975P-C, both declared and found with the pair) · the harvests: records/heap-ci-v0p81.json, records/ci-ctx-v0p77.json · 4db repinned and run alone, with 4bg, 4bm, 4bn, 4bo · UNRUN PASS, WITNESS LIVE 238 pushes, CI WATCH PASS, MACHINES CHECK 7 models, 129 of 129 runs
