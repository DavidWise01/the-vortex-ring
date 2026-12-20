# 111 · matching survivors across records by (line, change, kind) (mutate_gate cc_class and check58, v0+56 to v0+58)
WHAT IT WAS: how the CI replay and the fixture measurement were joined back to the mutation record. A survivor was "caught by CI" if every replay row with its line, change and kind was caught.
KILLED BY: the measurement's one "trips differently" row. Line 303 holds two `2`s, so it has two "2 → 3" mutants. One of them CI catches: with a real log the guard from v0+56 fires. The other it doesn't. The join couldn't tell them apart, so neither was counted as CI-caught. The caught one was then measured as a fixture and showed up as "different".
CAUSE: a line, a change and a kind don't name one mutant when the same constant appears twice on a line. 98 was the same mistake: a key that looks unique and isn't.
REPLACED BY: a survivor's position among the record's survivors (surv_index), the order both the replay and the measurement write in. The fixture rows carry it as "i". After the fix: CI 42, own-fixture 79, and 0 tripping differently.
WHY IT'S KEPT: Three versions joined records on a key that was never unique. The first two never collided.
