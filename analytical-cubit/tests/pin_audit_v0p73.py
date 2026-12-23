#!/usr/bin/env python3
"""v0+73: machine-dependent pins, found from CI logs before CI fails on them (calls H4, H5). Each CI run runs the same commit on two
machines. Every gate output line is compared between the two jobs, line by gate line; a line whose text differs, other than one naming
either job's CPU, is a machine reading. If check.sh pins that exact text, the gate fails on one of the two machines.
  pin_audit_v0p73.py --harvest RUN...   reads each run's two jobs (gh, after CI) and writes records/pin-audit-v0p73.json: the differing
                                        lines, and whether check.sh at that run's commit pinned each (not in the gate)
  pin_audit_v0p73.py                    the stored runs: lines differing, pinned then, and pinned now by today's check.sh (gate line 4cs)
  pin_audit_v0p73.py --self-test        known-bad: run 51216041053's old-way count, pinned again in a copy of today's check.sh, is flagged
                                        by gate line (4cq); today's check.sh as it is flags nothing (gate line 4cs)"""
import collections, json, os, re, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); AC = os.path.dirname(HERE); REC = os.path.join(AC, "records", "pin-audit-v0p73.json")
HEAD = re.compile(r"^(\d+[a-z]*) ")
def pins(text):
    """every exact text check.sh pins with grep -qxF, unescaped"""
    return {re.sub(r'\\(.)', r'\1', m) for m in re.findall(r'grep -qxF "((?:[^"\\]|\\.)*)"', text)}
def by_line(lines):
    out, cur = collections.defaultdict(list), "-"
    for x in lines:
        m = HEAD.match(x)
        if m: cur = m.group(1); continue
        out[cur].append(x[3:] if x.startswith("   ") else x)
    return out
def flagged(runs, ptext):
    p = pins(ptext); return sorted({(r["run"], d["line"]) for r in runs for d in r["differ"] if any(t in p for t in d["a"] + d["b"])})
if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["--harvest"]:
        keep = json.load(open(REC)).get("acknowledged", {}) if os.path.exists(REC) else {}
        rec = dict(rule="v0+73: per run, gate output lines that differ between its two jobs (CPU-naming lines left out), and whether check.sh at the run's commit pinned them", acknowledged=keep, runs=[])
        for run in a[1:]:
            sha = subprocess.run(["gh", "run", "view", run, "--json", "headSha", "-q", ".headSha"], capture_output=True, text=True, cwd=AC).stdout.strip()
            log = subprocess.run(["gh", "run", "view", run, "--log"], capture_output=True, text=True, cwd=AC).stdout.split("\n")
            jobs = sorted({l.split("\t")[0] for l in log if "\t" in l}); text, cpu = {}, {}
            for j in jobs:
                g = [l.split("\t")[2].lstrip("\ufeff")[29:] for l in log if l.startswith(j + "\t") and len(l.split("\t")) >= 3]   # the step's name can be "UNKNOWN STEP" in GitHub's log
                s = next((k for k, x in enumerate(g) if x.startswith("1 compile:")), None); e = next((k for k, x in enumerate(g) if s is not None and k > s and x in ("GATE: PASS", "GATE: FAIL")), None)
                if s is None or e is None: continue
                text[j] = by_line(g[s:e]); cpu[j] = next((l.split("FINGERPRINT cpu: ")[1].split(" · ")[0].strip() for l in log if l.startswith(j + "\t") and "FINGERPRINT cpu: " in l), "?")
            if len(text) != 2: continue
            A, B = jobs[0], jobs[1]; then = pins(subprocess.run(["git", "-C", AC, "show", f"{sha}:analytical-cubit/scripts/check.sh"], capture_output=True, text=True).stdout)
            names = [c for c in cpu.values() if c != "?"]; diff = []; n = 0
            for i in sorted(set(text[A]) | set(text[B]), key=lambda x: (len(x), x)):
                ca, cb = collections.Counter(text[A].get(i, [])), collections.Counter(text[B].get(i, [])); n += sum(ca.values())
                oa = [t for t in (ca - cb).elements() if not any(c in t for c in names)]; ob = [t for t in (cb - ca).elements() if not any(c in t for c in names)]
                if oa or ob: diff.append(dict(line=i, a=oa, b=ob, pinned_then=any(t in then for t in oa + ob)))
            rec["runs"].append(dict(run=run, sha=sha[:7], jobs={A: cpu[A], B: cpu[B]}, compared=n, differ=diff))
        json.dump(rec, open(REC, "w"), indent=1); print("wrote", REC, len(rec["runs"]), "runs"); sys.exit(0)
    rec = json.load(open(REC)); now = open(os.path.join(AC, "scripts", "check.sh")).read()
    if a == ["--self-test"]:
        r2 = [r for r in rec["runs"] if r["run"] == "51216041053"]; old = next(t for d in r2[0]["differ"] if d["line"] == "4cq" for t in d["a"] + d["b"] if "without the wait" in t)
        planted = now + f'\n: planted pin, never run: grep -qxF "{old}" <<<"$kq0"\n'; f1 = flagged(r2, planted); f0 = flagged(r2, now)
        ok = ("51216041053", "4cq") in f1 and not f0
        print(f"PIN AUDIT SELF-TEST (run 51216041053's old-way count pinned again in a copy of today's check.sh): {'PASS' if ok else 'FAIL'} · flagged: "
              f"{', '.join(f'{l} (run {r})' for r, l in f1) or 'none'} · today's check.sh as it is: {', '.join(l for _, l in f0) or 'none'}"); sys.exit(0 if ok else 1)
    bad = [x for x in flagged(rec["runs"], now) if "/".join(x) not in rec.get("acknowledged", {})]; ack = [x for x in flagged(rec["runs"], now) if "/".join(x) in rec.get("acknowledged", {})]
    for r in rec["runs"]:
        print(f"PIN AUDIT run {r['run']} ({r['sha']}: {' and '.join(r['jobs'].values())}): {r['compared']} output lines compared · gate lines with a machine reading: {len(r['differ'])}"
              + (f" ({', '.join(d['line'] for d in r['differ'])})" if r["differ"] else "") + f" · pinned at that commit: {', '.join(d['line'] for d in r['differ'] if d['pinned_then']) or 'none'}")
    print(f"PIN AUDIT v0+73: {'PASS' if not bad else 'FAIL'} · {len(rec['runs'])} runs · machine readings pinned by today's check.sh: {len(bad)}" + (f" ({', '.join(f'{l} (run {r})' for r, l in bad)})" if bad else "")
          + (f" · acknowledged, with a reason in the record: {', '.join(f'{l} (run {r})' for r, l in ack)}" if ack else "")); sys.exit(0 if not bad else 1)
