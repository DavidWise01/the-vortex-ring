"""v0+16 · the records are deterministic. After the gate, every tracked file under analytical-cubit/ must match HEAD:
JSON by value (same keys, same strings, numbers within 1e-4 relative: the optimizers' own precision, v0+16 C3);
everything else byte for byte. Usage: check_clean.py [--self-test]"""
import json, os, subprocess, sys
RTOL = 1e-4   # v0+16 C3: folds come from bounded optimizers (xatol 1e-3 on values ≈ 10); 1e-9 (C1) asked for precision they never had
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
def git(*a): return subprocess.run(["git", "-C", ROOT, *a], capture_output=True, text=True).stdout
PREC = None
def load_prec():
    """records/precision.json: ordered rules {file, path (regex), class, why}; first match wins; default class 'exact'"""
    global PREC
    f = os.path.join(ROOT, "records", "precision.json")
    PREC = json.load(open(f)) if os.path.exists(f) else {"classes": {"exact": {"rel": RTOL}}, "rules": []}
    import re
    for r in PREC["rules"]: r["_f"], r["_p"] = re.compile(r["file"]), re.compile(r["path"])
def tol_for(fname, path):
    for r in PREC["rules"]:
        if r["_f"].search(fname) and r["_p"].search(path): return r["class"], PREC["classes"][r["class"]]
    return "exact", PREC["classes"]["exact"]
def close(fname, path, a, b):
    cls, t = tol_for(fname, path)
    if t.get("none"): return True
    if abs(a) < PREC.get("zero", 0) and abs(b) < PREC.get("zero", 0): return True
    return within(t, a, b)
def within(t, a, b):
    """v0+56: a class's arithmetic alone, so the self-test can move a value just inside and just outside every declared tolerance"""
    return abs(a - b) <= t.get("abs", 0) + t.get("rel", 0) * max(abs(a), abs(b))
def diffs(a, b, fname, path=""):
    """every leaf that differs beyond its declared class (not just the first)"""
    out = []
    if isinstance(a, dict) and isinstance(b, dict):
        for k in sorted(set(a) | set(b), key=str):
            if k not in a or k not in b: out.append(f"{path}.{k}: key only on one side")
            else: out += diffs(a[k], b[k], fname, f"{path}.{k}")
    elif isinstance(a, list) and isinstance(b, list):
        if len(a) != len(b): out.append(f"{path}: length {len(a)} vs {len(b)}")
        else:
            for i, (x, y) in enumerate(zip(a, b)): out += diffs(x, y, fname, f"{path}[{i}]")
    elif isinstance(a, bool) or isinstance(b, bool) or isinstance(a, str) or isinstance(b, str) or a is None or b is None:
        if a != b: out.append(f"{path}: {a!r} vs {b!r}")
    elif isinstance(a, (int, float)) and isinstance(b, (int, float)):
        if not close(fname, path, a, b): out.append(f"{path}: {a} vs {b} [{tol_for(fname, path)[0]}]")
    elif a != b: out.append(f"{path}: type")
    return out
def same(a, b, path=""):
    if isinstance(a, dict) and isinstance(b, dict):
        if set(a) != set(b): return f"{path}: keys differ ({sorted(set(a) ^ set(b))[:4]})"
        for k in a:
            r = same(a[k], b[k], f"{path}.{k}")
            if r: return r
        return None
    if isinstance(a, list) and isinstance(b, list):
        if len(a) != len(b): return f"{path}: length {len(a)} vs {len(b)}"
        for i, (x, y) in enumerate(zip(a, b)):
            r = same(x, y, f"{path}[{i}]")
            if r: return r
        return None
    if isinstance(a, bool) or isinstance(b, bool) or isinstance(a, str) or isinstance(b, str) or a is None or b is None:
        return None if a == b else f"{path}: {a!r} vs {b!r}"
    if isinstance(a, (int, float)) and isinstance(b, (int, float)):
        return None if abs(a - b) <= RTOL * max(abs(a), abs(b)) + 1e-12 else f"{path}: {a} vs {b}"
    return None if a == b else f"{path}: type {type(a).__name__} vs {type(b).__name__}"
def check():
    changed = [l[3:] for l in git("status", "--porcelain", "--untracked-files=no", "--", ".").splitlines() if l.strip()]
    bad = []
    for p in changed:
        rel = os.path.relpath(os.path.join(git("rev-parse", "--show-toplevel").strip(), p), ROOT)
        if p.endswith(".json"):
            try:
                head = json.loads(git("show", f"HEAD:{p}")); now = json.load(open(os.path.join(ROOT, rel)))
                if PREC is None: load_prec()
                dd = diffs(head, now, p); r = ("; ".join(dd[:6]) + (f" … (+{len(dd)-6} more)" if len(dd) > 6 else "")) if dd else None
            except Exception as e: r = f"unreadable ({e})"
            if r: bad.append(f"{p}: {r}")
        else: bad.append(f"{p}: changed (byte compare)")
    if bad: print("CLEAN: FAIL, the gate changed tracked records:"); [print("   " + b) for b in bad]; return 1
    print(f"CLEAN: PASS ({len(changed)} tracked file(s) rewritten, all equal by value)"); return 0
