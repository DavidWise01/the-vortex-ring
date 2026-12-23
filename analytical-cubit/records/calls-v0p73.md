# v0+73 calls · committed alone and pushed alone, before any run

## Flags first
- **What the nine lines have in common, read from v0+72's exit-hook log:** each runs one simulator script (run_calls_v1 … v10, five_level for 4ad), and every one of those imports the stepper `sim/dot5.py`, which advances a 5×5 state through many small numpy steps inside a Python loop. That is a third kind of work: small arrays, many calls, little time in any one numpy call.
- **So the label is "loaded dot5", measured, not a list of script names.** The exit hook gets one more field, whether `dot5` is in sys.modules. A first full gate of this turn runs with the hook; a gate line is simulator kind if any process in its gap loaded dot5, else numeric if numpy or scipy, else python. The kinds and the local times for the gate's own known-bad come from that run, so the gate reads a record written before it.
- **4cr runs dot5 itself:** a fixed ramp stepped through `d.run` for a fixed number of steps, about 3 s here. It prints no number from the physics (last turn showed what machine-dependent pins cost), only whether the state's norm stayed within 1e-6 of 1.
- **The pin audit compares two runners on the same commit.** Each CI run gives two jobs on two machines with identical code. Every gate output line is compared between the two; a line that differs, other than one naming a CPU, is machine-dependent. If check.sh at that commit pins the line, that difference fails a job. Stored: the differing lines of the last four runs (v0+71 and v0+72's three) and how many lines each comparison saw.
- **The Lean hypothesis is 0 < q.** With q = 0 the rule holds for every k (KnownBad74).

## Calls
| # | call |
|---|---|
| H1 | the hooked gate: exactly the gate lines that run a run_calls simulator or five_level (4ad, 4ai, 4b … 4o, and any others) load dot5; no other line does |
| H2 | this turn's CI, scaled by three kinds: 0 lines stand out on either job (over by 20 s and by 10%) |
| H3 | known-bad on this turn's CI: scaling the simulator lines by the numeric yardstick instead (4cr's scale dropped), the EPYC 7763-like slow-down reappears: at least 5 simulator lines stand out on any job where the simulator scale exceeds the numeric scale by more than 30% (AMBER: such a job exists this run) |
| H4 | the pin audit over the four stored runs: the only pinned line that differs between a run's two machines is 4cq's old-way count in run 51216041053, plus the lines of the job that crashed in run 51205884640 |
| H5 | known-bad: the audit, given run 51216041053's logs and check.sh as of 2767bf6, flags gate line 4cq by name; given this turn's CI and check.sh, it flags no pinned line |
| C1 | on runner A's kind of machine (EPYC 7763, if drawn), the simulator scale is at least 1.5× the numeric scale |
| C2 | scaled by three kinds, each job's gate total is predicted within 10% |
| L241 | `KMono.looser`: for 0 < q and k·q′ ≤ k′·q, `rule e f k q R D = true → rule e f k′ q′ R D = true`; no axioms |
| L242 | control: a quarter too loose (k = 5, q = 4) is caught at ε = 1/5, rel = 1/2, through the theorem from the tenth (11·4 ≤ 5·10) |
| L243 | KnownBad74: "a quarter too loose slips there" and "q = 0 is fine", both rejected by decide |

# GATE · appended
GATE: PASS · 1179 lines · 1524 s, through scripts/ts_tee.py · verdicts 573 → 580 (added 7, removed 0) · VERDICTS, FRAME, UNTRACKED, TABLE self-tests PASS · fixture log 580 lines, REPORT no number moved · LABELS 84 · VERDICT NAMES PASS (one new cut name, listed) · the hooked gate before it was cut at gate line 4ai by an environment restart; 4ai and 4m were rerun alone with the hook, and their lines and processes joined to the cut log (the cut run's own 4ai processes dropped), so records/gate-kinds-v0p73.json's 4ai and 4m come from a second sitting · records/gate-times-v0p73.json, for the harvest, comes from this gate alone

# Scores · appended after CI and the harvests (the calls above were committed alone as 6393aba and pushed alone; GitHub's log: 2026-12-23T02:47:49Z)
| # | result | measured |
|---|---|---|
| H1 | **broke** | 33 gate lines loaded dot5, but not exactly the run_calls and five_level lines: 4w (precision_probe) and 4ap (kernel_probe, kernel_variants) load it too; 4ad runs five_level through a launcher whose argv reads "x"; gate line 4 runs run_calls.py, the v0 simulator, which never loads it (tombstone 137). The kind is now what the hook measured |
| H2 | **broke** | run 51242360339: gate A (AMD EPYC 9V74) and gate B (Xeon 6975P-C) each have 2 lines standing out, the same two: 4ai (513 s against 428 expected; 420 against 356) and 4d (63 against 38; 52 against 32) |
| H3 | **not tested** (AMBER part broke) | the simulator scale exceeded the numeric scale by 14% on A and 4% on B, under the 30% the call needed; scaled as numeric, 3 and 2 simulator lines stand out |
| H4 | **held** | four stored runs: pinned lines that differ between a run's machines are run 51205884640's 4cp and 4cq (the job that crashed) and run 51216041053's 4cq (the old-way count), and no others |
| H5 | **held** | the audit flags 4cq when run 51216041053's old-way count is pinned again in a copy; this turn's run, added as a fifth, differs between its machines only on 4s (a printed build time, not pinned) |
| C1 | **not tested** | no EPYC 7763 was drawn (A: EPYC 9V74, B: Xeon 6975P-C) |
| C2 | **held** | three kinds: A predicted 1690 s, measured 1562 (−7.6%); B predicted 1286, measured 1267 (−1.5%) |
| L241 | **held** | `KMono.core`, `KMono.looser`: no axioms |
| L242 | **held** | `KMono.quarter_caught` through the theorem from `RelMono.catch_half` (11·4 ≤ 5·10): no axioms |
| L243 | **held** | KnownBad74: errors 2, by-decide 2 (gate line 2bv) |

**What 4ai and 4d say.** Across v0+71, v0+72 and v0+73 they stood out on every job but one (B in v0+72, a Xeon 6973P-C): five CPU models, every yardstick tried. The rest of the simulator family fits within 10% this time. So they aren't a kind; they are two lines whose time on CI runs past the scaled time here, this turn by 1.1× to 1.3× (4ai) and 1.5× to 1.8× (4d) against their kind's yardstick. That points at this machine or at what those two lines do here, not at CI. **[nobody asked]** An environment restart cut the hooked gate at gate line 4ai; 4ai and 4m were rerun alone with the hook and joined to the log. **The ledger's cost of the C1 call:** it could only be tested if the CI draw gave an EPYC 7763, which it didn't. A call that depends on the draw should be made on the runner that is drawn.

# v0+73b · CI
Run 51242360339 on fc6924a: both jobs passed, first time (gate A on AMD EPYC 9V74, gate B on Xeon 6975P-C) · the harvests: records/ci-kind-v0p73.json (three kinds: A −7.6%, B −1.5%, 4ai and 4d standing out on both) and records/pin-audit-v0p73.json, now five runs (this one differs between its machines only on 4s, unpinned); gate line 4cs repinned for the fifth run and run alone · harvests: unrun PASS, witness v0p73 held (live 214 pushes), CI watch PASS, machines 113 of 113, 0 disagreements · the ocho, the index row and WORKFLOW T632–T639 ride in this commit
