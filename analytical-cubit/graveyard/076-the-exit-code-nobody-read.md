# 076 · gate line 4ba reading only the verdict self-test's printout (v0+46, first draft)
WHAT IT WAS: 4ba grepped "SELF-TEST (one verdict flipped): PASS (caught)".
KILLED BY: the re-run fault on check_clean line 205: reached, SILENT.
CAUSE: v0+45's rule took the last comparison on that line, `rc == 1` inside sys.exit(…). Flipped, the script still prints PASS and exits 1. 4ba ran it inside `$(…; …)`, which keeps the output and drops the exit code.
REPLACED BY: 4ba also requires "SELF-TEST exit code 0". Re-run: CAUGHT.
WHY IT'S KEPT: Most gate lines have the same shape. A fault that only changes an exit code is invisible to every one of them.