if len(sys.argv) > 1 and sys.argv[1] == "--self-test-shorter":   # v0+44: the mutation run flipped `len(a) != len(b)` and no self-test noticed
    # v0+44b: compare the record with itself minus one entry through diffs() directly. The first version called check(), which
    # returns 1 whenever ANY tracked file differs from HEAD, so on a dirty tree it passed vacuously under the mutant too (tombstone 069).
    load_prec(); a = json.load(open(os.path.join(ROOT, "records", "results-v0.json"))); b = json.loads(json.dumps(a)); b["A5"]["st0"] = b["A5"]["st0"][:-1]
    same = diffs(a, json.loads(json.dumps(a)), "results-v0.json", ""); out = diffs(a, b, "results-v0.json", "")
    ok = same == [] and any("st0" in x and "length" in x for x in out)
    b2 = json.loads(json.dumps(a)); b2["A5"]["st0"] = b2["A5"]["st0"][:-2]; out2 = diffs(a, b2, "results-v0.json", "")   # v0+60, fixture 2: two short
    ok = ok and any("st0" in x and "length" in x for x in out2)
    if os.environ.get("CC_DETAIL"): print(f"  detail: [f2] list two short: {len(out2)} diff · " + " | ".join(__import__("re").sub(r"-?\d[\d.e+-]*", "#", g) for g in out2))
    # v0+56: seven planted leaf faults, one at a time, each must come back as exactly one diff naming its own kind (the type branches'
    # and/or survived the mutation run: nothing ever planted a key on one side, a string, a bool, or a list where a dict was)
    L = {"x": 1.0, "s": "a", "b": True, "l": [1, 2], "d": {"k": 1}, "z": 1e-11, "y": 1e-11}
    P = [("x", None, ".x: key only on one side"), ("s", "b", ".s: 'a' vs 'b'"), ("b", False, ".b: True vs False"), ("l", {"0": 1}, ".l: type"),
         ("d", [1], ".d: type"), ("z", 5.0, ".z: 1e-11 vs 5.0"), ("x", 1.5, ".x: 1.0 vs 1.5 [exact]"), ("x", [1], ".x: type")]
    leaf = diffs(L, json.loads(json.dumps(L)), "results-v0.json") == []
    for k, v, want in P:
        M2 = json.loads(json.dumps(L))
        if v is None: del M2[k]
        else: M2[k] = v
        got = diffs(L, M2, "results-v0.json"); leaf = leaf and len(got) == 1 and (got[0] == want if want.endswith("]") else got[0].startswith(want))
        if os.environ.get("CC_DETAIL"): print(f"  detail: plant {k}: {len(got)} diff · " + " | ".join(__import__("re").sub(r"-?\d[\d.e+-]*", "#", g) for g in got))
    leaf = leaf and diffs(L, dict(L, y=2e-11), "results-v0.json") == []   # both under the declared zero (precision.json "zero"): equal
    # v0+56: every class with digits, at 10.0: a move of half its tolerance is within, twice its tolerance is not
    cls = {**{c: t for c, t in PREC["classes"].items() if not t.get("none")}, "syn-half": {"abs": 0.005, "rel": 0.01}, "syn-big": {"abs": 4.0}}; inout = 0   # v0+64: two classes no declared one is: abs = rel/2 (a mutant that subtracts rel/2 makes its tolerance 0) and abs above 1 (a mutant that divides by the tolerance makes its outside move small)
    for k, (c, t) in enumerate(cls.items()):   # v0+68: k counts the classes seen, so a failed one stops the sweep
        tol = t.get("abs", 0) + t.get("rel", 0) * 10.0; out_d = 2 * tol / (1 - t.get("rel", 0)); d_in = tol / 2; edge = tol / (1 - t.get("rel", 0))   # rel is of the larger value, so the outside move must clear rel·(10 + d) too
        inout += within(t, 10.0, 10.0 + d_in) and within(t, 10.0, 10.0 + 1.5 * d_in) and not within(t, 10.0, 10.0 + 1.25 * edge) and not within(t, 10.0, 10.0 + out_d)   # v0+67: 1.25·edge, just past the edge from outside, must not pass · v0+66: 1.5·d_in is 0.75·tol, inside; were d_in the whole tol it would be 1.5·tol, past it on purpose
        if os.environ.get("CC_DETAIL"): print(f"  detail: class {c}: inside {within(t, 10.0, 10.0 + tol / 2)} · outside {within(t, 10.0, 10.0 + out_d)}")
        if inout <= k: break   # v0+68: once a class fails the count can't reach len(cls); skip the rest
    inout2 = 0   # v0+60, fixture 2: the same classes at 0.5. (1000.0 was tried first: there residual's abs 1e-14 is under one float step, 1.1e-13, so no move of twice it exists)
    for k, (c, t) in enumerate(cls.items()):
        tol2 = t.get("abs", 0) + t.get("rel", 0) * 0.5; out2_d = 2 * tol2 / (1 - t.get("rel", 0)); d2_in = tol2 / 2; edge2 = tol2 / (1 - t.get("rel", 0))
        inout2 += within(t, 0.5, 0.5 + d2_in) and within(t, 0.5, 0.5 + 1.5 * d2_in) and not within(t, 0.5, 0.5 + 1.25 * edge2) and not within(t, 0.5, 0.5 + out2_d)   # v0+66: the same margin probe at 0.5 · v0+67: and the outside-edge probe
        if os.environ.get("CC_DETAIL"): print(f"  detail: [f2] class {c}: inside {within(t, 0.5, 0.5 + tol2 / 2)} · outside {within(t, 0.5, 0.5 + out2_d)}")
        if inout2 <= k: break   # v0+68: the same, at 0.5
    leaf = leaf and inout == len(cls) and inout2 == len(cls) and len(cls) >= 6
    ok = ok and leaf
    print("SELF-TEST (a record list loses its last entry, and its last two; eight planted leaf faults, each named once; two values under zero equal; every class's tolerance from both sides, at 10 and at 0.5):", "PASS (caught)" if ok else f"FAIL (missed: {out[:2]}; self-compare {same[:2]}; leaf faults {leaf})"); sys.exit(0 if ok else 1)
if len(sys.argv) > 1 and sys.argv[1] == "--self-test-fold":
    f = os.path.join(ROOT, "records", "results-v0p16.json"); orig = open(f).read()
    try:
        d = json.loads(orig); d["powers"]["3"]["fold"] *= 1.01; json.dump(d, open(f, "w"), indent=1); rc = check()
    finally: open(f, "w").write(orig)
    print("SELF-TEST (fold +1%):", "PASS (caught)" if rc == 1 else "FAIL (missed)"); sys.exit(0 if rc == 1 else 1)
