# v0+58 calls · committed alone and pushed alone, before any run

## Flags first
- **The 22 failure-text survivors are on four lines** (check_clean 248, 255, 260, 261), the diagnostics `--verdicts-lines` and `--verdicts` print when they fail. Some of the 22 can't be killed with today's records. Two of them, for example, slice the "missing" list at 5 lines and 120 characters, but records/untracked-verdicts.txt names only 3 lines, each short. Those stay data-equivalent, named.
- **"Show the planted failure still trips" needs something to compare.** A self-test that passes has already checked that its plant trips. The question is whether it trips the *same way* with the changed fixture. I'll add an opt-in detail channel (`CC_DETAIL=1`) that prints what each plant observed. The normal output doesn't change. A measurement compares the mutant's detail with the original's. "Same" backs a survivor; "different but still passing" means the test is too weak and gets a second fixture.
- **Source edits move line numbers,** so check_clean's mutation record and the CI replay are rerun on the new source.

## Calls
| # | call |
|---|---|
| P1 | after the self-tests compare their children's printed failure text, at least 15 of the 22 failure-text survivors are caught by the gate |
| P2 | known-bad: changing one failure message on each of the four lines (248, 255, 260, 261) makes the self-test that reads it fail, 4 of 4 |
| F1 | of the 63 own-fixture survivors still surviving, every one observes the same failure as the original under `CC_DETAIL=1`; none trips differently |
| F2 | known-bad: three fixture edits that make a plant harmless (the shorter test's x 1.0 → 1.5 plant turned into 1.0 → 1.0; a class's outside move turned into its inside move; the untracked plant's PASS turned into "pass") each make their self-test fail, 3 of 3 |
| K1 | check_clean's after-fix run finishes in under 20 minutes |
| L196 | `Observe.indistinguishable`: if obs ∘ p = obs ∘ q, every test t : γ → Bool of the observation gives the same answer for p and q; no Mathlib, no axioms beyond propext |
| L197 | control: an observation of (verdict, message) tells two programs apart that the verdict alone can't (by decide) |
| L198 | KnownBad59, "a check that reads only the verdict line sees every changed failure message": 2 claims, both rejected by decide |
