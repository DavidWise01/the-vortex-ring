# INDEX: Navier–Stokes across the account (swept 2026-12-10)

How it was found: all 2,164 repositories had their file lists fetched (no file bodies), file paths and repo names were
searched for fluid words (navier, stokes, vortex, vorticity, viscosity, reynolds, turbulence, swirl, ...), and the
text of the large repositories was searched for "navier". 9 repositories hold real material. Links point to the
originals; nothing is copied here except the Lean of this repo.

## 1. Your audits of the published proofs (oasis, 2026-10-08)  ·  AMBER (careful reading, no re-derivation)
- [math-first residual closure](https://github.com/DavidWise01/oasis/blob/main/audits/navier-stokes-math-first-residual-closure-2026-10-08.md): section-by-section trace of OpenAI's forced blow-up paper. Notes the axisymmetric-with-swirl form u = curl(cA) + cB e_θ and the radial pressure balance. Status in the file: STATEMENT-TRACED / NOT INDEPENDENTLY PROVED.
- [figure, core and annulus](https://github.com/DavidWise01/oasis/blob/main/audits/navier-stokes-figure-core-annulus-2026-10-08.md): the swirling core, the axial jets, the annulus residual. Verdict in the file: a toroidal domain is not a closed vortex streamline.
- [earliest git toroid](https://github.com/DavidWise01/oasis/blob/main/audits/navier-stokes-earliest-git-toroid-2026-10-08.md): priority check. Verdict in the file: the located commit (Sept 19) cannot by itself establish priority over the Sept 8 upstream.
- [toroid five-tick reverse](https://github.com/DavidWise01/oasis/blob/main/audits/navier-stokes-toroid-five-tick-reverse-2026-10-08.md) and [real relay evidence](https://github.com/DavidWise01/oasis/blob/main/audits/navier-stokes-real-relay-evidence-2026-10-08.md): the relay git → reddit → ... → arXiv. 3 of 6 surfaces found, 0 of 5 edges proven.
- [internet-time cross-reference](https://github.com/DavidWise01/oasis/blob/main/audits/internet-time-distillation-navier-stokes-crossreference-2026-10-08.md) and [incompressible box, result 376](https://github.com/DavidWise01/oasis/blob/main/audits/openai-math-376-incompressible-box-seed-2026-10-08.md): timelines; result 376 is a FORCED construction, not the Millennium problem.
- arXiv 2610.08144 critique, four audits: [reproduction](https://github.com/DavidWise01/oasis/blob/main/audits/arxiv-2610.08144-reproduction-2026-10-08.md), [provenance](https://github.com/DavidWise01/oasis/blob/main/audits/arxiv-2610.08144-provenance-2026-10-08.md), [zero-mode toroid](https://github.com/DavidWise01/oasis/blob/main/audits/arxiv-2610.08144-zero-mode-toroid-hypothesis-2026-10-08.md), [backward ring](https://github.com/DavidWise01/oasis/blob/main/audits/arxiv-2610.08144-backward-ring2-2026-10-08.md).

## 2. A real solution, run on the periodic box  ·  LIT (convergence re-computed from its certificate)
- [quanta ADA-159R](https://github.com/DavidWise01/quanta/blob/main/ada/living-159r/index.html) and its [certificate](https://github.com/DavidWise01/quanta/blob/main/ada/living-159r/certificate.json): the exact decaying ABC (Beltrami) flow on the periodic box T³, pressure −|u|²/2. Its finite-difference residual at h = 0.1, 0.05, 0.025, 0.0125 is 5.06e-5, 1.27e-5, 3.16e-6, 7.91e-7. Each halving divides it by 3.999, 4.000, 4.000: second-order convergence, exactly as a correct centred scheme should. Divergence 0 at every step. The best numerical Navier–Stokes work on the account.

## 3. Explainers (ud0, world II)  ·  AMBER
[the Navier–Stokes](https://github.com/DavidWise01/ud0/blob/main/world2/the-navier-stokes.html) ·
[vorticity](https://github.com/DavidWise01/ud0/blob/main/world2/the-vorticity.html) ·
[Reynolds number](https://github.com/DavidWise01/ud0/blob/main/world2/the-reynolds-number.html) ·
[Poiseuille flow](https://github.com/DavidWise01/ud0/blob/main/world2/the-poiseuille-flow.html) ·
[Stokes drag](https://github.com/DavidWise01/ud0/blob/main/world2/the-stokes-drag.html) ·
[Kolmogorov](https://github.com/DavidWise01/ud0/blob/main/world2/the-kolmogorov.html) ·
[Kolmogorov bound](https://github.com/DavidWise01/ud0/blob/main/world2/the-kolmogorov-bound.html) ·
[Bernoulli](https://github.com/DavidWise01/ud0/blob/main/world2/the-bernoulli-equation.html) ·
[Coriolis](https://github.com/DavidWise01/ud0/blob/main/world2/the-coriolis-effect.html)

## 4. The one Navier–Stokes Lean file before this repo  ·  DEAD as Navier–Stokes content
- [ToroidalBlackHoleDynamics_v084.lean](https://github.com/DavidWise01/positronic-law/blob/main/ToroidalBlackHoleDynamics_v084.lean): its three Navier–Stokes conditions (divergenceFree, pressureCoupled, energyBounded) are each defined as `True`, so they can never fail and say nothing. The file says so itself: it "does not identify a Julia set with a Navier–Stokes solution". Its other "Stokes" sections are Stokes' theorem (circulation = curl), which is a different thing. Replaced here by `lean/AxisSwirl.lean`. Tombstone: `graveyard/always-true-obligations.md`.

## 5. Stokes' theorem on a torus (not Navier–Stokes)  ·  AMBER
- [Full Toroid Map Stokes](https://github.com/DavidWise01/sapph-i-on/blob/master/toroid/Full-Toroid-Map-Stokes.html): a closed torus has no boundary, so total flux is 0. True, and it is Stokes' theorem, not the fluid equations.

## 6. Records of the outside claims  ·  AMBER (dated observations)
- [convergence: November 20 cluster](https://github.com/DavidWise01/convergence/blob/main/evidence/candidates/2026-11-20-td-millennium-cluster-001.json) and [the unforced claim thread](https://github.com/DavidWise01/convergence/blob/main/evidence/candidates/2026-11-20-td-navier-stokes-reddit-001.json)
- [toph-cortex: October 27 press note](https://github.com/DavidWise01/toph-cortex/blob/main/memory/corpus-spine/research/navier-stokes-scientificamerican-20261027.json)
- mayhem: [seal navier-stokes](https://github.com/DavidWise01/mayhem/blob/master/seals/navier-stokes.dlw), [seal millennium-prize](https://github.com/DavidWise01/mayhem/blob/master/seals/millennium-prize.dlw), [ad](https://github.com/DavidWise01/mayhem/blob/master/ads/ad_navierstokes.html) (hash seals and an ad; no mathematics)

## 7. Spheres with fluid names (pages, no mathematics checked here)
[the-vortex-ring](https://github.com/DavidWise01/the-vortex-ring) · [the-coriolis-drain](https://github.com/DavidWise01/the-coriolis-drain) · [the-cosmos: fluid dynamics piece](https://github.com/DavidWise01/the-cosmos)

## Where the outside world stands (2026-12-10)
- Forced blow-up (an outside push keeps acting): published Sept 8 with a Lean check; disputed on credit and on whether the formal statement matches.
- Unforced blow-up (Alpöge and Buckmaster, Nov 20): claimed; the Lean part is an IF-THEN ("if a special self-similar profile exists, blow-up follows"); the certificate that would show the profile exists is not released. Not proven, not disproven.
- Nothing on this account proves or disproves either.

---

## v0+1 (2026-12-10) appended
- **A real solution that now runs here**: `tests/abc_flow.py` re-runs quanta ADA-159R's exact ABC flow on the periodic box as part of the gate. Ratios 3.999 / 4.000 / 4.000, the same as its certificate, from independent code. LIT.
- **Lean inside pages, account-wide**: 29 pages hold Lean (sapph-i-on 26, cern 3); **none mentions Navier–Stokes**. One axiom, `center_null` in sapph-i-on's toroid page, is false as intended and does not compile as written. Full record: `records/HTML_LEAN.ascii`.
- **The ring's own page now links here** (3 lines added to its index.html, 0 removed).

## v0+2 (2026-12-10), appended
- records/lean-in-pages.tsv: every Lean block pulled from a page, with its compile result
- records/pages-over-3mb.tsv: all 30 pages over 3 MB in the account, with md5s; none hold Lean
- graveyard/the-axis-blow-up.md

## v0+3 (2026-12-10), appended
- tests/radial_axial.py: the 2D (radius + height) friction test, exit code read by the gate
- graveyard/the-step-that-lived-in-the-fail-branch.md, graveyard/the-compiler-that-was-not-there.md

## v0+4 (2026-12-10), appended
- tests/uneven_steps.py, tests/carrying.py (gate steps 6, 7)
- graveyard/the-test-that-wanted-infinity.md, graveyard/the-ad-template-with-a-fixed-name.md

## v0+5 (2026-12-10), appended
- tests/swirl_carry.py, tests/box2d.py, tests/shock.py (gate steps 8, 9, 10)
- graveyard/the-blow-up-posing-as-a-leak.md

## v0+6 (2026-12-10), appended
- requirements.txt, tests/preflight.py, tests/known_bad_requirements.txt
- scripts/gen_box_lean.py (writes the Box2D proof), lean/KnownBad7.lean (generated)
- tests/swirl_builds.py (gate step 11); graveyard/the-box-that-thought-it-was-a-can.md

## v0+7 (2026-12-10), appended
- tests/swirl_matched.py (gate step 12; `study` mode for the resolution study), records/resolution_study_v0p7.txt

## v0+8 (2026-12-10), appended
- tests/sharpening.py (gate step 13; `uniform N T` / `mapped N T` study modes), records/sharpening_v0p8/ (7 runs)

## v0+9 (2026-12-10), appended
- tests/inside_peak.py (gate step 14; `sheet N T`, `moving N T`, REMAP=plm), lean/KnownBad8.lean, records/inside_peak_v0p9/
- graveyard/the-regrid-that-made-its-own-sheets.md

## v0+10 (2026-12-10), appended
- csrc/kernels.c, tests/compiled.py (gate step 15; `sheet N T`), tests/weighted_regrid.py (gate step 16; `moving N T`)
- records/compiled_v0p10/ (static 256 / 384 / 512, energy-weighted moving 128)

## v0+11 (2026-12-10), appended
- tests/tstar.py (gate step 17; `run N T [state]`, `fit logs…`), records/tstar_v0p11/, records/calls-v0p11.md (rules set before the fit)

## v0+12 (2026-12-10), appended
- tests/focused.py (gate step 18; `run N T`, FOCUS=gentle|hard), records/focused_v0p12/, saved states in /home/claude/states/

## v0+13 (2026-12-10), appended
- tests/sheet_shape.py (gate step 19; `fit logs…` = length vs thickness rates), records/focused_v0p13/g512.txt,
  records/calls-v0p13.md (scored), saved state /home/claude/states/focused_gentle_N512_state.npz

## v0+14 (2026-12-10), appended
- tests/sheet_wide.py (gate step 20; `run N T DTDIV TAG` keeps snapshots, `read DIR` re-reads them), records/wide_v0p14/,
  records/calls-v0p14.md (scored), graveyard/the-ruler-that-measured-two-sheets.md, snapshots in /home/claude/states/snap_*

## v0+15 (2026-12-11), appended
- tests/extrapolate.py (step 21), tests/sheet_fwhm.py (step 22, `read DIR`), records/stripe_v0p15/ (fine and FWHM
  re-reads, both extrapolation tables), records/calls-v0p15.md (scored)

## v0+16 (2026-12-11), appended
- tests/resume_fine.py (resume a finer grid from a snapshot), tests/resume_check.py (gate step 23),
  records/late_v0p16/g1024_from768_t045.txt, snapshots /home/claude/states/snap_g1024r/, records/calls-v0p16.md (scored)

## v0+17 (2026-12-11), appended
- records/depth_v0p17/ (1536 log, 1024 to 0.70 log, depth/width table, opposite-layer table), records/calls-v0p17.md,
  snapshots /home/claude/states/snap_g1536r/ and snap_g1024r/ to t = 0.70

## v0+18 (2026-12-11), appended
- records/verdict_v0p18/VERDICT.md (the window's verdict), tests/squeeze.py (gate step 24; `read DIR`),
  records/verdict_v0p18/ (768 to 0.70, squeeze table), records/calls-v0p18.md (scored)

## v0+19 (2026-12-11), appended
- lean SteadyRate + KnownBad9 (gate 2j), tests/switch_budget.py (gate 25), tests/budget.py (graveyard),
  records/past070_v0p19/, records/verdict_v0p18/ADDENDUM_v0p19.md, records/calls-v0p19.md (scored)

## v0+20 (2026-12-11), appended
- lean FitWindow + KnownBad10 (gate 2k), tests/pulse.py, records/three_grids_v0p20/ (1536 log, pulse log),
  snapshots /home/claude/states/snap_g1536b/, records/calls-v0p20.md (scored)

## v0+21 (2026-12-11), appended
- tests/peak_meter.py (gate 26; read / run), lean LastDrop + KnownBad11 (gate 2l), records/peak_v0p21/,
  snapshots /home/claude/states/snap_g1536c/ (0.8025-0.82 every 0.0025), records/calls-v0p21.md (scored)

## v0+22 (2026-12-11), appended
- tests/strips.py (gate 27), lean StripCount + KnownBad12 (gate 2m), records/strips_v0p22/, records/calls-v0p22.md (scored)

## v0+23 (2026-12-14), appended
- records/verdict_v0p23/ (VERDICT_082.md, 2048 log), tests/remap_save.py, lean NoBlowupFit + KnownBad13 (gate 2n), records/calls-v0p23.md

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
