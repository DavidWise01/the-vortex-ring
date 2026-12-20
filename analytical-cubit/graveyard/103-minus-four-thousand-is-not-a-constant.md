# 103 · "every probe loop runs over a tuple of ast.Constant" (E26, first draft, v0+56)
WHAT IT WAS: E26's test that the kernel probe's keys are literals no environment variable can reach. It asked whether each loop runs over a tuple whose elements are all ast.Constant.
KILLED BY: E26 itself, which printed DEAD on its first run: "all over literals False".
CAUSE: in Python's syntax tree, -4000.0 is not a constant. It is unary minus applied to the constant 4000.0. The probe's first loop is over (-4000.0, -16000.0), so my test failed on a fact that was true.
REPLACED BY: ast.literal_eval on the loop's tuple. That accepts what Python itself would evaluate as a literal, including negative numbers.
WHY IT'S KEPT: Here the reason was right and the check was wrong, the reverse of 100. A check printing DEAD doesn't say which of the two is broken. Somebody has to read it.
