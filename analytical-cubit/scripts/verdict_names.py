#!/usr/bin/env python3
"""v0+60: verdict names. check_clean's SV_KEY takes a label up to its first ':', even one inside the label's parenthesis, so a long label
can be cut short. Two labels cut to the same name would merge into one verdict name, and records/verdicts.txt could no longer tell them
apart. This reads every SV label in a gate log twice: the name SV_KEY gives it, and the whole label (up to its first ':' outside any
parenthesis). It fails on a COLLISION (two different whole labels, one name) and on any CUT name (whole label longer than the name) that
isn't listed, with its whole label, in records/cut-names.txt. The patterns are read from check_clean's own source, so they can't drift.
  verdict_names.py --check LOG   the real log (post-gate, and in CI on /tmp/gate.log)
  verdict_names.py --self-test   made-up logs: a control, two labels sharing an opening before ': ', a new cut name, a listed one changed"""
import collections, os, re, sys
AC = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); CUT = os.path.join(AC, "records", "cut-names.txt")
SRC = open(os.path.join(AC, "scripts", "check_clean.py")).read()
SV_KEY = re.compile(re.search(r'^SV_KEY = r"(.*?)"   #', SRC, re.M).group(1)); SV_WORDS = re.search(r'^SV_WORDS = r"(.*?)"\n', SRC, re.M).group(1)
def whole(line):
    """the label up to its first ':' (or ' —', or ' (v0') outside any parenthesis; None if a parenthesis never closes"""
    s = line[len(line) - len(line.lstrip(" ")):]; d = 0
    for i, ch in enumerate(s):
        if ch == "(": d += 1
        elif ch == ")": d -= 1
        elif d == 0 and (s.startswith(":", i) or s.startswith(" —", i) or s.startswith(" (v0", i)): return s[:i].strip()
    return None
def names(lines):
    """[(name, whole label)] for every SV verdict line, as check_clean's script_verdicts would take it"""
    out = []
    for l in lines:
        m = SV_KEY.match(l)
        if not m or "cpu=" in m.group(1) or not re.findall(SV_WORDS, l[m.end():]): continue
        k = m.group(1).strip(); w = whole(l); out.append((k, w if w is not None else k))
    return out
def check(lines, listed):
    """(collisions, unlisted cut names, labels read)"""
    by = collections.defaultdict(set); cut = set()
    for k, w in names(lines):
        by[k].add(w)
        if w != k: cut.add((k, w))
    return sorted((k, sorted(v)) for k, v in by.items() if len(v) > 1), sorted(cut - set(listed)), len(by), sorted(cut)
def listed():
    return [tuple(l.split("\t")) for l in open(CUT).read().split("\n") if l]
if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["--check"]:
        raw = [re.sub(r"^.*?\d{4}-\d\d-\d\dT[\d:.]+Z ", "", l).rstrip("\n") for l in open(a[1])]   # a CI log carries timestamps
        col, new, n, cut = check(raw, listed())
        ok = not col and not new
        print(f"VERDICT NAMES: {'PASS' if ok else 'FAIL'} ({n} names · collisions {len(col)} · cut names {len(cut)}, each listed in records/cut-names.txt: {not new})")
        for k, v in col: print(f"   collision: {k!r} ← {v}")
        for k, w in new: print(f"   cut, not listed: {k!r} (whole label: {w[:100]!r})")
        sys.exit(0 if ok else 1)
    if a[:1] == ["--self-test"]:
        L = listed(); base = ["   ALPHA SELF-TEST: PASS", "   BETA SELF-TEST (one thing, then another): PASS (caught)"] + [f"   {w}: PASS" for _, w in L]
        cases = [("control", base, (0, 0)),
                 ("two labels sharing an opening before ': '", base + ["   GAMMA SELF-TEST (the half: one way): PASS", "   GAMMA SELF-TEST (the half: another way): PASS"], (1, 2)),
                 ("one new cut name", base + ["   DELTA SELF-TEST (cut: here): PASS"], (0, 1)),
                 ("a listed whole label changed", base[:2] + [f"   {w}, changed: PASS" for _, w in L[:1]] + base[3:], (0, 1))]
        res = []
        for name, lines, (wc, wn) in cases:
            col, new, _, _ = check(lines, L); res.append((name, len(col), len(new), len(col) == wc and len(new) == wn))
        ok = all(r[3] for r in res) and len(L) > 0
        print("VERDICT NAMES SELF-TEST (two labels sharing an opening before a colon, a new cut name, a listed one changed, a control): " + ("PASS" if ok else "FAIL") + " · "
              + " · ".join(f"{n}: collisions {c}, unlisted cut {u}" for n, c, u, _ in res))
        sys.exit(0 if ok else 1)
    print(__doc__); sys.exit(2)
