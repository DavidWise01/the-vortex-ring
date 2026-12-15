# navier-stokes (inside the-vortex-ring)

One home for everything on this account about the Navier–Stokes equations, plus a small set of facts about
swirling flow that a computer has actually checked.

**Live page:** https://davidwise01.github.io/the-vortex-ring/navier-stokes/

## Explain like I'm 5
Water moves by one rule: push it and it speeds up, rub it and it slows down, and it can't be squeezed smaller.
That rule is called Navier–Stokes. Nobody knows for sure whether the rule can ever "break", meaning water going
infinitely fast at one spot. This repo keeps two things:
1. **A map** of every place on this account that talks about that rule, each one honestly labelled.
2. **Twelve small facts** about water spinning around a pole, checked by a computer for every height forever.
   For example: right at the pole nothing spins, and spinning left or right pushes out exactly the same.

## Why it lives in the vortex ring
A vortex ring is a toroidal swirl: a ring of fluid spinning around its own core. The sphere this folder lives in
already carries Kelvin's speed law for it, U ≈ (Γ/4πR)(ln(8R/a) − ¼). The Γ there is the same circulation Γ = r·u_θ
that `lean/AxisSwirl.lean` is about. The ring moves because of Γ; the facts here are what Γ must obey around an axis.

## What is here
| path | what |
|---|---|
| `INDEX.md` | every Navier–Stokes-related file found across all 2,164 repos, labelled LIT / AMBER / DEAD |
| `lean/AxisSwirl.lean` | 12 kernel-checked theorems about swirl around an axis (core Lean 4.34, no Mathlib) |
| `lean/KnownBad.lean` | two FALSE claims that the build must reject (the alarm that has to ring) |
| `scripts/check.sh` | the gate: compile clean, reject the false claims, no axiom beyond `propext` / `Quot.sound` |
| `../.github/workflows/navier-stokes-gate.yml` | runs the gate on every push that touches this folder |
| `index.html` | the live page: 3D axis, rings coloured by Γ², a spin slider and a flip button |
| `records/` | the record, the predictions made before the code, the workflow board |
| `graveyard/` | what died here, and why it is kept |

## Labels
- **LIT**: checked by a compiler, a kernel, or a computation that was re-run.
- **AMBER**: read or constructed, not re-checked.
- **DEAD**: shown false, or shown to say nothing.

## What this repo does NOT claim
Nothing here proves or disproves the Millennium problem. `AxisSwirl.lean` has no pressure, no viscosity and no
time. It is the bookkeeping any swirling flow around an axis must obey, written so a computer can check it.

## Build it yourself
```
curl -sSfL https://raw.githubusercontent.com/leanprover/elan/master/elan-init.sh | sh -s -- -y --default-toolchain leanprover/lean4:v4.34.0
bash navier-stokes/scripts/check.sh   # prints GATE: PASS
```

---

## v0+1 (2026-12-10): time, friction, the periodic box, and a real solution that runs here
Appended; nothing above changed.
- **Time** (T10, T11): without friction, Γ rides with each bit of water, every tick, every height.
- **Friction** (T12 to T15): one heat step along the height. It never makes a new peak, leaves uniform spin alone,
  keeps the total on a closed ring, and can only lose Γ² energy. The identity behind it,
  4(a²+2b²+c²) − (a+2b+c)² = 2(a−b)² + 2(b−c)² + (a−c)², is proved in core Lean.
- **The periodic box** (T16): the divergence of a curl is zero on any integer grid, periodic or not.
- **A real solution, run here** (`tests/abc_flow.py`): the exact decaying ABC flow on the periodic box (the quanta
  ADA-159R model). Its error falls by 4 per halving; a wrong decay rate is caught. Pure python, part of the gate.
- **New known-bads** (`lean/KnownBad2.lean`): Γ rides down, friction makes a peak, the spike keeps its energy,
  div curl = 1. All four must be rejected, or the build fails.

## v0+2 (2026-12-10), appended
- Radial friction near the axis: AxisSwirl R1–R4. The safe step there is 3/8, not 1/2. Stability is unchanged (≈ 1/2).
- `center_null` fixed: `S` is defined, and the axiom is now a theorem (CenterNull).
- Lean in pages: 56 blocks; results in records/lean-in-pages.tsv. Pages over 3 MB: records/pages-over-3mb.tsv.
- Gate: 89 theorems, KnownBad3 must give 4 errors.

