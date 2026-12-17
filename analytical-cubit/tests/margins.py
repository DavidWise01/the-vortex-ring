"""v0+25: run a scorer with every verdict's comparison operands recorded as data, the scorer file itself unchanged.
usage: margins.py SCORER.py OUT.json   (the scorer prints its verdicts as usual; OUT gets tag → class, comparisons)
       margins.py --table DIR1 DIR8 [OUT.json]   (per-verdict slack vs shift, margin theorem)   |   --self-test"""
import ast, json, os, sys, math
class Rewrite(ast.NodeTransformer):
    def visit_Call(self, node):
        self.generic_visit(node)
        if isinstance(node.func, ast.Name) and node.func.id in ("scored", "say", "verdict") and len(node.args) >= 2:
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
        if hasattr(a, "pick_ties"):   # v0+27: a pick made by a chain of tie verdicts: record the chain, the membership test is structure
            for x in a.pick_ties: REC.setdefault(CUR[0], []).append(dict(op="Tie", a=abs(x.tie_dP), b=x.tie_floor, dP=x.tie_dP, amps=x.tie_amps, numeric=True, result=r))
            REC.setdefault(CUR[0], []).append(dict(op=op, a=num(a), b=None, numeric=False, guard=True, result=r)); out = out and r; a = b
            if not out: break
            continue
        tl = a if isinstance(a, (list, tuple)) and a and all(hasattr(x, "tie_dP") for x in a) else None
        if tl is not None:   # v0+26: a list of tie-rule verdicts compared as a whole (v0+21 C9): one record per verdict in it
            for x in tl: REC.setdefault(CUR[0], []).append(dict(op="Tie", a=abs(x.tie_dP), b=x.tie_floor, dP=x.tie_dP, amps=x.tie_amps, numeric=True, result=r))
            out = out and r; a = b
            if not out: break
            continue
        tv = a if hasattr(a, "tie_dP") else (b if hasattr(b, "tie_dP") else None)
        if tv is not None:   # v0+26: a tie-rule verdict carries its numbers; its slack is | |ΔP| − floor |
            REC.setdefault(CUR[0], []).append(dict(op="Tie", a=abs(tv.tie_dP), b=tv.tie_floor, dP=tv.tie_dP, amps=tv.tie_amps, numeric=True, result=r)); out = out and r; a = b
            if not out: break
            continue
        guard = (op in ("Is", "IsNot") and b is None) or (op in ("In", "NotIn") and na is None)   # v0+26: a None-check or a key lookup, structure not a threshold
        REC.setdefault(CUR[0], []).append(dict(op=op, a=na, b=nb, numeric=na is not None and nb is not None and op not in ("In", "NotIn", "Is", "IsNot"), guard=guard, result=r))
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
    if any(c["numeric"] for c in cmps) and all(c["numeric"] or c.get("guard") for c in cmps): return "numeric"   # v0+26: guards around real thresholds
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
                if cb is not None and len(cb) == len(ca) and all(x["numeric"] or x.get("guard") for x in cb):
                    sh = max(max(abs(x["a"] - y["a"]), abs(x["b"] - y["b"])) for x, y in zip(ca, cb) if x["numeric"]); row["shift"] = sh
                    row["status"] = "flipped" if ra != rb else ("certified" if 2 * sh <= row["slack"] else "held-uncertified")
                    if all(x["op"] == "Tie" and x.get("amps") for x in ca + cb if x["numeric"]) and any(x["op"] == "Tie" for x in ca):   # v0+26 L98: three inputs, each moving under m/4, keep the verdict
                        s4 = max(max(abs(x["dP"] - y["dP"]), abs(x["amps"][0] - y["amps"][0]), abs(x["amps"][1] - y["amps"][1])) for x, y in zip(ca, cb) if x["numeric"])
                        row["shift4"] = s4; row["tie4"] = 4 * s4 < row["slack"]
                        row["links"] = links_stand(ca, cb)   # v0+27: per link, one-sided (L98)
                        if row["status"] == "held-uncertified" and row["links"]: row["status"] = "certified-per-link"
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
STEP_LIKE = 1 / 8   # v0+27: a first-order step error moves 1/14 as far from 8× to 16× as from 1× to 8× (Lean ConvRatio); noise doesn't shrink
def move(X, Y): return max(max(abs(x["a"] - y["a"]), abs(x["b"] - y["b"])) for x, y in zip(X, Y) if x["numeric"])
def harmful(x, y):
    """v0+27, Lean TieCompose (L98): only a move toward the boundary counts. Decided (|ΔP| > floor): |ΔP| falling, a wobble rising.
    TIE (|ΔP| ≤ floor): |ΔP| rising, a wobble falling. Returns the largest harmful move of the three inputs."""
    dec = abs(x["dP"]) > x["b"]; s = 1 if x["dP"] >= 0 else -1; toward = s * (x["dP"] - y["dP"])   # > 0: ΔP moved toward 0 (or past it)
    if dec: return max(0.0, toward, y["amps"][0] - x["amps"][0], y["amps"][1] - x["amps"][1])
    return max(0.0, abs(y["dP"]) - abs(x["dP"]), x["amps"][0] - y["amps"][0], x["amps"][1] - y["amps"][1])
