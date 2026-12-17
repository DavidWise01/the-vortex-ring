# Calls · analytical cubit · v0+25 · 2026-12-16 (appended; v0 to v0+24c untouched)

## Rec 1 · every verdict's value and threshold as data
Survey first: the 221 verdicts come from exactly 221 call sites `scored(tag, cond, msg)` / `say(tag, cond, msg)`. In 196 the condition is a
comparison; 17 pass a constant (`True`: an instrument that only reports); 8 pass a name or a call computed earlier (opaque here).
**Method (STOP-FLAG: instrumentation by source transformation, not hand edits):** `tests/margins.py` loads a scorer, rewrites its syntax tree so
that every comparison inside a verdict's condition records its two operands under that verdict's tag, then runs it unchanged otherwise. The
scorer files are not edited, so no verdict can change by a slip of the hand. Each verdict is classed:
**numeric** (slack = the smallest |left − right| among the comparisons that decided it), **exact-match** (== / != on numbers: zero slack by
design, as K1), **categorical** (strings, booleans, e.g. the tie rule's "LIT" == "LIT"), **unconditional** (constant), **opaque** (no comparison
in the call). The margin theorem uses the SAME operands at REFINE 1 and 8: shift = their largest change; certified if 2·shift ≤ slack.
| id | call | scored by |
|----|------|-----------|
| D1 | The instrumented run prints the same 221 verdict lines as the gate (instrumentation changes no verdict) | verdict diff |
| D2 | At least 180 of 221 verdicts get a value-and-threshold record (numeric, exact-match or categorical) | margins |
| D3 | Of the numeric verdicts, at least 90% are certified by the margin theorem from REFINE 1 to 8 | margins |
| D4 | Exact-match verdicts are listed apart and none is counted as certified or uncertified | margins |
| D5 | KNOWN-BAD: a fabricated scorer whose comparison flips between two runs is classed "flipped", and one whose operands move by more than half its slack is "held-uncertified" | must make noise |

## Rec 2 · check every CI run, every turn
`scripts/ci_watch.py` lists every dot-gate run since the last one checked (records/ci_seen.json), with each job's conclusion, and exits 1
loudly on any failed job. It runs before every final reply. The gate runs its self-test.
| id | call | scored by |
|----|------|-----------|
| W1 | Run now, back to v0+21, it reports the two known failures (v0+22b job B, v0+24 job A) and exits 1 | ci_watch |
| W2 | After they're acknowledged in ci_seen.json (with the reason), a re-run exits 0 | ci_watch |
| W3 | KNOWN-BAD: a fabricated list with one failed job exits 1 | must make noise |

## Rec 3 · Lean: one feature level, one answer
| id | call | scored by |
|----|------|-----------|
| L95 | If two machines agree on every input at every feature level in a shared set S, then pinned to any level in S they give equal outputs | Lean |
| L96 | Pinning is what does it: the two machines below agree at level 3 on every input in range | decide |
| L97 | KNOWN-BAD (KnownBad26): "machines agree on all features" (they differ at level 4, the AVX-512 one), and "they agree at level 4 on input 1". Both FALSE | exactly 2 errors |

## Scores (appended after the runs; the calls above are untouched)
Instrument notes first: (1) the first table called v0+18 E4 "flipped" because the `all()` inside it stopped at a different element at the two
steps, while the verdict itself didn't flip. A verdict now counts as flipped only if its printed line flips; E4 is "held, a sub-comparison
changed". (2) 8 of the 221 printed verdicts never pass through `scored`/`say` (printed directly, or through a helper with another name: v0+1 B4
… B4d, v0+4b M6, v0+6b H1b/H2b, the probe's Z2), so the instrument can't reach them; they're listed in results-v0p25.json.
**D1 LIT:** instrumented, every scorer prints the same 221 verdicts. **D2 LIT:** 193 of 221 carry their value and threshold as data (174 numeric,
3 exact-match, 16 categorical); 20 are unconditional or opaque, 8 unreached. **D3 LIT:** of the 174 numeric verdicts, **161 certified (93%)**,
2 flipped (both instrument checks, v0+15 S0 and v0+16 W0), 1 held with a sub-comparison changed (E4), and **10 held without the certificate,
named:** v0+1 B7b · v0+6 H3 · v0+14 A1 · v0+16 W1, W3 · v0+18 E7 · v0+19 D2, A2 · v0+21b S2, S3. Most compare a quantity the step is known to move
(ripple fits, the π/Δ line, folds, kernel spreads at 1e-12). **D4 LIT:** exact-match verdicts (K1-like) listed apart, never certified.
**D5 PASS.** The sentence-parsing of v0+24 reached 57 verdicts; reading the comparisons themselves reaches 193.
Cost: the 8× instrumented run ≈ 55 min (one-off, scripts/margins_all.sh).
**Rec 2.** **W1 LIT** (back to v0+21: the two failed jobs, exit 1). **W2 LIT** (acknowledged with reasons in records/ci_seen.json: exit 0).
**W3 PASS** (self-test in the gate, 4ah).
**Rec 3.** L95 · L96 **LIT** · L97 **PASS** (KnownBad26 2/2).
