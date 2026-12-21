# 115 · "VERDICT NAMES SELF-TEST (two labels sharing an opening before ': ', …)" (scripts/verdict_names.py, v0+60, first draft)
WHAT IT WAS: the printed label of the new name check's own self-test. It described its first known-bad in the natural words: "two labels sharing an opening before ': '".
KILLED BY: the name check, run on a log holding that line. It reported `cut, not listed: "VERDICT NAMES SELF-TEST (two labels sharing an opening before '"`. The label held a ": " inside its parenthesis, so the verdict parser would have cut it, the same mistake as REACH's.
CAUSE: the most natural way to describe the fault is to quote the fault. The parser can't tell a quoted colon from a real one.
REPLACED BY: "two labels sharing an opening before a colon". The check now passes on a log holding its own line, and a sixth cut name would fail CI.
WHY IT'S KEPT: a tool built to catch a mistake made the same mistake in its first sentence, and caught it. That's the case for running every new check on its own output before trusting it.