def report(path_filter=None):
    """v0+19: for each precision class, the largest move seen against the committed records, absolute and as a fraction of its tolerance"""
    load_prec(); best = {}
    for p in sorted(os.listdir(os.path.join(ROOT, "records"))):
        if not (p.startswith("results-") and p.endswith(".json")): continue
        try: head = json.loads(git("show", f"HEAD:analytical-cubit/records/{p}"))
        except Exception: continue
        now = json.load(open(os.path.join(ROOT, "records", p)))
        def walk(a, b, path):
            if isinstance(a, dict) and isinstance(b, dict):
                for k in a:
                    if k in b: walk(a[k], b[k], f"{path}.{k}")
            elif isinstance(a, list) and isinstance(b, list) and len(a) == len(b):
                for i, (x, y) in enumerate(zip(a, b)): walk(x, y, f"{path}[{i}]")
            elif isinstance(a, (int, float)) and isinstance(b, (int, float)) and not isinstance(a, bool):
                cls, t = tol_for(p, path); d = abs(a - b)
                if t.get("none") or d == 0: return
                tol = t.get("abs", 0) + t.get("rel", 0) * max(abs(a), abs(b)); q = d / tol if tol else float("inf")
                if q > best.get(cls, (0, 0, ""))[0]: best[cls] = (q, d, p + path)
        walk(head, now, "")
    for cls, (q, d, where) in sorted(best.items()): print(f"REPORT {cls:14s} largest move {d:.2e} = {q:.2e} × its tolerance  ({where})")
    if not best: print("REPORT: no number moved")
    return best
def labels(steps=None):
    """v0+22: every results file must carry a step label in records/steps.json"""
    steps = steps if steps is not None else json.load(open(os.path.join(ROOT, "records", "steps.json")))["files"]
    miss = [p for p in sorted(os.listdir(os.path.join(ROOT, "records"))) if p.startswith("results-") and p.endswith(".json") and p not in steps]
    print(f"LABELS: {'PASS' if not miss else 'FAIL'} ({len(steps)} labelled" + (f"; unlabelled: {', '.join(miss)}" if miss else "") + ")"); return 1 if miss else 0
if len(sys.argv) > 1 and sys.argv[1] == "--labels": sys.exit(labels())
if len(sys.argv) > 1 and sys.argv[1] == "--self-test-labels":
    st = json.load(open(os.path.join(ROOT, "records", "steps.json")))["files"]; st.pop("results-v0p7.json")
    rc = labels(st); print("SELF-TEST (a label removed):", "PASS (caught)" if rc == 1 else "FAIL (missed)"); sys.exit(0 if rc == 1 else 1)
if len(sys.argv) > 1 and sys.argv[1] == "--self-test-1e12":
    # v0+22 T7: a P and a residual, each moved by 1e-12, must both fail the tightened table
    out = []
    for fn, path in (("results-v0p16.json", ("powers", "3", "P")), ("results-v0p18.json", ("rows", "p3", "envelope"))):
        f = os.path.join(ROOT, "records", fn); orig = open(f).read()
        try:
            d = json.loads(orig); x = d
            for k in path[:-1]: x = x[k]
            x[path[-1]] += 1e-12; json.dump(d, open(f, "w"), indent=1); out.append(check())
        finally: open(f, "w").write(orig)
    good = out == [1, 1]; print("SELF-TEST (P and residual moved 1e-12):", "PASS (both caught)" if good else f"FAIL {out}"); sys.exit(0 if good else 1)
if len(sys.argv) > 1 and sys.argv[1] == "--report":
    report(); sys.exit(0)
if len(sys.argv) > 1 and sys.argv[1] == "--self-test-report":
    # v0+19 P4: a residual moved by 2× its class tolerance must show up as > 1 × tolerance in the report
    f = os.path.join(ROOT, "records", "results-v0p18.json"); orig = open(f).read()
    try:
        d = json.loads(orig); d["rows"]["p3"]["envelope"] += 2e-14; json.dump(d, open(f, "w"), indent=1); b = report()
    finally: open(f, "w").write(orig)
    good = b.get("residual", (0,))[0] > 1.5; print("SELF-TEST (residual moved 2× tolerance):", "PASS (reported)" if good else "FAIL (missed)"); sys.exit(0 if good else 1)
if len(sys.argv) > 1 and sys.argv[1] == "--self-test-undeclared":
    # v0+17 V4: a number no rule names is exact; moving it by 1 part in a million must fail
    f = os.path.join(ROOT, "records", "results-v0p16.json"); orig = open(f).read()
    try:
        d = json.loads(orig); d["powers"]["3"]["P"] *= 1 + 1e-6; json.dump(d, open(f, "w"), indent=1); rc = check()
    finally: open(f, "w").write(orig)
    print("SELF-TEST (undeclared P x(1+1e-6)):", "PASS (caught)" if rc == 1 else "FAIL (missed)"); sys.exit(0 if rc == 1 else 1)
if len(sys.argv) > 1 and sys.argv[1] == "--self-test":
    f = os.path.join(ROOT, "records", "results-v0p16.json"); orig = open(f).read()
    try:
        d = json.loads(orig); d["written_at"] = subprocess.run(["date"], capture_output=True, text=True).stdout.strip(); json.dump(d, open(f, "w"), indent=1)
        rc = check()
    finally: open(f, "w").write(orig)
    print("SELF-TEST:", "PASS (a date written into a record made the check fail)" if rc == 1 else "FAIL (the check missed it)"); sys.exit(0 if rc == 1 else 1)
if len(sys.argv) > 2 and sys.argv[1] == "--against":
    # v0+17: compare a directory of records (e.g. a gate run under another OPENBLAS_CORETYPE) with the committed ones, listing EVERY leaf
    load_prec(); other = sys.argv[2]; n = 0; bad = 0
    for p in sorted(os.listdir(os.path.join(ROOT, "records"))):
        if not p.startswith("results-") or not p.endswith(".json"): continue
        if not os.path.exists(os.path.join(other, p)): continue
        a = json.load(open(os.path.join(ROOT, "records", p))); b = json.load(open(os.path.join(other, p))); dd = diffs(a, b, p); n += 1
        for d in dd: print(f"   {p}{d}"); bad += 1
    print(f"AGAINST {other}: {n} records, {bad} leaves outside their declared precision"); sys.exit(1 if bad else 0)