## v0+3 (2026-12-10), appended
- Friction across the radius AND the height together. Next to the axis the safe step is 3/14: the radial limit (3/8)
  and the height limit (1/2) combine like resistors in parallel. Stability stays ≈ 1/4. Lean: RadialAxial.
- Gate: 102 theorems, KnownBad4 (4 errors), step 5 tests/radial_axial.py, and a no-compiler guard.

## v0+4 (2026-12-10), appended
- Uneven steps: the safe step at the axis is 3/(8 + 6ρ²), ρ = Δr/Δz — still two limits in parallel (Lean: Uneven).
- The water carrying itself (1D ring, Burgers model): written the skew way, the carrying term moves energy and
  makes none, on any ring (Lean: Carry, proved by telescoping). Either plain half alone leaks.
- Gate: 123 theorems, KnownBad5 (4 errors), steps 6 and 7.

## v0+5 (2026-12-10), appended
- The swirl carried around the axis by a given flow, flux form: total kept for any face values (Lean: SwirlCarry).
- The 2D carrying term on the wrapped box: one averaged form keeps energy and enstrophy (exact-integer checks).
- Shocks: a shock-capturing flux — no ringing; energy converges to the exact value (Lean: Shock).
- Gate: 138 theorems, KnownBad6, steps 8–10.

## v0+6 (2026-12-10), appended
- Gate hygiene: navier-stokes/requirements.txt (pinned) and a preflight that fails on any missing package.
- The 2D box result is now PROVED in Lean for every n×n wrapped box (Box2D), from a generated proof checked against
  its generator (scripts/gen_box_lean.py).
- The swirl builds its own flow in the can (tests/swirl_builds.py): Γ² drives the ring-spin; flip and mirror
  symmetries exact; total swirl and energy NOT exactly kept here (recorded misses); frictionless sharpening
  measured but grid-dependent past t ≈ 0.3.
- Gate: 170 theorems, KnownBad7, steps 0 (preflight) and 11.

## v0+7 (2026-12-10), appended
- Fast flow solve (sine transform + tridiagonal), equal to the dense one to 7e-15.
- A matched pair at the walls, derived then built: flux-form swirl (total exact) + the push defined as the mirror of
  the carrying (energy exact up to time-stepping error), and the push is a second-order-right ∂z(Γ²)/r⁴.
- Frictionless resolution study 32² … 128² (records/resolution_study_v0p7.txt): grids agree to t ≈ 0.3, then each
  finer grid sees a sharper peak; the peak drifts outward toward the wall. Not settled. Gate step 12.

## v0+8 (2026-12-10), appended
- Uniform 192²: the gap between grids keeps growing — uniform grids cannot settle the frictionless run.
- Crowded (mapped) grids, derived then built, exact total and time-only energy: ≈ 2× finer near the peak; extends the
  agreement window only to t ≈ 0.33.
- Sharpening measured directly (width, steepest slope) plus a resolution meter (slope × cell ÷ peak). The peak
  holds at r ≈ 0.66, z ≈ 1/3 and 2/3 for t = 0.35–0.6 (it does not reach the wall in that window). Logs: records/sharpening_v0p8/. Gate step 13.

## v0+9 (2026-12-10), appended
- Inside the peak: a thin sheet (≈ 14× longer than thick) forms at t ≈ 0.3-0.35 on the wall side of the peak and
  thins ×6.5 while the lobe thins ×3. Static grids agree on it to t ≈ 0.35.
- Moving grids: a regrid keeps the total for any grids (proved, Lean: Regrid). Energy cannot be kept across
  different grids and was measured to rise on some regrids. The first (flat) regrid manufactured fake sheets
  (graveyard); the sloped one does not, and moving 128 ≈ static 192. Not converged past t ≈ 0.36.
- Gate: KnownBad8, step 14. Logs: records/inside_peak_v0p9/.

## v0+10 (2026-12-10), appended
- C kernels for the matched crowded stepper (csrc/kernels.c), identical to the Python to 3e-16 — 1.8× faster, not 50×.
- Static crowded grids 128…512: the sheet's thickness settles through t ≈ 0.40 and the last refinement left it unchanged at
  t = 0.45; the peak's grid-to-grid steps shrink (estimated limit ≈ 170 at t = 0.45, AMBER). Logs: records/compiled_v0p10/.
