"""v0+24: per-verdict re-score table from two runs of every scorer (REFINE 1 and REFINE 8).
For each verdict: flipped or not; shift = largest change of the numbers it prints; where a value and its threshold are parseable
("A vs B", "X (call < Y)" etc.), slack = |value − threshold| and the margin theorem (Lean Margin.survives) is applied:
certified if 2·shift ≤ slack, else held-uncertified, or flipped.   usage: rescore_table.py DIR1 DIR8 [OUT.json] | --self-test"""
import os, re, sys, json
RX = re.compile(r'^\s*([A-Z][A-Za-z0-9-]*) (SCORED LIT|SCORED DEAD|PASS|FAIL)\s+(.*)$')
NUM = re.compile(r'[-+]?\d+(?:\.\d+)?(?:e[-+]?\d+)?')
def nums(m): return [float(x) for x in NUM.findall(m.replace("−", "-").replace("×", " "))]
def pair(m):
    m = m.replace("−", "-")
    a = re.search(r'([-+]?\d+(?:\.\d+)?(?:e[-+]?\d+)?)\s*(?:\([^)]*\))?\s+vs\.?\s+[^\d-]*?([-+]?\d+(?:\.\d+)?(?:e[-+]?\d+)?)', m)
    if a: return float(a.group(1)), float(a.group(2)), "vs"
    b = re.search(r'([-+]?\d+(?:\.\d+)?(?:e[-+]?\d+)?)\s*\(call\s*(?:[<>≤≥]=?)\s*([-+]?\d+(?:\.\d+)?(?:e[-+]?\d+)?)', m)
    if b: return float(b.group(1)), float(b.group(2)), "call"
    return None
def verdicts(path):
    return [(m.group(1), m.group(2), m.group(3)) for l in open(path) for m in [RX.match(l)] if m]
def judge(v1, v8):
    (t, s1, m1), (_, s8, m8) = v1, v8; n1, n8 = nums(m1), nums(m8)
    shift = max((abs(a - b) for a, b in zip(n1, n8)), default=0.0) if len(n1) == len(n8) else None
    row = dict(tag=t, at1=s1, at8=s8, msg1=m1[:140], msg8=m8[:140], shift=shift)
    p1, p8 = pair(m1), pair(m8)
    if s1 != s8: row["status"] = "flipped"
    elif p1 and p8:
        slack = abs(p1[0] - p1[1]); sh = max(abs(p8[0] - p1[0]), abs(p8[1] - p1[1])); row.update(slack=slack, pair_shift=sh)
        row["status"] = "certified" if 2 * sh <= slack else "held-uncertified"
    else: row["status"] = "held-no-threshold"
    return row
def table(d1, d8):
    rows = []
    for f in sorted(os.listdir(d1)):
        if not f.endswith(".txt") or f.startswith("_"): continue
        a, b = verdicts(os.path.join(d1, f)), verdicts(os.path.join(d8, f))
        for x, y in zip(a, b): r = judge(x, y); r["scorer"] = f[:-4]; rows.append(r)
        for x in a[len(b):]: rows.append(dict(scorer=f[:-4], tag=x[0], at1=x[1], at8="MISSING", status="flipped", msg1=x[2][:140]))
    return rows
if "--self-test" in sys.argv:
    a = judge(("Q1", "SCORED LIT", "x 1.00 vs 0.50"), ("Q1", "SCORED DEAD", "x 0.40 vs 0.50"))
    b = judge(("Q2", "SCORED LIT", "x 1.00 vs 0.50"), ("Q2", "SCORED LIT", "x 0.70 vs 0.50"))
    c = judge(("Q3", "SCORED LIT", "x 1.00 vs 0.50"), ("Q3", "SCORED LIT", "x 1.10 vs 0.50"))
    ok = a["status"] == "flipped" and b["status"] == "held-uncertified" and c["status"] == "certified"
    print("SELF-TEST (fabricated flip, uncertified hold, certified hold):", "PASS (all three classified)" if ok else f"FAIL {a['status']} {b['status']} {c['status']}"); sys.exit(0 if ok else 1)
d1, d8 = sys.argv[1], sys.argv[2]; rows = table(d1, d8)
from collections import Counter; C = Counter(r["status"] for r in rows)
print(f"RESCORE: {len(rows)} verdicts · " + " · ".join(f"{k} {v}" for k, v in sorted(C.items())))
for r in rows:
    if r["status"] in ("flipped", "held-uncertified"): print(f"   {r['status']:16s} {r['scorer']:16s} {r['tag']:6s} {r['at1']} → {r['at8']}  {r.get('msg8', '')[:90]}")
if len(sys.argv) > 3: json.dump(dict(counts=dict(C), rows=rows), open(sys.argv[3], "w"), indent=1)
