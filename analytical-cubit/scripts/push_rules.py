#!/usr/bin/env python3
"""v0+55: every pushed work commit gets a CI run.
A push head (the commit a push moves a ref to) is a calls head if it touches exactly one records/calls-v0pNN.md, else a work head.
  --markers        offline, git only (gate line): from v0+54's calls commit on, a commit whose message carries a skip marker must be calls-only
  --unrun          network: GitHub's push log + the dot-gate run list into records/unrun.json (run here each turn, like the witness)
  --unrun-check    offline, from that record (gate line): every work head whose push touched the workflow's paths has a dot-gate run
  --self-test      made-up histories for both rules
Known-bad from real history, acknowledged by name: ed9a65b (v0+54's work, its message quoted the marker; graveyard 099)."""
import json, os, re, subprocess, sys, datetime
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); REC = os.path.join(ROOT, "records", "unrun.json")
MARKER = re.compile(r"\[(skip ci|ci skip|no ci|skip actions|actions skip)\]|^skip-checks:\s*true", re.I | re.M)   # GitHub's documented skip markers
CALLS = re.compile(r"^analytical-cubit/records/calls-v0p\d+\.md$")
PATHS = (re.compile(r"^analytical-cubit/"), re.compile(r"^\.github/workflows/analytical-cubit-gate\.yml$"))   # the workflow's own path filter
ACK = {"ed9a65b": "v0+54's work commit; its message quoted the marker, so no run (graveyard 099)"}

def git(*a): return subprocess.run(["git", "-C", ROOT, *a], capture_output=True, text=True).stdout.strip()
def files_of(c): return [f for f in git("show", "--name-only", "--format=", c).split("\n") if f]
def calls_only(files): return len(files) == 1 and bool(CALLS.match(files[0]))
def start():
    """v0+54's calls commit: the first commit the rules cover"""
    return git("log", "--diff-filter=A", "--format=%H", "--", "records/calls-v0p54.md").split()[-1]

def marker_faults(commits):
    """commits: [(sha, message, files)] → the shas that carry a marker without being calls-only"""
    return [c for c, msg, files in commits if MARKER.search(msg) and not calls_only(files)]

def unrun(pushes, has_run, touched, is_calls):
    """pushes: [(head)]; has_run: heads with a dot-gate push run; touched(head) → paths its push changed; is_calls(head) → bool. → work heads with no run"""
    return [h for h in pushes if not is_calls(h) and any(p.match(f) for f in touched(h) for p in PATHS) and h not in has_run]

def markers():
    first = start(); cs = git("rev-list", "--reverse", f"{first}^..HEAD").split()
    commits = [(c, git("log", "-1", "--format=%B", c), files_of(c)) for c in cs]
    carriers = [(c, f) for c, msg, f in commits if MARKER.search(msg)]
    faults = marker_faults(commits); bad = 0
    for c, f in carriers:
        if calls_only(f): print(f"MARKER {c[:7]}: calls-only, held")
        elif c[:7] in ACK: print(f"MARKER {c[:7]}: flagged, a work commit carrying the marker (acknowledged: {ACK[c[:7]]})")
        else: print(f"MARKER {c[:7]}: flagged, a work commit carrying the marker  ← NOT ACKNOWLEDGED"); bad += 1
    seen = {c[:7] for c in faults}; missing = [a for a in ACK if a not in seen]
    for a in missing: print(f"MARKER {a}: the acknowledged known-bad is no longer flagged  ← WRONG"); bad += 1
    print(f"MARKERS: {'PASS' if bad == 0 else 'FAIL'} (since v0+54's calls commit, only calls-only commits carry a skip marker, but the acknowledged one)")
    return 1 if bad else 0

