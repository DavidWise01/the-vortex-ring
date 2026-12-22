# 126 · call M5 as worded: "every caught mutant on the rewritten lines has a caught twin" (DROPPED, v0+64 → v0+66)
WHAT IT WAS: the counterpart rule from v0+65, applied to this turn's own rewrite of lines 103–104 and 108–109.
KILLED BY: its own run. Of 48 dropped caught mutants, 44 had a caught twin on the aligned line, and 4 had none: line 104's and line 109's `/ → *` and `2 → 1` on `tol / 2` and `tol2 / 2`.
CAUSE: this turn moved those expressions to the line above (`d_in = tol / 2`, `d2_in = tol2 / 2`). The rule looks for a twin only on the one new line it aligned. A token that moves to another line has no twin there by construction. Graveyard 125 is the same blind spot, found in older code.
REPLACED BY: `dropped_read_v0p66.py --current`. A dropped mutant with no twin on the aligned line passes only if a reading names its twin (line, change, place). The script checks that the named twin is the same token and is caught. All 4 are on lines 103 and 108, and all 4 are caught.
WHY IT'S KEPT: the call broke by its own measure. It's scored as broken and the replacement is named; it is not quietly reworded into a pass.
