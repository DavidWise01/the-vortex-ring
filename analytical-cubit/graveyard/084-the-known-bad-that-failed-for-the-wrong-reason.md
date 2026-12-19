# 084 · my first two runs of the STAKE_MIN edge known-bad (v0+49, before anything was recorded)
WHAT IT WAS: plant three STAKE_MIN values (next up, next down, ×10) in a copy of superseded.py and require the self-test to fail on each.
KILLED BY: the control I added on the second try, STAKE_MIN = 0.1 unchanged, which also "failed".
CAUSE: First run: my edit's `import math` went nowhere (the import line reads `json, math…` in another order), so every copy died of a NameError. Second run: the copies sat in /tmp, where the script can't find its records, so every copy died of a missing file. Each time, all three "failed": the expected result, for the wrong reason.
REPLACED BY: copies run from inside scripts/, with the unchanged value as the first row: 0.1 → exit 0, 9 of 9 checks; each planted value → exit 1, 8 of 9.
WHY IT'S KEPT: A known-bad without a known-good beside it can't tell "caught" from "broken". Same trap as 069 and 074, third time.
