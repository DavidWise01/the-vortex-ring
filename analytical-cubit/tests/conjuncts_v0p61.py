#!/usr/bin/env python3
"""v0+61: check_clean's logic survivors, one by one (calls C1–C3). A logic survivor is an `and → or` (or an arithmetic change) inside a
self-test whose run passes either way: on a passing run every part of `rc == want and same and counts == mv and right` is True, so `and`
and `or` agree. What separates them is a run where exactly ONE part is False. Each FAULT below is one edit to a copy of check_clean that is
meant to make one kind of part False and leave the others True:
  output@k  the k-th child run's output gets one extra line (its exit kept): that run's `same` False
  counts@k  the k-th child run's counts are one higher (its rows kept): that run's `counts == mv` False
  which@k   the k-th child run's rows get one extra (its counts kept): that run's `right` False
            (k = 1…8: a fault on every run at once falsifies every case's part together, and an `or` on one line can't
            rescue the others, so each fault hits one run only)
  frame   the frame check names its first fault 'opening line' instead of 'first line' (exit kept): the frame's `named == ...` False
  length  a list that changed length is reported as 'len' instead of 'length': the shorter's `any("length" ...)` False
  zero    the planted y moved above the declared zero, so the zero check finds a diff: the shorter's zero check False
A mutant is killed by a fault if, with the fault, it behaves differently from the original with the same fault: it exits 0 where the
original fails (killed by exit), or it fails too but prints something else (killed by output; CI compares every printed line since v0+57).
For each survivor and each fault: the self-test on the copy with the fault must FAIL (the fault is noticed); if the copy with the fault AND
the mutant PASSES, the mutant is killed by that fault. A survivor no fault kills is named, with the reason, in REASONS.
  conjuncts_v0p61.py --measure LOG   write records/conjuncts-v0p61.json
  conjuncts_v0p61.py --print         the summary line (gate line 4cc)
  conjuncts_v0p61.py --self-test     known-bads: (A2) rows16[-2] fails the table self-test; (C2) the table's `ok &=` with its second `and`
                                     made `or` is killed by the counts fault on its second run; controls: the unchanged copy passes, each fault alone fails"""
import json, os, re, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); AC = os.path.dirname(HERE); sys.path.insert(0, os.path.join(AC, "scripts")); sys.path.insert(0, HERE)
CC = os.path.join(AC, "scripts", "check_clean.py"); OUT = os.path.join(AC, "records", "conjuncts-v0p61.json")
import fixture_trips_v0p59 as F59
GOT = '    got = r.stdout.rstrip("\\n").split("\\n"); same = r.returncode == want[0] and got == want[1]'
CNT = "counts = tuple(len(x) for x in moved); LAST_MOVED[:] = moved"
COUNTER = [("\ndef run_child(", "\nRC_N = [0]\ndef run_child(")]   # v0+62: anchored on run_child alone (v0+62 put rows_paired between it and LAST_MOVED)
def at(k):
    """three faults, each on the k-th child run of a self-test only, so one part of one conjunction is False and the rest True"""
    tick = GOT.replace("    got =", "    RC_N[0] += 1; got =")
    return {f"output@{k}": COUNTER + [(GOT, tick.replace('.split("\\n");', '.split("\\n") + (["!"] if RC_N[0] == %d else []);' % k))],
            f"counts@{k}": COUNTER + [(GOT, tick), (CNT, "counts = tuple(len(x) + (RC_N[0] == %d) for x in moved); LAST_MOVED[:] = moved" % k)],
            f"which@{k}": COUNTER + [(GOT, tick), (CNT, "counts = tuple(len(x) for x in moved); LAST_MOVED[:] = [x + ['?'] for x in moved] if RC_N[0] == %d else moved" % k)]}
