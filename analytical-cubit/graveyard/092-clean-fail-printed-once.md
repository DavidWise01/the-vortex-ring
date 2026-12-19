# 092 · "CLEAN: FAIL appears at most once in a CI job log" (v0+51, E15 as first drafted)
WHAT IT WAS: my reason why machines' split("CLEAN: FAIL", 1) equals split(…, 2): the line is only ever printed once.
KILLED BY: counting a real, passing job log (run 50501853494, both jobs): five times.
CAUSE: check_clean's own self-tests print "CLEAN: FAIL" when they tamper with a record. They run in the same CI step, after the real check.
REPLACED BY: what actually holds: the step runs under bash -e with the real check first, so in a failing job nothing prints after it. E15 measures both conditions from the workflow file.
WHY IT'S KEPT: The equivalence survived. The reason I would have written for it didn't, and it rests on step order now. Reorder that step, or add `|| true`, and the classifier's window silently widens.
