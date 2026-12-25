#!/usr/bin/env python3
"""v0+84 · gate line 4dp: a miscommitted record is not a machine that disagrees. scripts/machines.py records a job as a
disagreement when its CLEAN line says "PASS (N tracked file(s) rewritten, all equal by value)": the runner's arithmetic didn't
reproduce a committed record. When the committed record was wrong (this sandbox's rewrite, committed by mistake, tombstone 149),
the runner was right. This runs beside the classifier (machines.py and its v0+54 mutation record stay paired) and moves such a job
from `disagreements` to `miscommits` in records/machines.json when:
  (a) the job's head commit changed at least N files under analytical-cubit/records/,
  (b) a later commit restores each of them to its blob at the head's parent, and
  (c) that later commit names the run, in its message or in a line it adds.
  miscommit_v0p84.py --apply      after `machines.py`: move every qualifying job, write records/machines.json
  miscommit_v0p84.py              the gate: every listed miscommit re-checked against git (exit 1 if one doesn't qualify)
  miscommit_v0p84.py --self-test  a planted job whose head changed no records file must stay a disagreement"""
import json, os, subprocess, sys
AC = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); ROOT = os.path.dirname(AC); REC = os.path.join(AC, "records", "machines.json")
git = lambda *a: subprocess.run(["git", *a], capture_output=True, text=True, cwd=ROOT).stdout


def blob(rev, f):
    out = git("rev-parse", f"{rev}:{f}").strip(); return out if len(out) == 40 else None


def qualifies(row):
    """the restoring commits, if the job is a miscommit; None if it is not"""
    n = row.get("rewritten")
    if row.get("clean") != "PASS" or not isinstance(n, int) or n < 1: return None
    head = git("rev-parse", row["commit"]).strip()
    if len(head) != 40: return None
    files = [f for f in git("diff", "--name-only", f"{head}^", head, "--", "analytical-cubit/records/").split() if f]
    restored = {}
    for c in git("rev-list", "--reverse", f"{head}..HEAD").split():
        named = str(row["run"]) in git("show", "-s", "--format=%B", c) or any(
            l.startswith("+") and str(row["run"]) in l for l in git("show", "--format=", "-U0", c).split("\n"))
        if not named: continue
        for f in files:
            if f not in restored and blob(c, f) is not None and blob(c, f) == blob(f"{head}^", f) and blob(f"{c}^", f) != blob(c, f): restored[f] = c[:7]
    return restored if len(restored) >= n else None


def main(a):
    d = json.load(open(REC))
    if a == ["--apply"]:
        keep, moved = [], list(d.get("miscommits", []))
        for row in d["disagreements"]:
            r = qualifies(row)
            if r: moved.append(dict(row, restored_by=r))
            else: keep.append(row)
        d["disagreements"], d["miscommits"] = keep, moved; json.dump(d, open(REC, "w"), indent=1)
        print(f"MISCOMMIT84 apply: {len(moved)} miscommit(s) · {len(keep)} disagreement(s) left"); return 0
    if a == ["--self-test"]:
        real = next((m for m in d.get("miscommits", []) if m["run"] == 51623099403), None)
        planted = dict(run=51666626085, job="gate (A)", commit="1cac0fd", clean="PASS", rewritten=1)
        ok_real = real is not None and qualifies(real) is not None; ok_plant = qualifies(planted) is None
        ok = ok_real and ok_plant
        print(f"MISCOMMIT84 SELF-TEST (run 51666626085, whose head changed no records file, planted with 1 file rewritten): {'PASS (caught)' if ok else 'FAIL (missed)'} · "
              f"planted stays a disagreement: {'yes' if ok_plant else 'no'} · run 51623099403 still qualifies: {'yes' if ok_real else 'no'}"); return 0 if ok else 1
    if a == []:
        M = d.get("miscommits", []); bad = [m for m in M if qualifies(m) is None]
        runs = sorted({m["run"] for m in M})
        print(f"MISCOMMIT84: {'PASS' if not bad else 'FAIL'} ({len(M)} job(s) recorded as miscommits, runs {', '.join(map(str, runs)) or 'none'}; each re-checked against git: "
              f"its head changed the records, a later commit naming the run restored them)" + ("" if not bad else " · not a miscommit: " + ", ".join(f"{m['run']} {m['job']}" for m in bad)))
        return 0 if not bad else 1
    print(__doc__); return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
