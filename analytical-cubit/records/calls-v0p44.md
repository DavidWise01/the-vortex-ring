# v0+44 calls — written before any run (2026-12-18)

## Flags first
- **Rec 1 can't run as written here.** A 2³²-entry list of real terms through a kernel fuel site needs ≥ 16 GiB of list alone; this box has
  7 GB. Substitute: a Rust `Vec<()>` (zero-sized elements) has a real length of 2³²+3 and occupies no memory. That puts the cast and the
  patch on a genuine 2³²+3 length, inside the patched kernel crate's own tests, but NOT through the fuel path. Stamped as such.
- **Rec 2 is scaled, not the full gate per mutant.** 16 scripts × a 15-minute gate ≈ 4 h. Each mutant runs only the gate lines that call
  its script (extracted from scripts/check.sh, run with the gate's own env and cwd, scored by the gate's own `|| fail=1`), plus a diff of
  those lines' output against an unmutated baseline. A fault outside those lines' reach (e.g. one only check_clean's verdict compare
  would see) shows as VISIBLE, not CAUGHT.
- **The fault rule is fixed before any run, to avoid picking easy targets:** in each script, the FIRST numeric comparison in source order
  (ast.Compare with <, <=, >, >=, ==, !=; skipping comparisons with a string or `sys.argv` operand) is flipped to its negation
  (< ↔ >=, <= ↔ >, == ↔ !=).
- Outcomes: CAUGHT (a gate line sets fail=1) · VISIBLE (gate passes, output differs from baseline) · SILENT (gate passes, output
  identical: a blind spot) · CRASH counted as CAUGHT only if the gate line fails on it.

