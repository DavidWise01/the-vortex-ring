# the-ruler-that-measured-two-sheets  (v0+14, 2026-12-10)
WHAT IT WAS   sheet()'s length: the extent of every point along the tangent where the slope is above half its peak,
              in a +-0.12 window (tests/inside_peak.py, v0+9). Used for v0+13's "length vs thickness".
KILLED BY     A contiguous re-read (tests/sheet_wide.py): from t ~ 0.35 on, the old length is ~2.1x the contiguous one,
              on every grid. The profile along the tangent at t = 0.45 (gentle 512) shows why: the main sheet runs
              -0.02..+0.02, then the slope dips to 0.20 and rises again to 0.73 at -0.04. Two strips, counted as one.
CAUSE         "Above half" was taken over the whole window, not as one unbroken run. Known sheets in the gate were
              single strips, so the calibration could not see it.
REPLACED BY   length2: the unbroken half-max run around the steepest point, +-0.25 window, and a count of ends found.
WHY IT'S KEPT It passed its calibration to 0.3%. The fault was in what the calibration shapes were, not in the arithmetic,
              and v0+13 also blamed the wrong thing (a window cap) for an odd reading. Both mistakes are worth seeing.
