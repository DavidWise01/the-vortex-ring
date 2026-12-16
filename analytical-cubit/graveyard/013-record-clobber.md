# 013 · results-v0p6.json, overwritten by the gate (again)  (died 2026-12-15, v0+7)
WHAT IT WAS   the v0+6 scorer writing a fresh results file each run.
KILLED BY     a check of the record after the v0+7 gate: the 200-draw keys were gone.
CAUSE         v0+6's fix keyed the 200-draw record by N, but the main scorer still replaced the whole file.
REPLACED BY   the scorer loads the record and merges its keys into it.
WHY IT'S KEPT a fix aimed at one writer missed the other writer of the same file.
