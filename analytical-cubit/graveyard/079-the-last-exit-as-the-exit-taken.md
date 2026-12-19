# 079 · "the last sys.exit in a script is the exit the gate takes" (third-fault rule, call T1, v0+47)
WHAT IT WAS: the rule for the third planted fault, fixed before the run: flip the LAST sys.exit(…) in source order.
KILLED BY: the run: reached in 7 of 16 scripts. The last exit in source is often a build mode's `sys.exit(0)`, a FAIL branch's `sys.exit(1)`, or check_clean's plain path, which the gate never runs (CI does).
CAUSE: Source order isn't run order. Scripts put the main print at the bottom, but their self-test and gate modes exit early, above it.
REPLACED BY: the sweep, declared after this result and flagged so: every sys.exit the gate's own lines reach, traced: 28 of 47, all 28 CAUGHT.
WHY IT'S KEPT: The rule was fair and blind, and it measured something true: 9 scripts' final exits are code the gate never runs.
