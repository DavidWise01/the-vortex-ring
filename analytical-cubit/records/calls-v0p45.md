# v0+45 calls — written before any run (2026-12-18)

## Flags first
- **"The code that prints the verdict" needs a mechanical stand-in, fixed now:** the LAST numeric comparison (rule 2 of v0+44:
  dict-key reads allowed; argv and other string operands skipped; single-line only) at or before the script's last `print(` line.
  If that is the same line as fault 1, take the one before it. The 16 sites are listed below, before any mutant runs.
- **The 233-verdict compare only reads one-token lines** (`A1 PASS`, `C1 SCORED LIT`). A script's own verdict line
  (`VARIANT VERDICT S1: … → cleared`) never entered it, which is where blind spot 2 lived. Extension: from each indented script line,
  keep its label and ONLY its verdict words (PASS, FAIL, cleared, NOT cleared, CAUGHT, SILENT, kept, FLIPPED, LIT, DEAD, …), never its
  numbers, which jitter in the last digits across CPUs. Measured before writing it: 49 such lines in the v0+44 gate log, identical to
  both CI jobs' logs once lines naming a cpu (2, CI-only, machine-specific by design) are left out.
- **The harness scores the extension too:** after a mutant's gate lines run, every extracted verdict line whose label appears in the
  baseline must appear unchanged; a change there scores CAUGHT-BY-COMPARE (the gate line passed, the compare would fail).
- (A stray `cat` in my first attempt to write this file hung on stdin and was stopped; it had run nothing but the site computation.)

## Calls
| id | call | confidence |
|---|---|---|
| S1 | every one of the 16 scripts has a second site under the rule | medium |
| S2 | with gate lines alone (no extended compare), the second faults are caught in fewer scripts than the first faults were (< 16) | medium |
| S3 | the extended compare catches at least one second fault that no gate line catches | medium |
| S4 | at least one second fault survives both (SILENT): a fault in printing code that changes nothing printed | low-medium |
| V1 | the extended compare passes on the unmutated v0+44 log and on both CI logs | high |
| V2 | KB: S1's line flipped from "→ cleared" to "→ NOT cleared" in a gate log fails the extended compare; the old 233-line compare passes it | high |
| L155 | Lean: for natural numbers, decide (a ≤ b) = !decide (b < a) at EVERY a, b (the flip is an exact negation) | high |
| L156 | Lean: so the flipped comparison differs from the original at every input, e.g. at (0, 0) | high |
| L157 | KnownBad46: "a flipped comparison can leave every answer unchanged" (fails at (0,0)), and "flipping < to <= changes every answer" (they agree at (0,1)) | high |

## The 16 second sites (computed from source, before any run)
- blind_sweep.py: L42 >= (fault 1 was L24; last print L59): `res.append(dict(case=f"{h['scorer'].replace('run_calls_', '')} {h['tag']}", k=k, covered=b`
- check_clean.py: L175 == (fault 1 was L33; last print L178): `print("SELF-TEST (one verdict flipped):", "PASS (caught)" if rc == 1 else "FAIL (missed)")`
- ci_watch.py: L35 < (fault 1 was L20; last print L39): `elif pend: seen["checked_through"] = max([since] + [d for d in done if d < min(pend)])`
- drift_screen.py: L157 <= (fault 1 was L23; last print L161): `same = same and not S["g1_fail"] and S["max_ratio"] is not None and S["max_ratio"] <= 1`
- jump_sim.py: L66 > (fault 1 was L19; last print L67): `r = [c for c in S["law"] if c["D_sim"] > 0]`
- kappa_sweep.py: L46 > (fault 1 was L27; last print L48): `nz = [r for r in O if r["D_LD"] > 0]`
- kernel_spreads.py: NO SITE (no other single-line comparison before its last print; fault 1 was L24)
- kernel_variants.py: NO SITE (no other single-line comparison before its last print; fault 1 was L32)
- known_bad_steps.py: L50 != (fault 1 was L30; last print L51): `for s, t, a, b in rows: print(f"   {s:16s} {t:5s} 1x {a}  16x {b}" + (f"   (excepted: {EXC`
- ldx_sweep.py: L42 == (fault 1 was L17; last print L43): `rr = [r for r in S if r["R"] == R]; top = max(rr, key=lambda r: r.get("stake_toward", r["s`
- machines.py: L54 == (fault 1 was L21; last print L56): `runs=hist, reproduced_by=sorted({x["cpu"] for x in hist if x["clean"] == "PASS" and x["rew`
- mode_policy.py: NO SITE (no other single-line comparison before its last print; fault 1 was L12)
- norms.py: L20 > (fault 1 was L16; last print L20): `print(f"NORMS: {len(o)} scorers · largest {o[0][0]} {o[0][1]['norm']:.3e} · dot5 largest {`
- sign_modes.py: L42 <= (fault 1 was L21; last print L53): `v = {(r["scorer"], r["tag"]): (r["D_LD"], get(r)) for r in O}; cov[mode] = {str(k): sum(dl`
- superseded.py: L31 != (fault 1 was L22; last print L38): `ok = ok and all(problems([dict(base, **x)]) != [] for x in ({"kind": "round-off", "stake":`
- variant_verdict.py: L25 == (fault 1 was L16; last print L40): `out[t] = dict(recorded=rec, slack0=s0, variants=rows, cleared=(r0 == rec) and all(x["kept"`

