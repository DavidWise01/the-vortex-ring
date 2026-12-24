# v0+79 calls · committed alone and pushed alone, before any run

## Flags first
- **CPU models CI has assigned, listed before these calls** (`tests/call_cpu_v0p74.py --list`): 7 models in 232 jobs · EPYC 9V74 59 · EPYC 7763 53 · Xeon 6975P-C 53 · Xeon 8573C 29 · EPYC 9V45 25 · Xeon 6973P-C 9 · Xeon 8370C 4. A call naming a machine says "on any job where" and is scored **not drawn** if no job is that machine.
- **v0+78b's CI was still running** when these calls were written; it is read with this turn's harvest.
- **The trim switch** (`tests/trim_v0p79.py`, gate line 4df): v0+77's fault counter on 4d's copy with `MALLOC_TRIM_THRESHOLD_=268435456` (glibc keeps the freed top of its heap), and the known-bad with `MALLOC_TRIM_THRESHOLD_=0` (glibc gives the freed top back on every free). Each runs in a fresh process, with the bare loop as the reference and v0+78's probe (one fresh 1.6 MB array, the machine's own count). Printed unpinned: `GLIBC_TUNABLES` and every `MALLOC_*` variable in the environment. Here, after v0+78's CI: trim 256 MB 0.00 faults per call, trim 0 197.96.
- **The A/B run.** The workflow sets `MALLOC_TRIM_THRESHOLD_=268435456` for job B's whole gate (exported in the step's script for B only; an empty value would read as 0, so A gets nothing at all), and job A keeps the default. Both keep v0+78's per-line counter. The jobs are on two machines CI picks, so each line's B/A time ratio is compared with its kind's yardstick B/A ratio (python 4co, numeric 4cp, simulator 4cr): **relative** = (B/A of the line) / (B/A of its yardstick). Below 1 means the line sped up on B more than the machine explains. Only lines of at least 10 s on A are judged.
- **Which lines are "never faulted"**: those not in v0+78's list of lines faulting more than 10× their rate here, on this run's job A.
- **4d on B against the bare forecast**: 34.7 s × ((1 − 0.363) × B's simulator scale + 0.363 × B's bare scale (4cx)).
- **The Lean contrapositive** needs nothing new: if the far point were caught, Triple2 would carry it to the near point.

## Calls
| # | call |
|---|---|
| H1 | the env line: no `GLIBC_TUNABLES` and no `MALLOC_*` variable set on job A; on job B only `MALLOC_TRIM_THRESHOLD_` (and here, none) |
| H2 | on every job, with `MALLOC_TRIM_THRESHOLD_=268435456`, trapezoid inside 4d counts under 1 minor fault per call and takes within 25% of the bare loop's time per call |
| H3 | known-bad, here and on every job: with `MALLOC_TRIM_THRESHOLD_=0`, trapezoid inside 4d counts at least 1.8 × the probe's faults per call |
| H4 | A/B: 4d, 4c and 4cv each have relative below 0.8 (they speed up on B beyond their yardstick) |
| H5 | A/B: no judged line outside A's >10× fault list has relative below 0.75 |
| H6 | 4d on job B lands within 25% of the bare-scale forecast |
| H7 | job B's per-line faults: 4d's and 4c's faults per CPU-second on B are under 2× their rate here (trim off took their faults away) |
| H8 | known-bad: 4dd is credited with its 1,048,576 planted faults, within 1%, on both jobs (the trim setting leaves direct mmaps alone) |
| C1 | both jobs pass (the trim setting changes no pinned line) |
| L259 | `Triple2.missed`: under Triple2's conditions, `rule e′ f′ k′ q′ R′ D′ = false → rule e f k q R D = false`; no axioms |
| L260 | control at R = D = 3: K = 4/5 missed at ε = 1/5 (`Hinge.missed_fifth`) carries to missed at ε = 1 through the theorem |
| L261 | KnownBad80: "missed at ε′ ⇒ missed at a smaller ε" (`rule 1 1 5 4 1 2 = false → rule 1 5 5 4 1 2 = false`) and "missed at K ⇒ missed at a larger K" (`rule 1 5 4 5 3 3 = false → rule 1 5 5 4 3 3 = false`), both rejected by decide |
