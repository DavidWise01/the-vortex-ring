# Second verdict: what this run shows, t = 0.70 to 0.82 (written 2026-12-11, v0+23; frozen)

Scope. The same one flow as VERDICT.md (records/verdict_v0p18): swirling water in a closed can, axisymmetric, from one
smooth start, solved with a scheme that keeps the swirl total exactly and the energy to time-step error. No viscosity.
Nothing here speaks about any other start, container, viscous water, or any time after t = 0.82.

What is measured, and how. Two measures of the sheet, read AT its strongest point (peak meter, gate step 26):
- depth: the largest |eta| — the steady measure;
- width: the half-depth width across the sheet there, along the local curvature's principal axis.
The older steepest-edge meter is retired for t > 0.775: at 0.80 it read a side strip 27% thinner than the sheet.

Grids. 768 (unresolved after ≈ 0.78), 1024 (to 0.80), 1536 (from 1024 at 0.70, to 0.82). Grid-scale zigzag share on
1536: ≤ 0.025 to 0.80, 0.03-0.06 over 0.805-0.82 — resolution starts to run out at 0.82.

What the sheet is. ONE connected piece above half its peak at every sample to 0.82 (gate step 27). Its crest is nearly
flat (within 1-2% along its length), so its highest point slides along it. Separate, weaker pieces (51-60% of the peak)
exist elsewhere in the lower half of the can.

Depth. Grows smoothly (1536: 667 at 0.75, 786 at 0.80, 833 at 0.82). Its growth rate FALLS: 7.4 (t 0.375-0.50),
4.4 (0.50-0.70), 3.2 (0.70-0.82) on both the 1024 and 1536 series.                       records/strips_v0p22/

Width at the peak. 0.70-0.80 rate 3.5 (1536), 4.1 (1024), up from ~2.7 before 0.70: a ×1.4 speed-up, not the ×2.6
that the retired meter suggested. Through 0.80-0.82 it holds at 0.0015-0.0026 (≥ 6 cells).   records/peak_v0p21/

Finite-time collapse. The three fixed rules (v0+11) on width AND on 1/depth, every grid, every series to 0.82: no end
time passes. The late-window T* = 0.803 (v0+20) rested on the retired meter and the run went straight through it.
Lean (NoBlowupFit, v0+23): one power-law blow-up D = A(T*−t)^(−β) has a rate that never falls, so the falling
depth rates 7.4 > 4.4 > 3.2 fit no such law, for any T* and β (model: exact fits, centre-point rates).

What this is and isn't. Evidence that in this can, from this start, through t = 0.82, the sheet stays one piece and its
strongest swirl grows ever more slowly, with no sign of a finite-time collapse. It is not a proof about the equations,
it says nothing past 0.82, and by 0.82 the finest grid run here is starting to lose resolution.

Open. The weaker separate pieces; why depth growth slows; whether the slowing continues past 0.82 (a 2048 run from
0.80 was started with this verdict and is reported separately, not folded in).
