# 078 · gate lines 4al and 4aq accepting their scripts' two outputs in any order (v0+32 / v0+37 to v0+47)
WHAT IT WAS: `out=$(script --self-test; script)` then greps for the self-test's PASS and for the main verdict, anywhere in out.
KILLED BY: the full operator mutation of v0+47. Flipping `argv == ["--self-test"]` made each call do the other's job. The same lines came out in the other order, and both lines passed (VISIBLE in superseded L26 and variant_verdict L29).
CAUSE: The two commands' outputs were pooled before checking, so the gate could see what was printed but not which call printed it.
REPLACED BY: the self-test line must be the first line of the pooled output (head -1), in both.
WHY IT'S KEPT: Every gate line built as `$(a --self-test; a)` has this shape. 4al and 4aq are now pinned; the others are not.
