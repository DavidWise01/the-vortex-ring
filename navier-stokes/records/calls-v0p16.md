# Calls for v0+16 (2026-12-11), written before any re-read, run or plot
## 1. Earlier tests re-run on the WIDTH (half-depth width of the eta trough), snapshots on disk
- F1 flattening holds by width: length2 shrinks slower than width on all three grids over 0.375-0.50 (ratio < 0.9). ~55%
- F2 and the ratio is the SAME on all three within 0.15 (unlike the wall meter's 0.39 / 0.45 / 0.62). ~45%
- W1 trusted window by width (neighbouring grids within 10% at every sample, 384-512 and 512-768) reaches t = 0.60. ~60%
- T1 same three T* rules on width: no T* (already seen last turn; the call is that it survives on 0.375-0.60 too). ~80%
## 2. Late-window grid — decided by item 1. Called: item 1 leaves t >= 0.55 open (width order ~1 there), so run it.
- L1 a 1024 run resumed from the 768 snapshot at t = 0.45 (state moved by the total-keeping overlap regrid) costs
  under 75 min for 0.45 -> 0.60. ~60%
- L2 at t = 0.60 its width is below 768's (0.00460) and the 512/768/1024 fit gives an order between 1.5 and 3. ~40%
- L3 the transfer itself: width at t = 0.45 on 1024 right after the transfer is within 1% of 768's (0.00779). ~70%
## 3. Why the wall widens while the ditch narrows
- P1 the wall's 10% end sits on the FAR side's shallow tail, and the tail is longer on finer grids (the far-side level
  moves); the wall meter measures something real (the tail) but not the sheet. ~55%
Flagged before the run: L1 says "overlap regrid". v0+9's graveyard (the-regrid-that-made-its-own-sheets) showed the flat
overlap remap invents sharp sheets from a staircase; the sloped (plm) remap did not. Both keep the total exactly. The run
uses plm. Item 1 left t >= 0.55 open (width order ~1, neighbour gaps not shrinking), so item 2 runs.

## Scored (appended; nothing above changed)
Item 1, width re-runs from snapshots:
- F1 HIT (LIT). 0.375-0.50: length shrinks at 0.54 / 0.54 / 0.59 of the width rate (384 / 512 / 768).
- F2 HIT (LIT). The three ratios agree within 0.05 (the wall meter gave 0.39 / 0.45 / 0.62). Aspect length/width 4.2 -> 5.8.
- W1 HIT, but weaker than it sounds (AMBER). Neighbouring grids within 10% by width at every sample to 0.60 (worst
  -7.6%). Being within 10% is not convergence: past 0.55 the 512-768 gap was not smaller than the 384-512 gap.
- T1 HIT (LIT). Same three rules on width, 0.375-0.60: no T*. Rates 3.98 / 4.13 / 4.46.
Item 2 (run, because item 1 left t >= 0.55 unconverged):
- L3 HIT (LIT). 768 -> 1024 at t = 0.45 by the sloped remap: total identical to 12 digits; width 0.007795 -> 0.007807
  (+0.15%); energy -3.4e-6 relative. Control: the flat overlap remap on the same move read the width 2.0% thinner
  and the steepest slope 11% steeper (the v0+9 staircase fault again); the point copy broke the total by 3.8e-5.
- L1 HIT (LIT). 0.45 -> 0.60 on 1024 took 3679 s (61 min) plus setup.
- L2 HIT (AMBER). t = 0.60: 1024 width 0.004466 < 768's 0.004596; 512/768/1024 order 1.87. Limit 0.00428
  (10-90% under 1% read jitter: 0.00372-0.00444), 4.1% below 1024. At 0.475-0.575 order 2.5-4.4, limit within
  0.3-2.0% of 1024. 384 as a 4th-grid check lands within 10% except t = 0.50 (10.1%). AMBER because 1024 is not
  independent before t = 0.45: it starts from 768's state, which carries 768's ~1% width error at 0.45.
Item 3, the wall at t = 0.50:
- P1 PARTLY RIGHT (AMBER). Not the far side of the ditch. On every grid, beside the steep wall, eta crosses zero and
  sits in a small opposite-sign shoulder (~8% of the trough depth, -13 to -19). The wall meter's run ends at that
  shoulder, so its 10% level falls in the FOOT where eta crosses zero. The foot broadens with refinement (10%-level
  point at s = +0.0019 / -0.0025 / -0.0034 from the steepest point on 384 / 512 / 768) while the trough itself
  narrows. The old meter measured something real (the foot plus the shoulder), but not the sheet's width.
