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

# Scores · appended after the runs (the calls above were committed alone as 902f72f, before any run)
| # | result | measured |
|---|---|---|
| T1 | **held** | 25 table rows tracked; the named list 28 → 3 (rec2, instrument, the 4bk header); 0 existing verdict lines changed |
| T2 | **held** | one "16x PASS" made FAIL in the real v0+52 log, and again in v0+53's: exit 1, the compare |
| T3 | **held** | `TB precision_probe Z2 :: PASS FAIL`, gate passes |
| C1 | **held here** | `CALLS ORDER v0p53: held · first commit touches 1 file · its parent is v0+52's last commit`; CI pending |
| C2 | **held** | v0p50 17 files, v0p51 24, v0p52 16 (15 others, as the flags said): all broke on rule (a), all with the right parent |
| C3 | **held** | scratch repo: calls committed with records → not alone; calls alone but after the records → alone, not first of its turn; control → both hold |
| L181 | **held** | `Window.prefix_holds_since_pin`: induction on the list, propext + Quot.sound; first attempt compiled |
| L182 | **held** | `Window.full_listing`: propext only |
| L183 | **held** | KnownBad54: errors 2, by-decide 2 (gate line 2bb) |

**[nobody asked] My own clone was shallow too.** The first real run of calls_order.py refused: "shallow clone: no history to read". The working clone held 149 commits; unshallowing brought 151. Its shallow guard was written for CI and caught here first.

**[nobody asked] The picture's first check was a tautology.** The seed packet's "petals drawn = petals printed" compared one variable with itself. It now counts petals from the drawn shape (separate arcs on a ring at 80% of the radius).

## GATE
GATE: PASS, 660 lines. Verdicts, as a multiset: +7, −0 (CALLS ORDER ×6, the TABLE self-test), each reviewed; record 352 → 359 (the 25 TB rows went in before the gate, from v0+52's log, so the gate's own self-tests could be built from records that already followed the rule). Untracked: 3, all named, none new. On the real log: VERDICTS PASS, both flips caught (exit 1), FRAME, UNTRACKED and TABLE self-tests PASS, round trip through a scratch path. Whole-log diff against v0+52: every difference is this turn's. 3b: 668 → 672 = Window's 3 + 1 that Lean generated from `omega` (`prefix_holds_since_pin._proof_1_1`).

## v0+53b · CI
Run 50554676793 on 430dfff (pushed together with 902f72f, so CI ran once): gate (A) on AMD EPYC 9V74, gate (B) on Intel Xeon 6975P-C, both success. In each job's log: GATE: PASS; VERDICTS: PASS (359); TABLE SELF-TEST on the real log gate.log: PASS; **CALLS ORDER v0p53: held**, read from full history (fetch-depth 0). **C1 held in CI.** ci_watch: PASS. Harvest afterwards: read 69 of 69 runs since the pin, 136 jobs, 7 CPU models, 0 disagreements; --check PASS. This commit's subject starts `analytical-cubit v0+53`: it is the parent that v0+54's calls commit must sit on.
