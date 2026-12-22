#!/usr/bin/env python3
"""v0+68: rerun on v0+68's source (the sweeps stop early). v0+67: rerun on v0+67's source (an outside-edge probe). v0+66: rerun on v0+66's source (a margin probe in the class sweeps). v0+64: rerun on v0+64's source (two synthetic classes in the class sweeps). v0+63: rerun on v0+63's source. v0+62: rerun of the two-fixture measurement on v0+62's source. v0+61: rerun of v0+60's two-fixture measurement on v0+61's source. v0+60: is "same" the same on a second fixture? (calls S1–S4)
v0+59 measured each own-fixture survivor of check_clean on one fixture per self-test mode: 70 tripped exactly as the original did. v0+60
gave every mode a second planted case (another row or size), always run, whose CC_DETAIL lines are tagged [f2]. Each survivor is now
compared on each fixture alone:
  same     the same on fixture 1 and on fixture 2
  apart    the same on one and different on the other: it came apart, and is named
  different  different on both
A survivor is also called DATA (a constant or a float: a fixture's own value or size, which a second fixture never runs) or LOGIC (an
arithmetic or logic operator in the test itself, which a second fixture can reach).
  fixture_trips_v0p60.py --measure LOG   write records/fixture-trips-v0p68.json (and follow v0+59's 70 into the new record)
  fixture_trips_v0p60.py --print         the summary lines (gate line 4cb)
  fixture_trips_v0p60.py --self-test     known-bad (S3): a row the same on fixture 1 and different on fixture 2 is 'apart', not 'same'"""
import json, os, re, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); AC = os.path.dirname(HERE); sys.path.insert(0, os.path.join(AC, "scripts")); sys.path.insert(0, HERE)
CC = os.path.join(AC, "scripts", "check_clean.py"); OUT = os.path.join(AC, "records", "fixture-trips-v0p68.json")
import fixture_trips_v0p59 as F59
def split(det):
    """detail lines (or a printed line's ' · ' segments, for a mode with no detail lines) for fixture 1 and fixture 2"""
    segs = det if any(x.startswith("  detail:") for x in det) else [p for x in det for p in x.split(" · ")]
    return [x for x in segs if "[f2]" not in x], [x for x in segs if "[f2]" in x]
def classify2(base, rc, det):
    b1, b2 = split(base); d1, d2 = split(det)
    if not b2: return "no fixture 2", None, None
    k1 = "same" if rc == 0 and d1 == b1 else F59.classify(b1, rc, d1); k2 = "same" if rc == 0 and d2 == b2 else F59.classify(b2, rc, d2)
    out = "same" if k1 == k2 == "same" else "apart" if "same" in (k1, k2) else "different"
    return out, k1, k2