# v0+45: a gate script's own verdict line (indented, "LABEL: …") enters the verdict compare as its label plus ONLY its verdict words,
# never its numbers (which jitter in the last digits across CPUs). Lines naming a cpu are machine-specific by design and left out.
VPAT = r"^\s*([A-Z][A-Za-z0-9-]* (?:SCORED (?:LIT|DEAD)|PASS|FAIL))"   # the pattern verdict, shared by --verdicts and --fixture-log (v0+46)
SV_WORDS = r"NOT cleared|cleared|PASS|FAIL|GREEN|RED|CAUGHT|SILENT|VISIBLE|NO SITE|FLIPPED|kept|held|broke|caught|missed|LIT|DEAD|AMBER"
SV_KEY = r"^\s{3,}([A-Z][A-Z0-9][^:\n]*?)(?::| —|\s\(v0)"   # v0+52: a label is anything up to its colon (before: letters, digits, space, + ( ) . / = -, so a comma or a semicolon silently untracked the line, 093)
TABLE_ROW = r"^\s{3,}([a-z][a-z0-9_]*)\s+([A-Za-z0-9]+)\s+1x (PASS|FAIL)\s+16x (PASS|FAIL)\b"   # v0+53: 4ai's 1x/16x table, one verdict line per row (name, tag, the two words; a trailing note is not tracked)
def table_verdicts(lines):
    import re
    return [f"{m.group(1)} {m.group(2)} :: {m.group(3)} {m.group(4)}" for l in lines for m in [re.match(TABLE_ROW, l)] if m]
def untracked_lines(raw):
    """v0+52: lines that say PASS or FAIL but that neither the pattern verdict nor an SV label tracks (the gate's closing line excluded)"""
    import re
    body = [l.rstrip() for l in raw if l.strip()]
    if body and body[-1] in ("GATE: PASS", "GATE: FAIL"): body = body[:-1]
    return [l.strip() for l in body if re.search(r"\b(PASS|FAIL)\b", l) and not re.match(VPAT, l) and not re.match(SV_KEY, l) and not re.match(TABLE_ROW, l)]
def script_verdicts(lines):
    import re
    key = re.compile(SV_KEY); out = []
    for l in lines:
        m = key.match(l)
        if not m or "cpu=" in m.group(1): continue
        words = re.findall(SV_WORDS, l[m.end():])
        if words: out.append(f"{m.group(1).strip()} :: {' '.join(words)}")
    return out
def fixture_lines(rows=None):
    """the fewest lines that carry every verdict in records/verdicts.txt (v0+46; a function since v0+51, which also uses it as the frame's floor).
    v0+57: rows may be passed in, so the untracked self-test can feed it rows the record never holds (two " :: " in one row)"""
    import re, collections
    rows = rows if rows is not None else [w for w in open(os.path.join(ROOT, "records", "verdicts.txt")).read().split("\n") if w]
    sv = ["   " + w[3:].replace(" :: ", ": ", 1) for w in rows if w.startswith("SV ")]
    tb = ["   {}  {}  1x {}  16x {}".format(*w[3:].replace(" :: ", " ").split()) for w in rows if w.startswith("TB ")]   # v0+53
    left = collections.Counter(w for w in rows if not w.startswith(("SV ", "TB "))) - collections.Counter(m.group(1) for l in sv for m in [re.match(VPAT, l)] if m)   # an SV line can carry a pattern verdict too
    return sorted(left.elements()) + sv + tb
if len(sys.argv) > 2 and sys.argv[1] == "--fixture-log":
    # v0+46: a log rebuilt from records/verdicts.txt alone, so the gate itself can run --self-test-verdict (before, only CI did).
    # Pattern verdicts go in as written; each "SV LABEL :: words" goes in as an indented "LABEL: words" line.
    rows = [w for w in open(os.path.join(ROOT, "records", "verdicts.txt")).read().split("\n") if w]
    open(sys.argv[2], "w").write("\n".join(fixture_lines()) + "\n")
    print(f"FIXTURE LOG: {len(rows)} verdict lines written"); sys.exit(0)
def frame_faults(raw):
    """v0+51: is this a gate run, or a summary of one? Its first line, its last line, and a floor of (verdict lines + one header per gate line declared in check.sh)"""
    import re
    body = [l.rstrip() for l in raw if l.strip()]
    carry = len(fixture_lines())   # 293 verdicts ride on 289 lines: an SV line can carry a pattern verdict too (the first floor, verdicts + headers, overcounted by 4)
    heads = set(re.findall(r'^\s*echo "(\d+[a-z]*) ', open(os.path.join(ROOT, "scripts", "check.sh")).read(), re.M))
    floor = carry + len(heads); f = []
    if not body or not body[0].startswith("1 compile:"): f.append("first line is not '1 compile:'")
    if not body or body[-1] != "GATE: PASS": f.append("last line is not 'GATE: PASS'")
    if len(body) < floor: f.append(f"{len(body)} lines, under the floor {floor} ({carry} lines to carry the verdicts + {len(heads)} gate-line headers)")
    return f
def named_lines():
    """v0+59: the named untracked lines. CC_NAMED may name a .named file directly in the temp directory (the untracked self-test's planted
    list of 6 long lines, so the "missing" slice is reached without changing the record); any other path is ignored and the record is read.
    Directly in it, not under it: the mutation harness and the CI replay run copies of this tree from under the temp directory."""
    import tempfile
    p = os.environ.get("CC_NAMED", ""); tmp = os.path.realpath(tempfile.gettempdir())
    if not (p.endswith(".named") and os.path.dirname(os.path.realpath(p)) == tmp): p = os.path.join(ROOT, "records", "untracked-verdicts.txt")
    return [l for l in open(p).read().split("\n") if l]
def compare_verdicts(raw):
    import re
    pat = re.compile(VPAT)
    got = sorted([m.group(1) for line in raw for m in [pat.match(line)] if m] + ["SV " + x for x in script_verdicts(raw)] + ["TB " + x for x in table_verdicts(raw)])
    want = open(os.path.join(ROOT, "records", "verdicts.txt")).read().split("\n"); return got, [w for w in want if w]
def read_log(path):
    import re
    return [re.sub(r"^.*?\d{4}-\d\d-\d\dT[\d:.]+Z ", "", line).rstrip("\n") for line in open(path)]
