# 073 · "the extended verdict compare will catch second faults the gate lines miss" (call S3, v0+45)
WHAT IT WAS: the bet that pinning each script's verdict words, across CPUs, would turn VISIBLE mutants into caught ones.
KILLED BY: the run: 0 second faults caught by the compare alone. The 3 VISIBLE ones changed numbers and table rows, and the compare drops numbers on purpose.
CAUSE: The compare was built to survive last-digit jitter across machines, so it can't see a change that IS a number. It does catch what it was built for: a flipped verdict word (self-test V2).
REPLACED BY: nothing yet. The compare stays, because it closes v0+44's blind spot 2 for good. The number-only changes are named in the record as VISIBLE.
WHY IT'S KEPT: Each observer has a blind side shaped like its tolerance.
