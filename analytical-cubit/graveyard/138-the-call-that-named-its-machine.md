# 138 · the call that named its machine

**WHAT IT WAS.** v0+73's C1: "on runner A's kind of machine (EPYC 7763, if drawn), the simulator scale is at least 1.5× the numeric scale." A call that could only be tested if CI happened to assign one CPU model, worded as if it would.

**KILLED BY.** CI assigned an EPYC 9V74 and a Xeon 6975P-C, so C1 was scored "not tested", the same word as a call nobody checked. At v0+74 `tests/call_cpu_v0p74.py` reads the calls table at call time and refuses it by line: it names a machine without "on any job where".

**CAUSE.** CI draws its machine; the call was written for one draw. Seven CPU models have been seen in 214 jobs, and the one C1 needed came up in 49 of them.

**REPLACED BY.** Calls that name a machine say "on any job where …", name only models seen in a past job, and score **not drawn** when no job this turn is that machine. The check also refused the first draft of v0+74's own calls, whose H5 named its known-bad's unseen model; the call was reworded before it was committed.

**WHY IT'S KEPT.** Gate line 4cu still runs the check on v0+73's calls file and pins the refusal, so the rule can't be loosened without the old call passing.
