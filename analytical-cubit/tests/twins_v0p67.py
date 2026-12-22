#!/usr/bin/env python3
"""v0+67: the twin rule looks at nearby lines (calls W1–W4). A caught mutant that drops out of the fixed set because its line changed
needs a twin: a new mutant with the same change, the same replaced text and the same text around it. "The same text around it" is a
score: 6 characters on each side, and how many of them match running outward from the token (the left side read leftward, the right
side read rightward), 0 to 12. A twin scores at least 6. The search looks on the aligned line first, then on every other new line of
the same rewritten block (difflib, over the lines that carry mutants). Each new mutant can be one old mutant's twin, once, greedily in
order. A token that moved is found; a token deleted outright has nothing to match.
  twins_v0p67.py               every round since v0+56, and this one: dropped caught mutants, twins found caught, surviving, none (4ci)
  twins_v0p67.py --current     v0+66 → v0+67 alone: every dropped caught mutant has a caught twin
  twins_v0p67.py --self-test   known-bads: the margin probe deleted outright from line 104 in a planted copy: its caught mutants have no
                               twin; the 4 moved twins v0+64 → v0+66 and v0+62's 24 are found, caught, with no reading"""
import difflib, json, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); AC = os.path.dirname(HERE); sys.path.insert(0, os.path.join(AC, "scripts")); sys.path.insert(0, HERE)
import score as SC, mutate_gate as M, dropped_read_v0p66 as DR
COMMIT = dict(DR.COMMIT, v0p66="5be3da9", v0p67="34a2a25")   # v0+68: v0+67 is committed; read its source from git
HISTORY = SC.HISTORY66 + ["v0p67"]; MIN = 6
def source(tag):
    if COMMIT[tag] is None: return open(os.path.join(AC, "scripts", "check_clean.py")).read()
    return subprocess.run(["git", "-C", AC, "show", f"{COMMIT[tag]}:analytical-cubit/scripts/check_clean.py"], capture_output=True, text=True, check=True).stdout
def span(src, m, K=6):
    """the replaced text, by the longest common prefix and suffix of the line and its mutated line (canonical, unlike a character
    diff, which can hand a closing bracket to either side depending on what follows), and K characters on each side"""
    a = src.split("\n")[m[4] - 1]; b = M.apply_kind(src, m).split("\n")[m[4] - 1]
    i = next((k for k in range(min(len(a), len(b))) if a[k] != b[k]), min(len(a), len(b)))
    j = next((k for k in range(min(len(a), len(b)) - i) if a[-1 - k] != b[-1 - k]), min(len(a), len(b)) - i)
    return a[i:len(a) - j], a[max(0, i - K):i], a[len(a) - j:len(a) - j + K]
def score(o, n):
    if o[0] != n[0]: return -1
    l = next((k for k in range(min(len(o[1]), len(n[1]))) if o[1][-1 - k] != n[1][-1 - k]), min(len(o[1]), len(n[1])))
    r = next((k for k in range(min(len(o[2]), len(n[2]))) if o[2][k] != n[2][k]), min(len(o[2]), len(n[2])))
    return l + r
def block_lines(old_rows, new_rows):
    """old line → the new lines of its block (equal: the one line; replace: every new line of the block)"""
    lo, ln = SC.lines_of(old_rows), SC.lines_of(new_rows); m = {}
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, [t for _, t in lo], [t for _, t in ln], autojunk=False).get_opcodes():
        if op == "equal":
            for k in range(i2 - i1): m[lo[i1 + k][0]] = [ln[j1 + k][0]]
        if op == "replace":
            for i in range(i1, i2): m[lo[i][0]] = [ln[j][0] for j in range(j1, j2)]
    return m
def twins(old_src, new_src, old_rows, new_rows):
    om, nm = DR.muts_of(old_src, old_rows), DR.muts_of(new_src, new_rows); bl = block_lines(old_rows, new_rows); used = set(); out = []
    for d in SC.dropped(old_rows, new_rows):
        o = span(old_src, om[d["o_index"]]); lines = bl.get(d["line"], [])
        cand = [(0 if r["line"] == d["new_line"] else 1, i) for i, r in enumerate(new_rows) if r["line"] in lines and r["change"] == d["change"] and i not in used]
        best = None
        for pref, i in sorted(cand):
            s = score(o, span(new_src, nm[i]))
            if s >= MIN and (best is None or (pref, -s) < (best[0], -best[1])): best = (pref, s, i)
        if best is None: out.append(dict(d, status="none", twin=None, score=None)); continue
        used.add(best[2]); r = new_rows[best[2]]
        out.append(dict(d, status="caught" if r["outcome"] == "CAUGHT" and r["mark"] == "code" else "survives", twin=r["line"], score=best[1], moved=r["line"] != d["new_line"]))
    return out
