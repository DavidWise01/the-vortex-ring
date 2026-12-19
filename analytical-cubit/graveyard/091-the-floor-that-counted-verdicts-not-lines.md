# 091 · the frame's floor as "verdict lines + gate-line headers" (v0+51)
WHAT IT WAS: my first minimum line count for a gate run: 293 verdicts + 113 headers = 406.
KILLED BY: the synthetic control. Built from the real headers and the real fixture, it fell 2 under the floor and exited 2, where it should have passed.
CAUSE: 293 verdicts ride on 289 lines. Four lines each carry two verdicts: an SV line whose text also matches the pattern verdict. I counted verdicts where the floor needed lines.
REPLACED BY: fixture_lines(), the fewest lines that carry every verdict (already what --fixture-log writes), plus the headers: 402.
WHY IT'S KEPT: Only a control that should PASS could catch this. Every known-bad would have exited 2 either way, so a floor that was too high looked fine to all of them.
