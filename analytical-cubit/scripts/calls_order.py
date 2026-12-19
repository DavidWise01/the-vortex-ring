#!/usr/bin/env python3
"""v0+53: calls before runs, read from history. For records/calls-v0pNN.md:
  (a) the commit that first adds it touches that file and nothing else
  (b) that commit's parent is the previous turn's last commit (subject starts "analytical-cubit v0+(NN-1)"),
      so every other change of the turn lands after it.
The rule starts at v0+53; calls files before it are listed as known-bads from real history and must fail (a).
usage: calls_order.py | --self-test (a scratch repo: one calls file committed with its records, one on the wrong parent, one control)"""
import os, re, subprocess, sys, tempfile, shutil
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FROM = 53                      # the first turn under the rule
KNOWN_BAD = (50, 51, 52)       # earlier calls files, each first committed together with its records

def git(repo, *a): return subprocess.run(["git", "-C", repo, *a], capture_output=True, text=True).stdout.strip()

def judge(repo, path, nn):
    """(rule a holds, rule b holds, files in the first commit, parent subject)"""
    adds = git(repo, "log", "--diff-filter=A", "--format=%H", "--", path).split()
    if not adds: return False, False, 0, "(never committed)"
    first = adds[-1]
    files = [f for f in git(repo, "show", "--name-only", "--format=", first).split("\n") if f]
    parent = git(repo, "log", "-1", "--format=%s", first + "^")
    return files == [path], parent.startswith(f"analytical-cubit v0+{nn - 1}"), len(files), parent

def self_test():
    d = tempfile.mkdtemp(); g = lambda *a: subprocess.run(["git", "-C", d, "-c", "user.name=t", "-c", "user.email=t@t", *a], capture_output=True, text=True)
    try:
        g("init", "-q"); os.makedirs(os.path.join(d, "records"))
        def commit(msg, files):
            for f, body in files.items(): open(os.path.join(d, f), "w").write(body)
            g("add", *files); g("commit", "-q", "-m", msg)
        commit("analytical-cubit v0+1: start", {"records/r.json": "1"})
        commit("analytical-cubit v0+2: work and its calls together", {"records/r.json": "2", "records/calls-v0p2.md": "calls"})     # (a) broken
        commit("analytical-cubit v0+2b: ci", {"records/ci.json": "x"})
        commit("analytical-cubit v0+3 work: the records first", {"records/r.json": "3"})
        commit("analytical-cubit calls v0+3", {"records/calls-v0p3.md": "calls"})                                                  # alone, but (b) broken
        commit("analytical-cubit v0+3: scores", {"records/calls-v0p3.md": "calls + scores", "records/r.json": "3b"})
        commit("analytical-cubit calls v0+4", {"records/calls-v0p4.md": "calls"})                                                  # control: alone, right after v0+3
        k2 = judge(d, "records/calls-v0p2.md", 2); k3 = judge(d, "records/calls-v0p3.md", 3); c4 = judge(d, "records/calls-v0p4.md", 4)
        ok = (not k2[0]) and k3[0] and not k3[1] and c4[0] and c4[1]
        print("CALLS ORDER SELF-TEST (a scratch repo: calls committed with records, calls alone but after the records, a control):", "PASS" if ok else "FAIL",
              f"· with records: alone {k2[0]} · after the records: alone {k3[0]}, first of its turn {k3[1]} · control: alone {c4[0]}, first of its turn {c4[1]}")
        return 0 if ok else 1
    finally: shutil.rmtree(d, ignore_errors=True)

if __name__ == "__main__":
    if "--self-test" in sys.argv: sys.exit(self_test())
    repo = git(ROOT, "rev-parse", "--show-toplevel"); rel = os.path.relpath(os.path.join(ROOT, "records"), repo)
    if git(repo, "rev-parse", "--is-shallow-repository") == "true": print("CALLS ORDER: FAIL (shallow clone: no history to read)"); sys.exit(1)
    nums = sorted(int(m.group(1)) for f in os.listdir(os.path.join(ROOT, "records")) for m in [re.match(r"calls-v0p(\d+)\.md$", f)] if m)
    bad = 0
    for nn in [n for n in nums if n in KNOWN_BAD or n >= FROM]:
        a, b, nf, parent = judge(repo, f"{rel}/calls-v0p{nn}.md", nn)
        held = a and b; want = nn >= FROM; bad += held != want
        print(f"CALLS ORDER v0p{nn}: {'held' if held else 'broke'} · first commit touches {nf} file{'s' if nf != 1 else ''} · its parent is " + (f"v0+{nn - 1}'s last commit" if b else "not the previous turn's last commit")
              + ("" if held == want else "  ← WRONG"))
    under = [n for n in nums if n >= FROM]
    print(f"CALLS ORDER: {'PASS' if bad == 0 else 'FAIL'} ({len(under)} calls file{'s' if len(under) != 1 else ''} under the rule, all held; {len(KNOWN_BAD)} earlier files, all broke, as known-bads)")
    sys.exit(1 if bad else 0)