if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["--print"]:
        d = json.load(open(OUT)); c = d["counts"]; f = d["followed"]
        print(f"FIXTURE TRIPS v0+68: {d['survivors']} own-fixture survivors of check_clean, each on two fixtures · same on both {c.get('same', 0)} "
              f"(data {d['same_data']}, logic {d['same_logic']}) · apart {c.get('apart', 0)} · different on both {c.get('different', 0)} · no second fixture {c.get('no fixture 2', 0)}")
        print(f"FIXTURE TRIPS v0+68 · v0+67's 177 followed: caught by the gate now {f['caught']} · still alive {f['alive']} · not found {f['missing']}")
        sys.exit(0)
    if a[:1] == ["--self-test"]:
        base = ["  detail: --verdicts exit 1 · 10 lines · VERDICTS: FAIL · as expected True · moved (1, 1, 0, 0) · rows -A | +B",
                "  detail: [f2] --verdicts exit 1 · 10 lines · VERDICTS: FAIL · as expected True · moved (1, 1, 0, 0) · rows -C | +D"]
        apart = [base[0], base[1].replace("-C | +D", "-E | +F")]   # the same on fixture 1, other rows on fixture 2
        k_apart = classify2(base, 0, apart)[0]; k_same = classify2(base, 0, list(base))[0]; k_both = classify2(base, 0, [base[0].replace("-A", "-X"), apart[1]])[0]
        k_none = classify2(base[:1], 0, base[:1])[0]
        ok = k_apart == "apart" and k_same == "same" and k_both == "different" and k_none == "no fixture 2"
        print(f"FIXTURE TRIPS v0+68 SELF-TEST (the same on fixture 1, other rows on fixture 2): {'PASS' if ok else 'FAIL'} · that row: {k_apart} · "
              f"the original against itself: {k_same} · different on both: {k_both} · a mode with no second fixture: {k_none}")
        sys.exit(0 if ok else 1)
    if a[:1] == ["--measure"]:
        import mutate_gate as M
        log = os.path.abspath(a[1]); src = open(CC).read(); sl = src.split("\n")
        rows = json.load(open(os.path.join(AC, "records", "mutants-v0p68-kinds.json")))["scripts"]["check_clean.py"]["after_fix"]
        muts = M.kind_mutants(src) + M.float_mutants(src); assert len(rows) == len(muts) and all(r["line"] == m[4] and r["change"] == m[5] for r, m in zip(rows, muts))
        base = {}; out = []
        for r, m in zip(rows, muts):
            if r["mark"] != "code" or r["outcome"] == "CAUGHT" or M.cc_class(r, "ci-net-v0p68.json", "caught_by_output", rows) != "R5-fixture": continue
            mode = F59.mode_of(sl, r["line"]); args = [mode] + ([log] if mode in F59.LOGGED else [])
            if mode not in base: base[mode] = F59.run(src, args)
            rc, det = F59.run(M.apply_kind(src, m), args); kind, k1, k2 = classify2(base[mode][1], rc, det)
            out.append(dict(i=M.surv_index(rows, r), line=r["line"], change=r["change"], kind=r["kind"], data=r["kind"] in ("constant", "float"), mode=mode,
                            outcome=kind, fixture1=k1, fixture2=k2, code=sl[r["line"] - 1].strip()[:160], detail=det if kind != "same" else None))
        # v0+64: follow v0+67's own-fixture survivors into this record by score.keyed: the line's text, the change, and the place among ALL code
        # rows with that text and change, on both sides. Until v0+63 the old side counted its place among survivors only and the new side among
        # all rows, so a survivor whose earlier twin was caught was followed onto the caught twin (graveyard 122): v0+63 reported 17 caught.
        import score as SC
        r67 = json.load(open(os.path.join(AC, "records", "mutants-v0p67-kinds.json")))["scripts"]["check_clean.py"]["after_fix"]
        by67 = {M.surv_index(r67, x): x for x in r67 if x["mark"] == "code" and x["outcome"] != "CAUGHT"}
        a67 = {id(v): k for k, v in SC.keyed(r67).items()}; b68 = SC.keyed(rows); fol = dict(caught=0, alive=0, missing=0)
        for x in json.load(open(os.path.join(AC, "records", "fixture-trips-v0p67.json")))["rows"]:
            r = b68.get(a67[id(by67[x["i"]])]); fol["missing" if r is None else "caught" if r["outcome"] == "CAUGHT" else "alive"] += 1
        counts = {}
        for o in out: counts[o["outcome"]] = counts.get(o["outcome"], 0) + 1
        sd = sum(o["outcome"] == "same" and o["data"] for o in out); slg = sum(o["outcome"] == "same" and not o["data"] for o in out)
        json.dump(dict(about="v0+60: each own-fixture survivor of check_clean run with CC_DETAIL=1 and compared with the original on each fixture alone",
                       log=os.path.basename(log), survivors=len(out), counts=counts, same_data=sd, same_logic=slg, followed=fol,
                       modes=sorted({o["mode"] or "?" for o in out}), base={k: v[1] for k, v in base.items()}, rows=out), open(OUT, "w"), indent=1)
        print(f"wrote {OUT}: {counts} · same data {sd} logic {slg} · followed {fol}")
