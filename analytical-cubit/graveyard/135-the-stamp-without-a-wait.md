# 135 · the stamp without a wait

**WHAT IT WAS.** v0+71's isolation search: touch a stamp, run the gate line, then list every path newer than the stamp. A write outside the line's copy would show as newer.

**KILLED BY.** Twenty runs of the hardest case, a `touch` on a fixed /tmp path straight after the stamp with no bash in between: without a wait, only 3 of 20 were named. A write that lands in the stamp's own clock tick is not newer than it.

**CAUSE.** The search trusted that "after" in time would read as "newer" on disk. File times move in ticks, and the stamp and a fast write can share one.

**REPLACED BY.** tests/isolate_v0p72.py: after the stamp, a probe file is rewritten every millisecond until its time is past the stamp's, and only then does the line start. The same 20 writes: 20 of 20 named.

**WHY IT'S KEPT.** v0+71 reported "0 paths outside" for all six lines. That result stands, because every line now passes the stricter search too. But for the first instants of each run, v0+71's zero was not a measurement. Tombstone 134 saw the same tick inside the copy and dropped the count; it didn't ask whether the outside search had the same hole.
