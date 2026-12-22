#!/usr/bin/env python3
"""v0+69: check_clean.py did not change, so v0+69's mutation record must equal v0+68's row by row (call H1): the same mutant on the same
line, with the same change, the same text and the same outcome. Only the order of the gate lines changed. If it holds, every survivor's
backing (KINDS17, the CI net, the fixture trips, the conjuncts, the targeted faults, all measured on v0+68's rows) carries over unchanged.
  carry_v0p69.py               the row-by-row compare, and v0+69's cost (gate line 4ck)
  carry_v0p69.py --self-test   known-bad: one row's outcome flipped in a copy must fail the compare and be named"""
import json, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); AC = os.path.dirname(HERE)
R = lambda t: json.load(open(os.path.join(AC, "records", f"mutants-{t}-kinds.json")))["scripts"]["check_clean.py"]["after_fix"]
def same_source():
    old = subprocess.run(["git", "-C", AC, "show", "8d6f08f:analytical-cubit/scripts/check_clean.py"], capture_output=True, text=True, check=True).stdout
    return old == open(os.path.join(AC, "scripts", "check_clean.py")).read()
def compare(a, b):
    keys = ("kind", "line", "change", "code", "mark", "outcome", "line_sha")
    return [i for i, (x, y) in enumerate(zip(a, b)) if any(x.get(k) != y.get(k) for k in keys)] + list(range(min(len(a), len(b)), max(len(a), len(b))))
if __name__ == "__main__":
    a, b = R("v0p68"), R("v0p69")
    if sys.argv[1:] == ["--self-test"]:
        c = [dict(r) for r in b]; i = next(k for k, r in enumerate(c) if r["outcome"] == "CAUGHT" and r["mark"] == "code"); c[i]["outcome"] = "SILENT"
        d = compare(a, c); ok = d == [i]
        print(f"CARRY SELF-TEST (one outcome flipped): {'PASS' if ok else 'FAIL'} · row {i} (line {c[i]['line']} {c[i]['change']}) CAUGHT → SILENT: the compare names {len(d)} row{'s' if len(d) != 1 else ''}, row {d[0] if d else '-'}"); sys.exit(0 if ok else 1)
    d = compare(a, b); src = same_source(); ok = src and not d
    cnt = lambda rows: {o: sum(r["outcome"] == o for r in rows) for o in ("CAUGHT", "VISIBLE", "SILENT", "NOT VALID")}
    run = [r for r in b if "s" in r]; cg = [r["s"] for r in run if r["outcome"] == "CAUGHT"]; un = [r["s"] for r in run if r["outcome"] != "CAUGHT"]
    old = [r for r in a if "s" in r]; ocg = [r["s"] for r in old if r["outcome"] == "CAUGHT"]; oun = [r["s"] for r in old if r["outcome"] != "CAUGHT"]
    print(f"CARRY v0+69: {'PASS' if ok else 'FAIL'} · check_clean.py as at v0+68: {src} · {len(b)} rows against {len(a)}, rows that differ {len(d)} · outcomes "
          + " · ".join(f"{k} {v}" for k, v in cnt(b).items()) + " · so the survivors' backing carries (KINDS17, CI net, fixture trips, conjuncts, targeted)")
    print(f"COST v0+69: {len(run)} mutants timed, {sum(r['s'] for r in run):.0f} s in all (v0+68 {sum(r['s'] for r in old):.0f} s) · caught {sum(cg) / len(cg):.2f} s (v0+68 {sum(ocg) / len(ocg):.2f}) · "
          f"not caught {sum(un) / len(un):.2f} s (v0+68 {sum(oun) / len(oun):.2f}: the same six lines in any order, so this ratio, {sum(un) / len(un) / (sum(oun) / len(oun)):.2f}, is the machine, not the order) · caught per gate line: " + " · ".join(f"{l} {sum(1 for r in run if r.get('by') == l)}" for l in json.load(open(os.path.join(AC, "records", "gate-order-v0p69.json")))["order"]))
    sys.exit(0 if ok else 1)
