#!/usr/bin/env python3
"""v0+72: CI's time per gate line, scaled by the line's kind (calls H1–H4, C1, C2). This turn's first full gate ran with
scripts/kindhook on PYTHONPATH: every Python process wrote its exit time and whether numpy or scipy was loaded. A gate line is numeric
if any process that exited in its gap (header to next header) loaded either; otherwise python (lines with no Python process count as
python). 4co (pure Python) and 4cp (numpy) are fixed workloads: a numeric line's expected CI time is its local time × CI(4cp)/local(4cp),
a python line's × CI(4co)/local(4co). A line stands out when CI runs more than 20 s past that.
  ci_kind_v0p72.py --label TSLOG HOOKLOG   writes records/gate-kinds-v0p72.json: each line's kind and local seconds (not in the gate)
  ci_kind_v0p72.py                         the kinds (gate line 4cq)
  ci_kind_v0p72.py --self-test             synthetic CI from the local times: python 1.0, numeric 1.4, ±10% (seed 72); kinds right, none
                                           stands out; kinds swapped, 4ai must (gate line 4cq). From v0+72 a line stands out when it runs
                                           over by 20 s and by 10% (the 20 s rule alone broke on 4ai's jitter)
  ci_kind_v0p72.py --harvest RUN           both jobs of a CI run, kinds right and swapped; writes records/ci-kind-v0p72.json (after CI)
  ci_kind_v0p72.py --check                 reads that record (pinned by the gate from v0+73)"""
import datetime, json, os, random, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); AC = os.path.dirname(HERE); sys.path.insert(0, HERE)
import ci_time_v0p71 as CT
KF = os.path.join(AC, "records", "gate-kinds-v0p72.json"); OUT = os.path.join(AC, "records", "ci-kind-v0p72.json"); LIMIT = 20.0; CAL = dict(python="4co", numeric="4cp")
REL = 0.10   # v0+72, after H4 broke: a line stands out when CI runs more than 20 s AND more than 10% past its scaled time
def stands(loc, kinds, ci, rel=0.0):
    sc = {k: ci[c] / loc[c] for k, c in CAL.items()}; exp = {i: loc[i] * sc[kinds[i]] for i in loc if i in ci}
    return sc, exp, sorted(i for i in exp if ci[i] - exp[i] > max(LIMIT, rel * exp[i]))