FAULTS = {}
for k in range(1, 9): FAULTS.update(at(k))
FAULTS.update({
 "frame":  [("f.append(\"first line is not '1 compile:'\")", "f.append(\"opening line is not '1 compile:'\")")],
 "length": [('        if len(a) != len(b): out.append(f"{path}: length {len(a)} vs {len(b)}")', '        if len(a) != len(b): out.append(f"{path}: len {len(a)} vs {len(b)}")')],
 "zero":   [('"z": 1e-11, "y": 1e-11}', '"z": 1e-11, "y": 1e-3}')],   # y above the declared zero, so the zero check's diff is not empty (an edit away from the line under test)
})
REASONS = [   # (a pattern in the survivor's line, the reason no single fault kills it)
 ('ok = same == [] and any("st0"', "its two parts can't be false alone: a diff that lies on equal records (same != []) also breaks every leaf check downstream, and a missing 'length' breaks out2's check on the next line too"),
 ('ok = ok and any("st0"', "the 'length' fault falsifies this part and line 83's together, so the result is False either way"),
 ("within(t, 10.0, 10.0 + tol / 2)", "+ → −: within takes |a − b|, so 10 + d and 10 − d are the same move (equivalent). and → or: to make the inside check False and the outside one True for one class, the inside move itself must change, and that move is written on this same line, so any such fault edits the line the mutant edits; no fault elsewhere does it"),
 ("within(t, 0.5, 0.5 + tol2 / 2)", "the same as line 104, at 0.5"),
 ("tol2 = t.get(\"abs\", 0)", "arithmetic: a sign flip or 2/x on the outside move only makes the outside move bigger or mirrored, and an outside move only has to be at least twice the tolerance"),
 ("leaf = leaf and inout == len(cls)", "every part is computed from the same within(); a fault in within moves inout and inout2 together"),
 ("ok = ok and leaf", "ok and leaf fall together: every fault that falsifies leaf here leaves ok already False, or the reverse"),
 ("got = diffs(L, M2", "len(got) == 1 and its message match are made by the same diffs call; a fault that changes one changes the other"),
]
def run2(text, args):
    p = os.path.join(AC, "scripts", f"_cc_conj_{os.getpid()}.py"); open(p, "w").write(text)
    try: r = subprocess.run([sys.executable, p, *args], capture_output=True, text=True, timeout=600); return r.returncode, r.stdout.replace(p, "<CC>")
    finally: os.unlink(p)
def run(text, args): return run2(text, args)[0]
def apply(src, edits):
    for o, n in edits:
        if src.count(o) != 1: return None
        src = src.replace(o, n)
    return src
