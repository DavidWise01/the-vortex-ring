#!/usr/bin/env python3
"""v0+85 · gate line 4dr: every verdict line a log removed or added, printed and counted. check_clean.py's verdict diff prints
unified_diff(...)[2:12], ten lines, so a third hunk never shows (v0+83: two hunks of additions, and neither retired verdict named).
This script uses check_clean's own compare (its functions and constants, loaded from its source without running its modes) and
prints the whole difference. It sits beside check_clean so check_clean's source and line numbers, which mutation records pin, don't move.
  verdict_diff_v0p85.py LOG          every removed and added verdict line, exit 1 if any
  verdict_diff_v0p85.py --self-test  three verdict lines removed from a fixture, in three separate hunks; and the unchanged fixture"""
import ast, collections, os, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); AC = os.path.dirname(HERE); CC = os.path.join(AC, "scripts", "check_clean.py")


def load_cc():
    tree = ast.parse(open(CC).read())
    keep = [n for n in tree.body if isinstance(n, (ast.Import, ast.ImportFrom, ast.FunctionDef))
            or (isinstance(n, ast.Assign) and not isinstance(n.value, ast.Call) or isinstance(n, ast.Assign) and ast.unparse(n.value).startswith("os.path"))]
    g = {"__file__": CC, "__name__": "check_clean_parts"}; exec(compile(ast.Module(body=keep, type_ignores=[]), CC, "exec"), g); return g


def diff(log):
    g = load_cc(); got, want = g["compare_verdicts"](g["read_log"](log))
    gone = sorted((collections.Counter(want) - collections.Counter(got)).elements())
    new = sorted((collections.Counter(got) - collections.Counter(want)).elements()); return gone, new, len(want), len(got)


def show(log):
    gone, new, w, n = diff(log)
    out = [f"VERDICT DIFF v0+85: removed {len(gone)} · added {len(new)} (records/verdicts.txt {w} lines, the log {n})"]
    out += ["   - " + l for l in gone] + ["   + " + l for l in new]; return (0 if not gone and not new else 1), out


def self_test():
    fd, fx = tempfile.mkstemp(); os.close(fd)
    subprocess.run([sys.executable, CC, "--fixture-log", fx], capture_output=True, text=True, check=True)
    lines = open(fx).read().split("\n"); want = [w for w in open(os.path.join(AC, "records", "verdicts.txt")).read().split("\n") if w]
    plain = [i for i, w in enumerate(want) if not w.startswith(("SV ", "TB ")) and lines.count(w) == 1 and want.count(w) == 1]
    picks = [min(plain, key=lambda i: abs(i - len(want) * f)) for f in (0.2, 0.5, 0.8)]
    apart = all(b - a > 7 for a, b in zip(picks, picks[1:]))   # more than twice unified_diff's three lines of context: three hunks
    gone3 = [want[i] for i in picks]; planted = [l for l in lines if l not in gone3]
    fd, pl = tempfile.mkstemp(); os.close(fd); open(pl, "w").write("\n".join(planted))
    rc_c, out_c = show(fx); rc_p, out_p = show(pl)
    cc = subprocess.run([sys.executable, CC, "--verdicts-lines", pl], capture_output=True, text=True)
    hunks = sum(1 for l in cc.stdout.split("\n") if l.strip().startswith("@@"))
    named_by_cc = sum(1 for g3 in gone3 if any(l.strip() == "-" + g3 for l in cc.stdout.split("\n")))
    printed = all(("   - " + g3) in out_p for g3 in gone3)
    ok = rc_c == 0 and out_c[0].startswith("VERDICT DIFF v0+85: removed 0 · added 0 ") and len(out_c) == 1 and rc_p == 1 \
        and out_p[0].startswith("VERDICT DIFF v0+85: removed 3 · added 0 ") and printed and len(out_p) == 4 and apart and cc.returncode == 1
    os.unlink(fx); os.unlink(pl)
    print(f"VERDICT DIFF SELF-TEST (three verdict lines removed in three separate hunks; the unchanged fixture): {'PASS (caught)' if ok else 'FAIL'} · "
          f"control: removed 0 · added 0: {'yes' if rc_c == 0 and len(out_c) == 1 else 'no'} · planted: removed 3 · added 0, all three printed: {'yes' if printed and rc_p == 1 else 'no'} · "
          f"the picks more than 7 rows apart: {'yes' if apart else 'no'}")
    print(f"VERDICT DIFF beside check_clean (v0+85, not pinned): check_clean --verdicts-lines on the planted log: exit {cc.returncode} · hunks shown {hunks} · removed lines it names {named_by_cc} of 3")
    return 0 if ok else 1


if __name__ == "__main__":
    a = sys.argv[1:]
    if a == ["--self-test"]: sys.exit(self_test())
    if len(a) == 1 and os.path.exists(a[0]):
        rc, out = show(a[0]); print("\n".join(out)); sys.exit(rc)
    print(__doc__); sys.exit(2)
