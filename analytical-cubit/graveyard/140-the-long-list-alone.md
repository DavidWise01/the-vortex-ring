# 140 · the long list, timed alone

**WHAT IT WAS.** v0+76's fourth yardstick, gate line 4cx: `np.trapezoid` over 200,001 points, the same call with the same array sizes that v0+75's profile found carrying 4d's extra CPU, repeated 4800 times in a tight loop. It was to scale the long-list part of a two-part forecast for 4d.

**KILLED BY.** Run 51429778215, two Intel Xeons (6973P-C, 6975P-C). 4cx ran 0.93× and 0.89× its time here; 4d ran 1.67× and 1.55×, and the two-part forecast missed by +74% and +73%. The profile running in the same jobs (gate line 4cv) put the miss in `np.trapezoid` again: 2.68× and 2.36× its time here, while every stepper function ran 0.82× to 1.12×. Per call: about 1.09 ms inside 4d on job A against about 0.58 ms alone; here, 0.41 ms inside 4d against 0.63 ms alone.

**CAUSE.** The profile named the function, and I took the function for the cost. The same call costs different amounts depending on what runs around it: the cost lives in 4d's context (memory, allocation, cache; not yet measured), not in the arithmetic.

**REPLACED BY.** Nothing yet. 4cx stays as a record of the isolated call; the next step is to time the call inside 4d without the profiler, and count page faults around it.

**WHY IT'S KEPT.** On v0+75's AMD jobs the profile's own trapezoid ratio (3.36×, 2.93×) used as the long-list scale did forecast 4d within 5%. That worked because it measured the call in context. A yardstick of the call alone does not.
