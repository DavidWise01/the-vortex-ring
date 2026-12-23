#!/usr/bin/env python3
"""v0+73: CI time per gate line, scaled by three kinds (calls H1–H3, C1, C2). This turn's first full gate ran with scripts/kindhook:
every Python process wrote its exit time, whether numpy or scipy was loaded, and whether sim/dot5.py was. A gate line is simulator if
any process in its gap loaded dot5; else numeric if any loaded numpy or scipy; else python. Three fixed workloads give each machine
three scales: 4co (python), 4cp (numeric) and 4cr (simulator). A line stands out when CI runs over its scaled time by 20 s and by 10%.
  ci_kind_v0p73.py --label TSLOG HOOKLOG   writes records/gate-kinds-v0p73.json from the hooked gate (not in the gate)
  ci_kind_v0p73.py                         the kinds (gate line 4cs)
  ci_kind_v0p73.py --self-test             synthetic CI from the hooked gate's times: python 1.0, numeric 1.4, simulator 2.4, ±10% (seed 73);
                                           three kinds: none stands out; simulator scaled as numeric: the simulator lines do (gate line 4cs)
  ci_kind_v0p73.py --times TSLOG           writes records/gate-times-v0p73.json, this turn's official gate (one sitting) for the harvest
  ci_kind_v0p73.py --harvest RUN           both jobs; three kinds, and the simulator lines scaled as numeric; writes records/ci-kind-v0p73.json
  ci_kind_v0p73.py --check                 reads that record (pinned by the gate from v0+74)"""
import json, os, random, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); AC = os.path.dirname(HERE); sys.path.insert(0, HERE)
import ci_time_v0p71 as CT
KF = os.path.join(AC, "records", "gate-kinds-v0p73.json"); TF = os.path.join(AC, "records", "gate-times-v0p73.json"); OUT = os.path.join(AC, "records", "ci-kind-v0p73.json")
LIMIT, REL = 20.0, 0.10; CAL = dict(python="4co", numeric="4cp", simulator="4cr")
def stands(loc, kinds, ci):
    sc = {k: ci[c] / loc[c] for k, c in CAL.items() if c in ci and c in loc}; exp = {i: loc[i] * sc[kinds[i]] for i in loc if i in ci and kinds.get(i) in sc}
    return sc, exp, sorted(i for i in exp if ci[i] - exp[i] > max(LIMIT, REL * exp[i]))
as_numeric = lambda kinds: {i: ("numeric" if k == "simulator" else k) for i, k in kinds.items()}
def label(tslog, hooklog):
    pairs = [(CT.ts(l[:27]), l[28:].rstrip("\n")) for l in open(tslog) if len(l) > 28]; loc = CT.times(pairs)
    hs = [(t.timestamp(), m.group(1)) for t, x in pairs if (m := CT.HEAD.match(x))]; end = next(t.timestamp() for t, x in pairs if x.startswith("GATE: "))
    rank = dict(python=0, numeric=1, simulator=2); kinds = {i: "python" for _, i in hs}; scripts = {i: set() for _, i in hs}
    for p in (l.split() for l in open(hooklog) if l.strip()):
        t = float(p[0]); k = "simulator" if len(p) > 4 and p[4] == "1" else "numeric" if "1" in (p[1], p[2]) else "python"
        hit = next((i for j, (t0, i) in enumerate(hs) if t0 <= t < (hs[j + 1][0] if j + 1 < len(hs) else end)), None)
        if hit is None: continue
        scripts[hit].add(os.path.basename(p[3]))
        if rank[k] > rank[kinds[hit]]: kinds[hit] = k
    return kinds, loc, {i: sorted(v) for i, v in scripts.items()}