def args_for(mode, log): return [mode] + ([log] if mode in F59.LOGGED else [])
if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["--print"]:
        d = json.load(open(OUT)); c = d["counts"]
        print(f"CONJUNCTS v0+61: {d['survivors']} logic survivors of check_clean · killed by a one-part fault {c['killed']} ({', '.join(f'{k} {v}' for k, v in sorted(d['by_fault'].items()))}) · "
              f"named with their reason {c['named']} · neither {c['neither']} · faults that land on no checked run: {len(d['unused_faults'])}")
        sys.exit(0 if c["neither"] == 0 else 1)
    if a[:1] == ["--self-test"]:
        import mutate_gate as M, tempfile
        fx = tempfile.NamedTemporaryFile("w", delete=False, suffix=".log").name; subprocess.run([sys.executable, CC, "--fixture-log", fx], capture_output=True)
        src = open(CC).read(); ctl = run(src, ["--self-test-table"])
        a2 = run(src.replace("last = rows16[-1];", "last = rows16[-2];"), ["--self-test-table"])
        L = next(i for i, l in enumerate(src.split("\n"), 1) if l.strip().startswith("ok &= rc == want and same and counts == mv"))   # v0+62: the line gained "and rr"; its second and is still the one
        m = [x for x in M.kind_mutants(src) if x[4] == L and x[5].startswith("and → or (")]   # v0+62: "(n ×)" counts the ands it flips, all at once; the line now has three
        fs = apply(src, FAULTS["counts@2"]); f_alone = run(fs, ["--self-test-table"]); f_mut = run(apply(M.apply_kind(src, m[0]), FAULTS["counts@2"]), ["--self-test-table"]) if m else None   # run 2: "one row's 16x PASS made FAIL"
        os.unlink(fx)
        ok = ctl == 0 and a2 != 0 and len(m) == 1 and f_alone != 0 and f_mut == 0
        print(f"CONJUNCTS SELF-TEST (rows16[-2] in the table; the table's ok &= with its second and made or, under the counts fault): {'PASS' if ok else 'FAIL'} · "
              f"the unchanged copy: exit {ctl} · rows16[-2]: exit {a2} · the counts fault alone: exit {f_alone} · the fault and the mutant: exit {f_mut} (killed: {f_mut == 0})")
        sys.exit(0 if ok else 1)
    if a[:1] == ["--measure"]:
        import mutate_gate as M
        log = os.path.abspath(a[1]); src = open(CC).read(); sl = src.split("\n")
        rows = json.load(open(os.path.join(AC, "records", "mutants-v0p61-kinds.json")))["scripts"]["check_clean.py"]["after_fix"]
        muts = M.kind_mutants(src) + M.float_mutants(src); assert len(rows) == len(muts) and all(r["line"] == m[4] and r["change"] == m[5] for r, m in zip(rows, muts))
        ft = {x["i"]: x for x in json.load(open(os.path.join(AC, "records", "fixture-trips-v0p61.json")))["rows"]}
        noticed = {}; alone = {}; out = []; by = {}
        for r, m in zip(rows, muts):
            if r["mark"] != "code" or r["outcome"] == "CAUGHT": continue
            i = M.surv_index(rows, r); x = ft.get(i)
            if not x or x["outcome"] != "same" or x["data"]: continue   # the logic survivors: the same on both fixtures, not a constant or a float
            mode = x["mode"]; ar = args_for(mode, log); killed = None; tried = []
            for name, edits in FAULTS.items():
                fsrc = apply(src, edits)
                if fsrc is None: continue
                if (name, mode) not in noticed: alone[(name, mode)] = run2(fsrc, ar); noticed[(name, mode)] = alone[(name, mode)][0] != 0
                if not noticed[(name, mode)]: continue
                both = apply(M.apply_kind(src, m), edits)
                if both is None: continue
                rc, so = run2(both, ar); tried.append(name)
                if rc == 0: killed = f"{name} (exit)"; break
                if so != alone[(name, mode)][1]: killed = f"{name} (output)"; break
            code = sl[r["line"] - 1].strip()
            reason = None if killed else next((why for pat, why in REASONS if pat in code), None)
            out.append(dict(i=i, line=r["line"], change=r["change"], kind=r["kind"], mode=mode, code=code[:160], killed_by=killed, tried=tried, reason=reason))
            if killed: by[killed.split(" ")[1].strip("()")] = by.get(killed.split(" ")[1].strip("()"), 0) + 1
        c = dict(killed=sum(1 for o in out if o["killed_by"]), named=sum(1 for o in out if not o["killed_by"] and o["reason"]), neither=sum(1 for o in out if not o["killed_by"] and not o["reason"]))
        # a fault counts as noticed if it fails at least one mode's self-test (each fault targets some modes, not all)
        per = {}
        for (f, md), v in noticed.items(): per[f] = per.get(f, False) or v
        unused = sorted(f for f, v in per.items() if not v)   # a fault no self-test notices: for which@6+, output@8 etc., no mode has that many checked runs
        json.dump(dict(about="v0+61: each logic survivor of check_clean against one-part faults; killed = the self-test passes with the fault and the mutant, fails with the fault alone",
                       log=os.path.basename(log), survivors=len(out), counts=c, by_fault=by, faults_noticed=True, unused_faults=unused, noticed={f"{f} {md}": v for (f, md), v in noticed.items()}, rows=out), open(OUT, "w"), indent=1)
        print(f"wrote {OUT}: {c} {by} · faults no self-test notices: {unused}")
