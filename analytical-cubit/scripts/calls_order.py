#!/usr/bin/env python3
"""v0+53: calls before runs, read from history. For records/calls-v0pNN.md:
  (a) the commit that first adds it touches that file and nothing else
  (b) that commit's parent is the previous turn's last commit (subject starts "analytical-cubit v0+(NN-1)"),
      so every other change of the turn lands after it.
The rule starts at v0+53; calls files before it are listed as known-bads from real history and must fail (a).
v0+54, a third-party witness: GitHub's activity log. A calls commit is witnessed alone if some push's `after` is exactly that commit,
and no push of a later commit of its turn (a strict descendant, on any ref) has an earlier timestamp. The rule starts at v0+54;
v0p53 (pushed inside the work's push) is the known-bad from real history.
usage: calls_order.py | --self-test | --witness [--live] (network: harvest GitHub's log into records/push-witness.json, or compare)
       | --witness-check (offline, from the record: the gate) | --self-test-witness (made-up logs)"""
import os, re, subprocess, sys, tempfile, shutil
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FROM = 53                      # the first turn under the rule
KNOWN_BAD = (50, 51, 52)       # earlier calls files, each first committed together with its records

WITNESS_FROM = 54; WITNESS_BAD = (53,); WREC = os.path.join(ROOT, "records", "push-witness.json")

def witnessed(pushes, first, later):
    """pushes: [{after, ref, timestamp}]; first: the calls commit; later: the strict descendants of it. (held, the alone push or None)"""
    alone = sorted((p for p in pushes if p["after"] == first), key=lambda p: p["timestamp"])
    after = sorted(p["timestamp"] for p in pushes if p["after"] in later)
    if not alone: return False, None
    return (not after or alone[0]["timestamp"] < after[0]), alone[0]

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

def harvest(repo, rel):
    import json
    url = git(repo, "remote", "get-url", "origin"); m = re.search(r"github\.com[/:]([^/]+/[^/.]+?)(?:\.git)?/?$", url)   # not gh repo view: it uses GraphQL, which this environment refuses
    if not m: print("WITNESS: FAIL (no github.com origin to read)"); sys.exit(1)
    slug = m.group(1)
    raw = subprocess.run(["gh", "api", "--paginate", f"repos/{slug}/activity?per_page=100&activity_type=push"], capture_output=True, text=True, cwd=repo).stdout
    pushes = [dict(after=a["after"], ref=a["ref"], timestamp=a["timestamp"]) for chunk in re.findall(r"\[.*?\](?=\[|$)", raw.strip(), re.S) for a in json.loads(chunk)]
    out = {}
    for nn in sorted(set(WITNESS_BAD) | {n for n in calls_numbers() if n >= WITNESS_FROM}):
        adds = git(repo, "log", "--diff-filter=A", "--format=%H", "--", f"{rel}/calls-v0p{nn}.md").split()
        if not adds: continue
        first = adds[-1]; later = set(git(repo, "rev-list", "--ancestry-path", f"{first}..HEAD").split())
        held, alone = witnessed(pushes, first, later)
        out[f"v0p{nn}"] = dict(first_commit=first, held=held, alone_push=alone, later_pushes=sorted(p["timestamp"] for p in pushes if p["after"] in later))
    if not pushes: print("WITNESS: FAIL (GitHub returned no pushes; nothing written)"); sys.exit(1)   # v0+54: the first harvest read 0 and its --live 'matched' an empty record
    return dict(about="GitHub's push activity for each calls file under the witness rule (v0+54); harvested by calls_order.py --witness", files=out, pushes_read=len(pushes))

def calls_numbers(): return sorted(int(m.group(1)) for f in os.listdir(os.path.join(ROOT, "records")) for m in [re.match(r"calls-v0p(\d+)\.md$", f)] if m)

def witness_check():
    import json
    rec = json.load(open(WREC))["files"]; bad = 0
    for nn in sorted(set(WITNESS_BAD) | {n for n in calls_numbers() if n >= WITNESS_FROM}):
        r = rec.get(f"v0p{nn}"); want = nn >= WITNESS_FROM
        if r is None: print(f"WITNESS v0p{nn}: broke · not in the record  ← WRONG" if want else f"WITNESS v0p{nn}: missing from the record  ← WRONG"); bad += 1; continue
        if r["held"]: line = f"WITNESS v0p{nn}: held · pushed alone to {r['alone_push']['ref'].split('/')[-1]} at {r['alone_push']['timestamp']}, before any later commit of its turn"
        elif r["alone_push"] is None: line = f"WITNESS v0p{nn}: broke · never the head of a push (it went up together with later commits)"
        else: line = f"WITNESS v0p{nn}: broke · a later commit of its turn was pushed first"
        bad += r["held"] != want; print(line + ("" if r["held"] == want else "  ← WRONG"))
    print(f"WITNESS: {'PASS' if bad == 0 else 'FAIL'} (GitHub's push log, read into records/push-witness.json; {len([n for n in calls_numbers() if n >= WITNESS_FROM])} calls file under the rule, {len(WITNESS_BAD)} known-bad)")
    return 1 if bad else 0

