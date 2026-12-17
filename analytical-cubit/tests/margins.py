"""v0+25: run a scorer with every verdict's comparison operands recorded as data, the scorer file itself unchanged.
usage: margins.py SCORER.py OUT.json   (the scorer prints its verdicts as usual; OUT gets tag → class, comparisons)
       margins.py --table DIR1 DIR8 [OUT.json]   (per-verdict slack vs shift, margin theorem)   |   --self-test"""
import ast, json, os, sys, math
class Rewrite(ast.NodeTransformer):
    def visit_Call(self, node):
        self.generic_visit(node)
        if isinstance(node.func, ast.Name) and node.func.id in ("scored", "say") and len(node.args) >= 2:
            node.args[0] = ast.Call(ast.Name("__m_tag", ast.Load()), [node.args[0]], [])
            node.args[1] = CmpWrap().visit(node.args[1])
        return node
class CmpWrap(ast.NodeTransformer):
    def visit_Compare(self, node):
        self.generic_visit(node)
        ops = [type(o).__name__ for o in node.ops]
        return ast.Call(ast.Name("__m_cmp", ast.Load()), [ast.Lambda(ast.arguments([], [], None, [], [], None, []), node.left),
                        ast.List([ast.Lambda(ast.arguments([], [], None, [], [], None, []), c) for c in node.comparators], ast.Load()),
                        ast.List([ast.Constant(o) for o in ops], ast.Load())], [])
OPS = {"Lt": lambda a, b: a < b, "LtE": lambda a, b: a <= b, "Gt": lambda a, b: a > b, "GtE": lambda a, b: a >= b, "Eq": lambda a, b: a == b,
       "NotEq": lambda a, b: a != b, "Is": lambda a, b: a is b, "IsNot": lambda a, b: a is not b, "In": lambda a, b: a in b, "NotIn": lambda a, b: a not in b}
REC = {}; CUR = [None]
def __m_tag(t): CUR[0] = t; REC.setdefault(t, []); return t
def num(x):
    try: return float(x) if not isinstance(x, (bool, str)) and math.isfinite(float(x)) else None
    except Exception: return None
def __m_cmp(lf, rfs, ops):
    a = lf(); out = True
    for rf, op in zip(rfs, ops):
        b = rf(); r = bool(OPS[op](a, b)); na, nb = num(a), num(b)
        REC.setdefault(CUR[0], []).append(dict(op=op, a=na, b=nb, numeric=na is not None and nb is not None and op not in ("In", "NotIn", "Is", "IsNot"), result=r))
        out = out and r; a = b
        if not out: break
    return out
def run(path, out):
    src = open(path).read(); tree = Rewrite().visit(ast.parse(src)); ast.fix_missing_locations(tree)
    g = {"__file__": os.path.abspath(path), "__name__": "__main__", "__m_tag": __m_tag, "__m_cmp": __m_cmp}
    sys.path.insert(0, os.path.dirname(os.path.abspath(path))); sys.argv = [path]
    try: exec(compile(tree, path, "exec"), g)
    except SystemExit: pass
    finally: json.dump(REC, open(out, "w"), indent=0)
def classify(cmps):
    if cmps is None: return "opaque"
    if not cmps: return "unconditional-or-opaque"
    if any(c["op"] in ("Eq", "NotEq") and c["numeric"] for c in cmps): return "exact-match"
    if all(c["numeric"] for c in cmps): return "numeric"
    return "categorical"
def slack(cmps):
    r = [abs(c["a"] - c["b"]) for c in cmps if c["numeric"]]; return min(r) if r else None
VRX = __import__("re").compile(r'^\s*([A-Z][A-Za-z0-9-]*) (SCORED LIT|SCORED DEAD|PASS|FAIL)')
def verdict_lines(path):
    out = {}
    if os.path.exists(path):
        for l in open(path):
            m = VRX.match(l)
            if m: out.setdefault(m.group(1), []).append(m.group(2))
    return out