if len(sys.argv) > 2 and sys.argv[1] == "--verdicts-lines":
    # v0+51: the compare alone, no frame. Only for logs rebuilt from records/verdicts.txt (gate line 4ba's round trip, --self-test-verdict); a real gate log goes through --verdicts.
    got, want = compare_verdicts(read_log(sys.argv[2]))
    if got == want: print(f"VERDICT LINES (no frame checked): PASS ({len(got)} verdict lines identical to records/verdicts.txt)"); sys.exit(0)
    import difflib; print("VERDICT LINES (no frame checked): FAIL"); [print("   " + d) for d in list(difflib.unified_diff(want, got, lineterm=""))[2:12]]; sys.exit(1)
if len(sys.argv) > 2 and sys.argv[1] == "--verdicts":
    # v0+16 C5: the blocking check. Every verdict line in the gate log, sorted, must equal records/verdicts.txt byte for byte.
    # v0+51: and the file must be a gate run, not its summary (090: a file of bare verdict lines passed). Exit 2 = not a gate run; exit 1 = verdicts differ.
    raw = read_log(sys.argv[2]); ff = frame_faults(raw)
    if ff: print("VERDICTS: FAIL (not a gate run: " + "; ".join(ff) + ")"); sys.exit(2)
    got, want = compare_verdicts(raw)
    if got != want: import difflib; print("VERDICTS: FAIL"); [print("   " + d) for d in list(difflib.unified_diff(want, got, lineterm=""))[2:12]]; sys.exit(1)
    # v0+52: every line that says PASS or FAIL is tracked above, or named in records/untracked-verdicts.txt; a line that is neither, or a named line now absent, exits 3
    import collections
    un = collections.Counter(untracked_lines(raw)); named = collections.Counter(named_lines())
    if un != named:
        print(f"VERDICTS: FAIL (PASS lines neither tracked nor named: {sum((un - named).values())} · named lines missing from the log: {sum((named - un).values())})")
        [print("   new:     " + l[:120]) for l in list((un - named).elements())[:5]]; [print("   missing: " + l[:120]) for l in list((named - un).elements())[:5]]; sys.exit(3)
    print(f"VERDICTS: PASS ({len(got)} verdict lines identical to records/verdicts.txt; {sum(un.values())} untracked PASS lines, each named in records/untracked-verdicts.txt)"); sys.exit(0)
def child_expect(path, mode):
    """v0+58: what `check_clean.py MODE path` must exit with and print, written out again here, apart from the code that prints it. The
    self-tests compare their child's stdout with this line by line, so a changed failure message (a mutant on the print, its slice, its
    sign) is caught. Before v0+58 they read only the child's exit code, and the message never reached any check (graveyard 107)."""
    import difflib, collections
    raw = read_log(path)
    if mode == "--verdicts":
        ff = frame_faults(raw)
        if ff: return 2, ["VERDICTS: FAIL (not a gate run: " + "; ".join(ff) + ")"]
    got, want = compare_verdicts(raw)
    head = "VERDICTS" if mode == "--verdicts" else "VERDICT LINES (no frame checked)"
    if got != want: return 1, [head + ": FAIL"] + ["   " + d for d in list(difflib.unified_diff(want, got, lineterm=""))[2:12]]
    if mode == "--verdicts-lines": return 0, [f"{head}: PASS ({len(got)} verdict lines identical to records/verdicts.txt)"]
    src = expect_named_file()
    un = collections.Counter(untracked_lines(raw)); named = collections.Counter(l for l in open(src).read().split("\n") if l)
    if un != named:
        return 3, ([f"VERDICTS: FAIL (PASS lines neither tracked nor named: {sum((un - named).values())} · named lines missing from the log: {sum((named - un).values())})"]
                   + ["   new:     " + l[:120] for l in list((un - named).elements())[:5]] + ["   missing: " + l[:120] for l in list((named - un).elements())[:5]])
    return 0, [f"VERDICTS: PASS ({len(got)} verdict lines identical to records/verdicts.txt; {sum(un.values())} untracked PASS lines, each named in records/untracked-verdicts.txt)"]
def expect_named_file():
    """v0+59: child_expect's own answer to which named list the child reads (apart from named_lines, so a mutant there is seen)"""
    import tempfile
    rec = os.path.join(ROOT, "records", "untracked-verdicts.txt"); p = os.environ.get("CC_NAMED")
    if not p: return rec
    head, tail = os.path.split(os.path.realpath(p))
    return p if head == os.path.realpath(tempfile.gettempdir()) and tail[-6:] == ".named" else rec
def rows_moved(path, mode):
    """v0+59: what a plant moved, read from the log itself: the verdict rows that left and arrived, and (for --verdicts, when those agree and
    the frame holds) the untracked lines that are new and the named ones missing. A self-test checks the counts are exactly what it planted."""
    import collections
    raw = read_log(path); got, want = compare_verdicts(raw); g, w = collections.Counter(got), collections.Counter(want)
    left, came = sorted((w - g).elements()), sorted((g - w).elements()); new = mis = []
    if mode == "--verdicts" and not left and not came and not frame_faults(raw):
        un = collections.Counter(untracked_lines(raw)); nm = collections.Counter(l for l in open(expect_named_file()).read().split("\n") if l)
        new, mis = sorted((un - nm).elements()), sorted((nm - un).elements())
    return left, came, new, mis
LAST_MOVED = []
def rows_paired(old, new):
    """v0+62: the rows the last child run moved pair up: every row that left ends in `old`, the rows that arrived are exactly those rows
    ending in `new` instead, and no untracked line moved. Read from what moved, never from the variable that made the plant (graveyard 116)."""
    L = LAST_MOVED
    return all(l.endswith(old) for l in L[0]) and L[1] == sorted(l[:len(l) - len(old)] + new for l in L[0]) and not L[2] and not L[3]