def line_of(tag0, tag1, t):
    return (f"{tag0} → {tag1}: dropped caught {len(t)} · a caught twin {sum(x['status'] == 'caught' for x in t)} (on another line of the block {sum(x['status'] == 'caught' and x['moved'] for x in t)}) · "
            f"twin survives {sum(x['status'] == 'survives' for x in t)} · no twin {sum(x['status'] == 'none' for x in t)}")
if __name__ == "__main__":
    a = sys.argv[1:]
    if a == ["--self-test"]:
        src = source("v0p67"); rows = SC.cc_rows("v0p67"); sl = src.split("\n")
        L = next(i for i, l in enumerate(sl, 1) if "and within(t, 10.0, 10.0 + 1.5 * d_in)" in l)
        s2 = sl[:]; s2[L - 1] = s2[L - 1].replace(" and within(t, 10.0, 10.0 + 1.5 * d_in)", ""); src2 = "\n".join(s2)
        ms2 = M.kind_mutants(src2) + M.float_mutants(src2); r2 = []
        for m in ms2:   # the planted copy's rows: outcomes carried over by key where the text is unchanged, CAUGHT on the rewritten line (a generous plant)
            r2.append(dict(line=m[4], change=m[5], code=s2[m[4] - 1].strip()[:140], mark="code", outcome="CAUGHT", kind="logic"))   # the record keeps a line's first 140 characters
        k0 = SC.keyed(rows)
        for k, r in SC.keyed(r2).items():
            if k in k0: r.update(outcome=k0[k]["outcome"], mark=k0[k]["mark"])
        t = [x for x in twins(src, src2, rows, r2) if x["line"] == L]
        om = DR.muts_of(src, rows); gone = [x for x in t if "1.5 * d_in" in (lambda q: q[1] + q[0] + q[2])(span(src, om[x["o_index"]], 12))]   # the caught mutants inside the deleted probe
        lost_probe = [x for x in gone if x["status"] == "none"]
        t64 = twins(source("v0p64"), source("v0p66"), SC.cc_rows("v0p64"), SC.cc_rows("v0p66")); found4 = [x for x in t64 if x["moved"] and x["status"] == "caught"] if t64 else []
        named62 = {x["o_index"] for x in SC.dropped(SC.cc_rows("v0p61"), SC.cc_rows("v0p62")) if x["status"] == "survives" and x["line"] in (390, 391)}   # the 24 the v0+65 rule named
        t62 = twins(source("v0p61"), source("v0p62"), SC.cc_rows("v0p61"), SC.cc_rows("v0p62")); found24 = [x for x in t62 if x["o_index"] in named62 and x["status"] == "caught"]
        ok = len(gone) == 2 and len(lost_probe) == len(gone) and len(found4) == 4 and len(named62) == 24 and len(found24) == 24
        print(f"TWINS SELF-TEST (the margin probe deleted outright; the 4 moved twins of v0+66; v0+62's 24): {'PASS' if ok else 'FAIL'} · deleted probe, its caught mutants: "
              f"{len(gone)}, with no twin {len(lost_probe)} · v0+64 → v0+66, moved twins found caught: {len(found4)} · v0+61 → v0+62, the 24 the old rule named: found caught {len(found24)}")
        sys.exit(0 if ok else 1)
    if a == ["--current"]:
        t = twins(source("v0p66"), source("v0p67"), SC.cc_rows("v0p66"), SC.cc_rows("v0p67")); ok = all(x["status"] == "caught" for x in t)
        print(f"TWINS v0+67: {'PASS' if ok else 'FAIL'} · " + line_of("v0p66", "v0p67", t))
        for x in t:
            if x["status"] != "caught": print(f"   named: line {x['line']} {x['change']}: {x['status']}")
        sys.exit(0 if ok else 1)
    tot = 0; unread = 0; rd = {r["key"]: r for r in json.load(open(os.path.join(AC, "records", "twins-read-v0p67.json")))["readings"]}
    for x, y in zip(HISTORY, HISTORY[1:]):
        t = twins(source(x), source(y), SC.cc_rows(x), SC.cc_rows(y)); print("TWINS HISTORY " + line_of(x, y, t))
        for z in t:
            if z["status"] == "caught": continue
            tot += 1; r = rd.get(f"{x} → {y} · line {z['line']} · {z['change']} · old row {z['o_index']}"); unread += r is None
            print(f"   named: line {z['line']} → {z['twin'] or z['new_line']} {z['change']}: {z['status']} · read: {r['verdict'] if r else 'NOT READ'}")
    print(f"TWINS HISTORY: {'PASS' if unread == 0 else 'FAIL'} · {len(HISTORY) - 1} rounds · named (a twin that survives, or none) {tot} · read {tot - unread}"); sys.exit(0 if unread == 0 else 1)
