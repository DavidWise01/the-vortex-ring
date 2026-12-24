# v0+80 calls · committed alone and pushed alone, before any run

## Flags first
- **CPU models CI has assigned, listed before these calls** (`tests/call_cpu_v0p74.py --list`): 7 models in 236 jobs · EPYC 9V74 60 · Xeon 6975P-C 54 · EPYC 7763 53 · Xeon 8573C 29 · EPYC 9V45 27 · Xeon 6973P-C 9 · Xeon 8370C 4. A call naming a machine says "on any job where" and is scored **not drawn** if no job is that machine.
- **The local gate on glibc's defaults.** This sandbox sets `MALLOC_TRIM_THRESHOLD_=268435456` and `MALLOC_MMAP_THRESHOLD_=67108864` for every process (v0+79, tombstone 144). This turn's gate runs with both removed (`env -u` on the gate command), so here matches the runners as they come. v0+79's gate, with the pair, gave 4d 32.2 s and 4cv 65.7 s here.
- **The forecast for 4d here**: 34.7 s (the three-sitting base, records/gate-times-v0p75.json) + 36,029 trapezoid calls × (1.162 − 0.566) ms = 34.7 + 21.5 ≈ 56 s.
- **The quiet lines**: the 23 lines of at least 10 s in v0+79's local gate that are not in v0+79's job-A faulting list (4ai, 4bg, 4c, 4cp, 4cv, 4d, 4da) and are not 4dc to 4df (whose copies set their own memory settings). Local sittings vary per line by up to 1.4× (records/gate-times-v0p75.json), so their call is on the median.
- **Both CI jobs on the pair.** The workflow exports the pair for both jobs' gates. The step on glibc's defaults that stays is 4df's own "default" copy (every copy starts from an environment with `MALLOC_*` removed). A new gate line, **4dg**, reads 4df's output and turns that copy into a verdict, at no extra run: at least 1.8 × the probe's faults per call. Its own known-bad: the same reading with the defaults copy at 0.01 faults per call (as if the strip had failed) must report FAIL.
- **The machine-free call for 4d** uses the simulator yardstick 4cr on the same job: 4d ÷ 4cr was 18.1 on v0+79's job A (defaults) and 5.8 on job B (the pair).
- **The Lean threshold.** With q·D ≤ k·R, write k·R = q·D + B. If k ≤ q, q = k + d and the rule reduces to f·(d·D) ≤ e·B. If q < k, the threshold's left side is 0 and the rule holds outright. Python: 65,072 cases in 0..6, 0 mismatches; without the condition, 1,891 mismatches in 0..4.

## Calls
| # | call |
|---|---|
| H1 | control, here: 4df's environment line in this turn's gate reads "no GLIBC_TUNABLES, no MALLOC_* variable" |
| H2 | here: 4d's time in this turn's gate lies within 25% of the forecast 56 s (42.0 to 70.0 s) |
| H3 | known-bad, here: 4d run alone after the gate with the sandbox's pair kept lands below 42.0 s, so the forecast misses it |
| H4 | here: 4cv (the profiled copy of 4d) takes at least 15 s longer than in v0+79's gate (65.7 s) |
| H5 | here: the 23 quiet lines' median time ratio (this gate / v0+79's) lies within 0.9 to 1.1, and none of them rises by more than 15 s |
| H6 | CI: job A's 4d takes under 26.2 s (0.4 × its v0+79 time of 65.4 s) |
| H7 | CI, on every job: 4d ÷ 4cr is under 9 |
| H8 | control, CI, on every job: 4df's environment line shows `MALLOC_MMAP_THRESHOLD_=67108864 · MALLOC_TRIM_THRESHOLD_=268435456` |
| H9 | known-bad, here and on every job: 4dg passes (glibc's defaults inside 4d's copy give at least 1.8 × the probe's faults per call), and its self-test with the defaults copy at 0.01 per call reports FAIL |
| C1 | both jobs pass |
| L262 | `Threshold.threshold`: under q·D ≤ k·R, `Near.rule e f k q R D = decide (f * ((q - k) * D) ≤ e * (k * R - q * D))`; no axioms |
| L263 | controls through the theorem, at R = 4, D = 3, K = 4/5: `rule 3 1 4 5 4 3 = true` (equality: 60 = 60) and `rule 2 1 4 5 4 3 = false` |
| L264 | KnownBad81: the threshold without its condition (`rule 1 1 1 1 1 2` against the threshold form's true) and the threshold with e and f swapped (at 3 1 4 5 4 3), both rejected by decide |
