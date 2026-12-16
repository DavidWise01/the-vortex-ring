# 019 · The known-bad that assumed one cause (v0+10, M5)
WHAT IT WAS: KNOWN-BAD M5: switch the push off during the exchange pulses, and the 2×2 model must stop asking for a fold (miss 28.75 by more than 20).
KILLED BY: its own run: it still asked for 19.13. Silent.
CAUSE: The known-bad was built on the very premise under test: that the push is the only reason for the fold. A known-bad that shares the hypothesis can't check it.
REPLACED BY: M5b: push AND hum both off gives f = 0.00 at P = 1.000000, which is noise as required.
WHY IT'S KEPT: Its silence was the finding. A known-bad should switch off everything that could cause the effect, not just the suspect.
