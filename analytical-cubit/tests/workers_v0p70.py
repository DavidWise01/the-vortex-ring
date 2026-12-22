#!/usr/bin/env python3
"""v0+70: two workers, two copies (calls H1, H2, C1, C2). The known-bad forces the clash two workers sharing one copy would have: five
(CAUGHT, SILENT) pairs from v0+69's record; for each pair both workers write their mutant, wait at a barrier, then run. In one shared
copy both runs see the mutant written last, so exactly one row per pair comes out wrong; in two copies none does.
  workers_v0p70.py               v0+70's record against v0+69's, row by row, and the wall time against this sitting's one-worker prediction
  workers_v0p70.py --self-test   the barrier known-bad, live (about 20 mutant runs)"""
import json, os, shutil, sys, threading
HERE = os.path.dirname(os.path.abspath(__file__)); AC = os.path.dirname(HERE); sys.path.insert(0, HERE)
import gate_order_v0p69 as GO, carry_v0p69 as CA
M = GO.M; R = CA.R; S = "check_clean.py"
KEYS = ("kind", "line", "change", "code", "mark", "outcome", "line_sha", "line_nsha", "by")
def pairs(rows, n=5):
    c = [i for i, r in enumerate(rows) if r["mark"] == "code" and r["outcome"] == "CAUGHT"]; u = [i for i, r in enumerate(rows) if r["mark"] == "code" and r["outcome"] == "SILENT"]
    return list(zip(c[::97][:n], u[::61][:n]))
def clash(shared):
    old = R("v0p69"); w1, d1, _ = M.workdir("kb70a_"); w2, d2, _ = (w1, d1, None) if shared else M.workdir("kb70b_")
    src = open(os.path.join(d1, "scripts", S)).read(); allm = M.kind_mutants(src) + M.float_mutants(src)
    lines = M.ordered(M.gate_lines(S, os.path.join(d1, "scripts", "check.sh"))); base = M.run_lines(d1, lines); wrong = []
    for a, b in pairs(old):
        bar, got, first = threading.Barrier(2), {}, threading.Event()   # the CAUGHT one writes first, the SILENT one second: the clash is the same every run
        def go(i, d, wait):
            p = os.path.join(d, "scripts", S)
            if wait: first.wait()
            open(p, "w").write(M.apply_kind(src, allm[i])); first.set(); bar.wait(); got[i] = M.score(base, M.run_lines(d, lines, early=True)); bar.wait(); open(p, "w").write(src)
        ts = [threading.Thread(target=go, args=(a, d1, False)), threading.Thread(target=go, args=(b, d2, True))]; [t.start() for t in ts]; [t.join() for t in ts]
        wrong += [i for i in (a, b) if got[i] != old[i]["outcome"]]
    shutil.rmtree(w1, ignore_errors=True)
    if not shared: shutil.rmtree(w2, ignore_errors=True)
    return wrong
if __name__ == "__main__":
    if sys.argv[1:] == ["--self-test"]:
        sh, sep = clash(True), clash(False); ok = len(sh) == 5 and not sep
        print(f"WORKERS SELF-TEST (5 CAUGHT/SILENT pairs, both written before either runs): {'PASS' if ok else 'FAIL'} · one shared copy: rows wrong {len(sh)} (one per pair, the CAUGHT one, run on its SILENT partner: lines "
              f"{', '.join(str(R('v0p69')[i]['line']) for i in sh)}) · two copies: rows wrong {len(sep)}"); sys.exit(0 if ok else 1)
    a, b = R("v0p69"), R("v0p70"); d = [i for i, (x, y) in enumerate(zip(a, b)) if any(x.get(k) != y.get(k) for k in KEYS)] + list(range(min(len(a), len(b)), max(len(a), len(b))))
    e = json.load(open(os.path.join(AC, "records", "mutants-v0p70-kinds.json")))["scripts"][S]; wall = e["wall"]
    dr = json.load(open(os.path.join(AC, "records", "order-drift-v0p70.json"))); cost, over = {}, dr["overhead"]
    for l in dr["check_sh_order"]: cost[l] = sum(r["s"][l] for r in dr["rows"]) / len(dr["rows"])
    order = json.load(open(GO.REC))["order"]
    one = sum(over + sum(cost[l] for l in (order[:order.index(r["by"]) + 1] if r.get("by") else order)) for r in a if r["outcome"] != "NOT VALID")   # this sitting's costs, v0+69's catching lines
    run = [r for r in b if "s" in r]; un = [r["s"] for r in run if r["outcome"] != "CAUGHT"]; un1 = over + sum(cost.values()); rise = (sum(un) / len(un)) / un1 - 1
    ok = not d and wall <= 0.65 * one   # the rise was a call (C2), scored in calls-v0p70.md; reported here, not gated
    print(f"WORKERS v0+70: {'PASS' if ok else 'FAIL'} · {len(b)} rows against v0+69's {len(a)}, rows that differ {len(d)} ({len(KEYS)} fields) · two workers, wall {wall:.0f} s · "
          f"this sitting's one-worker prediction {one:.0f} s (the 50 fresh rows' line costs, v0+69's catching lines) · ratio {wall / one:.2f} (call: at most 0.65)")
    print(f"WORKERS v0+70 · each row under two workers: not caught {sum(un) / len(un):.3f} s against this sitting's serial {un1:.3f} s, {100 * rise:+.0f}% (called +10% to +60%: broke) · "
          f"caught {sum(r['s'] for r in run if r['outcome'] == 'CAUGHT') / sum(1 for r in run if r['outcome'] == 'CAUGHT'):.3f} s · rows {sum(r['s'] for r in run):.0f} s in all"); sys.exit(0 if ok else 1)
