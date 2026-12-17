#!/usr/bin/env python3
"""v0+32: records/superseded.json retires old verdicts without editing them. --check (gate line 4al): every entry's old and new tag must be
a verdict its scorer prints (a scored/say/verdict call with that tag), no replacement may itself be superseded (no chains), and no old
tag may appear twice. Prints the live count = verdict lines − entries. --self-test: a bogus tag and a chain must each FAIL."""
import json, os, re, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def load(): return json.load(open(os.path.join(ROOT, "records", "superseded.json")))["entries"]
def prints(scorer, tag):
    p = os.path.join(ROOT, "tests", scorer + ".py")
    return os.path.exists(p) and re.search(r'\b(?:say|scored|verdict)\(\s*"' + re.escape(tag) + r'"', open(p).read()) is not None
def problems(E):
    bad = []; olds = [e["old"] for e in E]
    for e in E:
        for side in ("old", "new"):
            s, t = e[side].split(":")
            if not prints(s, t): bad.append(f"{e[side]} is not a verdict its scorer prints")
        if e["new"] in olds: bad.append(f"{e['old']} → {e['new']}, which is itself superseded (a chain)")
    if len(set(olds)) != len(olds): bad.append("an old tag is listed twice")
    return bad
def superseded_keys(): return {tuple(e["old"].split(":")) for e in load()}
if __name__ == "__main__":
    if sys.argv[1:] == ["--self-test"]:
        E = load(); ok = not problems(E)
        ok = ok and problems(E + [{"old": "run_calls_v14:A1", "new": "run_calls_v30:NOPE"}]) != []
        ok = ok and problems(E[:1] + [{"old": "run_calls_v30:A1s", "new": "run_calls_v30:A4s"}]) != []
        print("SUPERSEDED SELF-TEST (bogus tag, chain):", "PASS (both caught)" if ok else "FAIL"); sys.exit(0 if ok else 1)
    E = load(); bad = problems(E)
    n = len([w for w in open(os.path.join(ROOT, "records", "verdicts.txt")).read().split("\n") if w])
    for b in bad: print("   " + b)
    print(f"SUPERSEDED: {'PASS' if not bad else 'FAIL'} ({len(E)} retired, lines stay printed · verdict lines {n} · live {n - len(E)})")
    sys.exit(0 if not bad else 1)
