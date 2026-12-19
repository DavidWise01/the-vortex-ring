# 095 · v0+52's calls for recommendations 1 and 2 (written after their measurements)
WHAT IT WAS: the calls file that is supposed to exist before any run of the turn.
KILLED BY: me, noticing when I went to write it: the widened label rule and both machines harvests had already been run.
CAUSE: I started measuring to decide how wide the rule should be, and the measurement turned into the work. Nothing stopped a run before the file existed.
REPLACED BY: calls-v0p52.md says so at the top. Those rows are marked as records, not calls; only the Lean and gate calls were made before their runs.
WHY IT'S KEPT: A call written after its result can't break, so it measures nothing. Labelling it as a record keeps the scoreboard honest. The next step would be a check that the calls file's commit time precedes the record files', which the repo can't see yet: everything lands in one commit.