## Calls
| id | call | confidence |
|---|---|---|
| M1 | every one of the 16 scripts yields a flippable comparison under the rule | medium |
| M2 | at least 1 of the 16 mutants is SILENT (the gate has a nameable blind spot) | medium-high |
| M3 | CAUGHT ≥ 9 of 16 | low-medium |
| M4 | harness KB: a toy script whose gate line greps its output, mutated, is CAUGHT; a mutant in dead code is SILENT | high |
| R1 | Rust: on `Vec<()>` of length 2³²+3, `len() as u32` gives 3 and `len().to_u32()` panics (should_panic test passes in the patched crate) | high |
| L152 | Lean: n ≥ 2³² ⇒ n mod 2³² < n (a charge cut to 32 bits undercharges) | high |
| L153 | Lean: the shortfall at n = 2³²+3 is exactly 2³² | high |
| L154 | KnownBad45: "a charge cut to 32 bits never undercharges" and "the shortfall is at most 1" | high |
    blind_sweep.py         lines 1  L24 <: x = [1.0, 1e-4]; dl = 1e-6; rel = abs(x[1] * dl); nrm = dl * math.hypot(*x); t1  
    check_clean.py         lines 1  L23 <: if abs(a) < PREC.get("zero", 0) and abs(b) < PREC.get("zero", 0): return True 
    ci_watch.py            lines 1  L19 ==: bad, _, _ = judge(runs, {"acknowledged": {}}); ok = bad == [(1, "gate (B)", "fai 
    drift_screen.py        lines 1  L22 ==: if row["slack"] == 0 or (float(v).is_integer() and float(b).is_integer()): retur 
    jump_sim.py            lines 1  L19 ==: if top == 0: return None 
    kappa_sweep.py         lines 1  L20 <=: return dict(kappa_cov=row["D_LD"] <= K * row["kappa"] * EPS * (1 + row["norm"]), 
    kernel_spreads.py      lines 1  L24 <: ch = max(abs(x - y) for x, y in zip(a[t], b[t])); out[t] = dict(change=ch, bar=B 
    kernel_variants.py     lines 1  L26 ==: if a[:1] == ["--self-test"]: 
    known_bad_steps.py     lines 1  L30 !=: if r[2] is None or r[3] is None or r[2] != r[3]: bad.append(r) 
    ldx_sweep.py           lines 3  L15 !=: flips = [x.get("result") != y.get("result") for x, y in zip(D[t], L.get(t, []))] 
    machines.py            lines 2  L21 ==: reproduced=bool(pinned and cpu and clean and clean.group(1) == "PASS" and rew == 
    mode_policy.py         lines 1  L12 <=: def clears(meas, sim): return sim is not None and meas <= K * sim 
    norms.py               lines 1  L16 <: ok = abs(v["expm_max"] - 3.0) < 1e-12 and abs(v["dot5_max"] - 0.5) < 1e-12 and v 
    sign_modes.py          lines 1  L19 ==: if a[:1] == ["--self-test"]: 
    superseded.py          lines 1  L21 >: if k == "round-off" and not (isinstance(e.get("stake"), (int, float)) and e["sta 
    variant_verdict.py     lines 1  L16 <=: return {"S1": (s1 <= bound, abs(bound - s1)), 

## Amendment before any mutant ran
The rule skipped bare str operands but not a list of str, so kernel_variants.py and sign_modes.py picked `a[:1] == ["--self-test"]`
(argument parsing). Rule tightened: skip a comparison if a str constant appears anywhere inside an operand. Their new sites:
    kernel_variants.py     NO SITE under the tightened rule
    sign_modes.py          L21 ==: ok = f1 == f2 and r[0] != f1[0] and p[0] != f1[0] and abs(ph[1]) < 1e-11 and abs
    RULE2 kernel_variants.py   L32 ==: c = compare(V["V0"], V[n]); same = V[n] == V["V0"]; out[n] = dict(c, identical=s
    RULE2 ldx_sweep.py         L17 !=: st = [abs((y["a"] - y["b"]) - (x["a"] - x["b"])) / abs(x["a"] - x["b"]) for x, y
    RULE2 norms.py             L16 <: ok = abs(v["expm_max"] - 3.0) < 1e-12 and abs(v["dot5_max"] - 0.5) < 1e-12 and v

## Scores (appended after the runs)
| id | result | measured |
|---|---|---|
| M1 | **broke** | 13 of 16 had a site under the amended rule; kernel_variants, ldx_sweep and norms had none. The amendment, meant to skip argument parsing, also skipped dict-key subscripts like `v["expm_max"]` (tombstone 070). The preview list above was taken BEFORE the amendment; the sites actually mutated are in records/mutants-v0p44.json (check_clean moved from L23 to L33, ci_watch L19→L20, drift_screen L22→L23, kappa_sweep L20→L27). Under a disclosed rule 2 (dict-key subscripts allowed), all 3 got sites |
| M2 | **held** | first run: 1 SILENT (check_clean.py:33, `len(a) != len(b)` → `==`: a record list that loses its last entries compares as unchanged; none of check_clean's 5 self-tests noticed, and check.sh only calls it with --labels) and 1 VISIBLE (variant_verdict.py:16: S1 flipped to "NOT cleared", gate line 4aq passed, and the verdict compare doesn't hold that line) |
| M3 | **held** | first run: CAUGHT 11 of 16 (≥ 9) |
| M4 | **held** | self-test: dead-code mutant SILENT, printed-path mutant CAUGHT |
| R1 | **held** | rust, patched crate, `Vec<()>` of a real 2³²+3 length: `len() as u32` = 3; `len().to_u32()` panics "past u32::MAX"; every length up to 2³²−1 kept. 3/3. Not through a fuel site |
| L152 | **held** | `Fuel.cut_undercharges`, 0 warnings |
| L153 | **held** | `Fuel.shortfall_at_wrap` by decide |
| L154 | **held** | KnownBad45: errors 2, by-decide 2 |

## Fixed in this turn (the blind spots, closed)
- 4aq now also requires S1 cleared, S2 cleared, S3 NOT cleared → the variant_verdict mutant: CAUGHT.
- check_clean --self-test-shorter + gate line 4ay → the check_clean mutant: CAUGHT. First version called check(), which returns 1 on
  ANY dirty tracked file, so it passed vacuously under the mutant (tombstone 069); it now runs diffs() on the record vs itself minus one entry.
- After both fixes + rule 2: **CAUGHT 16 of 16**. First run kept in the record (`first_run`).

## Gate
GATE v0+44: PASS · Dot.lean 0 errors 0 warnings · 2as KB45 2/2 · 4ax MUTATE GATE CAUGHT 16 of 16, self-test PASS · 4ay PASS · 4aq with outcomes PASS · 233 verdicts identical · no number moved · 72 labelled · L152 L153 L154 LIT* → LIT

## v0+44b · CI
CI 50395205558 (d5b4927): gate (A) AMD EPYC 7763, gate (B) Intel Xeon 6975P-C. Both logs end `GATE: PASS`, show `MUTATE GATE (v0+44): CAUGHT 16 of 16`, and the pipe known-bad prints PASS. ci_watch PASS · machines: 7 CPU models, 0 disagreements.
