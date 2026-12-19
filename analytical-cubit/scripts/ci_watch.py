#!/usr/bin/env python3
"""v0+25: check EVERY dot-gate CI run since the last one checked, every turn, before the final reply. Exits 1 LOUDLY on any failed job that
hasn't been acknowledged (with a reason) in records/ci_seen.json. A run still in progress is reported as pending and checked next time.
usage: ci_watch.py [--since RUN_ID] [--ack RUN_ID "reason"] | --self-test"""
import json, os, subprocess, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); SEEN = os.path.join(ROOT, "records", "ci_seen.json")
def gh(*a): return subprocess.run(["gh", *a], capture_output=True, text=True, cwd=ROOT).stdout
def judge(runs, seen):
    bad, pend, lines = [], [], []
    for r in runs:
        for j in r["jobs"]:
            st = j["conclusion"] or "pending"; lines.append(f"   run {r['id']} {r['sha'][:7]} {r['event']:8s} {j['name']:10s} {st}")
            if st == "pending": pend.append(r["id"])
            elif st not in ("success", "skipped") and str(r["id"]) not in seen.get("acknowledged", {}): bad.append((r["id"], j["name"], st))
    return bad, pend, lines
def load(): return json.load(open(SEEN)) if os.path.exists(SEEN) else {"checked_through": 0, "acknowledged": {}}
def advance(since, runs, pend, cur):
    """v0+46: the checkpoint, moved into a function so the self-test reaches the pending path. Never past the first pending run."""
    done = [r["id"] for r in runs if r["id"] not in pend]
    if done and not pend: return max(done)
    if pend: return max([since] + [d for d in done if d < min(pend)])
    return cur
if "--self-test" in sys.argv:
    runs = [dict(id=1, sha="a" * 9, event="push", jobs=[dict(name="gate (A)", conclusion="success"), dict(name="gate (B)", conclusion="failure")])]
    bad, _, lines = judge(runs, {"acknowledged": {}}); ok = bad == [(1, "gate (B)", "failure")]
    ok = ok and lines == ["   run 1 aaaaaaa push     gate (A)   success", "   run 1 aaaaaaa push     gate (B)   failure"]   # v0+51: the printed lines, which mutation found unread
    bad2, _, _ = judge(runs, {"acknowledged": {"1": "known"}}); ok = ok and bad2 == []
    fx = [dict(id=i) for i in (11, 12, 13, 14)]   # v0+46 KB: run 13 still pending; the checkpoint must stop at 12, not jump to 14
    ok = ok and advance(10, fx, [13], 10) == 12 and advance(10, fx, [], 10) == 14 and advance(10, [], [], 10) == 10
    print("SELF-TEST (one failed job is loud; acknowledged it is quiet; the checkpoint stops before a pending run):", "PASS (caught)" if ok else "FAIL (missed)"); sys.exit(0 if ok else 1)
seen = load()
if "--ack" in sys.argv:
    i = sys.argv.index("--ack"); seen["acknowledged"][sys.argv[i + 1]] = sys.argv[i + 2]; json.dump(seen, open(SEEN, "w"), indent=1); print("acknowledged", sys.argv[i + 1]); sys.exit(0)
since = int(sys.argv[sys.argv.index("--since") + 1]) if "--since" in sys.argv else seen.get("checked_through", 0)
lst = json.loads(gh("run", "list", "--workflow", "analytical-cubit-gate.yml", "--limit", "100", "--json", "databaseId,headSha,event,status") or "[]")
runs = []
for r in sorted(lst, key=lambda r: r["databaseId"]):
    if r["databaseId"] <= since: continue
    jobs = json.loads(gh("run", "view", str(r["databaseId"]), "--json", "jobs") or "{}").get("jobs", [])
    runs.append(dict(id=r["databaseId"], sha=r["headSha"], event=r["event"], jobs=[dict(name=j["name"], conclusion=j["conclusion"]) for j in jobs]))
bad, pend, lines = judge(runs, seen); print("\n".join(lines))
seen["checked_through"] = advance(since, runs, pend, seen.get("checked_through", 0))
json.dump(seen, open(SEEN, "w"), indent=1)
if bad:
    print("CI WATCH: FAIL !!! " + " · ".join(f"run {i} {n} {s}" for i, n, s in bad) + "  ← unacknowledged failed jobs"); sys.exit(1)
print(f"CI WATCH: PASS ({len(runs)} runs checked{', ' + str(len(set(pend))) + ' pending' if pend else ''}; {len(seen['acknowledged'])} acknowledged failures on record)")