def harvest():
    url = git("remote", "get-url", "origin"); m = re.search(r"github\.com[/:]([^/]+/[^/.]+?)(?:\.git)?/?$", url)
    if not m: print("UNRUN: FAIL (no github.com origin to read)"); sys.exit(1)
    slug = m.group(1)
    raw = subprocess.run(["gh", "api", "--paginate", f"repos/{slug}/activity?per_page=100&activity_type=push"], capture_output=True, text=True, cwd=ROOT).stdout
    pushes = [a for chunk in re.findall(r"\[.*?\](?=\[|$)", raw.strip(), re.S) for a in json.loads(chunk)]
    runs = json.loads(subprocess.run(["gh", "run", "list", "--workflow", "analytical-cubit-gate.yml", "--limit", "1000", "--json", "headSha,event"], capture_output=True, text=True, cwd=ROOT).stdout or "[]")
    if not pushes or not runs: print(f"UNRUN: FAIL (read {len(pushes)} pushes and {len(runs)} runs; nothing written)"); sys.exit(1)
    first = start(); t0 = git("log", "-1", "--format=%cI", first)
    since = [p for p in pushes if datetime.datetime.fromisoformat(p["timestamp"].replace("Z", "+00:00")) >= datetime.datetime.fromisoformat(t0)]
    has_run = {r["headSha"] for r in runs if r["event"] == "push"}
    rows = []
    for p in since:
        h, b = p["after"], p["before"]
        if set(h) == {"0"}: continue   # a deleted ref
        touched = files_of(h) if set(b) == {"0"} else [f for f in git("diff", "--name-only", b, h).split("\n") if f]
        rows.append(dict(head=h, ref=p["ref"], timestamp=p["timestamp"], calls=calls_only(files_of(h)), in_filter=any(q.match(f) for f in touched for q in PATHS), run=h in has_run))
    return dict(about="push heads since v0+54's calls commit: calls or work, inside the workflow's path filter or not, with a dot-gate push run or not (push_rules.py --unrun)", heads=rows)

def unrun_check():
    rec = json.load(open(REC))["heads"]; bad = 0
    if not rec: print("UNRUN: FAIL (the record is empty)"); return 1
    flagged = [r for r in rec if not r["calls"] and r["in_filter"] and not r["run"]]
    for r in flagged:
        if r["head"][:7] in ACK: print(f"UNRUN {r['head'][:7]}: flagged, a work head with no dot-gate run (acknowledged: {ACK[r['head'][:7]]})")
        else: print(f"UNRUN {r['head'][:7]}: flagged, a work head with no dot-gate run  ← NOT ACKNOWLEDGED"); bad += 1
    for a in ACK:
        if a not in {r["head"][:7] for r in flagged}: print(f"UNRUN {a}: the acknowledged known-bad is no longer flagged  ← WRONG"); bad += 1
    print(f"UNRUN: {'PASS' if bad == 0 else 'FAIL'} (every work head pushed since v0+54's calls has a dot-gate run, but the acknowledged one)")
    return 1 if bad else 0

def self_test():
    T = {"w1": ["analytical-cubit/scripts/x.py"], "c1": ["analytical-cubit/records/calls-v0p9.md"], "w2": ["navier-stokes/a.py"], "w3": ["analytical-cubit/x"]}
    got = unrun(["w1", "c1", "w2", "w3"], {"w3"}, lambda h: T[h], lambda h: calls_only(T[h]))
    mk = marker_faults([("a", "work [skip ci]", T["w1"]), ("b", "calls [skip ci]", T["c1"]), ("c", "work, quoting [ci skip]", T["w3"]), ("d", "work\n\nskip-checks: true", T["w1"]), ("e", "a plain work commit", T["w1"])])
    ok = got == ["w1"] and mk == ["a", "c", "d"]
    print("PUSH RULES SELF-TEST (made-up histories: a work head with no run, a calls head with no run, a push outside the path filter, a work head with a run; markers in work and calls commits, two marker spellings and the trailer):",
          "PASS" if ok else "FAIL", f"· unrun flagged {got} · marker faults {mk}")
    return 0 if ok else 1

if __name__ == "__main__":
    if "--self-test" in sys.argv: sys.exit(self_test())
    if "--markers" in sys.argv: sys.exit(markers())
    if "--unrun-check" in sys.argv: sys.exit(unrun_check())
    if "--unrun" in sys.argv:
        r = harvest(); json.dump(r, open(REC, "w"), indent=1)
        print(f"UNRUN harvest: {len(r['heads'])} push heads since v0+54's calls · work heads in the filter with no run: " + (", ".join(h["head"][:7] for h in r["heads"] if not h["calls"] and h["in_filter"] and not h["run"]) or "none")); sys.exit(0)
    print(__doc__)
