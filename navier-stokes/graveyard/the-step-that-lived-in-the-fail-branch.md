# the-step-that-lived-in-the-fail-branch  (v0+3, 2026-12-10)
WHAT IT WAS   Gate step 5 (radius + height test), inserted by searching for the last 'echo "GATE' in check.sh.
KILLED BY     Reading the gate output: no step-5 lines, yet "GATE: PASS".
CAUSE         The last 'echo "GATE' is the FAIL message inside `|| { ... }`. The step only ran when the gate failed.
REPLACED BY   Step 5 placed before the verdict line; its output is now in every run.
WHY IT'S KEPT A check that never runs looks the same as a check that passes. Read for the lines, not the verdict.
