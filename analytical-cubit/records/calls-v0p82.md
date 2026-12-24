# v0+82 calls · committed alone and pushed alone, before any run

## Flags first
- **CPU models CI has assigned, listed before these calls** (`tests/call_cpu_v0p74.py --list`): 7 models in 244 jobs · EPYC 9V74 63 · Xeon 6975P-C 56 · EPYC 7763 53 · Xeon 8573C 30 · EPYC 9V45 28 · Xeon 6973P-C 10 · Xeon 8370C 4. No call below names a machine. This sandbox: "Intel(R) Xeon(R) Processor @ 2.60GHz", with its own `MALLOC_*` pair set for every process; the gate runs with both removed, as v0+81's.
- **The recommendation's "here, under 100 in total" is not what I call.** strace counts every `mmap` from the start of the process, and starting Python and loading numpy and scipy maps their libraries: hundreds of calls before the first trapezoid. The property the recommendation meant is "not one per call", so the call is a tenth of one per call: under 3,603.
- **How the syscalls are counted** (new gate line **4dk**, tests/strace_v0p82.py): 4d's own script behind v0+81's wrapper (one array of S bytes freed first), on glibc's defaults, under `strace -f -c -e trace=brk,mmap,munmap,madvise`; the counts are read from strace's summary table. S = 1.75 MB (the call) and S = 1.55 MB (the known-bad), run at once. If strace is missing the line fails, it does not skip. The workflow installs strace before the gate (`sudo apt-get install -y strace`).
- **The runners' own edge** (new gate line **4dl**, tests/heap_v0p82.py, reusing v0+81's runner): S = 3.0 MB, 3.5 MB and 40 MB (the known-bad), faults per trapezoid call from the exit hook. If 4 temporaries are live on the runners, their heap top is about 4 × 1,600,016 + 131,072 = 6,531,136 bytes and the edge about 3,265,568 bytes: 3.5 MB (a 3,502,080-byte mapping) is over it, 3.0 MB (3,002,368) under it. Here, both are over this sandbox's 1,665,552-byte edge.
- **The axiom-free ceiling.** `Ceil.search L B fuel c` returns c if L ≤ c·B (tested with `Nat.ble`, through `cond`), else searches from c + 1 with one less fuel; `Ceil.ceil L B = Ceil.search L B L 0`. With B ≥ 1 the answer is at most L, so L fuel is enough. Python: the same search against (L + B − 1) / B, L < 60 and 1 ≤ B < 12: 0 mismatches.

## Calls
| # | call |
|---|---|
| H1 | here: with S = 1.75 MB freed first, strace counts under 3,603 `mmap` and under 3,603 `munmap` for 4d's own script |
| H2 | on every job: with S = 1.75 MB freed first, strace counts at least 36,029 `mmap` and at least 36,029 `munmap` |
| H3 | known-bad, here and on every job: with S = 1.55 MB freed first, strace counts at least 72,058 `brk` |
| H4 | on every job: S = 3.5 MB gives under 1 fault per trapezoid call, and S = 3.0 MB gives at least 1.8 × the probe |
| H5 | here: S = 3.0 MB and S = 3.5 MB both give under 1 fault per trapezoid call |
| H6 | known-bad, here and on every job: S = 40 MB in 4dl gives at least 1.8 × the probe |
| H7 | known-bad, here, before the gate: 4dk run with no strace on its path fails |
| C1 | both jobs pass |
| L269 | `Ceil.ceil_iff`: for B > 0, `L ≤ e * B ↔ Ceil.ceil L B ≤ e`; no axioms |
| L270 | `Ceil.catches`: under q·D < k·R, `Near.rule e f k q R D = decide (Ceil.ceil (f * ((q - k) * D)) (k * R - q * D) ≤ e)`; no axioms |
| L271 | `Ceil.agree`: `Ceil.ceil L B = (L + B - 1) / B` for every L < 60 and 1 ≤ B < 12, by decide |
| L272 | KnownBad83: the floor version (`Ceil.ceil 3 2 = 3 / 2`) and the search with too little fuel (`Ceil.search 7 1 3 0 = 7`), both rejected by decide |
