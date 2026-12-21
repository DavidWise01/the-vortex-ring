#!/usr/bin/env python3
"""v0+59 known-bads for the "missing" half (calls R2, R3). Before v0+59 the record named 3 short lines, so the slice that lists missing named
lines (at most 5, 120 characters each) was never reached, and 8 mutants on it survived. The untracked self-test now plants a named list of
the record's lines + 6 of 130 characters, in a temp file the child reads through CC_NAMED. Each edit below goes into a copy of check_clean
beside the original; the untracked self-test must fail on each, and pass on the unchanged copy. Gate line 4by."""
import os, subprocess, sys
AC = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); CC = os.path.join(AC, "scripts", "check_clean.py")
EDITS = [  # (name, the text, the edit)
    ("the missing list sliced at 4", '[print("   missing: " + l[:120]) for l in list((named - un).elements())[:5]]',
     '[print("   missing: " + l[:120]) for l in list((named - un).elements())[:4]]'),
    ("each missing line cut at 119", '[print("   missing: " + l[:120]) for l in list((named - un).elements())[:5]]',
     '[print("   missing: " + l[:119]) for l in list((named - un).elements())[:5]]'),
    ("CC_NAMED honoured from any path", "if not (p.endswith(\".named\") and os.path.dirname(os.path.realpath(p)) == tmp): p =", "if not p: p ="),
]
def run(text):
    p = os.path.join(AC, "scripts", f"_cc_reach_kb_{os.getpid()}.py"); open(p, "w").write(text)
    try: return subprocess.run([sys.executable, p, "--self-test-untracked"], capture_output=True, text=True, timeout=600).returncode
    finally: os.unlink(p)
src = open(CC).read(); ctl = run(src); res = []
for name, old, new in EDITS:
    assert src.count(old) == 1, f"the line moved: {old[:50]}"
    res.append((name, run(src.replace(old, new))))
caught = sum(rc != 0 for _, rc in res); ok = ctl == 0 and caught == len(EDITS)
print(f"REACH SELF-TEST (the missing half, sliced at 4 or cut at 119, and a named list read from outside the temp dir): {'PASS' if ok else 'FAIL'} · "
      f"caught {caught} of {len(EDITS)} · the unchanged copy: exit {ctl} · " + " · ".join(f"{n}: exit {rc}" for n, rc in res))
sys.exit(0 if ok else 1)