if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["--label"]:
        kinds, loc, scripts = label(a[1], a[2])
        json.dump(dict(rule="v0+73: simulator if a Python process in the line's gap loaded sim/dot5.py, else numeric if numpy or scipy, else python (scripts/kindhook); seconds header to header in the hooked gate", kinds=kinds, lines=loc, scripts=scripts), open(KF, "w"), indent=1)
        print("wrote", KF, {k: sum(v == k for v in kinds.values()) for k in CAL}); sys.exit(0)
    if a[:1] == ["--times"]:
        pairs = [(CT.ts(l[:27]), l[28:].rstrip("\n")) for l in open(a[1]) if len(l) > 28]
        json.dump(dict(rule="v0+73: seconds per gate line, header to header, this turn's official gate (scripts/ts_tee.py, no hook)", lines=CT.times(pairs)), open(TF, "w"), indent=1); print("wrote", TF); sys.exit(0)
    d = json.load(open(KF)); kinds = d["kinds"]
    if a == []:
        sim = sorted((i for i, k in kinds.items() if k == "simulator"), key=lambda x: (len(x), x)); num = [i for i, k in kinds.items() if k == "numeric"]
        runs = sorted({i for i, v in d["scripts"].items() if any(s.startswith("run_calls") or s == "five_level.py" for s in v)}, key=lambda x: (len(x), x))
        nine = ["4ad", "4ai", "4c", "4d", "4i", "4j", "4l", "4n", "4o"]; ok = kinds.get("4cr") == "simulator" and all(kinds.get(i) == "simulator" for i in nine)
        k = lambda x: (len(x), x); extra = sorted(set(sim) - set(runs) - {"4cr"}, key=k); short = sorted(set(runs) - set(sim), key=k)   # H1 called these two lists empty: it broke
        print(f"KINDS v0+73: {'PASS' if ok else 'FAIL'} · {len(kinds)} gate lines · simulator (a process loaded sim/dot5.py) {len(sim)} · numeric {len(num)} · python {len(kinds) - len(sim) - len(num)} · "
              f"4cr and the nine slow lines of v0+72 all simulator: {ok} · against the script-name rule: dot5 without a run_calls or five_level script name {', '.join(extra) or 'none'}; "
              f"a run_calls script without dot5 {', '.join(short) or 'none'}"); sys.exit(0 if ok else 1)
    if a == ["--self-test"]:
        loc = d["lines"]; rng = random.Random(73); f = dict(python=1.0, numeric=1.4, simulator=2.4)
        ci = {i: loc[i] * f[kinds[i]] * (1 if i in CAL.values() else 1 + rng.uniform(-0.1, 0.1)) for i in loc}
        _, _, three = stands(loc, kinds, ci); _, _, two = stands(loc, as_numeric(kinds), ci); simst = [i for i in two if kinds[i] == "simulator"]
        ok = not three and len(simst) >= 5
        print(f"CI KIND3 SELF-TEST (synthetic CI: python 1.0, numeric 1.4, simulator 2.4, ±10%): {'PASS' if ok else 'FAIL'} · three kinds: standing out {len(three)} · "
              f"the simulator lines scaled as numeric: {len(two)} stand out, simulator lines among them {len(simst)}"); sys.exit(0 if ok else 1)
    if a[:1] == ["--harvest"]:
        loc = json.load(open(TF))["lines"]; log = subprocess.run(["gh", "run", "view", a[1], "--log"], capture_output=True, text=True, cwd=AC).stdout.split("\n"); rec = dict(run=a[1], jobs={})
        for job in sorted({l.split("\t")[0] for l in log if "\t" in l}):
            pairs = []
            for l in log:
                p = l.split("\t")
                if len(p) >= 3 and p[0] == job: s = p[2].lstrip("\ufeff"); pairs.append((CT.ts(s[:28].rstrip("Z")[:26] + "Z"), s[29:]))   # any step name ("UNKNOWN STEP" happens)
            i0 = next((k for k, (_, x) in enumerate(pairs) if x.startswith("1 compile:")), None); i1 = next((k for k, (_, x) in enumerate(pairs) if i0 is not None and k > i0 and x in ("GATE: PASS", "GATE: FAIL")), None)
            ci = CT.times(pairs[i0:i1 + 1]) if i0 is not None and i1 is not None else {}
            if not ci: continue
            cpu = next((l.split("FINGERPRINT cpu: ")[1].split(" · ")[0] for l in log if l.startswith(job + "\t") and "FINGERPRINT cpu: " in l), "?")
            sc, exp, st = stands(loc, kinds, ci); _, _, two = stands(loc, as_numeric(kinds), ci)
            rec["jobs"][job] = dict(cpu=cpu, scales={k: round(v, 3) for k, v in sc.items()}, predicted=round(sum(exp.values()), 1), actual=round(sum(ci[i] for i in exp), 1),
                                    stand=[dict(line=i, ci=round(ci[i], 1), expected=round(exp[i], 1)) for i in st], as_numeric=[i for i in two if kinds[i] == "simulator"], lines={i: round(ci[i], 2) for i in ci})
        json.dump(rec, open(OUT, "w"), indent=1); a = ["--check"]
    if a == ["--check"]:
        rec = json.load(open(OUT)); ok = True
        for job, j in sorted(rec["jobs"].items()):
            sc = j["scales"]; off = j["actual"] / j["predicted"] - 1; ok &= not j["stand"]
            print(f"CI KIND3 {rec['run']} {job} ({j['cpu']}): scales python {sc['python']:.2f}, numeric {sc['numeric']:.2f}, simulator {sc['simulator']:.2f} (simulator/numeric {sc['simulator'] / sc['numeric']:.2f}) · "
                  f"predicted {j['predicted']:.0f} s, measured {j['actual']:.0f} s ({100 * off:+.1f}%) · standing out, three kinds: {len(j['stand'])}"
                  + (" (" + ", ".join(f"{x['line']} {x['ci']:.0f} s against {x['expected']:.0f}" for x in j["stand"]) + ")" if j["stand"] else "")
                  + f" · simulator lines scaled as numeric, standing out: {len(j['as_numeric'])} ({', '.join(j['as_numeric']) or 'none'})")
        sys.exit(0 if ok else 1)
