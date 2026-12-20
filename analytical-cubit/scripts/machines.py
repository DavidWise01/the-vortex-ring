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
    if not clean and re.search(r"(?m)^(?:\S+Z )?CLEAN: FAIL", log):   # v0+24b: a value-check failure prints no file count; it is a disagreement. v0+56b: only a CLEAN line of its own counts; one quoted inside another line (score.py's self-test echoed by the gate) is not the CLEAN step
        # v0+43: unless every file it lists is compiled-Python cache (run 50327748393: four .pyc files committed by mistake). Those
        # say nothing about the machine's arithmetic; recorded as clean="CACHE", neither a reproduction nor a disagreement.
        listed = re.findall(r"(\S+): changed \(", log.split("CLEAN: FAIL", 1)[1].split("##[", 1)[0])
        if listed and all("__pycache__/" in f for f in listed):
            return dict(cpu=cpu.group(1).strip() if cpu else None, clean="CACHE", rewritten=None, pinned=True, reproduced=False, files=listed)
        return dict(cpu=re.search(r"FINGERPRINT cpu: ([^·\n]+)", log).group(1).strip() if cpu else None, clean="FAIL", rewritten=None,
                    pinned="NPY_ENABLE_CPU_FEATURES=X86_V3" in log and "OPENBLAS_CORETYPE=Haswell" in log, reproduced=False)
    pinned = "NPY_ENABLE_CPU_FEATURES=X86_V3" in log and "OPENBLAS_CORETYPE=Haswell" in log   # v0+24b: both pins
    return dict(cpu=cpu.group(1).strip() if cpu else None, clean=clean.group(1) if clean else None, rewritten=rew, pinned=pinned,
                reproduced=bool(pinned and cpu and clean and clean.group(1) == "PASS" and rew == 0))
def check(d):
    """v0+24 G1: the gate fails if any harvested runner since the pin disagreed. v0+52: or if the harvest's window didn't reach back past the pin"""
    bad = d.get("disagreements", []); n = len(d.get("reproduced_by", [])); w = d.get("window", {}); full = w.get("reached_before_pin") is True
    print(f"MACHINES CHECK: {'PASS' if not bad and full else 'FAIL'} ({n} CPU models reproduced, {len(bad)} disagreements" + (f", read {w['runs_since_pin']} of {w['runs_since_pin']} runs since the pin)" if full else ", the harvest window did not reach back past the pin)") + "".join(f"\n   disagreed: run {b.get('run')} {b.get('cpu')}" for b in bad)); return 1 if bad or not full else 0
def window(runs, after, pin_time):
    """v0+52: the runs since the pin that a listing holds, and whether that listing reached back past the pin (newest first, so then nothing since the pin is missing)"""
    import datetime
    t = lambda x: datetime.datetime.fromisoformat(x.replace("Z", "+00:00"))
    return sum(r["headSha"] in after for r in runs), any(t(r["createdAt"]) < t(pin_time) for r in runs)
if "--check" in sys.argv: sys.exit(check(json.load(open(os.path.join(ROOT, "records", "machines.json")))))
if "--self-test-check" in sys.argv:
    d = json.load(open(os.path.join(ROOT, "records", "machines.json"))); d["disagreements"] = d["disagreements"] + [dict(run=0, cpu="INJECTED", clean="PASS", rewritten=1)]
    import io, contextlib; buf = io.StringIO()
    with contextlib.redirect_stdout(buf): rc = check(d)
    named = "disagreed: run 0 INJECTED" in buf.getvalue()   # v0+51: the disagreement is named, not only counted
    print(buf.getvalue(), end=""); print("SELF-TEST (one injected disagreement counted and named):", "PASS (caught)" if rc == 1 and named else "FAIL (missed)"); sys.exit(0 if rc == 1 and named else 1)