def table(d1, d8):
    rows = []
    for f in sorted(os.listdir(d1)):
        if not f.endswith(".json"): continue
        A = json.load(open(os.path.join(d1, f))); B = json.load(open(os.path.join(d8, f))) if os.path.exists(os.path.join(d8, f)) else {}
        V1, V8 = verdict_lines(os.path.join(d1, f[:-5] + ".txt")), verdict_lines(os.path.join(d8, f[:-5] + ".txt"))
        for tag, ca in A.items():
            cb = B.get(tag); k = classify(ca); row = dict(scorer=f[:-5], tag=tag, cls=k, n=len(ca))
            ra = [c["result"] for c in ca]; rb = [c["result"] for c in (cb or [])]
            if k == "numeric":
                row["slack"] = slack(ca)
                if cb is not None and len(cb) == len(ca) and all(x["numeric"] for x in cb):
                    sh = max(max(abs(x["a"] - y["a"]), abs(x["b"] - y["b"])) for x, y in zip(ca, cb)); row["shift"] = sh
                    row["status"] = "flipped" if ra != rb else ("certified" if 2 * sh <= row["slack"] else "held-uncertified")
                else: row["status"] = "flipped" if cb is not None and ra[:len(rb)] != rb else "shape-changed"
            else: row["status"] = k if (cb is None or ra == rb) else "flipped"
            # v0+25: a verdict flips only if its printed line flips; a changed sub-comparison inside all()/any() is not a flip
            if V1 or V8:
                vflip = V1.get(tag) != V8.get(tag)
                if row.get("status") == "flipped" and not vflip: row["status"] = "held-subcomparison-changed"
                if vflip: row["status"] = "flipped"
            row["dup"] = len(V1.get(tag, [])) > 1
            rows.append(row)
    return rows
if __name__ == "__main__":
    if sys.argv[1] == "--self-test":
        A = {"Q1": [dict(op="Lt", a=1.0, b=2.0, numeric=True, result=True)], "Q2": [dict(op="Lt", a=1.0, b=2.0, numeric=True, result=True)],
             "Q3": [dict(op="Lt", a=1.0, b=2.0, numeric=True, result=True)], "Q4": [dict(op="Eq", a=3.0, b=3.0, numeric=True, result=True)]}
        B = {"Q1": [dict(op="Lt", a=2.5, b=2.0, numeric=True, result=False)], "Q2": [dict(op="Lt", a=1.6, b=2.0, numeric=True, result=True)],
             "Q3": [dict(op="Lt", a=1.1, b=2.0, numeric=True, result=True)], "Q4": [dict(op="Eq", a=3.0, b=3.0, numeric=True, result=True)]}
        import tempfile; d1, d8 = tempfile.mkdtemp(), tempfile.mkdtemp(); json.dump(A, open(d1 + "/s.json", "w")); json.dump(B, open(d8 + "/s.json", "w"))
        st = {r["tag"]: r["status"] for r in table(d1, d8)}
        ok = st == {"Q1": "flipped", "Q2": "held-uncertified", "Q3": "certified", "Q4": "exact-match"}
        print("SELF-TEST (flip, uncertified, certified, exact-match):", "PASS (all four classified)" if ok else f"FAIL {st}"); sys.exit(0 if ok else 1)
    if sys.argv[1] == "--table":
        rows = table(sys.argv[2], sys.argv[3]); from collections import Counter; C = Counter(r["status"] for r in rows)
        print(f"MARGINS: {len(rows)} verdicts · " + " · ".join(f"{k} {v}" for k, v in sorted(C.items())))
        for r in rows:
            if r["status"] in ("flipped", "held-uncertified", "shape-changed"): print(f"   {r['status']:16s} {r['scorer']:16s} {r['tag']:6s} slack {r.get('slack')} shift {r.get('shift')}")
        if len(sys.argv) > 4: json.dump(dict(counts=dict(C), rows=rows), open(sys.argv[4], "w"), indent=1)
        sys.exit(0)
    run(sys.argv[1], sys.argv[2])
