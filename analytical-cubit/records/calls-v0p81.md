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