if "--self-test-window" in sys.argv:   # v0+52 known-bads: a listing cut off before the pin is not a full window; a record saying so fails --check
    after = {"c3", "c2", "c1"}; pin = "2026-01-02T00:00:00Z"
    full = [dict(headSha=s, createdAt=f"2026-01-0{i}T00:00:00Z") for i, s in ((5, "c3"), (4, "c2"), (3, "c1"))] + [dict(headSha="old", createdAt="2026-01-01T00:00:00Z")]
    a = window(full, after, pin); b = window(full[:2], after, pin)   # the same listing, cut at 2
    import io, contextlib
    rec = json.load(open(os.path.join(ROOT, "records", "machines.json"))); rec["window"] = dict(rec.get("window", {}), reached_before_pin=False)
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf): rc = check(rec)
    said_fail = buf.getvalue().startswith("MACHINES CHECK: FAIL")   # v0+54: the printed word too, not only the exit code (mutation: `not bad and full` → `or` printed PASS and exited 1)
    ok = a == (3, True) and b == (2, False) and rc == 1 and said_fail
    print("WINDOW SELF-TEST (the full listing reads 3 of 3 and reaches past the pin; cut at 2 it does not; a record whose window missed the pin fails the check):", ("PASS (caught)" if ok else "FAIL") + f" · full {a} · cut {b} · check exit {rc}, said FAIL {said_fail}"); sys.exit(0 if ok else 1)
def summarize(pinned, models, hist):
    """v0+46: the record's shape, moved into a function so the self-test reaches the history split"""
    return dict(about="CI runners that reproduced the records (CLEAN PASS, 0 rewritten) under both pins (OPENBLAS Haswell + numpy X86_V3, v0+24b). Earlier runs are history. Harvested locally; CI has no write access.",
           runs=pinned, reproduced_by=models, disagreements=[x for x in pinned if x["clean"] and x["clean"] != "CACHE" and not x["reproduced"]],
           history=dict(note="before the numpy X86_V3 pin: AVX-512 runners agreed bit-for-bit; an AMD EPYC 9V74 without AVX-512 (run 49912866339) moved records by up to 1e-13",
                        runs=hist, reproduced_by=sorted({x["cpu"] for x in hist if x["clean"] == "PASS" and x["rewritten"] == 0}), disagreed=[x for x in hist if x["clean"] and not (x["clean"] == "PASS" and x["rewritten"] == 0)]))
if "--self-test" in sys.argv:
    good = classify("FINGERPRINT cpu: X · 4 cores\nFINGERPRINT pins: OPENBLAS_CORETYPE=Haswell NPY_ENABLE_CPU_FEATURES=X86_V3\nCLEAN: PASS (0 tracked file(s) rewritten, all equal by value)")
    bad = classify("FINGERPRINT cpu: X · 4 cores\nFINGERPRINT pins: OPENBLAS_CORETYPE=Haswell NPY_ENABLE_CPU_FEATURES=X86_V3\nCLEAN: PASS (1 tracked file(s) rewritten, all equal by value)")
    fail = classify("FINGERPRINT cpu: X · 4 cores\nFINGERPRINT pins: OPENBLAS_CORETYPE=Haswell NPY_ENABLE_CPU_FEATURES=X86_V3\nCLEAN: FAIL, the gate changed tracked records:")
    H = "FINGERPRINT cpu: X · 4 cores\nFINGERPRINT pins: OPENBLAS_CORETYPE=Haswell NPY_ENABLE_CPU_FEATURES=X86_V3\nCLEAN: FAIL, the gate changed tracked records:\n"
    cache = classify(H + "   analytical-cubit/scripts/__pycache__/a.cpython-313.pyc: changed (byte compare)")
    mixed = classify(H + "   analytical-cubit/scripts/__pycache__/a.cpython-313.pyc: changed (byte compare)\n   analytical-cubit/records/results-v0p7.json: changed (value)")   # v0+43 KB: one real record among cache files is still a disagreement
    ok = good["reproduced"] and not bad["reproduced"] and fail["clean"] == "FAIL" and not fail["reproduced"] and cache["clean"] == "CACHE" and mixed["clean"] == "FAIL"
    hs = summarize([], [], [dict(cpu="A", clean="PASS", rewritten=0), dict(cpu="B", clean="FAIL", rewritten=2), dict(cpu="C", clean="PASS", rewritten=1)])["history"]   # v0+46 KB
    ok = ok and hs["reproduced_by"] == ["A"] and [x["cpu"] for x in hs["disagreed"]] == ["B", "C"]
    # v0+51: whole records, not two flags (mutation found the cpu, rewritten, pinned and files fields never compared)
    one_pin = classify("FINGERPRINT cpu: X · 4 cores\nFINGERPRINT pins: OPENBLAS_CORETYPE=Haswell\nCLEAN: PASS (0 tracked file(s) rewritten, all equal by value)")
    counted = classify("FINGERPRINT cpu: X · 4 cores\nFINGERPRINT pins: OPENBLAS_CORETYPE=Haswell NPY_ENABLE_CPU_FEATURES=X86_V3\nCLEAN: FAIL (2 tracked file(s) rewritten)")
    want = [(good, dict(cpu="X", clean="PASS", rewritten=0, pinned=True, reproduced=True)), (bad, dict(cpu="X", clean="PASS", rewritten=1, pinned=True, reproduced=False)),
            (fail, dict(cpu="X", clean="FAIL", rewritten=None, pinned=True, reproduced=False)),
            (cache, dict(cpu="X", clean="CACHE", rewritten=None, pinned=True, reproduced=False, files=["analytical-cubit/scripts/__pycache__/a.cpython-313.pyc"])),
            (mixed, dict(cpu="X", clean="FAIL", rewritten=None, pinned=True, reproduced=False)), (one_pin, dict(cpu="X", clean="PASS", rewritten=0, pinned=False, reproduced=False)),
            (counted, dict(cpu="X", clean="FAIL", rewritten=2, pinned=True, reproduced=False)),
            # the listing stops at the runner's first ##[ marker: a real record after it doesn't count (L14's split, never fed a marker before v0+51)
            (classify(H + "   analytical-cubit/scripts/__pycache__/a.cpython-313.pyc: changed (byte compare)\n##[endgroup]\n   analytical-cubit/records/x.json: changed (value)"),
             dict(cpu="X", clean="CACHE", rewritten=None, pinned=True, reproduced=False, files=["analytical-cubit/scripts/__pycache__/a.cpython-313.pyc"])),
            # a CLEAN FAIL with one pin is not pinned (the FAIL path's own pin test, L18)
            (classify("FINGERPRINT cpu: X · 4 cores\nFINGERPRINT pins: OPENBLAS_CORETYPE=Haswell\nCLEAN: FAIL, the gate changed tracked records:"), dict(cpu="X", clean="FAIL", rewritten=None, pinned=False, reproduced=False))]
    ok = ok and all(g == w for g, w in want)
    print("SELF-TEST (1 file rewritten, or a CLEAN FAIL, is not a reproduction; cache-only is not a disagreement, but one real record among cache files is; 9 whole records compared):", "PASS (caught)" if ok else "FAIL"); sys.exit(0 if ok else 1)
