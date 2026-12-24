# 151 · the trim switch on the copy

**WHAT IT WAS.** Gate line 4df (v0+79, tests/trim_v0p79.py): four runs of 4d's copy, glibc's defaults, the trim threshold alone, the pair, and trim 0 (its known-bad, at least 1.8 × the probe's faults per call), each from an environment with every `MALLOC_*` removed. It found that this sandbox's pair was the fix and that either variable alone made things worse.

**KILLED BY.** A retirement, asked for in v0+83, not a failure. It cost 259 s of v0+82's 4,100 s local gate, and about 5 minutes a CI job. Its "default" copy had already stopped standing in for 4d here in v0+80 (0.06 faults per call against 4d's 749, tombstone 145).

**CAUSE.** Both CI jobs run the pair since v0+80, 4dj checks the declared environment, and 4dg keeps one run of 4d's own script on glibc's defaults. What 4df measured on the copy is now measured on 4d itself.

**REPLACED BY.** 4dg, 4dj, 4di, 4dk, 4dl, 4dm. tests/trim_v0p79.py and its records stay in the tree, unchanged and runnable (`--local`, `--check`). The deletion is listed in records/retired-lines.json and checked by gate line 4dn.

**WHY IT'S KEPT.** It found the pair. A gate that forgets which line found its fix can't say why the fix is there.
