# v0+56 calls · committed alone and pushed alone, before any run

## Flags first
- **Tags go on survivors, not on reasons.** Several reasons cover both kinds. E15 backs machines' two `maxsplit 1 → 2` mutants on line 14: the `##[` split keeps its `[0]` for every string (equivalent), the `CLEAN: FAIL` split's `[1]` changes when the text appears twice (data). E22 backs blind_sweep's centring (equivalent) and RS, which `--build` would change (not equivalent).
- **"Equivalent" is read strictly: no input in any mode can kill it.** A mutant that only `--build`, a second argument, or another record could expose is *data-equivalent* here. Mode counts as data.
- **E6 is data-equivalent, and its Lean proof covered less than the code needs.** variant_verdict's `max(…, 0)` sits inside a `min` over every other variant, in the branch where not all are in band. One in-band variant there makes the floor bind. Floor's theorem was stated for out-of-band values only.
- **Scores:** per script, from each script's latest mutation record. A killed mutant is CAUGHT; VISIBLE and SILENT are survivors. Score = killed ÷ (total − equivalent). machines appears in two records; v0+54's counts.
- **check_clean.py is named by most gate lines added since v0+46**, so its base run may be long. I'll measure before running it, and sample it too if a full run costs more than an hour.
- **known_bad_steps.py: a random sample of 10 of its mutants, seed 56.** That is a sample, so its rate comes with a 95% Wilson interval.

## Calls
| # | call |
|---|---|
| S1 | fewer than 1 in 10 of all survivors across the records is truly equivalent |
| S2 | a constructed input (an in-band and an out-of-band variant together) kills variant_verdict's floor mutant |
| S3 | known-bad: three data-equivalent survivors deliberately tagged equivalent (E1's float edge, E6's floor, machines' `CLEAN: FAIL` split) are each refuted by a constructed input |
| S4 | removing the equivalents from the denominators raises no script's score by more than 6 points |
| K1 | check_clean.py's gate lines take over 20 s per base run; kernel_spreads and kernel_variants each finish their full first run in under 5 minutes |
| K2 | of known_bad_steps' 10 sampled mutants, at least 5 that land in code under test are caught |
| L190 | `Centring.numerator_indep`: over integer pairs, if Σ(aᵢ − m) = 0 then Σ(aᵢ − m)(bᵢ − c) is the same for every c; by induction, no Mathlib, propext and Quot.sound at most |
| L191 | control: without Σ(aᵢ − m) = 0, the numerator does depend on c (a concrete case by decide) |
| L192 | KnownBad57, "the centring constant c changes the numerator": 2 concrete claims, both rejected by decide |
