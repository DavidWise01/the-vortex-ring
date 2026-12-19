# 085 · v0+48's hand-drawn self-test range (scope "test"), counted from the `if … "--self-test"` line itself
WHAT IT WAS: the line range used in v0+48 to split survivors into self-test inputs (test) and code under test.
KILLED BY: call A1 in v0+49: the automatic range (the if's BODY only) disagreed on 2 of 26 superseded rows, both on line 26, `if sys.argv[1:] == ["--self-test"]:`.
CAUSE: The if's test is the dispatch: it decides which branch runs, so it's code under test. Mutating its slice changes behaviour, and those 2 mutants were caught either way, so no score moved.
REPLACED BY: mutate_gate.self_test_range: body[0].lineno to body[-1].end_lineno.
WHY IT'S KEPT: A boundary drawn by hand drifts by one line at a time, and a rule can't.