def run_child(body_or_path, mode, text=None, env=None, tag=""):
    """v0+58: run the child on a temp log; return (rc, whether its stdout matched child_expect line for line). CC_DETAIL=1 prints both."""
    import tempfile
    t = tempfile.NamedTemporaryFile("w", delete=False, suffix=".log"); t.write(text if text is not None else "\n".join(body_or_path) + "\n"); t.close()
    try:
        r = subprocess.run([sys.executable, __file__, mode, t.name], capture_output=True, text=True, env=dict(os.environ, **(env or {})))
        saved = {k: os.environ.get(k) for k in (env or {})}; os.environ.update(env or {})   # child_expect and rows_moved read CC_NAMED as the child did
        try: want = child_expect(t.name, mode); moved = rows_moved(t.name, mode)
        finally: [os.environ.pop(k) if v is None else os.environ.__setitem__(k, v) for k, v in saved.items()]
    finally: os.unlink(t.name)
    got = r.stdout.rstrip("\n").split("\n"); same = r.returncode == want[0] and got == want[1]
    counts = tuple(len(x) for x in moved); LAST_MOVED[:] = moved   # v0+59: the rows themselves, for a case that must say WHICH row moved
    if os.environ.get("CC_DETAIL"):   # v0+59: and WHERE it tripped: the rows that left (−), arrived (+), the untracked lines new (n) and missing (m)
        where = " | ".join([f"-{x[:48]}" for x in moved[0]] + [f"+{x[:48]}" for x in moved[1]] + [f"n{x[:48]}" for x in moved[2]] + [f"m{x[:48]}" for x in moved[3]])
        print(f"  detail: {tag}{mode} exit {r.returncode} · {len(got)} lines · {got[0][:70]} · as expected {same} · moved {counts} · rows {where}")
    return r.returncode, same, counts
def synthetic_log(heads, summ):
    """v0+51 (+ v0+52: the named untracked lines, so a control built from records alone passes all three checks)"""
    named = ["   " + l for l in open(os.path.join(ROOT, "records", "untracked-verdicts.txt")).read().split("\n") if l]
    return ["1 compile: errors=0 warnings=0"] + [h + " (synthetic header)" for h in heads] + summ + named + ["GATE: PASS"]
if len(sys.argv) > 1 and sys.argv[1] == "--self-test-table":
    # v0+53: a table row's 16x PASS flipped to FAIL must exit 1 (the compare now tracks the row), not 3; control exit 0. With a path: the real log; without: synthetic.
    import tempfile, re
    fx = tempfile.NamedTemporaryFile("w", delete=False, suffix=".log").name; subprocess.run([sys.executable, __file__, "--fixture-log", fx], capture_output=True)
    summ = [l for l in open(fx).read().split("\n") if l]; os.unlink(fx)
    heads = sorted(set(re.findall(r'^\s*echo "(\d+[a-z]*) ', open(os.path.join(ROOT, "scripts", "check.sh")).read(), re.M)))
    given = sys.argv[2:3]   # v0+59: base and kind from one reading; two readings let a mutant test the synthetic log while naming the real one
    base = [l for l in read_log(given[0]) if l.strip()] if given else synthetic_log(heads, summ); kind = ("the real log " + os.path.basename(given[0])) if given else "a synthetic framed log"
    i = next(k for k, l in enumerate(base) if re.match(TABLE_ROW, l) and "16x PASS" in l); flipped = base[:i] + [base[i].replace("16x PASS", "16x FAIL", 1)] + base[i + 1:]
    out = []; ok = True; matched = 0
    rows16 = [k for k, l in enumerate(base) if re.match(TABLE_ROW, l) and "16x PASS" in l]; many = list(base)   # v0+58: enough rows flipped that the diff fills its 10-line window
    for k in rows16[:6]: many[k] = many[k].replace("16x PASS", "16x FAIL", 1)
    moved_ok = 0
    first = sorted(["TB " + x for x in table_verdicts(base) if x.endswith(" PASS")][:1]); first6 = sorted(["TB " + x for x in table_verdicts(base) if x.endswith(" PASS")][:6])   # v0+62: the rows each plant must move, read from the log's table
    last = rows16[-1]; flipped2 = base[:last] + [base[last].replace("16x PASS", "16x FAIL", 1)] + base[last + 1:]   # v0+60, fixture 2: another row
    both = flipped[:-1] + ["   planted row 1x PASS"] + flipped[-1:]   # v0+59: a row flipped AND an untracked line planted: the child exits at the verdicts, so the untracked line is never counted
    for name, body, want, mv, wl in (("control", base, 0, (0, 0, 0, 0), []), ("one row's 16x PASS made FAIL", flipped, 1, (1, 1, 0, 0), first), ("six rows made FAIL", many, 1, (6, 6, 0, 0), first6),
                                     ("a row flipped and a line planted", both, 1, (1, 1, 0, 0), first)):
        rc, same, counts = run_child(body, "--verdicts"); rr = LAST_MOVED[0] == wl and rows_paired(" PASS", " FAIL"); matched += same; moved_ok += counts == mv and rr   # v0+62: and which rows
        ok &= rc == want and same and counts == mv and rr; out.append(f"{name}: exit {rc}" + ("" if rc == want else " ← WRONG"))
    rc, same, counts = run_child(flipped2, "--verdicts", tag="[f2] "); right = LAST_MOVED[0] == ["TB " + [x for x in table_verdicts(base) if x.endswith(" PASS")][-1]] and rows_paired(" PASS", " FAIL")   # v0+61: the expected row read from the log's table, not from rows16 (graveyard 116); v0+63: and what arrived pairs with it, and no untracked line moved
    matched += same; moved_ok += counts == (1, 1, 0, 0) and right; ok &= rc == 1 and same and counts == (1, 1, 0, 0) and right; out.append(f"the last row's 16x PASS made FAIL: exit {rc}" + ("" if rc == 1 else " ← WRONG"))
    out.append(f"child output matched: {matched} of 5 · rows moved as planted: {moved_ok} of 5")
    ok &= kind.startswith("the real log") == (sys.argv[2:3] != [])   # v0+56: a log path given but the synthetic log used (an argv-length mutant) passed in CI
    print(f"TABLE SELF-TEST on {kind}: " + ("PASS" if ok else "FAIL") + " · " + " · ".join(out)); sys.exit(0 if ok else 1)
