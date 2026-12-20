# 109 · check_clean's first v0+58 mutation run: "0/81 arithmetic, 0/324 constant, 0/59 logic, 0/48 float" (records/mutants-v0p58-kinds.json, overwritten)
WHAT IT WAS: 512 mutants of check_clean run through its six gate lines, 818 s of work, and every one reported as not caught.
KILLED BY: the zeros themselves, then the record's own field: base_fail True.
CAUSE: I changed three self-tests' printed lines (each now reports "child output matched") and started the run before updating the three gate lines that pin those lines exactly. So the unmutated base already failed its gate lines, and no mutant could fail them "more". The harness saw this, wrote base_fail True into the record, and carried on measuring.
REPLACED BY: the three pins updated and check_clean's six gate lines run alone (pass) before the rerun. And the harness now stops: a build_kinds3 run whose base fails its own gate lines prints why and exits 1 without writing a record.
WHY IT'S KEPT: A field the harness wrote and nobody read. A control that records a fatal condition and carries on isn't doing its job.
