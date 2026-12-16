#!/usr/bin/env python3
"""v0+23: harvest CI fingerprints and CLEAN results from past dot-gate runs (gh API) into records/machines.json.
A run counts as a REPRODUCTION only if it ran after the Haswell pin (v0+21) and its first CLEAN line says 0 tracked files rewritten.
CI is never given write access: this script runs locally and its output is committed by hand.
usage: machines.py [--self-test]"""
import json, os, re, subprocess, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); PIN = "78d2a71"   # v0+21 commit that pinned OPENBLAS_CORETYPE=Haswell
def classify(log):
    cpu = re.search(r"FINGERPRINT cpu: ([^·\n]+)", log); clean = re.search(r"CLEAN: (PASS|FAIL)[^\n]*?(\d+) tracked file\(s\) rewritten", log)
    rew = int(clean.group(2)) if clean else None
    return dict(cpu=cpu.group(1).strip() if cpu else None, clean=clean.group(1) if clean else None, rewritten=rew,
                reproduced=bool(cpu and clean and clean.group(1) == "PASS" and rew == 0))
def check(d):
    """v0+24 G1: the gate fails if any harvested runner since the pin disagreed"""
    bad = d.get("disagreements", []); n = len(d.get("reproduced_by", []))
    print(f"MACHINES CHECK: {'PASS' if not bad else 'FAIL'} ({n} CPU models reproduced, {len(bad)} disagreements)" + "".join(f"\n   disagreed: run {b.get('run')} {b.get('cpu')}" for b in bad)); return 1 if bad else 0
if "--check" in sys.argv: sys.exit(check(json.load(open(os.path.join(ROOT, "records", "machines.json")))))
if "--self-test-check" in sys.argv:
    d = json.load(open(os.path.join(ROOT, "records", "machines.json"))); d["disagreements"] = d["disagreements"] + [dict(run=0, cpu="INJECTED", clean="PASS", rewritten=1)]
    rc = check(d); print("SELF-TEST (one injected disagreement):", "PASS (caught)" if rc == 1 else "FAIL (missed)"); sys.exit(0 if rc == 1 else 1)
if "--self-test" in sys.argv:
    good = classify("FINGERPRINT cpu: X · 4 cores\nCLEAN: PASS (0 tracked file(s) rewritten, all equal by value)")
    bad = classify("FINGERPRINT cpu: X · 4 cores\nCLEAN: PASS (1 tracked file(s) rewritten, all equal by value)")
    ok = good["reproduced"] and not bad["reproduced"]; print("SELF-TEST (1 file rewritten is not a reproduction):", "PASS (caught)" if ok else "FAIL"); sys.exit(0 if ok else 1)
gh = lambda *a: subprocess.run(["gh", *a], capture_output=True, text=True, cwd=ROOT).stdout
after = set(subprocess.run(["git", "rev-list", f"{PIN}^..HEAD"], capture_output=True, text=True, cwd=ROOT).stdout.split())
runs = json.loads(gh("run", "list", "--workflow", "analytical-cubit-gate.yml", "--limit", "60", "--json", "databaseId,headSha,conclusion,event,createdAt") or "[]")
rows = []
for r in runs:
    if r["headSha"] not in after: continue
    jobs = json.loads(gh("run", "view", str(r["databaseId"]), "--json", "jobs") or "{}").get("jobs", [])
    for j in jobs:
        c = classify(gh("run", "view", "--job", str(j["databaseId"]), "--log"))
        rows.append(dict(run=r["databaseId"], job=j["name"], commit=r["headSha"][:7], event=r["event"], conclusion=j["conclusion"], **c))
models = sorted({x["cpu"] for x in rows if x["reproduced"]})
out = dict(about="CI runners that reproduced the records bit-for-bit since the Haswell pin (v0+21). Harvested locally by scripts/machines.py; CI has no write access.",
           runs=rows, reproduced_by=models, disagreements=[x for x in rows if x["clean"] and not x["reproduced"]])
json.dump(out, open(os.path.join(ROOT, "records", "machines.json"), "w"), indent=1)
print(f"MACHINES: {len(rows)} jobs since the pin · {len(models)} CPU models reproduced: " + "; ".join(models) + f" · disagreements: {len(out['disagreements'])}")
