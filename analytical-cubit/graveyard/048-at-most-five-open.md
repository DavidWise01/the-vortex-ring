# 048 · "Flagged and not cleared by measurement at 1×: at most 5 verdicts" (v0+34 call Z4)
WHAT IT WAS: The call that a bound plus last turn's five long-double clearances would leave few verdicts unresolved.
KILLED BY: the count: 8 open after clearing 10 by measurement: v0 A1 A2 A4 A5 A6, v0+21b S2 S3, v0+9 instrument.
CAUSE: All 8 live in scorers that don't use the five-level stepper, so the long-double switch can't reach them. The bound's step count there comes from run time alone (≈ 2.5e5 for a 0.5 s scorer), which is a ceiling for any stepping, not a count of real steps.
REPLACED BY: the open list, printed by name in the gate (line 4an) and on the page.
WHY IT'S KEPT: A screen that can only clear what one tool can measure leaves the rest open. It has to say so, not round it to zero.
