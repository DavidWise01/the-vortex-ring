#!/usr/bin/env python3
"""v0+59: do check_clean's own-fixture survivors still trip, and WHERE? (calls W1, W2, W3)
v0+58 compared each case's exit code, line count and header with the unmutated self-test's, and called a survivor whose plants tripped with
the same exits but a different size "still trips" (7 of them). v0+59's CC_DETAIL also prints the rows each plant moved: the verdict rows
that left and arrived, and the untracked lines new and missing. A plant that moves other rows, even the same number of them, now trips
DIFFERENTLY. "Still trips" is left only for a change in size or header with every row the same.
  fixture_trips_v0p59.py --measure LOG   write records/fixture-trips-v0p59.json
  fixture_trips_v0p59.py --print         the summary line (gate line 4bz)
  fixture_trips_v0p59.py --self-test     known-bad (W2): six other rows flipped (the same count, shifted by one) is DIFFERENT under v0+59's
                                         detail and SAME under v0+58's; the unmutated self-test is SAME as itself"""
import json, os, re, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); AC = os.path.dirname(HERE); sys.path.insert(0, os.path.join(AC, "scripts"))
CC = os.path.join(AC, "scripts", "check_clean.py"); OUT = os.path.join(AC, "records", "fixture-trips-v0p59.json")
LOGGED = ("--self-test-verdict", "--self-test-verdict-flip", "--self-test-table", "--self-test-untracked", "--self-test-frame")
def mode_of(src_lines, L):
    for k in range(L - 1, -1, -1):
        t = src_lines[k]
        if t.startswith("def ") or t.startswith("rc = check()"): return None
        m = re.match(r'if len\(sys\.argv\) > \d and sys\.argv\[1\] == "(--[a-z0-9-]+)"', t)
        if m: return m.group(1)
    return None
def run(text, args):
    p = os.path.join(AC, "scripts", f"_cc_fixture59_kb_{os.getpid()}.py"); open(p, "w").write(text)
    try:
        r = subprocess.run([sys.executable, p, *args], capture_output=True, text=True, timeout=600, env=dict(os.environ, CC_DETAIL="1"))
        det = [l for l in r.stdout.split("\n") if l.startswith("  detail:")]
        return r.returncode, det or [l for l in r.stdout.split("\n") if l]
    finally: os.unlink(p)
def where(d): return [x.split(" · rows ", 1)[1] if " · rows " in x else None for x in d]          # the rows each case moved (None: an in-process plant)
def v58(d): return [x.split(" · moved ", 1)[0] for x in d]                                         # the detail as v0+58 printed it
def classify(base, rc, det, old=False):
    """same: every detail line identical. still trips: every case exits as before, matches its expectation, and moved the same rows; only a
    size or a header changed. different: anything else. old=True: v0+58's rule, which never saw the rows."""
    b = v58(base) if old else base; d = v58(det) if old else det
    if rc == 0 and d == b: return "same"
    ex = lambda z: [x.split(" · ")[0] for x in z]
    if rc == 0 and d and ex(d) == ex(b) and all(" as expected True" in x for x in d) and (old or where(det) == where(base)): return "still trips"
    return "different"
if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["--print"]:
        d = json.load(open(OUT)); c = d["counts"]
        print(f"FIXTURE TRIPS v0+59: {d['survivors']} own-fixture survivors of check_clean · trip exactly as the original {c.get('same', 0)} · "
              f"same rows, another size {c.get('still trips', 0)} · other rows or exits {c.get('different', 0)} · modes {', '.join(sorted(d['modes']))}")
        sys.exit(0)
    if a[:1] == ["--self-test"]:
        import tempfile
        fx = tempfile.NamedTemporaryFile("w", delete=False, suffix=".log").name; subprocess.run([sys.executable, CC, "--fixture-log", fx], capture_output=True)
        src = open(CC).read(); old, new = "for k in rows16[:6]: many[k]", "for k in rows16[1:7]: many[k]"
        assert src.count(old) == 1, "the six-row fixture moved"
        try:
            b = run(src, ["--self-test-table"]); m = run(src.replace(old, new), ["--self-test-table"])
        finally: os.unlink(fx)
        now, then, ctl = classify(b[1], m[0], m[1]), classify(b[1], m[0], m[1], old=True), classify(b[1], b[0], b[1])
        ok = ctl == "same" and ((now == "different" and then == "same" and m[0] == 0) or m[0] != 0)   # v0+62: the table now checks WHICH six rows, so this edit fails the self-test outright, which is stronger than being seen as different
        print(f"FIXTURE TRIPS v0+59 SELF-TEST (six other rows flipped, the same count shifted by one): {'PASS' if ok else 'FAIL'} · "
              f"the self-test still passes: {m[0] == 0} · v0+59's detail: {now} · v0+58's detail: {then} · the unmutated one against itself: {ctl}")
        sys.exit(0 if ok else 1)
    if a[:1] == ["--measure"]:
        import mutate_gate as M
        log = os.path.abspath(a[1]); src = open(CC).read(); sl = src.split("\n")
        rows = json.load(open(os.path.join(AC, "records", "mutants-v0p59-kinds.json")))["scripts"]["check_clean.py"]["after_fix"]
        muts = M.kind_mutants(src) + M.float_mutants(src); assert len(rows) == len(muts) and all(r["line"] == m[4] and r["change"] == m[5] for r, m in zip(rows, muts))
        base = {}; out = []
        for r, m in zip(rows, muts):
            if r["mark"] != "code" or r["outcome"] == "CAUGHT" or M.cc_class(r, "ci-net-v0p59.json", "caught_by_output", rows) != "R5-fixture": continue
            mode = mode_of(sl, r["line"]); args = [mode] + ([log] if mode in LOGGED else [])
            if mode not in base: base[mode] = run(src, args)
            rc, det = run(M.apply_kind(src, m), args); kind = classify(base[mode][1], rc, det)
            out.append(dict(i=M.surv_index(rows, r), line=r["line"], change=r["change"], kind=r["kind"], mode=mode, outcome=kind, exit=rc, detail=det if kind != "same" else None))
        counts = {}
        for o in out: counts[o["outcome"]] = counts.get(o["outcome"], 0) + 1
        json.dump(dict(about="v0+59: each own-fixture survivor's self-test run with CC_DETAIL=1 (which now names the rows each plant moved) and compared with the unmutated one's",
                       log=os.path.basename(log), survivors=len(out), counts=counts, modes=sorted({o["mode"] or "?" for o in out}), base={k: v[1] for k, v in base.items()}, rows=out), open(OUT, "w"), indent=1)
        print(f"wrote {OUT}: {counts}")
