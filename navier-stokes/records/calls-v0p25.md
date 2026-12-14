# Calls v0+25 (2026-12-14) — the conserving live solver, 30 recorded frames, Lean Conserve
Already SEEN before these calls were written (not scored as calls): the new solver's Σ rΓ drift on a scratch run
(~5e-15 at N = 48 and 96), and its energy at N = 96 (0.985 at t = 0.46, 0.85 at t = 2.15) with the MC limiter.
A minmod limiter was tried first and lost more energy (0.96 at t = 0.46); replaced (graveyard).

| id | call (written before the run) | scored | stamp |
|----|------|--------|-------|
| B1 | at N = 144, ν = 0, energy at t = 1.0 stays ≥ 0.90 of start | 0.9246 | LIT |
| B2 | in the browser, both modes run with no page errors, and the drift box reads below 1e-12 after ~9 s live | 0 errors; +5.8e-15 at t = 0.505 | LIT |
| B3 | the 2048 and 1536 frames at t = 0.805 put their peak in mirror bins (z ↔ 1 − z), within one bin | by the peak meter: 2048 z = 0.6857 (bin 65), 1536 z = 0.3100 (bin 29, mirror 66) — LIT. But the stored 96² frames cannot show it: both rings hit full scale (127) in both mirror bins, a tie | LIT (meter) / frames blind to it |
| B4 | gate 29's known-bad (a hole in the outer wall) is caught | drift 3.7e-3 vs < 1e-12 when sealed | LIT |
| B5 | the Lean namespace Conserve compiles on the first try | every proof went through first time, but one unused name gave a warning and the gate allows 0 | DEAD (gate caught it) |
| B6 | the frame recipe rebuilds the shipped t = 0.81 frame cell for cell | 0 cells differ | LIT (run first, to recover the recipe) |

Also seen: at N = 48 the live solver shows a brief spike (max |η| 395 at t ≈ 3.2) near the axis; not investigated this turn.
Score: 4 LIT, 1 DEAD (B5), B3 split; caught by a control: 1 (the zero-warning gate, B5).
