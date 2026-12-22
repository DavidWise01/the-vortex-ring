#!/usr/bin/env python3
"""v0+70: is the gate-line order still the right one? (calls H3, H4; and this sitting's serial costs for C1, C2.) A fresh sample of 50
run rows (seed 70, none of v0+69's 200): each mutant runs every gate line alone, fail reset, timed, serially. Their greedy order is
compared with the order in use (records/gate-order-v0p69.json). The order is stale when the one in use costs more than 5% over the
best greedy order of the fresh rows; identical or not, and the lines that moved, are reported too.
  order_drift_v0p70.py --measure    runs the 50 and writes records/order-drift-v0p70.json (not in the gate)
  order_drift_v0p70.py              the comparison, and this sitting's predictions for one worker (gate line 4cl)
  order_drift_v0p70.py --self-test  known-bad: 4ay's and 4bk's costs swapped in a copy: the order changes, the moved lines are named,
                                    and the order in use costs more than 5% over the new one"""
import json, os, random, sys
HERE = os.path.dirname(os.path.abspath(__file__)); AC = os.path.dirname(HERE); sys.path.insert(0, HERE)
import gate_order_v0p69 as GO
M = GO.M; REC = os.path.join(AC, "records", "order-drift-v0p70.json"); N, SEED, LIMIT = 50, 70, 0.05
def verdict(rows, use, L, over):
    best, cost = GO.greedy(L, rows); cu, cb = GO.predict(use, rows, over), GO.predict(best, rows, over)
    moved = [l for i, l in enumerate(use) if best[i] != l]; regret = cu / cb - 1
    return dict(best=best, cost=cost, cu=cu, cb=cb, regret=regret, moved=moved, same=best == use)
if __name__ == "__main__":
    use = json.load(open(GO.REC))["order"]
    if sys.argv[1:] == ["--measure"]:
        work, dst, tdir = M.workdir("drift70_"); s = "check_clean.py"; path = os.path.join(dst, "scripts", s); src = open(path).read()
        lines = M.gate_lines(s, os.path.join(dst, "scripts", "check.sh")); allm = M.kind_mutants(src) + M.float_mutants(src)
        old = json.load(open(os.path.join(AC, "records", "mutants-v0p69-kinds.json")))["scripts"][s]["after_fix"]; seen = {r["i"] for r in json.load(open(GO.REC))["rows"]}
        run = [i for i, r in enumerate(old) if r["outcome"] != "NOT VALID" and i not in seen]; pick = sorted(random.Random(SEED).sample(run, N))
        base, bw = GO.per_line(dst, lines); assert not any(f for _, f, _ in base)
        rows = []
        for i in pick:
            open(path, "w").write(M.apply_kind(src, allm[i])); got, w = GO.per_line(dst, lines); open(path, "w").write(src)
            rows.append(dict(i=i, line=old[i]["line"], change=old[i]["change"], was=old[i]["outcome"], f={a: f for a, f, _ in got}, s={a: round(t, 4) for a, _, t in got}, wall=round(w, 3)))
        over = sum(r["wall"] - sum(r["s"].values()) for r in rows) / N
        json.dump(dict(rule="v0+70: 50 fresh run rows (seed 70, none of v0+69's 200), each gate line alone with fail reset, timed, serially", seed=SEED, n=N, of=len(run) + len(seen),
                       check_sh_order=[GO.lab(l) for l in lines], overhead=round(over, 4), base=[dict(l=a, s=round(t, 4)) for a, _, t in base], rows=rows), open(REC, "w"), indent=1)
        import shutil; shutil.rmtree(work, ignore_errors=True); print("wrote", REC); sys.exit(0)
    d = json.load(open(REC)); rows, L, over, n_run = d["rows"], d["check_sh_order"], d["overhead"], d["of"]
    if sys.argv[1:] == ["--self-test"]:
        sw = [dict(r, s=dict(r["s"], **{"4ay": r["s"]["4bk"], "4bk": r["s"]["4ay"]})) for r in rows]; v = verdict(sw, use, L, over)
        ok = not v["same"] and v["moved"] and v["regret"] > LIMIT
        print(f"ORDER DRIFT SELF-TEST (4ay's and 4bk's costs swapped): {'PASS' if ok else 'FAIL'} · greedy order now {' '.join(v['best'])} · lines moved from the order in use: "
              f"{', '.join(v['moved'])} · the order in use costs {100 * v['regret']:.1f}% over it (limit {100 * LIMIT:.0f}%)"); sys.exit(0 if ok else 1)
    v = verdict(rows, use, L, over); agree = sum((r["was"] == "CAUGHT") == any(r["f"].values()) for r in rows)
    allc = sum(sum(r["s"].values()) for r in rows) / len(rows) + over; un = [r for r in rows if not any(r["f"].values())]
    ok = v["regret"] <= LIMIT and agree == len(rows)
    print(f"ORDER DRIFT v0+70: {'PASS' if ok else 'FAIL'} · {len(rows)} fresh rows (seed {d['seed']}), outcome as v0+69 for {agree} · their greedy order {' '.join(v['best'])} · "
          f"the order in use {' '.join(use)} · identical {v['same']}" + (f" (moved: {', '.join(v['moved'])})" if v["moved"] else "") + f" · the order in use costs {100 * v['regret']:+.1f}% against it (limit {100 * LIMIT:.0f}%)")
    print(f"THIS SITTING, ONE WORKER: mean s per line " + ", ".join(f"{l} {v['cost'][l]:.3f}" for l in use) + f" · overhead {over:.3f} · predicted per mutant {v['cu']:.3f} s, "
          f"for {n_run} rows {v['cu'] * n_run:.0f} s · not caught, all six lines: {allc:.3f} s a mutant ({len(un)} of the 50 caught by none)"); sys.exit(0 if ok else 1)
