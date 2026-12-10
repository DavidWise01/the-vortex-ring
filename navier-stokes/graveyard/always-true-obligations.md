# TOMBSTONE: the three always-True Navier–Stokes conditions (positronic-law, v084)
- WHAT IT WAS: divergenceFree, pressureCoupled, energyBounded, each defined as `True`, bundled as "the actual Stokes obligations, kept explicit rather than asserted".
- KILLED BY: a kernel audit (2026-12-10) of every definition that returns True after any arguments; the same three were found by hand on 2026-09-14. Two methods agree.
- CAUSE: a condition that cannot fail carries no information. Every theorem resting on it is true and says nothing. ("if true = true then heck yes.")
- REPLACED BY: lean/AxisSwirl.lean T3/T4: a balance condition that CAN fail (a rising flow gains 1 per cell) and CAN hold (any stream-function flow).
- WHY IT'S KEPT: the file was honest about it in prose. The kernel needed to be told.