swap = lambda kinds: {i: ("python" if k == "numeric" else "numeric") for i, k in kinds.items()}
if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["--label"]:
        pairs = [(CT.ts(l[:27]), l[28:].rstrip("\n")) for l in open(a[1]) if len(l) > 28]; loc = CT.times(pairs)
        hs = [(t.timestamp(), m.group(1)) for t, x in pairs if (m := CT.HEAD.match(x))]; end = next(t.timestamp() for t, x in pairs if x.startswith("GATE: "))
        procs = [l.split() for l in open(a[2]) if l.strip()]; kinds = {i: "python" for _, i in hs}; nproc = {i: 0 for _, i in hs}
        for p in procs:
            t = float(p[0]); hit = [i for k, (t0, i) in enumerate(hs) if t0 <= t < (hs[k + 1][0] if k + 1 < len(hs) else end)]
            if not hit: continue
            nproc[hit[0]] += 1
            if p[1] == "1" or p[2] == "1": kinds[hit[0]] = "numeric"
        json.dump(dict(rule="v0+72: a gate line is numeric if any Python process that exited in its gap loaded numpy or scipy (scripts/kindhook); seconds header to header", kinds=kinds, processes=nproc, lines=loc), open(KF, "w"), indent=1)
        print("wrote", KF, sum(k == "numeric" for k in kinds.values()), "numeric of", len(kinds)); sys.exit(0)
    d = json.load(open(KF)); kinds, loc = d["kinds"], d["lines"]
    if a == []:
        num = sorted(i for i, k in kinds.items() if k == "numeric"); ok = len(num) < len(kinds) / 2 and "4ai" in num and "4d" in num
        print(f"KINDS v0+72: {'PASS' if ok else 'FAIL'} · {len(kinds)} gate lines · numeric (a process in the line loaded numpy or scipy) {len(num)} · python {len(kinds) - len(num)} · "
              f"4ai {kinds.get('4ai')} · 4d {kinds.get('4d')} · the two yardsticks: 4co {kinds.get('4co')}, 4cp {kinds.get('4cp')}"); sys.exit(0 if ok else 1)
    if a == ["--self-test"]:
        rng = random.Random(72); ci = {i: loc[i] * (1.4 if kinds[i] == "numeric" else 1.0) * (1 if i in CAL.values() else 1 + rng.uniform(-0.1, 0.1)) for i in loc}
        _, _, r1 = stands(loc, kinds, ci); _, _, right = stands(loc, kinds, ci, REL); _, _, wrong = stands(loc, swap(kinds), ci, REL); ok = not right and "4ai" in wrong
        print(f"CI KIND SELF-TEST (synthetic CI: python 1.0, numeric 1.4, ±10%): {'PASS' if ok else 'FAIL'} · the v0+71 rule (over by 20 s), kinds right: standing out {len(r1)} "
              f"({', '.join(r1) or 'none'}: the call broke) · the v0+72 rule (over by 20 s and by 10%), kinds right: {len(right)} · kinds swapped: {len(wrong)} ({', '.join(wrong) or 'none'})"); sys.exit(0 if ok else 1)
    if a[:1] == ["--harvest"]:
        log = subprocess.run(["gh", "run", "view", a[1], "--log"], capture_output=True, text=True, cwd=AC).stdout.split("\n"); rec = dict(run=a[1], jobs={})
        for job in sorted({l.split("\t")[0] for l in log if "\t" in l}):
            pairs = []
            for l in log:
                p = l.split("\t")
                if len(p) >= 3 and p[0] == job and p[1].startswith("run the gate"): s = p[2].lstrip("\ufeff"); pairs.append((CT.ts(s[:28].rstrip("Z")[:26] + "Z"), s[29:]))
            ci = CT.times(pairs)
            if not ci: continue
            sc, exp, st1 = stands(loc, kinds, ci); _, _, st = stands(loc, kinds, ci, REL); _, _, sw = stands(loc, swap(kinds), ci, REL); _, _, sw1 = stands(loc, swap(kinds), ci); pt, at = sum(exp.values()), sum(ci[i] for i in exp)
            rec["jobs"][job] = dict(python=round(sc["python"], 3), numeric=round(sc["numeric"], 3), predicted=round(pt, 1), actual=round(at, 1),
                                    stand=[dict(line=i, ci=round(ci[i], 1), expected=round(exp[i], 1)) for i in st], swapped=sw, stand_20s=st1, swapped_20s=sw1, lines={i: round(ci[i], 2) for i in ci})
        json.dump(rec, open(OUT, "w"), indent=1); a = ["--check"]
    if a == ["--check"]:
        rec = json.load(open(OUT)); ok = True
        for job, j in sorted(rec["jobs"].items()):
            off = j["actual"] / j["predicted"] - 1; ok &= not j["stand"] and {"4ai", "4d"} <= set(j["swapped"])
            print(f"CI KIND {rec['run']} {job}: python scale {j['python']:.2f}, numeric {j['numeric']:.2f} ({j['numeric'] / j['python']:.2f}×) · predicted {j['predicted']:.0f} s, measured {j['actual']:.0f} s ({100 * off:+.1f}%) · "
                  f"standing out, kinds right: {len(j['stand'])}" + (" (" + ", ".join(f"{x['line']} {x['ci']:.0f} s against {x['expected']:.0f}" for x in j["stand"]) + ")" if j["stand"] else "")
                  + f" · kinds swapped: {len(j['swapped'])} ({', '.join(j['swapped']) or 'none'}) · on the v0+71 rule alone (over by 20 s): right {len(j['stand_20s'])} ({', '.join(j['stand_20s']) or 'none'}), swapped {len(j['swapped_20s'])}")
        sys.exit(0 if ok else 1)