if len(sys.argv) > 1 and sys.argv[1] == "--self-test-untracked":
    # v0+52: a control that must exit 0 and two known-bads that must exit 3 (a new untracked PASS line; a named line gone). With a path: the real log; without: synthetic.
    import tempfile, re
    fx = tempfile.NamedTemporaryFile("w", delete=False, suffix=".log").name; subprocess.run([sys.executable, __file__, "--fixture-log", fx], capture_output=True)
    summ = [l for l in open(fx).read().split("\n") if l]; os.unlink(fx)
    heads = sorted(set(re.findall(r'^\s*echo "(\d+[a-z]*) ', open(os.path.join(ROOT, "scripts", "check.sh")).read(), re.M)))
    if len(sys.argv) > 2: base = [l for l in read_log(sys.argv[2]) if l.strip()]; kind = "the real log " + os.path.basename(sys.argv[2])
    else: base = synthetic_log(heads, summ); kind = "a synthetic framed log"
    named = [l for l in open(os.path.join(ROOT, "records", "untracked-verdicts.txt")).read().split("\n") if l]
    gone = next(i for i, l in enumerate(base) if l.strip() == named[-1])
    longs = [f"   planted long row {i} " + "x" * 130 + " 1x PASS" for i in range(7)]   # v0+58: more than 5 new lines, each longer than 121 characters
    cases = [("control", base, 0, (0, 0, 0, 0)), ("a planted lowercase PASS line", base[:-1] + ["   planted row 1x PASS"] + base[-1:], 3, (0, 0, 1, 0)),
             ("a named line removed", base[:gone] + base[gone + 1:], 3, (0, 0, 0, 1)), ("seven long planted lines", base[:-1] + longs + base[-1:], 3, (0, 0, 7, 0))]
    out = []; ok = True; matched = 0; moved_ok = 0
    which = [[], ["planted row 1x PASS"], [named[-1]]]   # v0+59: and WHICH line: the planted one new, the last named one missing
    for (name, body, want, mv), w in zip(cases[:3], which):
        rc, same, counts = run_child(body, "--verdicts"); right = (LAST_MOVED[2] + LAST_MOVED[3]) == w and not LAST_MOVED[0] + LAST_MOVED[1]; matched += same; moved_ok += counts == mv and right   # v0+63: and no verdict row moved
        ok &= rc == want and same and counts == mv and right; out.append(f"{name}: exit {rc}" + ("" if rc == want else " ← WRONG"))
    gone0 = next(i for i, l in enumerate(base) if l.strip() == named[0])   # v0+60, fixture 2: another named line, the first
    rc2, same2, counts2 = run_child(base[:gone0] + base[gone0 + 1:], "--verdicts", tag="[f2] "); right2 = LAST_MOVED[3] == [named[0]] and not LAST_MOVED[0] + LAST_MOVED[1] + LAST_MOVED[2]   # v0+63: and nothing else moved
    matched += same2; moved_ok += counts2 == (0, 0, 0, 1) and right2; ok &= rc2 == 3 and same2 and counts2 == (0, 0, 0, 1) and right2; out.append(f"the first named line removed: exit {rc2}" + ("" if rc2 == 3 else " ← WRONG"))
    rc, same, counts = run_child(cases[3][1], "--verdicts"); r5 = LAST_MOVED[2] == sorted(l.strip() for l in set(cases[3][1]) - set(base)) and not LAST_MOVED[0] + LAST_MOVED[1] + LAST_MOVED[3]   # v0+62: which lines, from the body against the base
    matched += same; moved_ok += counts == cases[3][3] and r5; ok &= rc == 3 and same and counts == (0, 0, 7, 0) and r5
    # v0+59: the "missing" half, reached. The child reads a planted named list (the record's lines + 6 of 130 characters) from a temp file,
    # so 6 named lines are missing and its slice of 5 lines, 120 characters each, is exercised. And CC_NAMED outside the temp dir is ignored.
    import tempfile
    nf = tempfile.NamedTemporaryFile("w", delete=False, suffix=".named"); nf.write("\n".join(named + [f"planted named row {i} " + "y" * 130 + " 1x PASS" for i in range(6)]) + "\n"); nf.close()
    outside = os.path.join(ROOT, "scripts", f"_cc_named_outside_{os.getpid()}.named"); open(outside, "w").write(open(nf.name).read())   # a .named file, but not directly in the temp dir
    try:
        planted = sorted(l for l in open(nf.name).read().split("\n") if l and l not in named)   # v0+62: the lines that must go missing, read back from the file
        rc, same, counts = run_child(base, "--verdicts", env={"CC_NAMED": nf.name}); r6 = LAST_MOVED[3] == planted and not LAST_MOVED[0] + LAST_MOVED[1] + LAST_MOVED[2]
        matched += same; moved_ok += counts == (0, 0, 0, 6) and r6; ok &= rc == 3 and same and counts == (0, 0, 0, 6) and r6
        rco, sameo, countso = run_child(base, "--verdicts", env={"CC_NAMED": outside}); r7 = not LAST_MOVED[0] + LAST_MOVED[1] + LAST_MOVED[2] + LAST_MOVED[3]
        matched += sameo; moved_ok += countso == (0, 0, 0, 0) and r7; ok &= rco == 0 and sameo and countso == (0, 0, 0, 0) and r7
    finally: os.unlink(nf.name); os.unlink(outside)
    out.append(f"six long named lines missing: exit {rc}" + ("" if rc == 3 else " ← WRONG")); out.append(f"a named list outside the temp dir: exit {rco}" + ("" if rco == 0 else " ← WRONG"))
    ok &= kind.startswith("the real log") == (sys.argv[2:3] != [])   # v0+56: a log path given but the synthetic log used (an argv-length mutant) passed in CI
    # v0+57: four units for v0+56's open gaps. A log that doesn't end in a GATE line keeps its last line; an empty log is empty; a fixture
    # line keeps exactly three spaces and turns only the first " :: " into ": " (rows with two are possible in a hand-edited record)
    units = [untracked_lines(["   planted x PASS"]) == ["planted x PASS"], untracked_lines([]) == [],
             fixture_lines(["SV A :: PASS"]) == ["   A: PASS"], fixture_lines(["SV A :: PASS :: x"]) == ["   A: PASS :: x"]]
    ok &= all(units)
    print(f"UNTRACKED SELF-TEST on {kind}: " + ("PASS" if ok else "FAIL") + " · " + " · ".join(out) + f" · units {sum(units)} of {len(units)} · child output matched: {matched} of 7 · rows moved as planted: {moved_ok} of 7"); sys.exit(0 if ok else 1)
