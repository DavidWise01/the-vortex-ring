#!/usr/bin/env python3
"""v0+58 known-bad for propagation (call P2): one changed failure message on each of check_clean's four failure-text lines must make the
self-test that reads it fail. Each edit is applied to a copy of check_clean beside the original, so its paths resolve the same way. The
unchanged copy is the control and must pass all four. Gate line 4bw."""
import os, subprocess, sys, tempfile
AC = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); CC = os.path.join(AC, "scripts", "check_clean.py")
EDITS = [  # (the line's failure text, one word changed, the self-test that must now fail, does it need a log)
    ('import difflib; print("VERDICT LINES (no frame checked): FAIL")', 'import difflib; print("VERDICT LINES (no frame checked): FAILED")', "--self-test-verdict", True),
    ('if got != want: import difflib; print("VERDICTS: FAIL")', 'if got != want: import difflib; print("VERDICTS: FAILED")', "--self-test-table", False),
    ('print(f"VERDICTS: FAIL (PASS lines neither tracked nor named:', 'print(f"VERDICTS: FAIL (PASS lines neither tracked nor listed:', "--self-test-untracked", False),
    ('[print("   new:     " + l[:120])', '[print("   added:   " + l[:120])', "--self-test-untracked", False)]
def run(text, mode, need_log):
    p = os.path.join(AC, "scripts", "_cc_propagate_kb.py"); open(p, "w").write(text)
    try:
        args = [sys.executable, p, mode]
        if need_log:
            fx = tempfile.NamedTemporaryFile("w", delete=False, suffix=".log").name
            subprocess.run([sys.executable, CC, "--fixture-log", fx], capture_output=True); args.append(fx)
        r = subprocess.run(args, capture_output=True, text=True, timeout=600)
        if need_log: os.unlink(fx)
        return r.returncode
    finally:
        os.unlink(p)
src = open(CC).read(); res = []
for old, new, mode, log in EDITS:
    assert src.count(old) == 1, f"the failure text moved: {old[:40]}"
    res.append((mode, run(src, mode, log), run(src.replace(old, new), mode, log)))
control_ok = all(c == 0 for _, c, _ in res); caught = sum(b != 0 for _, _, b in res)
ok = control_ok and caught == len(EDITS)
print(f"PROPAGATE SELF-TEST (one word changed in each of the four failure messages): {'PASS' if ok else 'FAIL'} · caught {caught} of {len(EDITS)} · "
      f"the unchanged copy passes all four: {control_ok} · " + " · ".join(f"{m} exit {b}" for m, _, b in res))
sys.exit(0 if ok else 1)