## Note before the run
check_clean.py was edited (the extended compare) after its site was computed; the same code (`rc == 1` in the verdict self-test) moved from L175 to L195. The harness picks it by the same rule; the other 15 sites match the list above exactly.

## Scores (appended after the runs)
| id | result | measured |
|---|---|---|
| S1 | **broke** | 13 of 16 had a second site; kernel_spreads, kernel_variants and mode_policy have no other single-line comparison before their last print |
| S2 | **held** | gate lines alone caught the second fault in 4 scripts (drift_screen, ldx_sweep, superseded, variant_verdict), against 11 for the first fault on the first run and 16 after v0+44's fixes |
| S3 | **broke** | the extended verdict compare caught NO second fault that a gate line missed. The 3 VISIBLE mutants changed numbers and rows (kappa_sweep, known_bad_steps, norms), not verdict words |
| S4 | **held** | 6 SILENT. Traced (a line-hit tracer on the unmutated gate lines; positive control: all 3 VISIBLE lines hit): **5 are never reached** by the gate (blind_sweep:42, sign_modes:42 build-only; ci_watch:35, machines:54 record-update paths; check_clean:195 the CI-only verdict self-test). **1 is reached and masked**: jump_sim:66 runs 13 times and flips every time, swapping which law cases count as reached, but only the COUNT was printed and it is 6 either way (6 of 12 have D_sim > 0) |
| V1 | **held** | extended compare: local v0+44 log 282/282; both CI gate sections (AMD EPYC 7763, Intel Xeon 6975P-C) 282/282; old compare 233/233 on all three |
| V2 | **held** | --self-test-verdict-flip: S1 → NOT cleared fails the extended compare; the old compare passes the same flipped log (233 identical) |
| L155 | **held** | `Flip.flip_exact`, 0 warnings |
| L156 | **held** | `Flip.flip_differs`, `Flip.at_zero` |
| L157 | **held** | KnownBad46: errors 2, by-decide 2 |

## Fixed in this turn
- jump_sim's SIM line now prints the reached cases, and gate line 4at pins them ([v5:S1,v7:P1,v9:instrument,v3:R2,v3:R4,v4:F4]).
  The masked second fault is now CAUGHT; the first fault still is. (Re-checking the first fault rewrote jump_sim's timing row in the frozen
  v0+44 record; restored from git.)
- The 5 unreached faults are not fixed: they sit in code the gate never runs by design (build modes, record updates, a CI-only step).
  They are covered, if at all, by rebuilding a record (check_clean's value compare) or by CI's own step.

GATE (local, v0+45): PASS · 2at errors 2 by-decide 2 · 4at holds with the reached cases pinned · 4az MUTATE GATE 2nd CAUGHT 4 · NO SITE 3 · SILENT 6 · VISIBLE 3 · verdict compare 283 (282 + the new 4az line, reviewed) · labels 73 · report: no number moved

## v0+45b · CI (appended)
CI run 50407882825 on 1fd074a: success, both jobs. Both landed on AMD EPYC (no Intel this run).
Each job: GATE: PASS · 2at errors 2 by-decide 2 · MUTATE GATE (v0+44) 16 of 16 · MUTATE GATE 2nd (v0+45) CAUGHT 4 · NO SITE 3 · SILENT 6 · VISIBLE 3 of 16 ·
VERDICTS: PASS (283) · the S1-flip self-test caught.
ci_watch: PASS · machines: 104 jobs since the pin, 7 CPU models, 0 disagreements · machines --check: PASS.
