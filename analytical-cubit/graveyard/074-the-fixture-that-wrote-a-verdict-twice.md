# 074 · the first rebuilt verdict log (check_clean --fixture-log, v0+46, first draft)
WHAT IT WAS: a log rebuilt from records/verdicts.txt, one line per stored verdict, so the gate itself could run the verdict self-test.
KILLED BY: its own round trip: --verdicts on it gave 284 lines against the 283 stored (an extra "C1 SCORED LIT").
CAUSE: One real gate line, "C1 SCORED LIT  p 3 over p 1.5 / p 2 / Hann: LIT LIT LIT", yields a pattern verdict AND a script verdict. The rebuild wrote the pattern verdict once on its own and again inside the rebuilt script-verdict line.
REPLACED BY: script-verdict lines written first, then only the pattern verdicts they don't already yield; one regex (VPAT) shared by both modes.
WHY IT'S KEPT: Had 4ba checked only the flip self-test, this would have passed for the wrong reason: the unflipped log already failed. The plain compare on the rebuilt log is what caught it, the same trap as 069.