gh = lambda *a: subprocess.run(["gh", *a], capture_output=True, text=True, cwd=ROOT).stdout
after = set(subprocess.run(["git", "rev-list", f"{PIN}^..HEAD"], capture_output=True, text=True, cwd=ROOT).stdout.split())
LIMIT = sys.argv[sys.argv.index("--limit") + 1] if "--limit" in sys.argv else "1000"   # v0+52: was a fixed 60, which had silently dropped the 5 oldest of 65 runs since the pin
runs = json.loads(gh("run", "list", "--workflow", "analytical-cubit-gate.yml", "--limit", LIMIT, "--json", "databaseId,headSha,conclusion,event,createdAt") or "[]")
pin_time = subprocess.run(["git", "show", "-s", "--format=%cI", PIN], capture_output=True, text=True, cwd=ROOT).stdout.strip()
since, reached = window(runs, after, pin_time)
if not reached:
    print(f"MACHINES: FAIL (window: the listing of {len(runs)} runs (--limit {LIMIT}) never reached back past the pin; read {since} of at least {since} runs since the pin; nothing written)"); sys.exit(1)
rows = []
for r in runs:
    if r["headSha"] not in after: continue
    jobs = json.loads(gh("run", "view", str(r["databaseId"]), "--json", "jobs") or "{}").get("jobs", [])
    for j in jobs:
        c = classify(gh("run", "view", "--job", str(j["databaseId"]), "--log"))
        rows.append(dict(run=r["databaseId"], job=j["name"], commit=r["headSha"][:7], event=r["event"], conclusion=j["conclusion"], **c))
models = sorted({x["cpu"] for x in rows if x["reproduced"]})
pinned = [x for x in rows if x["pinned"]]; hist = [x for x in rows if not x["pinned"]]
out = summarize(pinned, models, hist); out["window"] = dict(runs_since_pin=since, reached_before_pin=True, limit=int(LIMIT))
json.dump(out, open(os.path.join(ROOT, "records", "machines.json"), "w"), indent=1)
print(f"MACHINES: read {since} of {since} runs since the pin, {len(rows)} jobs · {len(models)} CPU models reproduced: " + "; ".join(models) + f" · disagreements: {len(out['disagreements'])}")
