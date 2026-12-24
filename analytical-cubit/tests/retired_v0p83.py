#!/usr/bin/env python3
"""v0+83 · gate line 4dn: retired gate lines stay retired, on the record. records/retired-lines.json lists each gate line deleted
from scripts/check.sh, with the verdict prefix it pinned, its tombstone and its script. For each entry: no line of the gate starts
`echo "<id> `, records/verdicts.txt holds no verdict starting with its prefix, its tombstone exists, and its script still exists
(retired, not removed). Known-bad (--self-test): the same check with 4dg, still in the gate, planted in the list must fail.
  retired_v0p83.py              the check
  retired_v0p83.py --self-test  the known-bad"""
import json, os, sys
AC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def problems(entries):
    gate = open(os.path.join(AC, "scripts", "check.sh")).read().split("\n"); ver = open(os.path.join(AC, "records", "verdicts.txt")).read().split("\n"); bad = []
    for e in entries:
        if any(l.startswith(f'echo "{e["id"]} ') for l in gate): bad.append(f"{e['id']} is still a gate line")
        if any(l.startswith("SV " + e["verdict"]) for l in ver): bad.append(f"{e['id']}'s verdict is still in records/verdicts.txt")
        if not os.path.exists(os.path.join(AC, e["tombstone"])): bad.append(f"{e['id']} has no tombstone at {e['tombstone']}")
        if not os.path.exists(os.path.join(AC, e["script"])): bad.append(f"{e['id']}'s script {e['script']} is gone")
    return bad
E = json.load(open(os.path.join(AC, "records", "retired-lines.json")))["lines"]
if sys.argv[1:] == ["--self-test"]:
    bad = problems(E + [{"id": "4dg", "verdict": "DEFAULTS80 KNOWN-BAD v0+80", "tombstone": "graveyard/145-the-copy-stands-in-for-the-line.md", "script": "tests/defaults_v0p80.py"}])
    ok = bad == ["4dg is still a gate line", "4dg's verdict is still in records/verdicts.txt"]
    print(f"RETIRED83 SELF-TEST (4dg, still in the gate, planted in the retired list): {'PASS (caught)' if ok else 'FAIL (missed)'} · {' · '.join(bad) or 'nothing flagged'}"); sys.exit(0 if ok else 1)
bad = problems(E)
print(f"RETIRED83: {'PASS' if not bad else 'FAIL'} ({len(E)} retired: {', '.join(e['id'] for e in E)}; each gone from the gate and the verdicts, each with its tombstone and its script)" + ("" if not bad else " · " + " · ".join(bad)))
sys.exit(0 if not bad else 1)