def self_test_witness():
    F, L = "calls", {"work", "work2"}
    a = witnessed([dict(after="calls", ref="refs/heads/main", timestamp="2026-01-01T00:00:00Z"), dict(after="work", ref="refs/heads/main", timestamp="2026-01-01T01:00:00Z")], F, L)[0]
    b = witnessed([dict(after="work", ref="refs/heads/main", timestamp="2026-01-01T01:00:00Z")], F, L)[0]   # pushed together: the calls never a head
    c = witnessed([dict(after="work2", ref="refs/heads/side", timestamp="2026-01-01T00:00:00Z"), dict(after="calls", ref="refs/heads/main", timestamp="2026-01-01T00:30:00Z")], F, L)[0]
    # v0+54 (mutation): two alone pushes, the earlier before the work; two later pushes, the earlier before the calls. [0] and [-1] now differ
    d = witnessed([dict(after="calls", ref="refs/heads/main", timestamp="2026-01-01T00:00:00Z"), dict(after="work", ref="refs/heads/main", timestamp="2026-01-01T01:00:00Z"),
                   dict(after="calls", ref="refs/heads/copy", timestamp="2026-01-01T02:00:00Z")], F, L)
    e = witnessed([dict(after="work2", ref="refs/heads/side", timestamp="2026-01-01T00:00:00Z"), dict(after="calls", ref="refs/heads/main", timestamp="2026-01-01T00:30:00Z"),
                   dict(after="work", ref="refs/heads/main", timestamp="2026-01-01T01:00:00Z")], F, L)[0]
    ok = a and not b and not c and d[0] and d[1]["ref"] == "refs/heads/main" and not e
    print("WITNESS SELF-TEST (made-up logs: calls pushed alone then the work; both in one push; the work pushed to another ref first; the calls pushed alone twice; two later pushes around the calls):", "PASS" if ok else "FAIL",
          f"· alone then work {a} · together {b} · work first elsewhere {c} · alone twice {d[0]}, earliest kept {d[1]['ref'] == 'refs/heads/main'} · later pushes either side {e}")
    return 0 if ok else 1

if __name__ == "__main__":
    if "--self-test" in sys.argv: sys.exit(self_test())
    if "--self-test-witness" in sys.argv: sys.exit(self_test_witness())
    if "--witness-check" in sys.argv: sys.exit(witness_check())
    if "--witness" in sys.argv:
        import json
        repo = git(ROOT, "rev-parse", "--show-toplevel"); rel = os.path.relpath(os.path.join(ROOT, "records"), repo); new = harvest(repo, rel)
        if "--live" in sys.argv:
            old = json.load(open(WREC)); same = old["files"] == new["files"]
            print(f"WITNESS LIVE: {'matches' if same else 'differs from'} the record ({new['pushes_read']} pushes read from GitHub)"); sys.exit(0 if same else 1)
        json.dump(new, open(WREC, "w"), indent=1); print(f"WITNESS: {new['pushes_read']} pushes read; " + " · ".join(f"{k} {'held' if v['held'] else 'broke'}" for k, v in new["files"].items())); sys.exit(0)
    repo = git(ROOT, "rev-parse", "--show-toplevel"); rel = os.path.relpath(os.path.join(ROOT, "records"), repo)
    if git(repo, "rev-parse", "--is-shallow-repository") == "true": print("CALLS ORDER: FAIL (shallow clone: no history to read)"); sys.exit(1)
    nums = calls_numbers()
    bad = 0
    for nn in [n for n in nums if n in KNOWN_BAD or n >= FROM]:
        a, b, nf, parent = judge(repo, f"{rel}/calls-v0p{nn}.md", nn)
        held = a and b; want = nn >= FROM; bad += held != want
        print(f"CALLS ORDER v0p{nn}: {'held' if held else 'broke'} · first commit touches {nf} file{'s' if nf != 1 else ''} · its parent is " + (f"v0+{nn - 1}'s last commit" if b else "not the previous turn's last commit")
              + ("" if held == want else "  ← WRONG"))
    under = [n for n in nums if n >= FROM]
    print(f"CALLS ORDER: {'PASS' if bad == 0 else 'FAIL'} ({len(under)} calls file{'s' if len(under) != 1 else ''} under the rule, all held; {len(KNOWN_BAD)} earlier files, all broke, as known-bads)")
    sys.exit(1 if bad else 0)