- A regrid weighted by the swirl energy: the swirl energy bound holds on every regrid, yet it still invents sharpness —
  energy-safe is not sharpness-safe. Gate steps 15-16.

## v0+11 (2026-12-10), appended
- The sheet's thickness as a time sequence (256/384/512 to t = 0.6): converged within 10% to t = 0.45. A finite
  singular time T* was tested with rules fixed before the fit: none can be read. Late thinning looks exponential, but its
  rate is not converged. Logs: records/tstar_v0p11/. Gate step 17 (the fit tool's planted-T* check).

## v0+12 (2026-12-10), appended
- The sheet's normal is diagonal (measured), so radial-only refinement was dropped. A gentle focused grid (plain crowding +
  a narrow bump at the sheet) at 384 matches plain 512 within 9% to t = 0.6 and keeps ≥ 5 cells across to t = 0.50.
- Same pre-set T* rules: no T*. The exponential thinning rate now agrees across two grids (5.91 vs 5.97), halving every
  ≈ 0.1 over t 0.35-0.6. Resumed runs to t = 0.7 are under-resolved (the meter reads the grid). Gate step 18.

## v0+13 (2026-12-10), appended
- Gentle 512 (third grid): agrees with gentle 384 within 10% only to t = 0.45, and reads a thicker sheet. The trusted window
  goes back to t ≤ 0.45; the v0+12 claim "t ≤ 0.50" is retracted. Same pre-set T* rules: no T*. The exponential rate on
  the finest grid is 5.62, not 5.9: the rate is not converged (v0+12's "it agrees" retracted).
- Along the sheet as well as across: a calibrated length meter (gate step 19). Over 0.40-0.50 the length shrinks slower
  than the thickness on 4 of 5 grids; on the finest, 0.58 of the rate — the sheet is flattening. Logs: records/focused_v0p13/.

## v0+14 (2026-12-10), appended
- Gentle 768: thicker again than 512 past t = 0.45 (+11 to +18%), and the gaps are not shrinking. Halving the time step on
  384 changes nothing (1.8e-9), so the disagreement is spatial. The late sheet is not converged on any grid here.
- On the window where all three grids see the same sheet (0.375-0.60) the exponential rate falls with refinement: 5.74,
  5.48, 5.00. Same pre-set T* rules: no T*.
- The v0+13 length was wrong by ~2×: it counted a neighbouring strip. A contiguous, end-aware meter (gate step 20) shows the
  sheet still flattening, but less on each finer grid (0.39 / 0.45 / 0.62). Logs: records/wide_v0p14/.

## v0+15 (2026-12-11), appended
- The "second stripe" is the other flank of the same sheet: across it, eta is a thin trough. Measured as one peak (full
  width at half depth, gate step 22), the sheet is THINNER on finer grids, and converges to ~1% for t ≤ 0.45 and to 4-7%
  for 0.475-0.525. Past 0.55 it is not resolved.
- The old flank thickness never converges (gate step 21 fits thickness against cell size on 384/512/768 + 256): v0+14's
  "every finer grid reads thicker" belongs to that meter. Same T* rules on the width: no T*. Gentle 1024 not run.

## v0+16 (2026-12-11), appended
- On the width, earlier tests hold and agree across grids: the sheet flattens (length at 0.54-0.59 of the width rate),
  no T*. A 1024 grid resumed from 768 at t = 0.45 (sloped, total-keeping remap; gate step 23) gives the late width a
  limit: ≈ 0.0043 at t = 0.60, within 4% of 1024. The thinning slows after t ≈ 0.5. The depth still has no limit.
- The old wall meter's 10% end sits where eta crosses zero beside a small opposite-sign shoulder; that foot broadens
  with refinement while the trough narrows. Logs: records/late_v0p16/.

## v0+17 (2026-12-11), appended
- 1536 resumed from 1024 at t = 0.50: the depth (peak swirl across the sheet) now settles too, within 0.8-2.4% of 1536 to
  t = 0.60 (≈ 399 at 0.60). The width hits last turn's fitted limits within 0.1-2.1%, and the new limit (0.00429 at 0.60)
  agrees with the old to 0.3%.
- 1024 continued to t = 0.70: thinning and deepening both keep slowing; 13 cells across at 0.70; same T* rules: none.
- A layer of opposite-sign swirl beside the sheet is born at t ≈ 0.43 and grows to 14.5% of the depth by 0.60.

## v0+18 (2026-12-11), appended
- The window's verdict, frozen: records/verdict_v0p18/VERDICT.md. In this can, from this start, to t = 0.70: the sheet's
  width and depth settle under refinement, it thins at a roughly steady exponential rate after t ≈ 0.6, and no finite
  end time passes the pre-set rules. Evidence for this window, not a proof.
- 768 run to 0.70 agrees with 1024 within 5%. The thinning slowed until t ≈ 0.6 and then held steady (v0+17's
  "slower and slower" retracted). The squeeze across the sheet (gate step 24) does not explain the steady rate.

## v0+19 (2026-12-11), appended
- What thins the sheet: carrying (the flow's squeeze) does; the swirl's push widens it a little (switch_budget.py, gate
  step 25). The "steady" late rate is an average of strong pulses.
- Past t = 0.70 the thinning ACCELERATES on the finer grid, and both grids lose resolution by t ≈ 0.80. Whether the
  acceleration is real is open; the verdict for t ≤ 0.70 stands (records/verdict_v0p18/ADDENDUM_v0p19.md).
- Lean every turn: SteadyRate (a steady exponential never reaches 0 exactly; on any grid it always does).

## v0+20 (2026-12-11), appended
- 1536 from 1024 at t = 0.70: the speed-up after 0.70 is reproduced on the finer grid as an average (rate ~7 on 1024 and
  1536 over 0.70-0.80, vs ~2.7 before), though its timing differs. Fixed T* rules: none. An exploratory late fit gives
  T* ≈ 0.803 but rests on a final point where the width meter moved off the peak; it fails the two-grid rule.
- Width every 0.005 on 1024: no regular pulses (v0+19's swings were sub-0.005 jitter).
- Lean FitWindow: why the fixed window could not have seen a late speed-up in time.

## v0+21 (2026-12-11), appended
- A peak meter (gate step 26) reads the sheet at its strongest point. Re-read, v0+20's "speed-up to ~7" was mostly the old
  meter sliding onto a thinner side strip: at the peak the rate rises from ~2.7 to ~3.5-4.1. T* = 0.803 is dead: 1536 runs
  smoothly through it to t = 0.82, depth growing 786 → 833.
- Past 0.80 the sheet breaks into several thin strips (8 strong local maxima by 0.82) and its strongest point hops
  between them. Lean LastDrop: a straight-line end time is set by the last two samples alone.

## v0+22 (2026-12-11), appended
- The sheet is ONE piece above half its peak at every sample to t = 0.82; v0+21's "breaking into strips" was beads on a
  flat crest (strip counter, gate step 27). The depth — the steady measure — grows ever more slowly (rate 7.4 → 4.4 → 3.2)
  and the fixed T* rules find no end time on it. Lean StripCount: a grid band of 426 cells holds at most 85 resolvable strips.

## v0+23 (2026-12-14), appended
- Second verdict frozen: records/verdict_v0p23/VERDICT_082.md (t ≤ 0.82). Lean NoBlowupFit: falling growth rates fit no
  power-law blow-up. A 2048 run from 0.80 gave one sample (agrees with 1536 to 0.05% in depth at 0.805) before the
  workspace paused and stopped it.

## v0+24 (2026-12-14), appended
- lab.html: a 3D toroidal vortex lab. Live mode runs the real axisymmetric swirl equations in the browser (coarse,
  teaching grade); recorded mode replays 25 frames of the gated 768/1024/1536 runs. Gate 28 checks the frames; Lean
  LabBounds + KnownBad14 (gate 2o). records/calls-v0p24.md (C2 DEAD: the live solver drifts total swirl +20%).

## v0+25 (2026-12-14), appended
- lab.html live solver now carries rΓ and rη in conserving (flux) form: Σ rΓ holds to ~1e-15 (gate 29, tests/lab_conserve.js,
  with a hole-in-the-wall known-bad). Recorded run 25 -> 30 frames (tests/record_frames.py, the recipe written down).
  Lean Conserve + KnownBad15 (gate 2p). records/calls-v0p25.md. graveyard: the semi-Lagrangian live carrying, the minmod limiter.

## v0+26 (2026-12-14), appended
- lab.html live solver on a FOCUSED grid (toggle: focused / uniform, same cell count). Energy loss is NOT at the sheet:
  focus leaves it unchanged at t = 0.82 and makes it worse later; it does deepen the peak 2.2x. Limiter given a geometric
  cap (old one overshot on stretched cells). Gate 30 face audit; Lean LimiterCap + KnownBad16 (gate 2q). records/calls-v0p26.md.

## v0+27 (2026-12-14), appended
- lab.html: rolling rη moved to the corners; the push term is built from the swirl faces, so the exchange is exact (gate 31, Lean Exchange,
  KnownBad17 / gate 2r). Koren rebuild = MC at t = 0.82. The early energy rise is real and lives in the carrying of η (a ring with
  no swirl rises too), not in the push. records/calls-v0p27.md (4 LIT, 4 DEAD).

## v0+28 (2026-12-14), appended
- lab.html: three-stage (SSP-RK3) step; choice of carrying for the rolling: limited flux (default, measured best) or Arakawa +
  ρ-form smoothing (provably no energy made; smoothing = viscosity's own form). The early rise is gone. Start-up ψ now converged.
  Gate 32; Lean Arakawa + KnownBad18 (gate 2s). records/calls-v0p28.md (6 LIT, 1 DEAD).

## v0+29 (2026-12-14), appended
- Grid study of the lab's best scheme (flux + RK3) at N 48/96/192: energy converges (order rising 0.54 → 0.71), peak at 0.82 not
  converged. Live vs recorded: matches at t = 0.3 (0.14%), 42% low at 0.5, 70% low at 0.7. Stream-function solve fixed (ω tuned to N).
  Gate 33; Lean Smoothing + KnownBad19 (gate 2t). records/calls-v0p29.md.

## v0+30 (2026-12-15), appended
- lab.html: the recorded run now sits inside the live lab (toy-vs-record table, gold ring in 3D, mark on the slice) for the default can.
  Fourth grid N = 384 uniform: energy loss orders 0.54 → 0.71 → 0.98; a free three-grid Richardson still fails (order 0.38), a known-order
  one from 192/384 gives 0.9989. Lean Symmetric + KnownBad20 (gate 2u). records/calls-v0p30.md.

## v0+31 (2026-12-15), appended
- lab.html: toy/record ratio drawn against t in the history panel with N = 192 and N = 384 reference curves. Focused N = 384 grid:
  peak reaches 94% of the record at t = 0.5 and 73% at 0.7; energy order 0.90 (lower than uniform). Lean SymmetricZ + KnownBad21 (gate 2v).
  records/calls-v0p31.md (6 LIT, 1 DEAD).

## v0+32 (2026-12-15), appended
- lab.html: third grid option, gentle focus (coarsest cell 2× uniform): best energy at N = 192 (0.9429). The record's own error bar:
  ±1.5% in peak up to t = 0.80 (1024 vs 1536), 0.045% at 0.805 (1536 vs 2048). Lean NSD + KnownBad22 (gate 2w); gate 34 checks the
  lab's weighted L. records/calls-v0p32.md (7 LIT).

## v0+33 (2026-12-15), appended
- lab.html: face rebuild toggle MC / WENO5-Z. WENO5 at N = 96: energy 0.906 (MC 0.896), peak +47% at t = 0.82; not a substitute for 4× cells.
  csolver/swirl.c: C port, equal to the JS to ~1e-15 (gate 35), only 1.5–1.8× faster (the SOR solve dominates). Lean StencilSigns +
  KnownBad23 (gate 2x). records/calls-v0p33.md (4 LIT, 3 DEAD).

## v0+34 (2026-12-15), appended
- Energy-loss map (lab toggle "Slice: loss map", gate 37): the loss sits at the steep SWIRL front, not inside the η sheet (15–18%);
  the swirl side loses 3–5× more than the rolling side. csolver/swirl.c: multigrid ψ-solve with line smoothing, = converged SOR to
  4.7e-13 (gate 36); N = 384 in 438 s against 1677 s for C SOR (3.8×). Lean WenoExact + KnownBad24 (gate 2y). records/calls-v0p34.md
  (6 LIT, 3 DEAD); records/mg_v0p34/.

## v0+35 (2026-12-15), appended
- lab.html: face rebuild option "Γ WENO5 · η MC" (uniform 96: E 0.9036 vs 0.8957, but one new early step-up, so it is an option
  only); ψ-solve now multigrid by default (tol 1e-6, = C to ~1e-15, gate 38), SOR on a button; N slider to 384. Lean WidthAware +
  KnownBad25 (gate 2z): the width-aware middle candidate is exact for quadratics on any widths. records/calls-v0p35.md (6 LIT, 3 DEAD).

## v0+36 (2026-12-15), appended
- lab.html: width-aware WENO5 weights (exact for quadratics on any widths, gate 39) as an option; equal-spacing stays default
  because width-aware weights add energy step-ups on stretched grids. The early step-ups blamed on WENO5 in v0+35 were the SOR's:
  with multigrid there are none. Face rebuild now follows the grid (Γ WENO5 · η MC on uniform/gentle, MC on focused). Lean WenoZ
  + KnownBad26 (gate 2aa). records/calls-v0p36.md (7 LIT, 3 DEAD).

## v0+37 (2026-12-15), appended
- lab.html: default face rebuild Γ WENO5 · η MC with "Width weights only" (equal-spacing candidates, width-aware linear weights):
  0 energy step-ups at N = 96 on all three grids (gate 40). New options: width-aware smoothness indicators ("Exact + width β").
  Step-up recount with multigrid: 3, 4, 9 → 0; gentle WENO5 91 → 98. Lean WenoBlend + KnownBad27 (gate 2ab): exact candidates on
  any widths + WENO-Z weights ⇒ exact blend. records/calls-v0p37.md (6 LIT, 4 DEAD).

## v0+38 (2026-12-15), appended
- The stretched-grid step-ups' energy comes from the centred flux-form carrying of η (not the limiter): ΔE exceeds the loss map by
  up to 2.1e-4 on the focused grid, and the gap vanishes with Arakawa carrying (gate 41). lab.html: κ_s slider, η damping confined to
  stretched cells (provably energy-removing). Lean EqualOnStretched + KnownBad28 (gate 2ac): the default's candidates keep constants
  exact, not lines; exact for lines iff p + 2s = 3q. records/calls-v0p38.md (6 LIT, 3 DEAD).

## v0+39 (2026-12-15), appended
- η carried as Arakawa + limited correction ("arakawa+", the new lab default with full WENO5 and width weights only): the energy
  budget closes to ~1e-6 (flux form: +2.1e-4), 0 step-ups on all three grids with no extra damping, peaks 19–21% sharper on stretched
  grids (gate 42). Flux-form energy figures v0+24..v0+38 included a hidden gain (+1.6e-3 over a focused run). Lean FluxForms +
  KnownBad29 (gate 2ad). records/calls-v0p39.md (6 LIT, 3 DEAD).

## v0+40 (2026-12-15), appended
- Energy books per side (swirl / rolling, exchange between them): both close to time-integration error with Arakawa + limited
  correction; the flux form's gain sits entirely on the rolling side (gate 43). v0+39's −2e-5 was a one-ended time sum.
  Convergence redone with the honest scheme (N = 48, 96, 192, three grids): E(0.82) not yet asymptotic at 192 (orders 0.2–0.4),
  0 step-ups throughout. Lean ArakawaSkew + KnownBad30 (gate 2ae). records/calls-v0p40.md (6 LIT, 5 DEAD).

## v0+41 (2026-12-15), appended
- csolver/swirl.c: the honest scheme in C (CARRY=arakawa+, WENOW=dlin, DUMP=file), = the lab to ~1e-15 (gate 44). Uniform N = 384:
  E(0.82) = 0.97298, 0 step-ups. With ν = 0 the exact energy is 1, and the loss 1 − E halves with each halving of the cell
  (0.095 / 0.053 / 0.027): first-order convergence. Sheet 2.2 / 2.8 / 4.3 cells across on the uniform grid; 3.6 / 10.2 on the focused.
  Lean ArakawaAnyN + KnownBad31 (gate 2af): Arakawa skew for every grid size. records/calls-v0p41.md (9 LIT, 0 DEAD).

## v0+42 (2026-12-15), appended
- tools/sheet_profile.py (gate 45): profile across the sheet along its normal. At the finest grids the sheet's half-maximum width is
  ~0.010–0.012 on BOTH grids (uniform 192/384: 0.0108/0.0105; focused 192/384: 0.0117/0.0102): no longer set by the grid. A double
  layer (two peaks ~0.01 apart) shows at the finest N. Focused N = 384 (C): E 0.9686, loss halves per halving (÷1.70, ÷1.89). The lab's
  loss map now counts faces: ~half add energy at any step; the sum damps. Lean OneFace + KnownBad32 (gate 2ag). calls-v0p42 (8 LIT, 3 DEAD).
