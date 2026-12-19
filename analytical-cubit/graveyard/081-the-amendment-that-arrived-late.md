# 081 · the v0+48 swap run's first mutate_gate row (old SILENT, new SILENT)
WHAT IT WAS: the argument-swap result for mutate_gate.py, as the background chain first produced it.
KILLED BY: reproducing it by hand: the swap on mutate_gate's real `if "--self-test" in sys.argv:` makes each call do the other's job, which the new gate's pin must catch. The record showed line 261.
CAUSE: I queued kinds → swap in one background chain, then wrote the second amendment while it ran. The swap process started at 03:08:03, a moment before the amendment landed, and loaded the once-amended rule.
REPLACED BY: mutate_gate re-run alone with the twice-amended rule (--build-swap scripts/mutate_gate.py), with its row replaced and the race noted in the calls file.
WHY IT'S KEPT: Editing a program while a queued job is about to load it is a race, and "it was still running the step before" is a guess, not a check.
