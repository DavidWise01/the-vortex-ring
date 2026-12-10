# TOMBSTONE: step 4's first wiring (scripts/check.sh, v0+1 draft, 2026-12-10)
- WHAT IT WAS: `python3 ../tests/abc_flow.py | sed 's/^/   /' || fail=1`, meant to fail the gate when the ABC test fails.
- KILLED BY: its own known-bad. With the test broken in a copy, the test printed `ABC TEST: FAIL` and the gate still printed `GATE: PASS`.
- CAUSE: in a pipe, the shell reports the exit code of the LAST command. That was `sed`, which always succeeds.
- REPLACED BY: run the test, keep its own exit code, then print. Broken ABC now fails the gate; a known-bad quietly made true also fails it (2b counts 3 of 4 and stops the build).
- WHY IT'S KEPT: second time this gate passed a broken thing. Both times only a planted failure showed it. Every new check gets a planted failure before it is trusted.