def links_stand(ca, cb):
    """every tie link passes its OWN one-sided four-way test: 4·(largest harmful move) < its own slack"""
    T = [(x, y) for x, y in zip(ca, cb) if x["op"] == "Tie"]
    return bool(T) and all(4 * harmful(x, y) < abs(x["a"] - x["b"]) for x, y in T)
def converge_row(m18, m816, m1632=None):
    r = dict(move_1_8=m18, move_8_16=m816, ratio=(m816 / m18 if m18 else None))
    r["status"] = "unmoved" if m18 == 0 and m816 == 0 else ("step-like" if m18 and m816 / m18 <= STEP_LIKE else "noise-like")
    if m1632 is not None:
        r["move_16_32"] = m1632; r["order"] = (math.log2(m816 / m1632) if m816 > 0 and m1632 > 0 else None)
        r["settled"] = r["order"] is not None and r["order"] >= 0.8
    return r
ROUNDING = 1e-14
def order_label(m816, m1632):
    """v0+28: the main label, from two successive halvings (8×→16×, 16×→32×). The 1×→8× ratio is only a first look."""
    if m816 == 0 and m1632 == 0: return "unmoved", None
    if m816 < ROUNDING and m1632 < ROUNDING: return "at rounding", None
    if m1632 == 0: return "settled", math.inf
    if m816 == 0: return "not converging", -math.inf
    p = math.log2(m816 / m1632)
    return ("settled" if p >= 0.8 else "slow" if p > 0 else "not converging"), p
def turned(X, Y, Z):
    """v0+28: did the operand that moves most from 16× to 32× reverse direction? An order read from sizes alone assumes it didn't
    (Richardson needs same-sign differences)."""
    best, k = -1.0, None
    for i, (x, y, z) in enumerate(zip(X, Y, Z)):
        if not x["numeric"]: continue
        for f in ("a", "b"):
            if abs(z[f] - y[f]) > best: best, k = abs(z[f] - y[f]), (i, f)
    if k is None or best == 0: return False
    i, f = k; d1, d2 = Y[i][f] - X[i][f], Z[i][f] - Y[i][f]
    return d1 * d2 < 0
def _sup():   # v0+32: retired verdicts (records/superseded.json) stay in the table, marked, and out of the counts
    try:
        sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts")); from superseded import superseded_keys; return superseded_keys()
    except Exception: return set()
