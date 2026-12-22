#!/usr/bin/env python3
"""v0+69: the order of check_clean's six gate lines, measured (calls C1–C3, H2). Uncaught mutants run every line in any order, so only
the caught ones can get cheaper. A sample of 200 of v0+68's 1283 run rows (seed 69): each sampled mutant runs every gate line separately,
with fail reset before each, and each line is timed. The order is greedy: the line catching the most still-uncaught sampled mutants per
second of its mean cost, then the next. The sample predicts the run's total in both orders.
  gate_order_v0p69.py --measure      runs the sample and writes records/gate-order-v0p69.json (about 400 s; not in the gate)
  gate_order_v0p69.py                reads the record: the order is the greedy order of its own rows, and its predictions (gate line 4ck)
  gate_order_v0p69.py --vs-run       the prediction against the mutation run (records/mutants-v0p69-kinds.json)
  gate_order_v0p69.py --self-test    known-bad: a line set whose only failing line is the last is caught by the early runner and missed by
                                     one that drops the last line; a sampled mutant caught only by the last catching line stays caught"""
import json, os, random, re, subprocess, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); AC = os.path.dirname(HERE); sys.path.insert(0, os.path.join(AC, "scripts"))
argv = sys.argv[:]; sys.argv = [sys.argv[0]]; import mutate_gate as M; sys.argv = argv
REC = os.path.join(AC, "records", "gate-order-v0p69.json"); N, SEED = 200, 69
lab = lambda l: re.match(r'echo "(\S+)', l).group(1)
def per_line(root, lines):
    """every line on its own, fail reset before each; [(label, failed, seconds)] and the whole run's seconds"""
    sh = "set -u; cd lean; fail=0\nsource ../scripts/gate_lib.sh\n" + "".join(f'fail=0; __t=$(date +%s%N)\n{l}\necho "__L {lab(l)} $fail $(( $(date +%s%N) - __t ))"\n' for l in lines)
    t0 = time.time(); p = subprocess.run(["bash", "-c", sh], cwd=root, capture_output=True, text=True, timeout=600, env=M.ENV); w = time.time() - t0
    got = [(a, f == "1", int(ns) / 1e9) for a, f, ns in re.findall(r"^__L (\S+) (\d) (\d+)$", p.stdout, re.M)]
    assert [g[0] for g in got] == [lab(l) for l in lines], "a line did not report"
    return got, w
def greedy(lines, rows):
    """rows: [{label: failed}], cost: {label: mean s}; the greedy order and the caught set's cost in an order"""
    cost = {l: sum(r["s"][l] for r in rows) / len(rows) for l in lines}; left = [r for r in rows if any(r["f"].values())]; order = []; rest = list(lines)
    while rest:
        best = max(rest, key=lambda l: (sum(r["f"][l] for r in left) / cost[l], -lines.index(l)))
        if not any(r["f"][best] for r in left): order += sorted(rest, key=lambda l: cost[l]); break
        order.append(best); rest.remove(best); left = [r for r in left if not r["f"][best]]
    return order, cost
def predict(order, rows, over):
    """mean seconds per mutant: the overhead, then each line in order until the first that fails"""
    tot = 0
    for r in rows:
        s = over
        for l in order:
            s += r["s"][l]
            if r["f"][l]: break
        tot += s
    return tot / len(rows)
