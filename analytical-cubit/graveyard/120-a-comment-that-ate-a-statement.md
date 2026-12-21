# 120 · `…matched += same;   # v0+63: and no verdict row moved moved_ok += counts == mv and right` (check_clean --self-test-untracked, v0+63, first edit)
WHAT IT WAS: v0+63's fix for untracked runs 1–3: add "and no verdict row moved" to their `right`. The edit put its explanatory comment where the line's last statement had been.
KILLED BY: gate line 4bk, run alone before the mutation pass. Its pinned printed line said "rows moved as planted: 7 of 7". The self-test now printed "4 of 7" and still said PASS.
CAUSE: a `#` comment runs to the end of the line, so it swallowed `moved_ok += counts == mv and right`, the statement after it. The self-test's verdict (`ok`) didn't depend on that statement, so it kept passing. Only the printed count showed the loss, and only because the gate pins every printed line, not only the verdict word.
REPLACED BY: the statement back in place and the comment after it. The count reads 7 of 7.
WHY IT'S KEPT: it's the v0+58 lesson about reading output (graveyard 109's neighbour), caught in my own edit. A verdict that passes while the printed line next to it changes is a gap only a pinned output closes.
