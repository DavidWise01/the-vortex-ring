# 128 · the first selection in the deleted-probe known-bad: "every mutant on the line whose change mentions 1.5, and every `* → /`" (twins_v0p67 --self-test, v0+67)
WHAT IT WAS: how the known-bad chose which caught mutants belonged to the deleted probe `and within(t, 10.0, 10.0 + 1.5 * d_in)`.
KILLED BY: its own result. One `* → /` found a twin with a score of 12, and the self-test failed. That mutant was on `1.25 * edge`, which the plant didn't touch. Its twin was itself.
CAUSE: a change's label names the operator, not where on the line it is. Two `*` on one line share the label `* → /`.
REPLACED BY: the mutants whose replaced text with 12 characters around it contains `1.5 * d_in`, the deleted text: 2, both with no twin. (Before that, the plant's rows also used whole lines while the record keeps 140 characters, so every line looked rewritten and the search ran across the whole file.)
WHY IT'S KEPT: a known-bad that picks the wrong things to plant can pass, or fail, for reasons that have nothing to do with the rule it tests.