if __name__ == "__main__":
    if sys.argv[1:] == ["--measure"]:
        work, dst, tdir = M.workdir("ord69_"); s = "check_clean.py"; path = os.path.join(dst, "scripts", s); src = open(path).read()
        lines = M.gate_lines(s, os.path.join(dst, "scripts", "check.sh")); allm = M.kind_mutants(src) + M.float_mutants(src)
        old = json.load(open(os.path.join(AC, "records", "mutants-v0p68-kinds.json")))["scripts"][s]["after_fix"]; assert len(old) == len(allm)
        run = [i for i, r in enumerate(old) if r["outcome"] != "NOT VALID"]; pick = sorted(random.Random(SEED).sample(run, N))
        base, bw = per_line(dst, lines); assert not any(f for _, f, _ in base), "the base fails a line on its own"
        rows = []
        for i in pick:
            open(path, "w").write(M.apply_kind(src, allm[i])); got, w = per_line(dst, lines); open(path, "w").write(src)
            rows.append(dict(i=i, line=old[i]["line"], change=old[i]["change"], was=old[i]["outcome"], f={a: f for a, f, _ in got}, s={a: round(t, 4) for a, _, t in got}, wall=round(w, 3)))
        over = sum(r["wall"] - sum(r["s"].values()) for r in rows) / N; L = [lab(l) for l in lines]; order, cost = greedy(L, rows)
        json.dump(dict(rule="v0+69: 200 of v0+68's run rows (seed 69), each gate line run on its own with fail reset, timed; greedy by new catches per second", seed=SEED, n=N, of=len(run),
                       check_sh_order=L, order=order, cost={l: round(c, 4) for l, c in cost.items()}, overhead=round(over, 4), base=[dict(l=a, s=round(t, 4)) for a, _, t in base], rows=rows), open(REC, "w"), indent=1)
        import shutil; shutil.rmtree(work, ignore_errors=True); print("wrote", REC); sys.exit(0)
    d = json.load(open(REC)); rows = d["rows"]; L = d["check_sh_order"]; order, cost = greedy(L, rows); n_run = d["of"]
    pc_old, pc_new = predict(L, rows, d["overhead"]), predict(order, rows, d["overhead"])
    caught = [r for r in rows if any(r["f"].values())]; agree = sum((r["was"] == "CAUGHT") == any(r["f"].values()) for r in rows)
    if sys.argv[1:] == ["--self-test"]:
        tmp = os.path.join(AC, "lean"); ls = [f'echo "z{k} line"; {"false" if k == 6 else "true"} || fail=1' for k in range(1, 7)]
        a = M.run_lines(AC, ls, early=True); b = M.run_lines(AC, ls[:-1], early=True)
        only = [r for r in caught if sum(r["f"].values()) == 1]; ci = {l: k for k, l in enumerate(order)}
        last = max(only, key=lambda r: ci[next(l for l in order if r["f"][l])], default=None)
        lastl = next(l for l in order if last["f"][l]) if last else None
        ok = a["fail"] and a["by"] == "z6" and not b["fail"] and last is not None and last["was"] == "CAUGHT"
        print(f"GATE ORDER SELF-TEST (the last line only): {'PASS' if ok else 'FAIL'} · six lines, only the last fails: early runner caught {a['fail']}, by {a['by']} · "
              f"the runner without the last line caught {b['fail']} · a sampled mutant caught by one line only, the latest of them in the new order: "
              f"line {last['line'] if last else '-'} {last['change'] if last else ''}, caught only by {lastl} (place {ci.get(lastl, -1) + 1} of 6), v0+68: {last['was'] if last else '-'}"); sys.exit(0 if ok else 1)
    if sys.argv[1:] == ["--vs-run"]:
        v = json.load(open(os.path.join(AC, "records", "mutants-v0p69-kinds.json")))["scripts"]["check_clean.py"]; rr = [r for r in v["after_fix"] if "s" in r]; tot = sum(r["s"] for r in rr)
        pred = (pc_new) * len(rr); err = abs(pred - tot) / tot
        by = {}
        for r in rr:
            if r.get("by"): by[r["by"]] = by.get(r["by"], 0) + 1
        print(f"GATE ORDER VS RUN: {'PASS' if err <= 0.10 else 'FAIL'} · predicted {pred:.0f} s for {len(rr)} rows, measured {tot:.0f} s, off by {100 * err:.1f}% (call: within 10%) · "
              f"caught by, in order: " + ", ".join(f"{l} {by.get(l, 0)}" for l in order)); sys.exit(0 if err <= 0.10 else 1)
    ok = order == d["order"] and agree == len(rows)
    print(f"GATE ORDER v0+69: {'PASS' if ok else 'FAIL'} · {len(rows)} of {n_run} run rows sampled (seed {d['seed']}), each line alone, outcome as v0+68 for {agree} · "
          f"mean s per line: " + ", ".join(f"{l} {cost[l]:.3f}" for l in L) + f" · overhead {d['overhead']:.3f} · caught per line: " + ", ".join(f"{l} {sum(r['f'][l] for r in rows)}" for l in L))
    print(f"GATE ORDER: check.sh order {' '.join(L)} predicts {pc_old:.3f} s a mutant · the greedy order {' '.join(order)} predicts {pc_new:.3f} s · "
          f"for {n_run} rows: {pc_old * n_run:.0f} s → {pc_new * n_run:.0f} s"); sys.exit(0 if ok else 1)