SUP = _sup()
def orders(d1, d8, d16, d32):
    L = lambda d, f: json.load(open(os.path.join(d, f)))
    rows = []
    for f in sorted(os.listdir(d8)):
        if not f.endswith(".json") or not all(os.path.exists(os.path.join(d, f)) for d in (d1, d16, d32)): continue
        S = [L(d, f) for d in (d1, d8, d16, d32)]
        for tag, c1 in S[0].items():
            cs = [s.get(tag) for s in S]
            if any(c is None or len(c) != len(c1) for c in cs) or classify(c1) != "numeric": continue
            m = [move(cs[i], cs[i + 1]) for i in range(3)]
            lab, p = order_label(m[1], m[2])
            tn = lab in ("settled", "slow") and turned(cs[1], cs[2], cs[3])   # v0+28: a reversal is flagged, not a label: it can still shrink fast
            first = "unmoved" if m[0] == 0 and m[1] == 0 else ("step-like" if m[0] and m[1] / m[0] <= STEP_LIKE else "noise-like")
            rows.append(dict(scorer=f[:-5], tag=tag, moves=m, order=p, label=lab, turned=tn, first_look=first, superseded=(f[:-5], tag) in SUP))
    return rows
def converge(dirs, pairs):
    L = lambda d, s: json.load(open(os.path.join(d, s + ".json")))
    out = []
    for s, t in pairs:
        S = [L(d, s)[t] for d in dirs]; ms = [move(S[i], S[i + 1]) for i in range(len(S) - 1)]
        out.append(dict(scorer=s, tag=t, **converge_row(*ms)))
    return out
