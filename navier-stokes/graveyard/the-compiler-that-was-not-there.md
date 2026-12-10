# the-compiler-that-was-not-there  (v0+3, 2026-12-10)
WHAT IT WAS   Gate step 1: "compile: errors=0 warnings=0", counted by grepping the compiler's output.
KILLED BY     A run without Lean on PATH. The command failed, printed no ': error', and step 1 reported a clean compile.
              The known-bads (which must produce errors) produced 0 and failed the gate — the alarm worked.
CAUSE         Counting errors in output cannot tell "no errors" from "no compiler".
REPLACED BY   A guard before step 1: no `lean` on PATH ~~> "GATE: FAIL". Its known-bad: run with PATH=/usr/bin:/bin.
WHY IT'S KEPT Silence was the good news, and silence is also what a missing tool sounds like.
