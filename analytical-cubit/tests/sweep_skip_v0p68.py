#!/usr/bin/env python3
"""v0+68: the class sweeps stop at the first failing class (call C4), and what a mutant costs (C2).
  sweep_skip_v0p68.py               known-bads: a mutant that only the LAST class (syn-big) catches is still caught by the shorter
                                    self-test; with CC_DETAIL, a mutant the FIRST class catches evaluates 1 class in its sweep, the
                                    original 9; and the two sweeps' own cost, timed in-process
  sweep_skip_v0p68.py --cost        per-mutant seconds from v0+68's record: class-line mutants against the rest, caught against not"""
import json, os, re, statistics, subprocess, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); AC = os.path.dirname(HERE); sys.path.insert(0, os.path.join(AC, "scripts")); sys.path.insert(0, HERE)
import mutate_gate as M, class_logic_v0p68 as CL
CC = os.path.join(AC, "scripts", "check_clean.py"); REC = os.path.join(AC, "records", "mutants-v0p68-kinds.json")
def within_ns(src):
    ns = {}; exec(re.search(r"^def within\(.*?(?=^\S)", src, re.M | re.S).group(0), ns); return ns
def per_class(src, lines):
    """for each class, in the sweep's order: what this pair of statements adds to the count (1 or 0)"""
    ns = within_ns(src); out = []
    for name, t in CL.classes().items():
        loc = dict(ns, t=t, inout=0, inout2=0)
        try:
            for l in lines: exec(l.split("   #")[0].strip(), loc)
            out.append((name, loc["inout"] + loc["inout2"]))
        except Exception: out.append((name, 0))
    return out
def run(src, env=None):
    q = os.path.join(AC, "scripts", "_cc_sk68.py"); open(q, "w").write(src)   # beside the original, so its relative reads resolve the same
    try: r = subprocess.run([sys.executable, q, "--self-test-shorter"], capture_output=True, text=True, env=dict(os.environ, **(env or {})), timeout=300); return r.returncode, r.stdout
    finally: os.unlink(q)
if __name__ == "__main__":
    src = open(CC).read(); sl = src.split("\n")
    if sys.argv[1:] == ["--cost"]:
        rows = [r for r in json.load(open(REC))["scripts"]["check_clean.py"]["after_fix"] if "s" in r]
        mean = lambda v: statistics.mean(v) if v else float("nan")
        allv = [r["s"] for r in rows]; cls = [r["s"] for r in rows if r["line"] in CL.CLASS_LINES]; rest = [r["s"] for r in rows if r["line"] not in CL.CLASS_LINES]
        c = [r["s"] for r in rows if r["outcome"] == "CAUGHT"]; u = [r["s"] for r in rows if r["outcome"] != "CAUGHT"]
        ok = mean(cls) <= 1.1 * mean(allv) and mean(c) < mean(u)
        print(f"COST v0+68: {'PASS' if ok else 'FAIL'} · {len(rows)} mutants timed, {sum(allv):.0f} s in all · mean per mutant {mean(allv):.2f} s · "
              f"on the class lines {mean(cls):.2f} s ({len(cls)}) · elsewhere {mean(rest):.2f} s · caught {mean(c):.2f} s ({len(c)}) · not caught {mean(u):.2f} s ({len(u)})"); sys.exit(0 if ok else 1)
    first, last = None, None; order = list(CL.classes())
    for m in M.kind_mutants(src) + M.float_mutants(src):
        if m[4] not in CL.CLASS_LINES: continue
        pr = CL.pair_of(m[4], src); ml = M.apply_kind(src, m).split("\n")
        o = per_class(src, [sl[j] for j in pr]); mu = per_class(src, [ml[j] for j in pr]); fails = [n for (n, x), (_, y) in zip(o, mu) if x != y]
        if fails == [order[-1]] and last is None: last = m
        if fails and fails[0] == order[0] and first is None and m[4] in (103, 104): first = m
    rcL, _ = run(M.apply_kind(src, last)) if last else (None, "")
    rc0, out0 = run(src, {"CC_DETAIL": "1"}); rcF, outF = run(M.apply_kind(src, first), {"CC_DETAIL": "1"}) if first else (None, "")
    n0 = len(re.findall(r"detail: class ", out0)); nF = len(re.findall(r"detail: class ", outF))
    a = next(k for k, l in enumerate(sl) if l.strip().startswith("cls = {**")); b = next(k for k, l in enumerate(sl) if "if inout2 <= k: break" in l)
    code = compile("\n".join(l[4:] for l in sl[a:b + 1]), "sweep", "exec"); g = dict(within_ns(src), os=os, PREC=json.load(open(os.path.join(AC, "records", "precision.json"))))
    t0 = time.perf_counter()
    for _ in range(2000): exec(code, g)
    us = (time.perf_counter() - t0) / 2000 * 1e6
    ok = us < 1000 and last is not None and rcL == 1 and rc0 == 0 and n0 == 9 and first is not None and nF == 1
    print(f"SWEEP SKIP v0+68: {'PASS' if ok else 'FAIL'} · a mutant only the last class (syn-big) catches: line {last[4] if last else '-'} {last[5] if last else ''}, "
          f"the shorter self-test exits {rcL} (caught) · with CC_DETAIL, the original evaluates {n0} classes at 10.0; a mutant the first class catches "
          f"(line {first[4] if first else '-'} {first[5] if first else ''}) evaluates {nF} · both sweeps, all classes, in-process: under 1 ms {us < 1000} (timed live, so the line pins the bound, not the number)")
    sys.exit(0 if ok else 1)