if len(sys.argv) > 1 and sys.argv[1] == "--self-test-frame":
    # v0+51: known-bads that must exit 2, each naming only its own frame part, around a control that must exit 0.
    # With a path: the control is that real gate log (post-gate, CI). Without: a synthetic framed log (inside the gate, whose own log isn't finished).
    import tempfile, re
    rows = [w for w in open(os.path.join(ROOT, "records", "verdicts.txt")).read().split("\n") if w]
    fx = tempfile.NamedTemporaryFile("w", delete=False, suffix=".log").name
    subprocess.run([sys.executable, __file__, "--fixture-log", fx], capture_output=True)
    summ = [l for l in open(fx).read().split("\n") if l]
    if len(sys.argv) > 2: base = [l for l in read_log(sys.argv[2]) if l.strip()]; kind = "the real log " + os.path.basename(sys.argv[2])
    else:
        heads = sorted(set(re.findall(r'^\s*echo "(\d+[a-z]*) ', open(os.path.join(ROOT, "scripts", "check.sh")).read(), re.M)))
        base = synthetic_log(heads, summ); kind = "a synthetic framed log"
    cases = [("control", base, 0, ""), ("the fixture log", summ, 2, "first line|last line|under the floor"),
             ("first line dropped", base[1:], 2, "first line"), ("last line made GATE: FAIL", base[:-1] + ["GATE: FAIL"], 2, "last line"),
             ("verdicts only, inside the true frame", [base[0]] + summ + [base[-1]], 2, "under the floor"),
             ("first two lines dropped [f2]", base[2:], 2, "first line")]   # v0+60, fixture 2: another size
    out = []; ok = True
    for name, body, want_rc, want_parts in cases:
        t = tempfile.NamedTemporaryFile("w", delete=False, suffix=".log"); t.write("\n".join(body) + "\n"); t.close()
        r = subprocess.run([sys.executable, __file__, "--verdicts", t.name], capture_output=True, text=True); os.unlink(t.name)
        named = [p for p in ("first line", "last line", "under the floor") if p in r.stdout]
        good = r.returncode == want_rc and (named == want_parts.split("|") if want_parts else not named)
        ok &= good; out.append(f"{name}: exit {r.returncode}" + (f" ({', '.join(named)})" if named else "") + ("" if good else " ← WRONG"))
    os.unlink(fx)
    ok &= kind.startswith("the real log") == (sys.argv[2:3] != [])   # v0+56: a log path given but the synthetic log used (an argv-length mutant) passed in CI
    print(f"FRAME SELF-TEST on {kind}: " + ("PASS" if ok else "FAIL") + " · " + " · ".join(out)); sys.exit(0 if ok else 1)
if len(sys.argv) > 2 and sys.argv[1] == "--self-test-verdict-flip":   # v0+45: blind spot 2 of v0+44, as a log edit
    import tempfile, re; txt = open(sys.argv[2]).read(); new = re.sub(r"(VARIANT VERDICT S1: .*?→ )cleared", r"\1NOT cleared", txt, count=1)
    rc, same, counts = run_child(None, "--verdicts", text=new)   # v0+58: and its printed diff, line for line; v0+59: exactly one row out, one in
    ok = new != txt and rc == 1 and same and counts == (1, 1, 0, 0) and rows_paired(" cleared", " NOT cleared")   # v0+62: and the row that left is the one that arrived, flipped
    print("SELF-TEST (S1 flipped to NOT cleared):", "PASS (caught)" if ok else ("FAIL (no S1 line to flip)" if new == txt else "FAIL (missed)")); sys.exit(0 if ok else 1)
if len(sys.argv) > 2 and sys.argv[1] == "--self-test-verdict":
    txt = open(sys.argv[2]).read()
    rc, same, c1 = run_child(None, "--verdicts-lines", text=txt.replace("SCORED LIT", "SCORED DEAD", 1)); p1 = rows_paired(" LIT", " DEAD")   # v0+62: rows paired   # v0+51: a fixture has no frame; exit 1 exactly = the compare caught it
    rc5, same5, c5 = run_child(None, "--verdicts-lines", text=txt.replace("SCORED LIT", "SCORED DEAD", 5)); p5 = rows_paired(" LIT", " DEAD")
    rc2, same2, c2 = run_child(None, "--verdicts-lines", text=txt.replace("SCORED LIT", "SCORED DEAD", 2), tag="[f2] "); p2 = rows_paired(" LIT", " DEAD")   # v0+60, fixture 2: another size   # v0+58: five flipped, so the diff fills its 10-line window
    ok = rc == 1 and same and rc5 == 1 and same5 and c1 == (1, 1, 0, 0) and c5 == (5, 5, 0, 0) and rc2 == 1 and same2 and c2 == (2, 2, 0, 0) and p1 and p5 and p2   # v0+59: exactly the rows flipped, no more
    print("SELF-TEST (one verdict flipped, five flipped, two flipped; the child's diff read line for line; the rows moved counted):", "PASS (caught)" if ok else f"FAIL (exit {rc}, {rc5}, {rc2}; output matched {same}, {same5}, {same2}; moved {c1}, {c5}, {c2})"); sys.exit(0 if ok else 1)
if len(sys.argv) > 1 and sys.argv[1:] != ["--advisory"]:   # v0+56: a mode no block above claimed is an error, not a silent full check (a dispatch mutant fell through to exit 0)
    print(f"CHECK CLEAN: unknown mode {' '.join(sys.argv[1:])}"); sys.exit(2)
rc = check()
# v0+17: BLOCKING again. Each number is held to its method's declared precision (records/precision.json); --advisory restores v0+16 behaviour
if rc and "--advisory" in sys.argv: print("   (advisory run)")
sys.exit(0 if "--advisory" in sys.argv else rc)
