# v0+53 calls · committed on their own, before any run of this turn

## Flags first
- **What "calls before runs" will mean, so a gate can check it.** For a calls file `records/calls-v0pNN.md`: (a) the commit that first adds it touches that file and nothing else; (b) that commit's parent is the previous turn's last commit, whose subject starts `analytical-cubit v0+(NN-1)`, so every other change of this turn lands after it. This file's own commit is the first one under that rule. Earlier calls files can't meet it, and calls-v0p52.md (first committed with 15 other files) is the known-bad from real history.
- **CI's checkout is shallow** (`actions/checkout@v4`, default depth 1), so it has no history to check. It needs `fetch-depth: 0`, or the gate line fails in CI for the wrong reason.
- **The table pattern** reads only rows that start in lowercase, where neither the pattern verdict nor an SV label can match, so it can't change an existing verdict line. The rows' trailing notes (Z2's "excepted …") are not part of what's tracked: name, tag, the 1x word, the 16x word.
- **New gate-line headers must not say PASS or FAIL** (096).
- **One push at the end**, so CI runs once; the calls commit stays local until then. Its commit time and its ancestry are what the gate reads, not the push.

## Calls
| # | call |
|---|---|
| T1 | the table pattern tracks exactly 25 rows on the gate log; the named list falls from 28 to 3 (rec2, instrument, the 4bk header); 0 existing verdict lines change |
| T2 | known-bad: one "16x PASS" flipped to "16x FAIL" in a real log exits **1** (the compare), not 3 |
| T3 | the Z2 row, which already says "16x FAIL" (retired at 16x), is tracked as PASS FAIL and the gate still passes |
| C1 | the ordering check passes for calls-v0p53.md, in the gate here and in CI |
| C2 | it fails calls-v0p52.md, v0p51 and v0p50, every one on rule (a) |
| C3 | it can't pass a calls file whose first commit sits on the wrong parent: a second known-bad, built in a scratch repo, where the calls commit is not the first of its turn |
| L181 | `Window.prefix_holds_since_pin`: for a list sorted newest first, if some run in a prefix is older than the pin, every run in the list at or after the pin is in that prefix. A real induction, no Mathlib; propext and Quot.sound at most |
| L182 | control `Window.full_listing`: the whole list holds every run since the pin with no condition |
| L183 | KnownBad54, "a prefix that never reaches the pin still holds every run since the pin": 2 concrete claims, both rejected by decide |
