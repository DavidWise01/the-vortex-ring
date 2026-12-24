# 149 · the gate writes what it reads

**WHAT IT WAS.** Two commits that let the gate's own rewrites of tracked records into the repository. v0+81b staged the whole folder after this sandbox's gate had rewritten records/results-v0p3.json (its R4 moved 2.22e-15, inside tolerance). v0+82's new gate lines 4dk and 4dl wrote records/strace-local-v0p82.json and records/heap-local-v0p82.json on every gate run, not only when asked.

**KILLED BY.** Two CI controls. On the v0+81b run (51623099403) CI EXPECT failed: the runners reproduce the v0+24b value of results-v0p3.json, so their CLEAN and REPORT lines read "1 tracked file rewritten" and "largest move 2.22e-15" where the record expects none. I did not watch that run, so it sat red. On the v0+82 run (51636679326) CLEAN failed on both jobs: the gate passed, then found that it had changed two tracked records.

**CAUSE.** `git add analytical-cubit` stages whatever the last gate left in the tree, and I read `git status` for files I expected rather than for ones I didn't. In the new scripts I copied v0+81's record-writing without its `--local` guard.

**REPLACED BY.** results-v0p3.json restored to its v0+24b value. 4dk and 4dl write their local records only with `--local`, run outside the gate. Both failed runs are acknowledged in records/ci_seen.json with these reasons. Before a commit, the staged list is checked for any results-*.json, and the b-commit's own CI run is waited for.

**WHY IT'S KEPT.** Both controls worked. The failure was mine twice over: once in what I staged, once in not watching the run that would have told me.
