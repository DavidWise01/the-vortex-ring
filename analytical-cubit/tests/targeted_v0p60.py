#!/usr/bin/env python3
"""v0+60: one mutant the gate lines can't reach, run against the known-bad that can. check_clean, the same line as v0+58's 290, run_child's
`rc == want[0] and got == want[1]` made `or`: with a correct child the two always agree, so no gate line sees it. The propagation
known-bad (tests/propagate_v0p58.py) runs copies whose message was changed on purpose, so their output disagrees while the exit code
matches: under `or` those copies pass, and the known-bad must say so. Running it per mutant in the gate would cost hours, so it runs
here once, on this one mutant, in a copy of the tree, with the unmutated copy as control. Writes records/targeted-v0p60.json."""
import json, os, shutil, subprocess, sys, tempfile
AC = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(AC, "scripts"))
if sys.argv[1:] == ["--print"]:   # gate line 4bw: the recorded run
    r = json.load(open(os.path.join(AC, "records", "targeted-v0p60.json")))["rows"][0]
    print(f"TARGETED: line {r['line']} {r['change']} · control exit {r['control_exit']} · mutant exit {r['mutant_exit']} · killed {r['killed']}"); sys.exit(0 if r["killed"] else 1)
import mutate_gate as M
src = open(os.path.join(AC, "scripts", "check_clean.py")).read(); L = 1 + src.split("\n").index('    got = r.stdout.rstrip("\\n").split("\\n"); same = r.returncode == want[0] and got == want[1]')
m = next(x for x in M.kind_mutants(src) if x[4] == L and x[5].startswith("and → or"))
def run(text):
    d = tempfile.mkdtemp(prefix="tg60_"); t = os.path.join(d, "analytical-cubit")
    shutil.copytree(AC, t, ignore=shutil.ignore_patterns("__pycache__", ".lake", "*.olean"))
    open(os.path.join(t, "scripts", "check_clean.py"), "w").write(text)
    r = subprocess.run([sys.executable, os.path.join(t, "tests", "propagate_v0p58.py")], capture_output=True, text=True, timeout=1200)
    shutil.rmtree(d, ignore_errors=True); return r.returncode, r.stdout.strip()
c, co = run(src); k, ko = run(M.apply_kind(src, m))
json.dump(dict(about=__doc__.split("\n")[0], rows=[dict(line=L, change=m[5], kind="logic", control_exit=c, mutant_exit=k, control=co, mutant=ko, killed=c == 0 and k != 0)]),
          open(os.path.join(AC, "records", "targeted-v0p60.json"), "w"), indent=1)
print(f"TARGETED: line {L} {m[5]} · control exit {c} · mutant exit {k} · killed {c == 0 and k != 0}"); print("  " + ko)
