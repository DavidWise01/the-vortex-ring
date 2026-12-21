#!/usr/bin/env python3
"""v0+58: do check_clean's own-fixture survivors still trip the same way? (calls F1, F2)
An own-fixture survivor is a mutant inside a self-test's planted inputs that leaves the self-test passing. Passing already means each plant
tripped. What is measured here is whether it tripped the SAME WAY. Each such mutant's self-test is run with CC_DETAIL=1, which prints the
kind of each failure: a child's exit code, line count and header, or an in-process plant's diff count and message with numbers masked, or a
tolerance class's inside and outside verdicts. That output is compared with the unmutated self-test's. Same = backed. Different but still
passing = the test is too weak there.
  fixture_trips_v0p58.py --measure LOG   write records/fixture-trips-v0p58.json (LOG: a real gate log, for the modes that take one)
  fixture_trips_v0p58.py --print         the summary line (gate line 4bx)
  fixture_trips_v0p58.py --self-test     known-bad (F2): three edits that make a plant harmless each make their self-test fail; control passes"""
import json, os, re, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); AC = os.path.dirname(HERE); sys.path.insert(0, os.path.join(AC, "scripts"))
CC = os.path.join(AC, "scripts", "check_clean.py"); OUT = os.path.join(AC, "records", "fixture-trips-v0p58.json")
def mode_of(src_lines, L):
    for k in range(L - 1, -1, -1):
        t = src_lines[k]
        if t.startswith("def ") or t.startswith("rc = check()"): return None
        m = re.match(r'if len\(sys\.argv\) > \d and sys\.argv\[1\] == "(--[a-z0-9-]+)"', t)
        if m: return m.group(1)
    return None
def run(text, args, detail=True):
    p = os.path.join(AC, "scripts", f"_cc_fixture_kb_{os.getpid()}.py"); open(p, "w").write(text)   # one name per process: the measure and the self-test once shared a name and raced
    try:
        r = subprocess.run([sys.executable, p, *args], capture_output=True, text=True, timeout=600, env=dict(os.environ, CC_DETAIL="1") if detail else None)
        det = [l for l in r.stdout.split("\n") if l.startswith("  detail:")]
        return r.returncode, det or [l for l in r.stdout.split("\n") if l]   # a self-test with no detail lines (the frame one): its own printed line, which lists each case's exit and parts
    finally: os.unlink(p)
if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["--print"]:
        d = json.load(open(OUT)); c = d["counts"]
        print(f"FIXTURE TRIPS: {d['survivors']} own-fixture survivors of check_clean · trip exactly as the original {c.get('same', 0)} · "
              f"still trip, each case with its exit code and expected output, a different row or size {c.get('still trips', 0)} · trip differently {c.get('different', 0)} · modes {', '.join(sorted(d['modes']))}")
        sys.exit(0)
    if a[:1] == ["--self-test"]:
        src = open(CC).read()
        EDITS = [("the x 1.0 → 1.5 plant made 1.0 → 1.0", '("x", 1.5, ".x: 1.0 vs 1.5 [exact]")', '("x", 1.0, ".x: 1.0 vs 1.5 [exact]")', ["--self-test-shorter"]),
                 ("a class's outside move made its inside move", "and not within(t, 10.0, 10.0 + out_d)", "and not within(t, 10.0, 10.0 + tol / 2)", ["--self-test-shorter"]),
                 ("the untracked plant's PASS made 'pass'", 'base[:-1] + ["   planted row 1x PASS"] + base[-1:]', 'base[:-1] + ["   planted row 1x pass"] + base[-1:]', ["--self-test-untracked"])]   # v0+59: the table self-test plants the same line, so the third edit names the untracked one
        res = []
        for name, old, new, args in EDITS:
            assert src.count(old) == 1, f"the fixture moved: {old}"
            res.append((name, run(src, args, False)[0], run(src.replace(old, new), args, False)[0]))
        ok = all(c == 0 for _, c, _ in res) and all(b != 0 for _, _, b in res)
        print(f"FIXTURE TRIPS SELF-TEST (three edits that make a plant harmless): {'PASS' if ok else 'FAIL'} · " + " · ".join(f"{n}: exit {b}" for n, _, b in res)
              + f" · control exits {[c for _, c, _ in res]}")
        sys.exit(0 if ok else 1)
    if a[:1] == ["--measure"]:
        import mutate_gate as M
        log = os.path.abspath(a[1]); src = open(CC).read(); sl = src.split("\n")
        rows = json.load(open(os.path.join(AC, "records", "mutants-v0p58-kinds.json")))["scripts"]["check_clean.py"]["after_fix"]
        muts = M.kind_mutants(src) + M.float_mutants(src); assert len(rows) == len(muts) and all(r["line"] == m[4] and r["change"] == m[5] for r, m in zip(rows, muts))
        base = {}; out = []
        for r, m in zip(rows, muts):
            if r["mark"] != "code" or r["outcome"] == "CAUGHT" or M.cc_class(r, "ci-net-v0p58.json", "caught_by_output", rows) != "R5-fixture": continue   # the class itself, not the refined one
            mode = mode_of(sl, r["line"]); args = [mode] + ([log] if mode in ("--self-test-verdict", "--self-test-verdict-flip", "--self-test-table", "--self-test-untracked", "--self-test-frame") else [])
            if mode not in base: base[mode] = run(src, args)
            rc, det = run(M.apply_kind(src, m), args)
            ex = lambda d: [x.split(" · ")[0] for x in d]   # each case's "detail: MODE exit N"
            if (rc, det) == base[mode]: kind = "same"
            elif rc == 0 and det and ex(det) == ex(base[mode][1]) and all(x.endswith("as expected True") for x in det): kind = "still trips"   # every case exits as before and matches its expectation; only its size or row moved
            else: kind = "different"
            out.append(dict(i=M.surv_index(rows, r), line=r["line"], change=r["change"], kind=r["kind"], mode=mode, outcome=kind, exit=rc, detail=det if kind == "different" else None))
        counts = {}
        for o in out: counts[o["outcome"]] = counts.get(o["outcome"], 0) + 1
        json.dump(dict(about="v0+58: each own-fixture survivor's self-test run with CC_DETAIL=1 and compared with the unmutated one's", log=os.path.basename(log),
                       survivors=len(out), counts=counts, modes=sorted({o["mode"] or "?" for o in out}), base={k: v[1] for k, v in base.items()}, rows=out), open(OUT, "w"), indent=1)
        print(f"wrote {OUT}: {counts}")