if __name__ == "__main__":
    if sys.argv[1] == "--self-test":
        A = {"Q1": [dict(op="Lt", a=1.0, b=2.0, numeric=True, result=True)], "Q2": [dict(op="Lt", a=1.0, b=2.0, numeric=True, result=True)],
             "Q3": [dict(op="Lt", a=1.0, b=2.0, numeric=True, result=True)], "Q4": [dict(op="Eq", a=3.0, b=3.0, numeric=True, result=True)]}
        B = {"Q1": [dict(op="Lt", a=2.5, b=2.0, numeric=True, result=False)], "Q2": [dict(op="Lt", a=1.6, b=2.0, numeric=True, result=True)],
             "Q3": [dict(op="Lt", a=1.1, b=2.0, numeric=True, result=True)], "Q4": [dict(op="Eq", a=3.0, b=3.0, numeric=True, result=True)]}
        import tempfile; d1, d8 = tempfile.mkdtemp(), tempfile.mkdtemp(); json.dump(A, open(d1 + "/s.json", "w")); json.dump(B, open(d8 + "/s.json", "w"))
        st = {r["tag"]: r["status"] for r in table(d1, d8)}
        ok = st == {"Q1": "flipped", "Q2": "held-uncertified", "Q3": "certified", "Q4": "exact-match"}
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from floor import compare   # v0+26 T5: a tie verdict behaves as its string, and its numbers are read
        REC.clear(); __m_tag("T5"); tv = compare(0.9998, 0.9999, 1e-6, 1e-6)
        ok = ok and tv == "LIT" and __m_cmp(lambda: tv, [lambda: "LIT"], ["Eq"]) and REC["T5"][0]["op"] == "Tie" and abs(REC["T5"][0]["a"] - 1e-4) < 1e-12
        from floor import carry_pick   # v0+27 P4: a pick behaves as its plain number, and the chain is read
        pk = carry_pick(3, [tv]); ok = ok and (pk in (1.5, 2)) is False and f"{pk}" == "3" and json.dumps(pk) == "3"
        REC.clear(); __m_tag("P4"); __m_cmp(lambda: pk, [lambda: (1.5, 2)], ["In"]); ok = ok and classify(REC["P4"]) == "numeric" and REC["P4"][0]["op"] == "Tie"
        # v0+27 C1/C2: first-order step error is step-like with order ≈ 1; noise is noise-like; noise that shrinks once must not read as order ≥ 1
        e = lambda k: 1e-3 / k; c1 = converge_row(e(1) - e(8), e(8) - e(16), e(16) - e(32)); ok = ok and c1["status"] == "step-like" and abs(c1["order"] - 1) < 1e-9
        # v0+27 KNOWN-BAD: a harmful move just over m/4 must fail the one-sided test; a big helpful move must pass it
        X = dict(op="Tie", a=1.0, b=0.6, dP=1.0, amps=(0.3, 0.3)); m = 0.4
        ok = ok and not links_stand([X], [dict(X, dP=1.0 - 0.11, a=0.89)]) and links_stand([X], [dict(X, dP=5.0, a=5.0)])
        c2 = converge_row(1.0, 0.4, 0.5); ok = ok and c2["status"] == "noise-like" and not c2["settled"]
        # v0+28 K4: order 2 → settled at 2.00; zero moves → unmoved, never settled; a growing move → not converging
        l2, p2 = order_label(4e-6, 1e-6); l0, _ = order_label(0.0, 0.0); lg, _ = order_label(1e-6, 3e-6)
        R = lambda v: [dict(op="Gt", a=v, b=0.3, numeric=True, result=True)]
        ok = ok and turned(R(0.2644), R(0.2686), R(0.2662)) and not turned(R(5.97), R(5.76), R(5.71))   # KB: A2's own turn must be caught
        ok = ok and l2 == "settled" and abs(p2 - 2) < 1e-12 and l0 == "unmoved" and lg == "not converging" and order_label(1e-16, 2e-16)[0] == "at rounding"
        print("SELF-TEST (flip, uncertified, certified, exact-match, tie verdict read, pick read, order):", "PASS (all four classified)" if ok else f"FAIL {st}"); sys.exit(0 if ok else 1)
    if sys.argv[1] == "--orders":   # margins.py --orders OUT.json D1 D8 D16 D32
        rows = orders(*sys.argv[3:7]); json.dump(rows, open(sys.argv[2], "w"), indent=1, default=str)
        from collections import Counter; nsup = sum(r["superseded"] for r in rows); rows_all = rows; rows = [r for r in rows if not r["superseded"]]; C = Counter(r["label"] for r in rows)
        print(f"ORDERS: {len(rows)} live numeric verdicts ({nsup} superseded left out) · " + " · ".join(f"{k} {v}" for k, v in sorted(C.items())) + f" · turned {sum(r['turned'] for r in rows)}"); sys.exit(0)
    if sys.argv[1] == "--converge":   # margins.py --converge OUT.json D1 D8 D16 [D32] scorer:tag ...
        dirs = [a for a in sys.argv[3:] if os.path.isdir(a)]; pairs = [tuple(a.split(":")) for a in sys.argv[3:] if ":" in a]
        rows = converge(dirs, pairs); json.dump(rows, open(sys.argv[2], "w"), indent=1)
        for r in rows: print(f"   {r['scorer']:15s} {r['tag']:4s} ratio {r['ratio']:.3f} {r['status']}" + (f" · order {r['order']:.2f} {'settled' if r['settled'] else 'not settled'}" if 'order' in r and r['order'] is not None else ""))
        sys.exit(0)
    if sys.argv[1] == "--table":
        rows = table(sys.argv[2], sys.argv[3]); from collections import Counter; C = Counter(r["status"] for r in rows)
        print(f"MARGINS: {len(rows)} verdicts · " + " · ".join(f"{k} {v}" for k, v in sorted(C.items())))
        for r in rows:
            if r["status"] in ("flipped", "held-uncertified", "shape-changed"): print(f"   {r['status']:16s} {r['scorer']:16s} {r['tag']:6s} slack {r.get('slack')} shift {r.get('shift')}")
        if len(sys.argv) > 4: json.dump(dict(counts=dict(C), rows=rows), open(sys.argv[4], "w"), indent=1)
        sys.exit(0)
    run(sys.argv[1], sys.argv[2])
