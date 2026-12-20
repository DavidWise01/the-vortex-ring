# v0+57 calls · committed alone and pushed alone, before any run

## Flags first
- **Some "stubborn" survivors can't be killed by data through today's gate.** jump_sim's E23 survivors and kappa_sweep's E11/E12 live in modes the gate never calls, such as a second argument or `--build`. Adding an input to a self-test won't reach them. Killing them means the gate calls the mode, or the mode's logic moves into a function the self-test calls. I'll do whichever is cheaper, line by line, and say which.
- **"CI reads output" means a pinned expectation per command, not eyeballing.** The CI step will run each check_clean command and compare its printed lines with a record. Two kinds of text can't be pinned exactly: the log's file name and the machine's own CPU. Both are normalised by rule, and the rule is printed.
- **machines' v0+54 mutation outcomes predate line 11's new text (106).** I'm not rerunning them this turn.

## Calls
| # | call |
|---|---|
| C1 | all 6 of check_clean's named open gaps are caught by the gate after fixes (records/open-gaps-v0p57.json empty) |
| C2 | with CI comparing printed output as well as exit codes, the CI replay catches at least 10 more of check_clean's gate survivors than exit codes alone |
| C3 | known-bad: a copy of check_clean with one word changed in one printed message passes every exit-code check and fails the output check |
| J1 | jump_sim: at least 15 of its 31 survivors are caught after new inputs |
| J2 | kappa_sweep: at least 10 of its 21 survivors are caught after new inputs |
| J3 | known-bad: every survivor whose killing input was added to a self-test shows CAUGHT on the rerun; none that I targeted stays SILENT |
| K1 | jump_sim's and kappa_sweep's after-fix mutation runs each finish in under 10 minutes |
| L193 | `Split.first_piece`: for n ≥ 1, the first piece of a list split at most n times at a separator equals the first piece at n = 1; no Mathlib, propext and Quot.sound at most |
| L194 | control: at n = 0 the first piece can differ (a concrete case, by decide) |
| L195 | KnownBad58, "maxsplit 2 changes the first piece": 2 concrete claims, both rejected by decide |
