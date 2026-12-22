#!/usr/bin/env python3
"""v0+44: plant one fault in each script the gate calls, and score which gate line sees it (mutation testing of the gate itself).
Fault rule, fixed before any run: in each script, the FIRST numeric comparison in source order (ast.Compare with <, <=, >, >=, ==, !=,
no str operand, no sys.argv operand) is flipped to its negation. Each mutant runs only the gate lines that name its script
(extracted from scripts/check.sh, run in a scratch copy with the gate's env and cwd, scored by their own `|| fail=1`), and those lines'
output is diffed against an unmutated baseline.
  CAUGHT   a gate line set fail=1 (crashes count only if the line fails on them)
  VISIBLE  the gate passed, the output differs from baseline (only a verdict compare could catch it)
  SILENT   the gate passed, the output is identical: a blind spot
  mutate_gate.py --build     (writes records/mutants-v0p44.json; minutes per script)
  mutate_gate.py             print (gate line 4ax)
  mutate_gate.py --self-test KB: a toy script + a toy gate line: a flipped comparison on the path the line greps is CAUGHT; one in a
                             function nobody calls is SILENT"""
import hashlib, ast, random, collections, os, re, sys, json, shutil, subprocess, tempfile, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import linekey as LK   # v0+69
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); REPO = os.path.dirname(ROOT); OUT = os.path.join(ROOT, "records", "mutants-v0p44.json")
RULE2 = os.environ.get("MUT_RULE2") == "1"
FLIP = {ast.Lt: ast.GtE, ast.LtE: ast.Gt, ast.Gt: ast.LtE, ast.GtE: ast.Lt, ast.Eq: ast.NotEq, ast.NotEq: ast.Eq}
SYM = {ast.Lt: "<", ast.LtE: "<=", ast.Gt: ">", ast.GtE: ">=", ast.Eq: "==", ast.NotEq: "!="}
def first_compare(src):
    """(line, col, op) of the first numeric comparison under the rule, in source order."""
    best = None
    for n in ast.walk(ast.parse(src)):
        if not isinstance(n, ast.Compare) or len(n.ops) != 1 or type(n.ops[0]) not in FLIP: continue
        seg = ast.get_source_segment(src, n) or ""
        def strs(x):   # str constants in an operand; under RULE2 (v0+44, for the 3 scripts the amendment left with no site) dict-key subscripts don't count
            keys = {id(s.slice) for s in ast.walk(x) if isinstance(s, ast.Subscript)} if RULE2 else set()
            return any(isinstance(y, ast.Constant) and isinstance(y.value, str) and id(y) not in keys for y in ast.walk(x))
        if "argv" in seg or any(strs(x) for x in [n.left] + n.comparators): continue   # v0+44 amendment: a str in an operand (e.g. ["--self-test"]) is argument parsing
        k = (n.lineno, n.col_offset)
        if best is None or k < best[0]: best = (k, n)
    if best is None: return None
    n = best[1]; return n.lineno, n.col_offset, n.end_lineno, n.end_col_offset, type(n.ops[0])
def chars(line, bytecol): return len(line.encode()[:bytecol].decode())
def mutate(src, site):
    """flip the operator of the comparison at `site` by rewriting just that source span"""
    ln, col, eln, ecol, op = site; L = src.split("\n")
    if ln != eln: return None
    col, ecol = chars(L[ln - 1], col), chars(L[ln - 1], ecol)   # v0+46: ast columns are UTF-8 bytes; slicing needs characters
    seg = L[ln - 1][col:ecol]; s = SYM[op]; t = SYM[FLIP[op]]
    m = re.search(r"\s" + re.escape(s) + r"\s", seg)
    if not m: return None
    L[ln - 1] = L[ln - 1][:col] + seg[:m.start()] + " " + t + " " + seg[m.end():] + L[ln - 1][ecol:]
    return "\n".join(L)
def gate_lines(script, check):
    return [l for l in open(check).read().split("\n") if f"scripts/{script}" in l and "|| fail=1" in l]
ENV = dict(os.environ, OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1", OPENBLAS_CORETYPE="Haswell", NPY_ENABLE_CPU_FEATURES="X86_V3", PATH=os.path.expanduser("~/.elan/bin") + ":" + os.environ["PATH"])
ENV.pop("EXF", None)   # v0+70: a run started from inside the gate must not share the gate's exit record; each bash makes its own (gate_lib.sh)
def run_lines(root, lines, timeout=1500, early=False):
    # v0+68: early=True stops at the first gate line that fails. A caught mutant is CAUGHT whichever line catches it; VISIBLE and SILENT
    # need every line's output and happen only when no line fails, so no outcome changes. Only the mutant runs of build_kinds3 use it.
    stop = '\n[ "$fail" = 1 ] && { echo "__FAIL=1"; exit 0; }\n' if early else "\n"
    sh = "set -u; cd lean; fail=0\nsource ../scripts/gate_lib.sh\n" + stop.join(lines) + '\necho "__FAIL=$fail"\n'   # v0+47: x / exok
    t0 = time.time()
    try: p = subprocess.run(["bash", "-c", sh], cwd=root, capture_output=True, text=True, timeout=timeout, env=ENV); out = p.stdout + p.stderr
    except subprocess.TimeoutExpired: return dict(fail=True, out="TIMEOUT", s=time.time() - t0)
    heads = [h for h in (re.match(r'echo "(\S+)', l) for l in lines) if h]; seen = [h.group(1) for h in heads if re.search(r"^" + re.escape(h.group(1)) + r" ", p.stdout, re.M)]
    return dict(fail="__FAIL=1" in out, out=out.replace("__FAIL=0", "").replace("__FAIL=1", ""), s=time.time() - t0, by=seen[-1] if early and "__FAIL=1" in out and seen else None)   # v0+69: by = the line it stopped after
def score(base, mut):
    if mut["fail"] and not base["fail"]: return "CAUGHT"
    return "VISIBLE" if mut["out"] != base["out"] else "SILENT"

# ---- v0+45: a second fault per script, in its verdict code, and the extended verdict compare as a second observer ----
def all_compares(src):
    """every single-line numeric comparison under rule 2 (dict-key reads allowed; argv and other str operands skipped)"""
    out = []
    for n in ast.walk(ast.parse(src)):
        if not isinstance(n, ast.Compare) or len(n.ops) != 1 or type(n.ops[0]) not in FLIP: continue
        seg = ast.get_source_segment(src, n) or ""; keys = {id(s.slice) for s in ast.walk(n) if isinstance(s, ast.Subscript)}
        if "argv" in seg or any(isinstance(y, ast.Constant) and isinstance(y.value, str) and id(y) not in keys for x in [n.left] + n.comparators for y in ast.walk(x)): continue
        if n.lineno == n.end_lineno: out.append((n.lineno, n.col_offset, n.end_lineno, n.end_col_offset, type(n.ops[0])))
    return sorted(out)
def second_site(src, first_line):
    """the last comparison at or before the last print( line, skipping fault 1's line (fixed in calls-v0p45.md before any run)"""
    L = src.split("\n"); lastp = max(i + 1 for i, l in enumerate(L) if "print(" in l)
    for x in reversed([c for c in all_compares(src) if c[0] <= lastp]):
        if x[0] != first_line: return x
    return None
def sv_lines(out):
    src = open(os.path.join(HERE, "check_clean.py")).read(); ns = {}
    exec(src[src.index("SV_WORDS ="):src.index('if len(sys.argv) > 2 and sys.argv[1] == "--verdicts":')], ns)
    return ns["script_verdicts"](out.split("\n"))
def score2(base, mut):
    if mut["fail"] and not base["fail"]: return "CAUGHT"
    b = sv_lines(base["out"]); m = sv_lines(mut["out"]); labels = {x.split(" :: ")[0] for x in b}
    if [x for x in b] != [x for x in m if x.split(" :: ")[0] in labels] or len([x for x in m if x.split(" :: ")[0] in labels]) != len(b): return "CAUGHT-BY-COMPARE"
    return "VISIBLE" if mut["out"] != base["out"] else "SILENT"
OUT2 = os.path.join(ROOT, "records", "mutants-v0p45.json")
def build_second():
    first = {r["script"]: r.get("line") for r in json.load(open(OUT))["rows"]}
    work = tempfile.mkdtemp(prefix="mut45_"); dst = os.path.join(work, "analytical-cubit")
    shutil.copytree(ROOT, dst, ignore=shutil.ignore_patterns("__pycache__", ".lake")); os.symlink(os.path.join(REPO, ".git"), os.path.join(work, ".git"))
    rows = []
    for s in sorted(first):
        path = os.path.join(dst, "scripts", s); src = open(path).read(); lines = gate_lines(s, os.path.join(dst, "scripts", "check.sh"))
        site = second_site(src, first[s]); r = dict(script=s, first_line=first[s], gate_lines=[re.match(r'echo "(\S+)', l).group(1) if re.match(r'echo "(\S+)', l) else "?" for l in lines])
        if site is None: r.update(outcome="NO SITE"); rows.append(r); print(s, "NO SITE", flush=True); continue
        mt = mutate(src, site)
        if mt is None: r.update(outcome="NO SITE", why="operator not found in the span"); rows.append(r); print(s, "NO SITE (span)", flush=True); continue
        base = run_lines(dst, lines); open(path, "w").write(mt); mut = run_lines(dst, lines); open(path, "w").write(src)
        r.update(line=site[0], op=SYM[site[4]] + " → " + SYM[FLIP[site[4]]], code=src.split("\n")[site[0] - 1].strip()[:120],
                 outcome_lines_only=score(base, mut), outcome=score2(base, mut), base_s=round(base["s"], 1), mut_s=round(mut["s"], 1))
        rows.append(r); print(s, r["outcome"], "(lines alone:", r["outcome_lines_only"] + ")", r["line"], r["op"], flush=True)
        json.dump(dict(rule="second fault: last comparison before the last print, not fault 1's line", rows=rows), open(OUT2, "w"), indent=1)
    shutil.rmtree(work, ignore_errors=True)
# ---- v0+46: the same 13 second faults, found again by their exact comparison text after this turn's fixes moved them; reach traced in the base run ----
OUT3 = os.path.join(ROOT, "records", "mutants-v0p46.json"); V45 = "1fd074a"
TRACER = """import os, sys, atexit
_f, _l, _o = os.environ.get("MUT_TRACE_SCRIPT"), int(os.environ.get("MUT_TRACE_LINE", "0")), os.environ.get("MUT_TRACE_OUT")
if _f and _o:
    _hit = [0]
    def _local(frame, event, arg):
        if event == "line" and frame.f_lineno == _l: _hit[0] += 1
        return _local
    def _glob(frame, event, arg):
        return _local if frame.f_code.co_filename.endswith("/" + _f) else None
    sys.settrace(_glob)
    import threading; threading.settrace(_glob)
    atexit.register(lambda: open(_o, "a").write(f"{_hit[0]}\\n"))
"""
def seg_of(src, site):
    L = src.split("\n")[site[0] - 1]; return L[chars(L, site[1]):chars(L, site[3])]
def refind(old_src, row, new_src):
    """the v0+45 site (its line and operator in the v0+45 source), found in the new source by identical comparison text and operator"""
    # v0+46 amendment (after the first pass found 2 matches on some lines): v0+45's second_site took the LAST comparison on its line, so that one
    # is the site; and where the same text occurs several times, the site keeps its position among the identical texts, which must number the same
    op = row["op"].split(" → ")[0]
    old = [c for c in all_compares(old_src) if c[0] == row["line"] and SYM[c[4]] == op]
    if not old: return None, "no match in the v0+45 source"
    site = old[-1]; text = seg_of(old_src, site)
    same_old = [c for c in all_compares(old_src) if seg_of(old_src, c) == text and c[4] == site[4]]
    same_new = [c for c in all_compares(new_src) if seg_of(new_src, c) == text and c[4] == site[4]]
    if len(same_new) != len(same_old): return None, f"{len(same_old)} copies of {text!r} in the v0+45 source, {len(same_new)} now"
    return same_new[same_old.index(site)], text
def build_refix():
    only = [a for a in sys.argv[2:] if a.endswith(".py")]
    R = [r for r in json.load(open(OUT2))["rows"] if not only or r["script"] in only]
    keep = [r for r in json.load(open(OUT3))["rows"] if r["script"] not in only] if only and os.path.exists(OUT3) else []
    work = tempfile.mkdtemp(prefix="mut46_"); dst = os.path.join(work, "analytical-cubit")
    shutil.copytree(ROOT, dst, ignore=shutil.ignore_patterns("__pycache__", ".lake")); os.symlink(os.path.join(REPO, ".git"), os.path.join(work, ".git"))
    tdir = os.path.join(work, "tracer"); os.makedirs(tdir); open(os.path.join(tdir, "sitecustomize.py"), "w").write(TRACER)
    rows = []
    for r0 in R:
        s = r0["script"]; r = dict(script=s, v45_line=r0.get("line"), v45_outcome=r0["outcome"], v45_reach=r0.get("reach"))
        if not r0.get("line"): r.update(outcome="NO SITE"); rows.append(r); print(s, "NO SITE", flush=True); continue
        old_src = subprocess.run(["git", "show", f"{V45}:analytical-cubit/scripts/{s}"], cwd=ROOT, capture_output=True, text=True).stdout
        path = os.path.join(dst, "scripts", s); src = open(path).read(); site, text = refind(old_src, r0, src)
        if site is None: r.update(outcome="NO SITE", why=text); rows.append(r); print(s, "NO SITE:", text, flush=True); continue
        lines = gate_lines(s, os.path.join(dst, "scripts", "check.sh")); tf = os.path.join(work, "hits.txt")
        if os.path.exists(tf): os.remove(tf)
        ENV.update(MUT_TRACE_SCRIPT=s, MUT_TRACE_LINE=str(site[0]), MUT_TRACE_OUT=tf, PYTHONPATH=tdir)
        base = run_lines(dst, lines)
        for k in ("MUT_TRACE_SCRIPT", "MUT_TRACE_LINE", "MUT_TRACE_OUT", "PYTHONPATH"): ENV.pop(k, None)
        hits = sum(int(x) for x in open(tf).read().split()) if os.path.exists(tf) else 0
        open(path, "w").write(mutate(src, site)); mut = run_lines(dst, lines); open(path, "w").write(src)
        r.update(line=site[0], op=r0["op"], compare=text, gate_lines=[re.match(r'echo "(\S+)', l).group(1) for l in lines if re.match(r'echo "(\S+)', l)],
                 reach_hits=hits, reach="REACHED" if hits else "UNREACHED", base_fail=base["fail"], outcome=score(base, mut), base_s=round(base["s"], 1), mut_s=round(mut["s"], 1))
        rows.append(r); print(s, r["outcome"], r["reach"], hits, "line", r["line"], flush=True)
        json.dump(dict(rule="the v0+45 second faults, refound by exact comparison text and operator in the v0+46 source (the last on its v0+45 line; same position among identical texts); reach counted in the unmutated base run", rows=sorted(keep + rows, key=lambda x: x["script"])), open(OUT3, "w"), indent=1)
    shutil.rmtree(work, ignore_errors=True)
# ---- v0+47: (a) a third fault per script in its exit path, scored against the v0+46 gate (no wrapper) and the v0+47 gate;
#              (b) every comparison operator in one file, negated one at a time: a mutation score for that file ----
OUT4 = os.path.join(ROOT, "records", "mutants-v0p47-exit.json"); OUT5 = os.path.join(ROOT, "records", "mutants-v0p47-full.json"); V46 = "03effab"
def absoff(src, ln, bcol):
    L = src.split("\n"); return sum(len(x) + 1 for x in L[:ln - 1]) + chars(L[ln - 1], bcol)
def exit_site(src):
    """the LAST sys.exit(…) call in source order (rule fixed in calls-v0p47.md)"""
    calls = [n for n in ast.walk(ast.parse(src)) if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr == "exit"
             and isinstance(n.func.value, ast.Name) and n.func.value.id == "sys"]
    return max(calls, key=lambda n: (n.lineno, n.col_offset)) if calls else None
def exit_mutate(src, n):
    if not n.args: a = absoff(src, n.end_lineno, n.end_col_offset) - 1; return src[:a] + "1" + src[a:], "sys.exit() → sys.exit(1)"
    e = n.args[0]; a, b = absoff(src, e.lineno, e.col_offset), absoff(src, e.end_lineno, e.end_col_offset)
    return src[:a] + "int(not (" + src[a:b] + "))" + src[b:], f"sys.exit(E) → sys.exit(int(not (E))), E = {src[a:b][:60]}"
NEG = {ast.Eq: "!=", ast.NotEq: "==", ast.Lt: ">=", ast.GtE: "<", ast.LtE: ">", ast.Gt: "<=", ast.In: "not in", ast.NotIn: "in", ast.Is: "is not", ast.IsNot: "is"}
OPS = {ast.Eq: r"==", ast.NotEq: r"!=", ast.Lt: r"<(?!=)", ast.GtE: r">=", ast.LtE: r"<=", ast.Gt: r">(?!=)", ast.In: r"\bin\b", ast.NotIn: r"\bnot\s+in\b", ast.Is: r"\bis\b(?!\s+not)", ast.IsNot: r"\bis\s+not\b"}
def op_mutants(src):
    """every comparison operator occurrence (chains give one per operator), as (start, end, old text, new text, line)"""
    out = []
    for n in ast.walk(ast.parse(src)):
        if not isinstance(n, ast.Compare): continue
        prev = n.left
        for op, nxt in zip(n.ops, n.comparators):
            a, b = absoff(src, prev.end_lineno, prev.end_col_offset), absoff(src, nxt.lineno, nxt.col_offset); gap = src[a:b]
            m = re.search(OPS[type(op)], gap)
            if m: out.append((a + m.start(), a + m.end(), m.group(0), NEG[type(op)], prev.end_lineno))
            prev = nxt
    return sorted(out)
def workdir(tag):
    work = tempfile.mkdtemp(prefix=tag); dst = os.path.join(work, "analytical-cubit")
    shutil.copytree(ROOT, dst, ignore=shutil.ignore_patterns("__pycache__", ".lake")); os.symlink(os.path.join(REPO, ".git"), os.path.join(work, ".git"))
    tdir = os.path.join(work, "tracer"); os.makedirs(tdir); open(os.path.join(tdir, "sitecustomize.py"), "w").write(TRACER); return work, dst, tdir
def traced(dst, tdir, lines, s, line, tf):
    if os.path.exists(tf): os.remove(tf)
    ENV.update(MUT_TRACE_SCRIPT=s, MUT_TRACE_LINE=str(line), MUT_TRACE_OUT=tf, PYTHONPATH=tdir); base = run_lines(dst, lines)
    for k in ("MUT_TRACE_SCRIPT", "MUT_TRACE_LINE", "MUT_TRACE_OUT", "PYTHONPATH"): ENV.pop(k, None)
    return base, (sum(int(x) for x in open(tf).read().split()) if os.path.exists(tf) else 0)
def build_exit():
    scripts = [r["script"] for r in json.load(open(OUT2))["rows"]]
    only = [a for a in sys.argv[2:] if a.endswith(".py")]; scripts = only or scripts
    keep = [r for r in json.load(open(OUT4))["rows"] if r["script"] not in scripts] if only and os.path.exists(OUT4) else []
    work, dst, tdir = workdir("mut47e_"); old_check = os.path.join(work, "check_v46.sh")
    open(old_check, "w").write(subprocess.run(["git", "show", f"{V46}:analytical-cubit/scripts/check.sh"], cwd=ROOT, capture_output=True, text=True).stdout)
    rows = []
    for s in scripts:
        path = os.path.join(dst, "scripts", s); src = open(path).read(); n = exit_site(src); r = dict(script=s)
        if n is None: r.update(outcome_old="NO SITE", outcome_new="NO SITE"); rows.append(r); print(s, "NO SITE", flush=True); continue
        mt, desc = exit_mutate(src, n); r.update(line=n.lineno, mutation=desc)
        for tag, chk in (("old", old_check), ("new", os.path.join(dst, "scripts", "check.sh"))):
            lines = gate_lines(s, chk); base, hits = traced(dst, tdir, lines, s, n.lineno, os.path.join(work, "hits.txt"))
            open(path, "w").write(mt); mut = run_lines(dst, lines); open(path, "w").write(src)
            r.update({f"outcome_{tag}": score(base, mut), f"base_fail_{tag}": base["fail"], f"hits_{tag}": hits, f"s_{tag}": round(base["s"] + mut["s"], 1),
                      f"exit_line_{tag}": [l for l in mut["out"].split("\n") if l.strip().startswith("EXIT ")][:1]})
        r["gate_lines"] = [re.match(r'echo "(\S+)', l).group(1) for l in gate_lines(s, os.path.join(dst, "scripts", "check.sh")) if re.match(r'echo "(\S+)', l)]
        rows.append(r); print(s, "old", r["outcome_old"], "new", r["outcome_new"], "hits", r["hits_new"], "line", n.lineno, flush=True)
        json.dump(dict(rule="third fault: the LAST sys.exit(…) in source; E → int(not (E)); scored against the v0+46 gate (no wrapper) and the v0+47 gate", rows=sorted(keep + rows, key=lambda x: x["script"])), open(OUT4, "w"), indent=1)
    shutil.rmtree(work, ignore_errors=True)
OUT6 = os.path.join(ROOT, "records", "mutants-v0p47-exits.json")
TRACER_N = """import os, sys, atexit
_f, _ls, _o = os.environ.get("MUT_TRACE_SCRIPT"), {int(x) for x in os.environ.get("MUT_TRACE_LINES", "").split(",") if x}, os.environ.get("MUT_TRACE_OUT")
if _f and _o:
    _hit = {}
    def _local(frame, event, arg):
        if event == "line" and frame.f_lineno in _ls: _hit[frame.f_lineno] = _hit.get(frame.f_lineno, 0) + 1
        return _local
    def _glob(frame, event, arg):
        return _local if frame.f_code.co_filename.endswith("/" + _f) else None
    sys.settrace(_glob)
    import threading; threading.settrace(_glob)
    atexit.register(lambda: open(_o, "a").write(" ".join(f"{k}:{v}" for k, v in _hit.items()) + "\\n"))
"""
def build_exits():
    """v0+47, declared AFTER the last-sys.exit run showed most of its sites unreached (calls-v0p47.md says so): every sys.exit call the
    gate's own lines reach, flipped one at a time (E → int(not (E))), scored against the v0+47 gate only"""
    scripts = [r["script"] for r in json.load(open(OUT2))["rows"]]
    work, dst, tdir = workdir("mut47x_"); open(os.path.join(tdir, "sitecustomize.py"), "w").write(TRACER_N); rows = []
    for s in scripts:
        path = os.path.join(dst, "scripts", s); src = open(path).read(); lines = gate_lines(s, os.path.join(dst, "scripts", "check.sh"))
        calls = sorted([n for n in ast.walk(ast.parse(src)) if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr == "exit"
                        and isinstance(n.func.value, ast.Name) and n.func.value.id == "sys"], key=lambda n: (n.lineno, n.col_offset))
        tf = os.path.join(work, "hits.txt")
        if os.path.exists(tf): os.remove(tf)
        ENV.update(MUT_TRACE_SCRIPT=s, MUT_TRACE_LINES=",".join(str(n.lineno) for n in calls), MUT_TRACE_OUT=tf, PYTHONPATH=tdir); base = run_lines(dst, lines)
        for k in ("MUT_TRACE_SCRIPT", "MUT_TRACE_LINES", "MUT_TRACE_OUT", "PYTHONPATH"): ENV.pop(k, None)
        hits = {}
        for tok in (open(tf).read().split() if os.path.exists(tf) else []): k, v = tok.split(":"); hits[int(k)] = hits.get(int(k), 0) + int(v)
        for n in calls:
            r = dict(script=s, line=n.lineno, hits=hits.get(n.lineno, 0))
            if not r["hits"]: r["outcome"] = "UNREACHED"; rows.append(r); continue
            mt, desc = exit_mutate(src, n); open(path, "w").write(mt); mut = run_lines(dst, lines); open(path, "w").write(src)
            r.update(mutation=desc, outcome=score(base, mut), base_fail=base["fail"], exit_line=[l.strip() for l in mut["out"].split("\n") if l.strip().startswith("EXIT ")][:1])
            rows.append(r); print(s, n.lineno, r["hits"], r["outcome"], flush=True)
        print(s, "exits", len(calls), "reached", sum(1 for r in rows if r["script"] == s and r["hits"]), flush=True)
        json.dump(dict(rule="every sys.exit call reached by the script's own gate lines (traced), E → int(not (E)), v0+47 gate; declared after the last-sys.exit run", rows=rows), open(OUT6, "w"), indent=1)
    shutil.rmtree(work, ignore_errors=True)
# ---- v0+48: (a) the argument-swap fault in each pooled script, v0+47 gate vs v0+48 gate; (b) arithmetic, constant and logic mutants ----
OUT7 = os.path.join(ROOT, "records", "mutants-v0p48-swap.json"); OUT8 = os.path.join(ROOT, "records", "mutants-v0p48-kinds.json"); V47 = "a891c8f"
SWAP = ["scripts/drift_screen.py", "tests/ladder_v0p35.py", "scripts/kernel_spreads.py", "scripts/kernel_variants.py", "scripts/ldx_sweep.py", "scripts/norms.py",
        "scripts/kappa_sweep.py", "scripts/jump_sim.py", "scripts/sign_modes.py", "scripts/mode_policy.py", "scripts/blind_sweep.py", "scripts/mutate_gate.py",
        "scripts/known_bad_steps.py", "scripts/superseded.py", "scripts/variant_verdict.py"]   # the 13 unpinned pairs, then the 2 pinned controls
def lines_for(rel, check):
    return [l for l in open(check).read().split("\n") if rel in l and "|| fail=1" in l]
def swap_site(src):
    """the first comparison (source order) that is an if statement's whole test and has a string constant equal to "--self-test" (calls-v0p48.md, amended twice before the swap run)"""
    for a, b, o, nw, ln in op_mutants(src):
        n = [i.test for i in ast.walk(ast.parse(src)) if isinstance(i, ast.If) and isinstance(i.test, ast.Compare) and absoff(src, i.test.lineno, i.test.col_offset) <= a < absoff(src, i.test.end_lineno, i.test.end_col_offset)]
        if n and any(isinstance(y, ast.Constant) and y.value == "--self-test" for y in ast.walk(n[0])): return a, b, o, nw, ln   # amended twice before the swap run: an if's own test, with a real "--self-test" constant
    return None
def build_swap():
    only = [a for a in sys.argv[2:] if a.endswith(".py")]; todo = [r for r in SWAP if not only or r in only]
    keep = [r for r in json.load(open(OUT7))["rows"] if r["script"] not in todo] if only and os.path.exists(OUT7) else []
    work, dst, tdir = workdir("mut48s_"); old_check = os.path.join(work, "check_v47.sh"); rows = []
    open(old_check, "w").write(subprocess.run(["git", "show", f"{V47}:analytical-cubit/scripts/check.sh"], cwd=ROOT, capture_output=True, text=True).stdout)
    for rel in todo:
        path = os.path.join(dst, rel); src = open(path).read(); st = swap_site(src); r = dict(script=rel)
        if st is None: r["outcome_old"] = r["outcome_new"] = "NO SITE"; rows.append(r); print(rel, "NO SITE", flush=True); continue
        a, b, o, nw, ln = st; mt = src[:a] + nw + src[b:]; r.update(line=ln, op=f"{o} → {nw}", code=src.split("\n")[ln - 1].strip()[:100])
        for tag, chk in (("old", old_check), ("new", os.path.join(dst, "scripts", "check.sh"))):
            lines = lines_for(rel, chk); base = run_lines(dst, lines); open(path, "w").write(mt); mut = run_lines(dst, lines); open(path, "w").write(src)
            r.update({f"outcome_{tag}": score(base, mut), f"base_fail_{tag}": base["fail"], f"s_{tag}": round(base["s"] + mut["s"], 1),
                      f"lines_{tag}": [re.match(r'echo "(\S+)', l).group(1) for l in lines if re.match(r'echo "(\S+)', l)]})
        rows.append(r); print(rel, "old", r["outcome_old"], "new", r["outcome_new"], flush=True)
        json.dump(dict(rule="argument swap: the first comparison that is an if statement's whole test with a string constant \"--self-test\", negated; v0+47 gate vs v0+48 gate (split + stpin)", rows=sorted(keep + rows, key=lambda x: SWAP.index(x["script"]))), open(OUT7, "w"), indent=1)
    shutil.rmtree(work, ignore_errors=True)
ARITH = {ast.Add: (r"\+", "-"), ast.Sub: (r"(?<![eE])-", "+"), ast.Mult: (r"(?<!\*)\*(?!\*)", "/"), ast.Div: (r"(?<!/)/(?!/)", "*")}
def kind_mutants(src):
    """(start, end, new text, kind, line, description): arithmetic + ↔ -, * ↔ /; int constants c → c±1 (bools and floats excluded); and ↔ or; drop not"""
    out = []; T = ast.parse(src); seg = lambda n: (absoff(src, n.lineno, n.col_offset), absoff(src, n.end_lineno, n.end_col_offset))
    for n in ast.walk(T):
        if isinstance(n, ast.BinOp) and type(n.op) in ARITH:
            a, b = seg(n.left)[1], seg(n.right)[0]; m = re.search(ARITH[type(n.op)][0], src[a:b])
            if m: out.append((a + m.start(), a + m.end(), ARITH[type(n.op)][1], "arithmetic", n.lineno, f"{m.group(0)} → {ARITH[type(n.op)][1]}", seg(n)))
        elif isinstance(n, ast.Constant) and type(n.value) is int:
            a, b = seg(n)
            for d in (1, -1): out.append((a, b, str(n.value + d), "constant", n.lineno, f"{src[a:b]} → {n.value + d}", (a, b)))
        elif isinstance(n, ast.BoolOp):
            w, nw = ("and", "or") if isinstance(n.op, ast.And) else ("or", "and"); edits = []
            for x, y in zip(n.values, n.values[1:]):
                a, b = seg(x)[1], seg(y)[0]; m = re.search(r"\b" + w + r"\b", src[a:b])
                if m: edits.append((a + m.start(), a + m.end()))
            if edits: out.append((edits, None, nw, "logic", n.lineno, f"{w} → {nw} ({len(edits)} ×)", seg(n)))
        elif isinstance(n, ast.UnaryOp) and isinstance(n.op, ast.Not):
            a, b = seg(n); c, d = seg(n.operand); out.append((a, b, "(" + src[c:d] + ")", "logic", n.lineno, "drop not", (a, b)))
    return sorted(out, key=lambda x: (x[4], str(x[0])))
def apply_kind(src, m):
    a, b, nw = m[0], m[1], m[2]
    if isinstance(a, list):
        for s, e in sorted(a, reverse=True): src = src[:s] + nw + src[e:]
        return src
    return src[:a] + nw + src[b:]
def build_kinds(s):
    work, dst, tdir = workdir("mut48k_"); path = os.path.join(dst, "scripts", s); src = open(path).read(); lines = gate_lines(s, os.path.join(dst, "scripts", "check.sh"))
    base = run_lines(dst, lines); rows = []
    for m in kind_mutants(src):
        mt = apply_kind(src, m)
        try: ast.parse(mt)
        except SyntaxError: rows.append(dict(kind=m[3], line=m[4], change=m[5], outcome="NOT VALID")); continue
        open(path, "w").write(mt); mut = run_lines(dst, lines); open(path, "w").write(src)
        rows.append(dict(kind=m[3], line=m[4], change=m[5], code=src.split("\n")[m[4] - 1].strip()[:140], outcome=score(base, mut))); print(s, m[3], m[4], m[5], rows[-1]["outcome"], flush=True)
    rec = json.load(open(OUT8)) if os.path.exists(OUT8) else dict(rule="arithmetic (+ ↔ -, * ↔ /), int constants c → c±1 (bools and floats excluded), logic (and ↔ or per node, drop not); killed = the script's gate lines fail", scripts={})
    nf = sum(1 for n in ast.walk(ast.parse(src)) if isinstance(n, ast.Constant) and type(n.value) is float)
    rec["scripts"][s] = dict(gate_lines=[re.match(r'echo "(\S+)', l).group(1) for l in lines if re.match(r'echo "(\S+)', l)], base_fail=base["fail"], floats_skipped=nf, first_run=rows)
    json.dump(rec, open(OUT8, "w"), indent=1); shutil.rmtree(work, ignore_errors=True)
# ---- v0+49: four kinds incl. floats, marked automatically: T (self-test block), N (never run by the gate lines), code (the rest) ----
OUT9 = os.path.join(ROOT, "records", "mutants-v0p49-kinds.json")
TRACER_COV = """import os, sys, atexit
_f, _o = os.environ.get("MUT_TRACE_SCRIPT"), os.environ.get("MUT_TRACE_OUT")
if _f and _o:
    _seen = set()
    def _local(frame, event, arg):
        if event == "line": _seen.add(frame.f_lineno)
        return _local
    def _glob(frame, event, arg):
        return _local if frame.f_code.co_filename.endswith("/" + _f) else None
    sys.settrace(_glob)
    import threading; threading.settrace(_glob)
    atexit.register(lambda: open(_o, "a").write(" ".join(map(str, sorted(_seen))) + "\\n"))
"""
def float_mutants(src):
    """every float literal c: c*10, c/10, nextafter up, nextafter down (a mutant equal to c is skipped)"""
    import math; out = []
    for n in ast.walk(ast.parse(src)):
        if isinstance(n, ast.Constant) and type(n.value) is float:
            a, b = absoff(src, n.lineno, n.col_offset), absoff(src, n.end_lineno, n.end_col_offset); c = n.value
            for tag, v in (("×10", c * 10), ("/10", c / 10), ("next up", math.nextafter(c, math.inf)), ("next down", math.nextafter(c, -math.inf))):
                if v != c: out.append((a, b, repr(v), "float", n.lineno, f"{src[a:b]} → {repr(v)} ({tag})", (a, b)))
    return out
def self_test_range(src):
    """the body of the if whose whole test is a comparison with the constant "--self-test" (the swap rule's test)"""
    for i in ast.walk(ast.parse(src)):
        if isinstance(i, ast.If) and isinstance(i.test, ast.Compare) and any(isinstance(y, ast.Constant) and y.value == "--self-test" for y in ast.walk(i.test)):
            return i.body[0].lineno, i.body[-1].end_lineno
    return None
def stmt_span(src, line):
    """the innermost statement containing the line"""
    best = None
    for n in ast.walk(ast.parse(src)):
        if isinstance(n, ast.stmt) and n.lineno <= line <= n.end_lineno and (best is None or n.end_lineno - n.lineno < best[1] - best[0]): best = (n.lineno, n.end_lineno)
    return best or (line, line)
def build_kinds2(s, tag):
    work, dst, tdir = workdir("mut49k_"); open(os.path.join(tdir, "sitecustomize.py"), "w").write(TRACER_COV)
    path = os.path.join(dst, "scripts", s); src = open(path).read(); lines = gate_lines(s, os.path.join(dst, "scripts", "check.sh")); tf = os.path.join(work, "cov.txt")
    ENV.update(MUT_TRACE_SCRIPT=s, MUT_TRACE_OUT=tf, PYTHONPATH=tdir); base = run_lines(dst, lines)
    for k in ("MUT_TRACE_SCRIPT", "MUT_TRACE_OUT", "PYTHONPATH"): ENV.pop(k, None)
    cov = {int(x) for x in open(tf).read().split()} if os.path.exists(tf) else set(); st = self_test_range(src); rows = []
    for m in kind_mutants(src) + float_mutants(src):
        mt = apply_kind(src, m)
        try: ast.parse(mt)
        except SyntaxError: rows.append(dict(kind=m[3], line=m[4], change=m[5], outcome="NOT VALID", mark="-")); continue
        sp = stmt_span(src, m[4]); mark = "T" if st and st[0] <= m[4] <= st[1] else ("code" if any(l in cov for l in range(sp[0], sp[1] + 1)) else "N")
        open(path, "w").write(mt); mut = run_lines(dst, lines); open(path, "w").write(src)
        rows.append(dict(kind=m[3], line=m[4], change=m[5], code=src.split("\n")[m[4] - 1].strip()[:140], mark=mark, outcome=score(base, mut)))
    rec = json.load(open(OUT9)) if os.path.exists(OUT9) else dict(rule="arithmetic (+ ↔ -, * ↔ /), int constants c±1, logic (and ↔ or, drop not), floats (×10, /10, nextafter up and down); marks: T self-test block, N never run by the gate lines (traced), code otherwise", scripts={})
    e = rec["scripts"].setdefault(s, {}); e.update(gate_lines=[re.match(r'echo "(\S+)', l).group(1) for l in lines if re.match(r'echo "(\S+)', l)], base_fail=base["fail"], self_test=st, lines_run=len(cov))
    e[tag] = rows; json.dump(rec, open(OUT9, "w"), indent=1); shutil.rmtree(work, ignore_errors=True)
    c = lambda rr: f"{sum(r['outcome'] == 'CAUGHT' for r in rr)}/{len(rr)}"
    print(s, tag, "marks", dict(collections.Counter(r["mark"] for r in rows)), "· code:", {k: c([r for r in rows if r["kind"] == k and r["mark"] == "code"]) for k in ("arithmetic", "constant", "logic", "float")}, flush=True)
# ---- v0+50: marks by executed instruction (finer than branch coverage), re-applied to v0+49's rows without re-running any mutant ----
OUT10 = os.path.join(ROOT, "records", "mutants-v0p50-marks.json")
TRACER_INS = """import os, sys, atexit
_f, _o = os.environ.get("MUT_TRACE_SCRIPT"), os.environ.get("MUT_TRACE_OUT")
if _f and _o:
    _m = sys.monitoring; _T = 3; _hit = set()
    _m.use_tool_id(_T, "mutcov")
    def _ins(code, off):
        if not code.co_filename.endswith("/" + _f): return _m.DISABLE
        _hit.add((code, off)); return _m.DISABLE
    _m.register_callback(_T, _m.events.INSTRUCTION, _ins); _m.set_events(_T, _m.events.INSTRUCTION)
    def _dump():
        out = set()
        for code, off in _hit:
            pos = list(code.co_positions())[off // 2]
            if None not in pos: out.add(pos)
        open(_o, "a").write("\\n".join(" ".join(map(str, p)) for p in sorted(out)) + "\\n")
    atexit.register(_dump)
"""
def spans(src, positions):
    return {(absoff(src, a, c), absoff(src, b, d)) for a, b, c, d in positions}
def static_positions(src, path):
    def walk(co):
        yield co
        for c in co.co_consts:
            if hasattr(c, "co_code"): yield from walk(c)
    return {p for co in walk(compile(src, path, "exec")) for p in co.co_positions() if None not in p}
def ins_mark(node, static, executed):
    """reached iff an executed instruction lies inside the node; if the compiler emitted none inside it (folding), use the smallest instruction that contains it"""
    a, b = node; inside = [s for s in static if a <= s[0] and s[1] <= b and s[1] > s[0]]
    if inside: return "code" if any(s in executed for s in inside) else "N"
    cont = [s for s in static if s[0] <= a and b <= s[1]]
    if not cont: return None
    w = min(s[1] - s[0] for s in cont); return "code" if any(s in executed for s in cont if s[1] - s[0] == w) else "N"
def remark(s):
    work, dst, tdir = workdir("mut50m_"); open(os.path.join(tdir, "sitecustomize.py"), "w").write(TRACER_INS)
    path = os.path.join(dst, "scripts", s); src = open(path).read(); lines = gate_lines(s, os.path.join(dst, "scripts", "check.sh")); tf = os.path.join(work, "ins.txt")
    ENV.update(MUT_TRACE_SCRIPT=s, MUT_TRACE_OUT=tf, PYTHONPATH=tdir); base = run_lines(dst, lines)
    for k in ("MUT_TRACE_SCRIPT", "MUT_TRACE_OUT", "PYTHONPATH"): ENV.pop(k, None)
    executed = spans(src, {tuple(map(int, l.split())) for l in open(tf) if l.strip()}); static = spans(src, static_positions(src, path))
    rows = json.load(open(OUT9))["scripts"][s]["after_fix"]; muts = kind_mutants(src) + float_mutants(src)
    assert len(rows) == len(muts) and all(r["kind"] == m[3] and r["line"] == m[4] and r["change"] == m[5] for r, m in zip(rows, muts)), "v0+49 rows no longer match the source"
    out = []
    for r, m in zip(rows, muts):
        bm = r["mark"] if r["mark"] == "T" else (ins_mark(m[6], static, executed) or r["mark"])
        out.append(dict(kind=r["kind"], line=r["line"], change=r["change"], outcome=r["outcome"], line_mark=r["mark"], branch_mark=bm, v49_class=r.get("class")))
    rec = json.load(open(OUT10)) if os.path.exists(OUT10) else dict(rule="a mutant is reached iff an instruction executed by the script's gate lines (sys.monitoring INSTRUCTION, co_positions) lies inside the mutated expression; if the compiler emitted none inside it, the smallest instruction containing it decides; T marks kept", scripts={})
    rec["scripts"][s] = dict(base_fail=base["fail"], executed=len(executed), static=len(static), rows=out); json.dump(rec, open(OUT10, "w"), indent=1)
    shutil.rmtree(work, ignore_errors=True)
    moved = collections.Counter((r["line_mark"], r["branch_mark"]) for r in out); print(s, "line → branch marks", dict(moved), flush=True)
def build_full(s):
    work, dst, tdir = workdir("mut47f_"); path = os.path.join(dst, "scripts", s); src = open(path).read(); lines = gate_lines(s, os.path.join(dst, "scripts", "check.sh"))
    base = run_lines(dst, lines); rows = []
    for a, b, o, nw, ln in op_mutants(src):
        mt = src[:a] + nw + src[b:]; ast.parse(mt); open(path, "w").write(mt); mut = run_lines(dst, lines); open(path, "w").write(src)
        rows.append(dict(line=ln, col=a - absoff(src, ln, 0), op=f"{o} → {nw}", code=src.split("\n")[ln - 1].strip()[:140], outcome=score(base, mut)))
        print(s, ln, o, "→", nw, rows[-1]["outcome"], flush=True)
    rec = json.load(open(OUT5)) if os.path.exists(OUT5) else dict(rule="every comparison operator occurrence negated one at a time (chains: one per operator; argv and str operands included); killed = the script's gate lines fail", scripts={})
    rec["scripts"][s] = dict(gate_lines=[re.match(r'echo "(\S+)', l).group(1) for l in lines if re.match(r'echo "(\S+)', l)], base_fail=base["fail"], rows=rows)
    json.dump(rec, open(OUT5, "w"), indent=1); shutil.rmtree(work, ignore_errors=True)
# ---- v0+51: the four kinds on four more scripts, marked by executed instruction from the first run (no line marks) ----
OUT11 = os.path.join(ROOT, "records", "mutants-v0p51-kinds.json")
OUT12 = os.path.join(ROOT, "records", "mutants-v0p54-kinds.json")   # v0+54: machines (with its window code) and calls_order, same rule, a record of their own
OUT13 = os.path.join(ROOT, "records", "mutants-v0p55-kinds.json")   # v0+55: blind_sweep, jump_sim, sign_modes, ldx_sweep
OUT14 = os.path.join(ROOT, "records", "mutants-v0p56-kinds.json")   # v0+56: check_clean, kernel_spreads, kernel_variants, and a sample of known_bad_steps
OUT15 = os.path.join(ROOT, "records", "mutants-v0p57-kinds.json")   # v0+57: jump_sim and kappa_sweep with aimed inputs; check_clean after its six open gaps
OUT16 = os.path.join(ROOT, "records", "mutants-v0p58-kinds.json")   # v0+58: check_clean after its self-tests read their children's failure text
OUT17 = os.path.join(ROOT, "records", "mutants-v0p59-kinds.json")   # v0+59: check_clean after its self-tests count the rows each plant moved, and reach the missing half
OUT18 = os.path.join(ROOT, "records", "mutants-v0p60-kinds.json")   # v0+60: check_clean with a second planted case in every self-test mode
OUT19 = os.path.join(ROOT, "records", "mutants-v0p61-kinds.json")   # v0+61: check_clean with fixture 2's row checked against the log's table
OUT20 = os.path.join(ROOT, "records", "mutants-v0p62-kinds.json")   # v0+62: check_clean with rows checked on every child run
OUT21 = os.path.join(ROOT, "records", "mutants-v0p63-kinds.json")   # v0+63: check_clean with every child run reading every list
OUT22 = os.path.join(ROOT, "records", "mutants-v0p64-kinds.json")   # v0+64: check_clean whose class sweeps carry two synthetic classes
OUT23 = os.path.join(ROOT, "records", "mutants-v0p66-kinds.json")   # v0+66: check_clean whose class sweeps probe past the tolerance on purpose
OUT24 = os.path.join(ROOT, "records", "mutants-v0p67-kinds.json")   # v0+67: check_clean whose class sweeps also probe just outside the edge
OUT25 = os.path.join(ROOT, "records", "mutants-v0p68-kinds.json")   # v0+68: check_clean whose class sweeps stop at the first failing class; rows timed and hashed
OUT26 = os.path.join(ROOT, "records", "mutants-v0p69-kinds.json")   # v0+69: the same check_clean, its gate lines in the order records/gate-order-v0p69.json measured
V70 = "--v0p70" in sys.argv   # v0+70: two workers, each in its own copy of the folder
OUT27 = os.path.join(ROOT, "records", "mutants-v0p70-kinds.json")
V69 = "--v0p69" in sys.argv or V70
EARLY = "--v0p68" in sys.argv or V69   # v0+68: the early stop, and the per-row seconds and hash, from this record on
def ordered(lines):
    """v0+69: the gate lines in the measured order (records/gate-order-v0p69.json); every line kept, none added"""
    want = json.load(open(os.path.join(ROOT, "records", "gate-order-v0p69.json")))["order"]; lab = lambda l: re.match(r'echo "(\S+)', l).group(1)
    out = sorted(lines, key=lambda l: want.index(lab(l))); assert sorted(map(lab, out)) == sorted(want) and len(out) == len(lines); return out
KOUT = OUT27 if V70 else OUT26 if V69 else OUT25 if "--v0p68" in sys.argv else OUT24 if "--v0p67" in sys.argv else OUT23 if "--v0p66" in sys.argv else OUT22 if "--v0p64" in sys.argv else OUT21 if "--v0p63" in sys.argv else OUT20 if "--v0p62" in sys.argv else OUT19 if "--v0p61" in sys.argv else OUT18 if "--v0p60" in sys.argv else OUT17 if "--v0p59" in sys.argv else OUT16 if "--v0p58" in sys.argv else OUT15 if "--v0p57" in sys.argv else OUT14 if "--v0p56" in sys.argv else OUT13 if "--v0p55" in sys.argv else OUT12 if "--v0p54" in sys.argv else OUT11
SAMPLE = (int(sys.argv[sys.argv.index("--sample") + 1]), int(sys.argv[sys.argv.index("--sample") + 2])) if "--sample" in sys.argv else None   # v0+56: (n, seed): run only a seeded random n of the mutants; the rest are recorded as not run
def build_kinds3(s, tag):
    work, dst, tdir = workdir("mut51k_"); open(os.path.join(tdir, "sitecustomize.py"), "w").write(TRACER_INS)
    path = os.path.join(dst, "scripts", s); src = open(path).read(); lines = gate_lines(s, os.path.join(dst, "scripts", "check.sh")); tf = os.path.join(work, "ins.txt")
    if V69: lines = ordered(lines)
    ENV.update(MUT_TRACE_SCRIPT=s, MUT_TRACE_OUT=tf, PYTHONPATH=tdir); base = run_lines(dst, lines)
    if base["fail"]: print(f"{s}: the BASE run fails its own gate lines; nothing a mutant does can be measured against it. Fix the gate lines first (v0+58, graveyard 109)."); sys.exit(1)
    for k in ("MUT_TRACE_SCRIPT", "MUT_TRACE_OUT", "PYTHONPATH"): ENV.pop(k, None)
    executed = spans(src, {tuple(map(int, l.split())) for l in open(tf) if l.strip()}) if os.path.exists(tf) else set(); static = spans(src, static_positions(src, path))
    st = self_test_range(src); rows = []; allm = kind_mutants(src) + float_mutants(src); NL = LK.norm_lines(src)
    chosen = set(random.Random(SAMPLE[1]).sample(range(len(allm)), SAMPLE[0])) if SAMPLE else None
    pool = None; t_wall = time.time()
    if V70:   # v0+70: a second copy; each worker writes its mutant into its own copy only, and puts the source back before taking the next
        import queue, concurrent.futures as CF
        work2, dst2, _ = workdir("mut70b_"); pool = queue.Queue(); pool.put(dst); pool.put(dst2); jobs = {}
        def one(mt):
            d = pool.get(); pth = os.path.join(d, "scripts", s)
            try:
                open(pth, "w").write(mt); r = run_lines(d, lines, early=EARLY); open(pth, "w").write(src); assert open(pth).read() == src, "a copy kept its mutant"; return r
            finally: pool.put(d)
        ex = CF.ThreadPoolExecutor(max_workers=2)
        for idx, m in enumerate(allm):
            mt = apply_kind(src, m)
            try: ast.parse(mt)
            except SyntaxError: continue
            jobs[idx] = ex.submit(one, mt)
    for idx, m in enumerate(allm):
        mt = apply_kind(src, m)
        try: ast.parse(mt)
        except SyntaxError: rows.append(dict(kind=m[3], line=m[4], change=m[5], outcome="NOT VALID", mark="-")); continue
        mark = "T" if st and st[0] <= m[4] <= st[1] else (ins_mark(m[6], static, executed) or "N")
        if chosen is not None and idx not in chosen: rows.append(dict(kind=m[3], line=m[4], change=m[5], code=src.split("\n")[m[4] - 1].strip()[:140], mark=mark, outcome="NOT RUN (sample)")); continue
        if pool is not None: mut = jobs[idx].result()
        else: open(path, "w").write(mt); mut = run_lines(dst, lines, early=EARLY); open(path, "w").write(src)
        row = dict(kind=m[3], line=m[4], change=m[5], code=src.split("\n")[m[4] - 1].strip()[:140], mark=mark, outcome=score(base, mut))
        if EARLY: row.update(s=round(mut["s"], 3), line_sha=hashlib.sha256(src.split("\n")[m[4] - 1].strip().encode()).hexdigest())   # v0+68: its own seconds, and its whole line's hash
        if V69: row.update(line_nsha=LK.nsha(NL.get(m[4], "")), by=mut["by"])   # v0+69: the normalized line's hash, and the gate line that caught it
        rows.append(row)
    rec = json.load(open(KOUT)) if os.path.exists(KOUT) else dict(rule="the four kinds of v0+49 (arithmetic, int constants, logic, floats); marks from the first run by executed instruction (v0+50's rule): T self-test block, N no executed instruction inside the mutated expression, code otherwise", scripts={})
    e = rec["scripts"].setdefault(s, {}); e.update(sample_meta=dict(n=SAMPLE[0], seed=SAMPLE[1], of=len(allm))) if SAMPLE else None; e.update(gate_lines=[re.match(r'echo "(\S+)', l).group(1) for l in lines if re.match(r'echo "(\S+)', l)], base_fail=base["fail"], self_test=st, executed=len(executed), static=len(static))   # v0+56: sample_meta was e["sample"], the key the sample's own rows use, which overwrote it. (This comment first sat mid-line and commented out this update for three runs: tombstone 104.)
    e[tag] = rows
    if V70: e.update(workers=2, wall=round(time.time() - t_wall, 1)); shutil.rmtree(work2, ignore_errors=True)   # v0+70: the mutant runs' wall time, both workers
    json.dump(rec, open(KOUT, "w"), indent=1); shutil.rmtree(work, ignore_errors=True)
    c = lambda rr: f"{sum(r['outcome'] == 'CAUGHT' for r in rr)}/{len(rr)}"
    print(s, tag, f"executed {len(executed)}/{len(static)}", "marks", dict(collections.Counter(r["mark"] for r in rows)), "· code:", {k: c([r for r in rows if r["kind"] == k and r["mark"] == "code"]) for k in ("arithmetic", "constant", "logic", "float")}, flush=True)
def check51(s, r):
    """which measured reason (scripts/equiv_check.py) backs a v0+51 survivor; None = a real gap"""
    L, c = r["line"], r["change"]
    if s == "kappa_sweep.py":
        if L == 16: return "E11" if "2e-6" in c else "E10"
        return {20: "E10", 18: "E11", 29: "E11", 24: "E12", 46: "E13", 48: "E13"}.get(L)
    if s == "mode_policy.py": return {11: "E14", 50: "E13"}.get(L) if not (L == 11 and "1000" in c) else None
    if s == "machines.py": return {14: "E15", 28: "E16", 32: "E17"}.get(L)
    return None
def check54(s, r):
    """which measured reason (scripts/equiv_check.py) backs a v0+54 survivor; None = a real gap"""
    L, k = r["line"], r["kind"]
    if s == "machines.py": return {14: "E15", 33: "E16", 37: "E17", 40: "E20", 47: "E18"}.get(L)
    if s == "calls_order.py":
        if L in (52, 100): return "E18" if k == "logic" else "E19"
        return {32: "E21", 51: "E20", 54: "E19", 126: "E21"}.get(L)
    return None
def check55(s, r):
    """which measured reason (scripts/equiv_check.py) backs a v0+55 survivor; None = a real gap"""
    L = r["line"]
    return {"blind_sweep.py": {18: "E22", 20: "E22", 21: "E22", 29: "E22"},
            "jump_sim.py": {21: "E24", 22: "E24", 31: "E24", 67: "E24", 68: "E24", 36: "E23", 44: "E23"},
            "sign_modes.py": {11: "E14", 16: "E24", 57: "E24", 26: "E23", 31: "E23"},
            "ldx_sweep.py": {19: "E25", 20: "E25", 24: "E23", 34: "E23"}}.get(s, {}).get(L)
def check56(s, r):
    """which measured reason backs a v0+56 survivor; None = an open gap (check_clean's are named in records/open-gaps-v0p56.json)"""
    L = r["line"]
    if s == "kernel_spreads.py": return {15: "E26", 20: "E26", 30: "E26", 40: "E26"}.get(L)
    if s == "kernel_variants.py": return {11: "E14", 19: "E26", 26: "E26", 33: "E26"}.get(L)
    if s == "check_clean.py": return cc_class(r)
    return None
_CC = {}
def surv_index(rows, r):
    """v0+58: r's position among the record's code-under-test survivors, the order the CI replay and the fixture measurement write their rows in"""
    sv = [x for x in rows if x.get("mark") == "code" and x["outcome"] != "CAUGHT"]
    return next((i for i, x in enumerate(sv) if x is r), None)
def cc_class(r, net_file="ci-net-v0p56.json", key="caught_by", rows=None):
    """check_clean's survivors of the gate: caught by CI's own commands (records/ci-net-v0p56.json), or one of five classes read off the source
    and the callers (check.sh and the workflow), or None"""
    if _CC.get("file") != (net_file, key):
        _CC.clear(); _CC["file"] = (net_file, key)
        net = json.load(open(os.path.join(ROOT, "records", net_file))); _CC["net"] = {(x["line"], x["change"], i): x[key] for i, x in enumerate(net["rows"])}
        _CC["rows"] = net["rows"]; _CC["src"] = open(os.path.join(ROOT, "scripts", "check_clean.py")).read().split("\n")
        callers = open(os.path.join(ROOT, "scripts", "check.sh")).read() + open(os.path.join(ROOT, "..", ".github", "workflows", "analytical-cubit-gate.yml")).read()
        _CC["calls"] = re.findall(r"check_clean\.py (--[a-z0-9-]+)([^\n;|)]*)", callers)
    src = _CC["src"]; L = r["line"]; line = src[L - 1]
    i = surv_index(rows, r) if rows is not None else None   # v0+58: by position when the rows are given; two mutants can share line, change and kind
    hit = [_CC["rows"][i]] if i is not None and i < len(_CC["rows"]) and (_CC["rows"][i]["line"], _CC["rows"][i]["change"]) == (L, r["change"]) else \
          [x for x in _CC["rows"] if x["line"] == L and x["change"] == r["change"] and x["kind"] == r["kind"]]
    if hit and all(x[key] for x in hit): return "CI"
    mode = None
    for k in range(L - 1, -1, -1):
        t = src[k]
        if t.startswith("def ") or t.startswith("rc = check()"): break
        m = re.match(r'if len\(sys\.argv\) > \d and sys\.argv\[1\] == "(--[a-z0-9-]+)"', t)
        if m: mode = m.group(1); break
    used = {f for f, _ in _CC["calls"]}; header = mode is not None and re.match(r"if len\(sys\.argv\)", line)
    if "sys.argv[2:3]" in line and r["change"] == "3 → 4": return "EQ-slice"            # [2:3] and [2:4] are empty together
    if mode and mode not in used: return "R1-no-caller"
    if header and r["change"] == "2 → 1" and all(a.strip() for f, a in _CC["calls"] if f == mode): return "R2-path-always-given"
    if mode and "self-test" in mode and not header: return "R5-fixture"
    if "print(" in line and ("FAIL" in line or line.strip().startswith("[print(")): return "R3-failure-text"
    prec = json.load(open(os.path.join(ROOT, "records", "precision.json")))
    if line.startswith("RTOL = ") and "rules" in prec: return "R6-precision-file"                                   # RTOL is the fallback when precision.json is missing
    if 'PREC.get("zero", 0)' in line and r["kind"] == "constant" and "zero" in prec: return "R6-precision-file"    # the default is never taken: the file declares zero
    return None
def check57(s, r, rows=None):
    """v0+57: what backs a survivor of jump_sim, kappa_sweep or check_clean after this turn's fixes. Equivalent ones by score.py's own tags;
    the rest by the line they sit on. None = an open gap. AIMED marks the lines v0+57's new inputs were aimed at: a survivor there is a miss (J3)."""
    import score as SC
    rows = rows if rows is not None else json.load(open(OUT15))["scripts"][s]["after_fix"]
    t, _ = SC.tag(s, rows, r) if any(x is r for x in rows) else ("data", None)   # a planted row (the self-test's) is not in the record: never equivalent
    if t == "equivalent": return "EQ"
    code = r["code"]
    if s == "jump_sim.py":
        if code.startswith("if a[:1] =="): return "E23"
        if code.startswith(("first = min((j[", 'print(f"JUMP:')): return "E24"
        if code.startswith(("prev = moves[i - 1]", "if m >= 0.5 * top", "return next((k for k in (1, 10, 100")): return "AIMED"
    if s == "kappa_sweep.py":
        if code.startswith("if a[:1] =="): return "E12"
        if code.startswith("EPS = ") and r["change"].startswith("2e-6"): return "E11"
        if code.startswith(("nz = [r for r in O", 'print(f"KAPPA recheck')): return "E13"
        if code.startswith(("EPS = ", "return {t: max(", "return dict(kappa_cov=")): return "AIMED"
    if s == "check_clean.py": return cc_class(r, "ci-net-v0p57.json", "caught_by_output")
    return None
def check58(s, r, rows=None):
    """v0+58: check_clean after its self-tests read their children's failure text. Equivalent by score.py's tags; then CI's replay (exit
    code or printed output); then the classes read off the source. R5 is refined by records/fixture-trips-v0p58.json when it exists:
    "R5-same" = the mutated fixture's plants trip exactly as the original's do."""
    import score as SC
    rows = rows if rows is not None else json.load(open(OUT16))["scripts"][s]["after_fix"]
    t, _ = SC.tag(s, rows, r) if any(x is r for x in rows) else ("data", None)
    if t == "equivalent": return "EQ"
    src_l = open(os.path.join(ROOT, "scripts", s)).read(); line = src_l.split("\n")[r["line"] - 1]
    TG = os.path.join(ROOT, "records", "targeted-v0p58.json")
    if os.path.exists(TG) and any((x["line"], x["change"]) == (r["line"], r["change"]) and x["killed"] for x in json.load(open(TG))["rows"]): return "KB-targeted"   # killed by the propagation known-bad, run once (tests/targeted_v0p58.py)
    if '"   missing: " + l[:120]' in line and any(x is r for x in rows):   # v0+58: the "missing" half of the untracked message, in the child and in child_expect
        _, P = SC.paired(s, rows); mline = apply_kind(src_l, P[id(r)]).split("\n")[r["line"] - 1]
        if mline.split('"   missing: "')[0] == line.split('"   missing: "')[0]:   # the change is on the missing half
            named = [l for l in open(os.path.join(ROOT, "records", "untracked-verdicts.txt")).read().split("\n") if l]
            if len(named) < 5 and max(len(l) for l in named) < 119: return "R8-named-list"   # fewer than 5 named lines, none 119+ characters: that slice is never reached
    k = cc_class(r, "ci-net-v0p58.json", "caught_by_output", rows)
    if k == "R5-fixture" and os.path.exists(os.path.join(ROOT, "records", "fixture-trips-v0p58.json")):
        ft = json.load(open(os.path.join(ROOT, "records", "fixture-trips-v0p58.json")))["rows"]; i = surv_index(rows, r)
        hit = [x for x in ft if x.get("i") == i]
        if hit: return "R5-same" if all(x["outcome"] == "same" for x in hit) else "R5-still-trips" if all(x["outcome"] in ("same", "still trips") for x in hit) else "R5-DIFFERENT"
    return k
def check59(s, r, rows=None):
    """v0+59: check_clean after its self-tests count the rows each plant moved and reach the missing half. Equivalent by score.py's tags;
    then CI's replay (exit code or printed output); then the classes read off the source. No R8: the missing half is reached now, so a
    survivor there is open. R5 is refined by records/fixture-trips-v0p59.json, which compares the rows each plant moved, not only its size."""
    import score as SC
    rows = rows if rows is not None else json.load(open(OUT17))["scripts"][s]["after_fix"]
    t, _ = SC.tag(s, rows, r) if any(x is r for x in rows) else ("data", None)
    if t == "equivalent": return "EQ"
    TG = os.path.join(ROOT, "records", "targeted-v0p59.json")
    if os.path.exists(TG) and any((x["line"], x["change"]) == (r["line"], r["change"]) and x["killed"] for x in json.load(open(TG))["rows"]): return "KB-targeted"   # killed by the propagation known-bad, run once (tests/targeted_v0p59.py)
    k = cc_class(r, "ci-net-v0p59.json", "caught_by_output", rows)
    FT = os.path.join(ROOT, "records", "fixture-trips-v0p59.json")
    if k == "R5-fixture" and os.path.exists(FT):
        hit = [x for x in json.load(open(FT))["rows"] if x.get("i") == surv_index(rows, r)]
        if hit: return "R5-same" if all(x["outcome"] == "same" for x in hit) else "R5-still-trips" if all(x["outcome"] in ("same", "still trips") for x in hit) else "R5-DIFFERENT"
    return k
def check60(s, r, rows=None):
    """v0+60: check_clean with a second planted case in every self-test mode. Equivalent by score.py's tags; a targeted kill; CI's replay;
    then the classes read off the source. R5 is refined by records/fixture-trips-v0p60.json, which measures each survivor on each fixture
    alone: R5-same-data / R5-same-logic = the same on both; R5-APART = the same on one and different on the other (never backed)."""
    import score as SC
    rows = rows if rows is not None else json.load(open(OUT18))["scripts"][s]["after_fix"]
    t, _ = SC.tag(s, rows, r) if any(x is r for x in rows) else ("data", None)
    if t == "equivalent": return "EQ"
    TG = os.path.join(ROOT, "records", "targeted-v0p60.json")
    if os.path.exists(TG) and any((x["line"], x["change"]) == (r["line"], r["change"]) and x["killed"] for x in json.load(open(TG))["rows"]): return "KB-targeted"
    k = cc_class(r, "ci-net-v0p60.json", "caught_by_output", rows)
    FT = os.path.join(ROOT, "records", "fixture-trips-v0p60.json")
    if k == "R5-fixture" and os.path.exists(FT):
        hit = [x for x in json.load(open(FT))["rows"] if x.get("i") == surv_index(rows, r)]
        if hit and all(x["outcome"] == "same" for x in hit): return "R5-same-data" if all(x["data"] for x in hit) else "R5-same-logic"
        if hit and any(x["outcome"] == "apart" for x in hit):
            AP = os.path.join(ROOT, "records", "apart-v0p60.json"); named = {(x["i"], x["line"], x["change"]) for x in json.load(open(AP))["rows"]} if os.path.exists(AP) else set()
            return "R5-APART-named" if all((x["i"], x["line"], x["change"]) in named for x in hit) else "R5-APART"   # named, with its reason, in records/apart-v0p60.json (call S2)
        if hit: return "R5-DIFFERENT"
    return k
def check61(s, r, rows=None):
    """v0+61: check_clean with fixture 2's row read from the log's table. As check60, on v0+61's records; then each logic survivor (the same
    on both fixtures, an operator not a value) is refined by records/conjuncts-v0p61.json: KB-conjunct = killed by a one-part fault (one
    part of one conjunction False, the rest True); R5-logic-named = no single fault kills it, and its reason is written beside it."""
    import score as SC
    rows = rows if rows is not None else json.load(open(OUT19))["scripts"][s]["after_fix"]
    t, _ = SC.tag(s, rows, r) if any(x is r for x in rows) else ("data", None)
    if t == "equivalent": return "EQ"
    TG = os.path.join(ROOT, "records", "targeted-v0p61.json")
    if os.path.exists(TG) and any((x["line"], x["change"]) == (r["line"], r["change"]) and x["killed"] for x in json.load(open(TG))["rows"]): return "KB-targeted"
    k = cc_class(r, "ci-net-v0p61.json", "caught_by_output", rows)
    FT = os.path.join(ROOT, "records", "fixture-trips-v0p61.json"); i = surv_index(rows, r)
    if k == "R5-fixture" and os.path.exists(FT):
        hit = [x for x in json.load(open(FT))["rows"] if x.get("i") == i]
        if hit and all(x["outcome"] == "same" for x in hit):
            if all(x["data"] for x in hit): return "R5-same-data"
            CJ = os.path.join(ROOT, "records", "conjuncts-v0p61.json")
            cj = [x for x in json.load(open(CJ))["rows"] if x["i"] == i] if os.path.exists(CJ) else []
            if cj and all(x["killed_by"] for x in cj): return "KB-conjunct"
            if cj and all(x["killed_by"] or x["reason"] for x in cj): return "R5-logic-named"
            return "R5-same-logic"   # a logic survivor with no fault and no reason: not backed
        if hit: return "R5-APART" if any(x["outcome"] == "apart" for x in hit) else "R5-DIFFERENT"
    return k
def check62(s, r, rows=None):
    """v0+62: check_clean with rows checked on every child run. As check61, on v0+62's records; a logic survivor no one-part fault kills
    is backed only by a claim that runs and holds (records/conjuncts-v0p62.json: mask, together or classes): R5-logic-claimed. A claim
    that doesn't hold, or no claim, leaves it R5-same-logic, not backed."""
    import score as SC
    rows = rows if rows is not None else json.load(open(OUT20))["scripts"][s]["after_fix"]
    t, _ = SC.tag(s, rows, r) if any(x is r for x in rows) else ("data", None)
    if t == "equivalent": return "EQ"
    TG = os.path.join(ROOT, "records", "targeted-v0p62.json")
    if os.path.exists(TG) and any((x["line"], x["change"]) == (r["line"], r["change"]) and x["killed"] for x in json.load(open(TG))["rows"]): return "KB-targeted"
    k = cc_class(r, "ci-net-v0p62.json", "caught_by_output", rows)
    FT = os.path.join(ROOT, "records", "fixture-trips-v0p62.json"); i = surv_index(rows, r)
    if k == "R5-fixture" and os.path.exists(FT):
        hit = [x for x in json.load(open(FT))["rows"] if x.get("i") == i]
        if hit and all(x["outcome"] == "same" for x in hit):
            if all(x["data"] for x in hit): return "R5-same-data"
            CJ = os.path.join(ROOT, "records", "conjuncts-v0p62.json")
            cj = [x for x in json.load(open(CJ))["rows"] if x["i"] == i] if os.path.exists(CJ) else []
            if cj and all(x["killed_by"] for x in cj): return "KB-conjunct"
            if cj and all(x["killed_by"] or x["claim_holds"] for x in cj): return "R5-logic-claimed"
            return "R5-same-logic"
        if hit: return "R5-APART" if any(x["outcome"] == "apart" for x in hit) else "R5-DIFFERENT"
    if k is None:   # v0+62: a survivor in rows_paired, the helper every self-test calls: backed only if a one-part fault kills it
        CJ = os.path.join(ROOT, "records", "conjuncts-v0p62.json")
        cj = [x for x in json.load(open(CJ))["rows"] if x["i"] == i and x.get("helper")] if os.path.exists(CJ) else []
        if cj and all(x["killed_by"] for x in cj): return "KB-conjunct"
        if cj and all(x["killed_by"] or x["claim_holds"] for x in cj): return "R5-logic-claimed"
    return k
def check63(s, r, rows=None):
    """v0+63: as check62, on v0+63's records (every child run reads every list; the strict slot rule). v0+62: check_clean with rows checked on every child run. As check61, on v0+62's records; a logic survivor no one-part fault kills
    is backed only by a claim that runs and holds (records/conjuncts-v0p63.json: mask, together or classes): R5-logic-claimed. A claim
    that doesn't hold, or no claim, leaves it R5-same-logic, not backed."""
    import score as SC
    rows = rows if rows is not None else json.load(open(OUT21))["scripts"][s]["after_fix"]
    t, _ = SC.tag(s, rows, r) if any(x is r for x in rows) else ("data", None)
    if t == "equivalent": return "EQ"
    TG = os.path.join(ROOT, "records", "targeted-v0p63.json")
    if os.path.exists(TG) and any((x["line"], x["change"]) == (r["line"], r["change"]) and x["killed"] for x in json.load(open(TG))["rows"]): return "KB-targeted"
    k = cc_class(r, "ci-net-v0p63.json", "caught_by_output", rows)
    FT = os.path.join(ROOT, "records", "fixture-trips-v0p63.json"); i = surv_index(rows, r)
    if k == "R5-fixture" and os.path.exists(FT):
        hit = [x for x in json.load(open(FT))["rows"] if x.get("i") == i]
        if hit and all(x["outcome"] == "same" for x in hit):
            if all(x["data"] for x in hit): return "R5-same-data"
            CJ = os.path.join(ROOT, "records", "conjuncts-v0p63.json")
            cj = [x for x in json.load(open(CJ))["rows"] if x["i"] == i] if os.path.exists(CJ) else []
            if cj and all(x["killed_by"] for x in cj): return "KB-conjunct"
            if cj and all(x["killed_by"] or x["claim_holds"] for x in cj): return "R5-logic-claimed"
            return "R5-same-logic"
        if hit: return "R5-APART" if any(x["outcome"] == "apart" for x in hit) else "R5-DIFFERENT"
    if k is None:   # v0+62: a survivor in rows_paired, the helper every self-test calls: backed only if a one-part fault kills it
        CJ = os.path.join(ROOT, "records", "conjuncts-v0p63.json")
        cj = [x for x in json.load(open(CJ))["rows"] if x["i"] == i and x.get("helper")] if os.path.exists(CJ) else []
        if cj and all(x["killed_by"] for x in cj): return "KB-conjunct"
        if cj and all(x["killed_by"] or x["claim_holds"] for x in cj): return "R5-logic-claimed"
    return k
def check64(s, r, rows=None):
    """v0+64: as check63, on v0+64's records; a claim backs a survivor only if it holds WIDENED (its family plus its targeted input). v0+63: as check62, on v0+63's records (every child run reads every list; the strict slot rule). v0+62: check_clean with rows checked on every child run. As check61, on v0+62's records; a logic survivor no one-part fault kills
    is backed only by a claim that runs and holds (records/conjuncts-v0p64.json: mask, together or classes): R5-logic-claimed. A claim
    that doesn't hold, or no claim, leaves it R5-same-logic, not backed."""
    import score as SC
    rows = rows if rows is not None else json.load(open(OUT22))["scripts"][s]["after_fix"]
    t, _ = SC.tag(s, rows, r) if any(x is r for x in rows) else ("data", None)
    if t == "equivalent": return "EQ"
    TG = os.path.join(ROOT, "records", "targeted-v0p64.json")
    if os.path.exists(TG) and any((x["line"], x["change"]) == (r["line"], r["change"]) and x["killed"] for x in json.load(open(TG))["rows"]): return "KB-targeted"
    k = cc_class(r, "ci-net-v0p64.json", "caught_by_output", rows)
    FT = os.path.join(ROOT, "records", "fixture-trips-v0p64.json"); i = surv_index(rows, r)
    if k == "R5-fixture" and os.path.exists(FT):
        hit = [x for x in json.load(open(FT))["rows"] if x.get("i") == i]
        if hit and all(x["outcome"] == "same" for x in hit):
            if all(x["data"] for x in hit): return "R5-same-data"
            CJ = os.path.join(ROOT, "records", "conjuncts-v0p64.json")
            cj = [x for x in json.load(open(CJ))["rows"] if x["i"] == i] if os.path.exists(CJ) else []
            if cj and all(x["killed_by"] for x in cj): return "KB-conjunct"
            if cj and all(x["killed_by"] or x["claim_holds"] for x in cj): return "R5-logic-claimed"
            return "R5-same-logic"
        if hit: return "R5-APART" if any(x["outcome"] == "apart" for x in hit) else "R5-DIFFERENT"
    if k is None:   # v0+62: a survivor in rows_paired, the helper every self-test calls: backed only if a one-part fault kills it
        CJ = os.path.join(ROOT, "records", "conjuncts-v0p64.json")
        cj = [x for x in json.load(open(CJ))["rows"] if x["i"] == i and x.get("helper")] if os.path.exists(CJ) else []
        if cj and all(x["killed_by"] for x in cj): return "KB-conjunct"
        if cj and all(x["killed_by"] or x["claim_holds"] for x in cj): return "R5-logic-claimed"
    return k
def check66(s, r, rows=None):
    """v0+66: as check64, on v0+66's records. v0+64: as check63, on v0+64's records; a claim backs a survivor only if it holds WIDENED (its family plus its targeted input). v0+63: as check62, on v0+63's records (every child run reads every list; the strict slot rule). v0+62: check_clean with rows checked on every child run. As check61, on v0+62's records; a logic survivor no one-part fault kills
    is backed only by a claim that runs and holds (records/conjuncts-v0p66.json: mask, together or classes): R5-logic-claimed. A claim
    that doesn't hold, or no claim, leaves it R5-same-logic, not backed."""
    import score as SC
    rows = rows if rows is not None else json.load(open(OUT23))["scripts"][s]["after_fix"]
    t, _ = SC.tag(s, rows, r) if any(x is r for x in rows) else ("data", None)
    if t == "equivalent": return "EQ"
    TG = os.path.join(ROOT, "records", "targeted-v0p66.json")
    if os.path.exists(TG) and any((x["line"], x["change"]) == (r["line"], r["change"]) and x["killed"] for x in json.load(open(TG))["rows"]): return "KB-targeted"
    k = cc_class(r, "ci-net-v0p66.json", "caught_by_output", rows)
    FT = os.path.join(ROOT, "records", "fixture-trips-v0p66.json"); i = surv_index(rows, r)
    if k == "R5-fixture" and os.path.exists(FT):
        hit = [x for x in json.load(open(FT))["rows"] if x.get("i") == i]
        if hit and all(x["outcome"] == "same" for x in hit):
            if all(x["data"] for x in hit): return "R5-same-data"
            CJ = os.path.join(ROOT, "records", "conjuncts-v0p66.json")
            cj = [x for x in json.load(open(CJ))["rows"] if x["i"] == i] if os.path.exists(CJ) else []
            if cj and all(x["killed_by"] for x in cj): return "KB-conjunct"
            if cj and all(x["killed_by"] or x["claim_holds"] for x in cj): return "R5-logic-claimed"
            return "R5-same-logic"
        if hit: return "R5-APART" if any(x["outcome"] == "apart" for x in hit) else "R5-DIFFERENT"
    if k is None:   # v0+62: a survivor in rows_paired, the helper every self-test calls: backed only if a one-part fault kills it
        CJ = os.path.join(ROOT, "records", "conjuncts-v0p66.json")
        cj = [x for x in json.load(open(CJ))["rows"] if x["i"] == i and x.get("helper")] if os.path.exists(CJ) else []
        if cj and all(x["killed_by"] for x in cj): return "KB-conjunct"
        if cj and all(x["killed_by"] or x["claim_holds"] for x in cj): return "R5-logic-claimed"
    return k
def check67(s, r, rows=None):
    """v0+67: as check66, on v0+67's records. v0+66: as check64, on v0+66's records. v0+64: as check63, on v0+64's records; a claim backs a survivor only if it holds WIDENED (its family plus its targeted input). v0+63: as check62, on v0+63's records (every child run reads every list; the strict slot rule). v0+62: check_clean with rows checked on every child run. As check61, on v0+62's records; a logic survivor no one-part fault kills
    is backed only by a claim that runs and holds (records/conjuncts-v0p67.json: mask, together or classes): R5-logic-claimed. A claim
    that doesn't hold, or no claim, leaves it R5-same-logic, not backed."""
    import score as SC
    rows = rows if rows is not None else json.load(open(OUT24))["scripts"][s]["after_fix"]
    t, _ = SC.tag(s, rows, r) if any(x is r for x in rows) else ("data", None)
    if t == "equivalent": return "EQ"
    TG = os.path.join(ROOT, "records", "targeted-v0p67.json")
    if os.path.exists(TG) and any((x["line"], x["change"]) == (r["line"], r["change"]) and x["killed"] for x in json.load(open(TG))["rows"]): return "KB-targeted"
    k = cc_class(r, "ci-net-v0p67.json", "caught_by_output", rows)
    FT = os.path.join(ROOT, "records", "fixture-trips-v0p67.json"); i = surv_index(rows, r)
    if k == "R5-fixture" and os.path.exists(FT):
        hit = [x for x in json.load(open(FT))["rows"] if x.get("i") == i]
        if hit and all(x["outcome"] == "same" for x in hit):
            if all(x["data"] for x in hit): return "R5-same-data"
            CJ = os.path.join(ROOT, "records", "conjuncts-v0p67.json")
            cj = [x for x in json.load(open(CJ))["rows"] if x["i"] == i] if os.path.exists(CJ) else []
            if cj and all(x["killed_by"] for x in cj): return "KB-conjunct"
            if cj and all(x["killed_by"] or x["claim_holds"] for x in cj): return "R5-logic-claimed"
            return "R5-same-logic"
        if hit: return "R5-APART" if any(x["outcome"] == "apart" for x in hit) else "R5-DIFFERENT"
    if k is None:   # v0+62: a survivor in rows_paired, the helper every self-test calls: backed only if a one-part fault kills it
        CJ = os.path.join(ROOT, "records", "conjuncts-v0p67.json")
        cj = [x for x in json.load(open(CJ))["rows"] if x["i"] == i and x.get("helper")] if os.path.exists(CJ) else []
        if cj and all(x["killed_by"] for x in cj): return "KB-conjunct"
        if cj and all(x["killed_by"] or x["claim_holds"] for x in cj): return "R5-logic-claimed"
    return k
def check68(s, r, rows=None):
    """v0+68: as check67, on v0+68's records. v0+67: as check66, on v0+67's records. v0+66: as check64, on v0+66's records. v0+64: as check63, on v0+64's records; a claim backs a survivor only if it holds WIDENED (its family plus its targeted input). v0+63: as check62, on v0+63's records (every child run reads every list; the strict slot rule). v0+62: check_clean with rows checked on every child run. As check61, on v0+62's records; a logic survivor no one-part fault kills
    is backed only by a claim that runs and holds (records/conjuncts-v0p68.json: mask, together or classes): R5-logic-claimed. A claim
    that doesn't hold, or no claim, leaves it R5-same-logic, not backed."""
    import score as SC
    rows = rows if rows is not None else json.load(open(OUT25))["scripts"][s]["after_fix"]
    t, _ = SC.tag(s, rows, r) if any(x is r for x in rows) else ("data", None)
    if t == "equivalent": return "EQ"
    TG = os.path.join(ROOT, "records", "targeted-v0p68.json")
    if os.path.exists(TG) and any((x["line"], x["change"]) == (r["line"], r["change"]) and x["killed"] for x in json.load(open(TG))["rows"]): return "KB-targeted"
    k = cc_class(r, "ci-net-v0p68.json", "caught_by_output", rows)
    FT = os.path.join(ROOT, "records", "fixture-trips-v0p68.json"); i = surv_index(rows, r)
    if k == "R5-fixture" and os.path.exists(FT):
        hit = [x for x in json.load(open(FT))["rows"] if x.get("i") == i]
        if hit and all(x["outcome"] == "same" for x in hit):
            if all(x["data"] for x in hit): return "R5-same-data"
            CJ = os.path.join(ROOT, "records", "conjuncts-v0p68.json")
            cj = [x for x in json.load(open(CJ))["rows"] if x["i"] == i] if os.path.exists(CJ) else []
            if cj and all(x["killed_by"] for x in cj): return "KB-conjunct"
            if cj and all(x["killed_by"] or x["claim_holds"] for x in cj): return "R5-logic-claimed"
            return "R5-same-logic"
        if hit: return "R5-APART" if any(x["outcome"] == "apart" for x in hit) else "R5-DIFFERENT"
    if k is None:   # v0+62: a survivor in rows_paired, the helper every self-test calls: backed only if a one-part fault kills it
        CJ = os.path.join(ROOT, "records", "conjuncts-v0p68.json")
        cj = [x for x in json.load(open(CJ))["rows"] if x["i"] == i and x.get("helper")] if os.path.exists(CJ) else []
        if cj and all(x["killed_by"] for x in cj): return "KB-conjunct"
        if cj and all(x["killed_by"] or x["claim_holds"] for x in cj): return "R5-logic-claimed"
    return k
CHILD_LINES = ('import difflib; print("VERDICT LINES (no frame checked): FAIL")', 'if got != want: import difflib; print("VERDICTS: FAIL")', 'neither tracked nor named', '[print("   new:     " + l[:120])')
if __name__ == "__main__":
    if "--kinds17" in sys.argv:   # v0+68: gate line 4cj. As KINDS16, with every claim widened: no survivor rests on a claim its targeted input breaks
        v = json.load(open(OUT25))["scripts"]["check_clean.py"]; a = [r for r in v["after_fix"] if r["mark"] == "code"]
        b = [r for r in json.load(open(OUT24))["scripts"]["check_clean.py"]["after_fix"] if r["mark"] == "code"]
        sv = [r for r in a if r["outcome"] != "CAUGHT"]; ch = collections.Counter(check68("check_clean.py", r, v["after_fix"]) for r in sv)
        bad = sum(ch.get(q, 0) for q in ("R5-APART", "R5-DIFFERENT", "R5-fixture", "R5-same-logic")); opened = ch.get(None, 0)
        cj = json.load(open(os.path.join(ROOT, "records", "conjuncts-v0p68.json"))); unseen = cj["slots_nothing"]
        on_broken = sum(1 for x in cj["rows"] if not x["killed_by"] and x["claim"] in cj["broken"])
        print(f"KINDS17 check_clean.py: code under test caught: before {sum(r['outcome'] == 'CAUGHT' for r in b)}/{len(b)} · now {sum(r['outcome'] == 'CAUGHT' for r in a)}/{len(a)} · survivors {len(sv)}, each backed by: "
              + " · ".join(f"{'OPEN' if q is None else q} {n}" for q, n in sorted(ch.items(), key=str)))
        ok = bad == 0 and opened == 0 and not unseen and on_broken == 0
        print(f"KINDS17: {'PASS' if ok else 'FAIL'} (logic survivors killed by a one-part fault {ch.get('KB-conjunct', 0)}, of them by a targeted input {cj['counts']['targeted']} · "
              f"backed by a claim that holds widened {ch.get('R5-logic-claimed', 0)} · resting on a broken claim {on_broken} · unbacked {bad} · open {opened} · "
              f"(mode, slot) pairs unseen in their own mode {len(unseen)})"); sys.exit(0 if ok else 1)
    if "--self-test-kinds17" in sys.argv:   # KB: a claimed survivor whose claim a targeted input breaks is not backed; one planted unseen pair fails KINDS17
        p = os.path.join(ROOT, "records", "conjuncts-v0p68.json"); keep = open(p).read(); d = json.loads(keep)
        rows = json.load(open(OUT25))["scripts"]["check_clean.py"]["after_fix"]; sv = [x for x in rows if x["mark"] == "code" and x["outcome"] != "CAUGHT"]
        j = next((k for k, x in enumerate(d["rows"]) if not x["killed_by"] and x["claim_holds"]), None)
        if j is None: print("KINDS17 SELF-TEST: FAIL (no claimed survivor to plant on)"); sys.exit(1)
        r0 = sv[d["rows"][j]["i"]]
        try:
            before = check68("check_clean.py", r0, rows) == "R5-logic-claimed"
            d["rows"][j]["claim_holds"] = False; d["broken"] = sorted(set(d["broken"]) | {d["rows"][j]["claim"]}); open(p, "w").write(json.dumps(d))
            broken = check68("check_clean.py", r0, rows) == "R5-same-logic" and subprocess.run([sys.executable, __file__, "--kinds17"], capture_output=True, text=True).returncode != 0
            d = json.loads(keep); d["slots_nothing"] = ["left@2 --self-test-untracked"]; open(p, "w").write(json.dumps(d))
            unseen = subprocess.run([sys.executable, __file__, "--kinds17"], capture_output=True, text=True).returncode != 0
        finally: open(p, "w").write(keep)
        ok = before and broken and unseen
        print("KINDS17 SELF-TEST (a claimed survivor whose claim a targeted input breaks is not backed; one planted unseen pair fails KINDS17):", "PASS" if ok else "FAIL"); sys.exit(0 if ok else 1)
    if "--kinds16" in sys.argv:   # v0+68: check_clean's source changed again; its v0+67 rows no longer pair with it
        print("KINDS16 check_clean.py: carried to KINDS17 (v0+68: its source changed again, so its v0+67 rows no longer pair with it)"); sys.exit(0)
    if "--self-test-kinds16" in sys.argv:
        print("KINDS16 SELF-TEST: carried to KINDS17 SELF-TEST (v0+68)"); sys.exit(0)
    if "--kinds16" in sys.argv:   # v0+67: gate line 4ci. As KINDS15, with every claim widened: no survivor rests on a claim its targeted input breaks
        v = json.load(open(OUT24))["scripts"]["check_clean.py"]; a = [r for r in v["after_fix"] if r["mark"] == "code"]
        b = [r for r in json.load(open(OUT23))["scripts"]["check_clean.py"]["after_fix"] if r["mark"] == "code"]
        sv = [r for r in a if r["outcome"] != "CAUGHT"]; ch = collections.Counter(check67("check_clean.py", r, v["after_fix"]) for r in sv)
        bad = sum(ch.get(q, 0) for q in ("R5-APART", "R5-DIFFERENT", "R5-fixture", "R5-same-logic")); opened = ch.get(None, 0)
        cj = json.load(open(os.path.join(ROOT, "records", "conjuncts-v0p67.json"))); unseen = cj["slots_nothing"]
        on_broken = sum(1 for x in cj["rows"] if not x["killed_by"] and x["claim"] in cj["broken"])
        print(f"KINDS16 check_clean.py: code under test caught: before {sum(r['outcome'] == 'CAUGHT' for r in b)}/{len(b)} · now {sum(r['outcome'] == 'CAUGHT' for r in a)}/{len(a)} · survivors {len(sv)}, each backed by: "
              + " · ".join(f"{'OPEN' if q is None else q} {n}" for q, n in sorted(ch.items(), key=str)))
        ok = bad == 0 and opened == 0 and not unseen and on_broken == 0
        print(f"KINDS16: {'PASS' if ok else 'FAIL'} (logic survivors killed by a one-part fault {ch.get('KB-conjunct', 0)}, of them by a targeted input {cj['counts']['targeted']} · "
              f"backed by a claim that holds widened {ch.get('R5-logic-claimed', 0)} · resting on a broken claim {on_broken} · unbacked {bad} · open {opened} · "
              f"(mode, slot) pairs unseen in their own mode {len(unseen)})"); sys.exit(0 if ok else 1)
    if "--self-test-kinds16" in sys.argv:   # KB: a claimed survivor whose claim a targeted input breaks is not backed; one planted unseen pair fails KINDS16
        p = os.path.join(ROOT, "records", "conjuncts-v0p67.json"); keep = open(p).read(); d = json.loads(keep)
        rows = json.load(open(OUT24))["scripts"]["check_clean.py"]["after_fix"]; sv = [x for x in rows if x["mark"] == "code" and x["outcome"] != "CAUGHT"]
        j = next((k for k, x in enumerate(d["rows"]) if not x["killed_by"] and x["claim_holds"]), None)
        if j is None: print("KINDS16 SELF-TEST: FAIL (no claimed survivor to plant on)"); sys.exit(1)
        r0 = sv[d["rows"][j]["i"]]
        try:
            before = check67("check_clean.py", r0, rows) == "R5-logic-claimed"
            d["rows"][j]["claim_holds"] = False; d["broken"] = sorted(set(d["broken"]) | {d["rows"][j]["claim"]}); open(p, "w").write(json.dumps(d))
            broken = check67("check_clean.py", r0, rows) == "R5-same-logic" and subprocess.run([sys.executable, __file__, "--kinds16"], capture_output=True, text=True).returncode != 0
            d = json.loads(keep); d["slots_nothing"] = ["left@2 --self-test-untracked"]; open(p, "w").write(json.dumps(d))
            unseen = subprocess.run([sys.executable, __file__, "--kinds16"], capture_output=True, text=True).returncode != 0
        finally: open(p, "w").write(keep)
        ok = before and broken and unseen
        print("KINDS16 SELF-TEST (a claimed survivor whose claim a targeted input breaks is not backed; one planted unseen pair fails KINDS16):", "PASS" if ok else "FAIL"); sys.exit(0 if ok else 1)
    if "--kinds15" in sys.argv:   # v0+67: check_clean's source changed again; its v0+66 rows no longer pair with it
        print("KINDS15 check_clean.py: carried to KINDS16 (v0+67: its source changed again, so its v0+66 rows no longer pair with it)"); sys.exit(0)
    if "--self-test-kinds15" in sys.argv:
        print("KINDS15 SELF-TEST: carried to KINDS16 SELF-TEST (v0+67)"); sys.exit(0)
    if "--kinds15" in sys.argv:   # v0+66: gate line 4ch. As KINDS14, with every claim widened: no survivor rests on a claim its targeted input breaks
        v = json.load(open(OUT23))["scripts"]["check_clean.py"]; a = [r for r in v["after_fix"] if r["mark"] == "code"]
        b = [r for r in json.load(open(OUT22))["scripts"]["check_clean.py"]["after_fix"] if r["mark"] == "code"]
        sv = [r for r in a if r["outcome"] != "CAUGHT"]; ch = collections.Counter(check66("check_clean.py", r, v["after_fix"]) for r in sv)
        bad = sum(ch.get(q, 0) for q in ("R5-APART", "R5-DIFFERENT", "R5-fixture", "R5-same-logic")); opened = ch.get(None, 0)
        cj = json.load(open(os.path.join(ROOT, "records", "conjuncts-v0p66.json"))); unseen = cj["slots_nothing"]
        on_broken = sum(1 for x in cj["rows"] if not x["killed_by"] and x["claim"] in cj["broken"])
        print(f"KINDS15 check_clean.py: code under test caught: before {sum(r['outcome'] == 'CAUGHT' for r in b)}/{len(b)} · now {sum(r['outcome'] == 'CAUGHT' for r in a)}/{len(a)} · survivors {len(sv)}, each backed by: "
              + " · ".join(f"{'OPEN' if q is None else q} {n}" for q, n in sorted(ch.items(), key=str)))
        ok = bad == 0 and opened == 0 and not unseen and on_broken == 0
        print(f"KINDS15: {'PASS' if ok else 'FAIL'} (logic survivors killed by a one-part fault {ch.get('KB-conjunct', 0)}, of them by a targeted input {cj['counts']['targeted']} · "
              f"backed by a claim that holds widened {ch.get('R5-logic-claimed', 0)} · resting on a broken claim {on_broken} · unbacked {bad} · open {opened} · "
              f"(mode, slot) pairs unseen in their own mode {len(unseen)})"); sys.exit(0 if ok else 1)
    if "--self-test-kinds15" in sys.argv:   # KB: a claimed survivor whose claim a targeted input breaks is not backed; one planted unseen pair fails KINDS15
        p = os.path.join(ROOT, "records", "conjuncts-v0p66.json"); keep = open(p).read(); d = json.loads(keep)
        rows = json.load(open(OUT23))["scripts"]["check_clean.py"]["after_fix"]; sv = [x for x in rows if x["mark"] == "code" and x["outcome"] != "CAUGHT"]
        j = next((k for k, x in enumerate(d["rows"]) if not x["killed_by"] and x["claim_holds"]), None)
        if j is None: print("KINDS15 SELF-TEST: FAIL (no claimed survivor to plant on)"); sys.exit(1)
        r0 = sv[d["rows"][j]["i"]]
        try:
            before = check66("check_clean.py", r0, rows) == "R5-logic-claimed"
            d["rows"][j]["claim_holds"] = False; d["broken"] = sorted(set(d["broken"]) | {d["rows"][j]["claim"]}); open(p, "w").write(json.dumps(d))
            broken = check66("check_clean.py", r0, rows) == "R5-same-logic" and subprocess.run([sys.executable, __file__, "--kinds15"], capture_output=True, text=True).returncode != 0
            d = json.loads(keep); d["slots_nothing"] = ["left@2 --self-test-untracked"]; open(p, "w").write(json.dumps(d))
            unseen = subprocess.run([sys.executable, __file__, "--kinds15"], capture_output=True, text=True).returncode != 0
        finally: open(p, "w").write(keep)
        ok = before and broken and unseen
        print("KINDS15 SELF-TEST (a claimed survivor whose claim a targeted input breaks is not backed; one planted unseen pair fails KINDS15):", "PASS" if ok else "FAIL"); sys.exit(0 if ok else 1)
    if "--kinds14" in sys.argv:   # v0+66: check_clean's source changed again; its v0+64 rows no longer pair with it
        print("KINDS14 check_clean.py: carried to KINDS15 (v0+66: its source changed again, so its v0+64 rows no longer pair with it)"); sys.exit(0)
    if "--self-test-kinds14" in sys.argv:
        print("KINDS14 SELF-TEST: carried to KINDS15 SELF-TEST (v0+66)"); sys.exit(0)
    if "--kinds14" in sys.argv:   # v0+64: gate line 4cf. As KINDS13, with every claim widened: no survivor rests on a claim its targeted input breaks
        v = json.load(open(OUT22))["scripts"]["check_clean.py"]; a = [r for r in v["after_fix"] if r["mark"] == "code"]
        b = [r for r in json.load(open(OUT21))["scripts"]["check_clean.py"]["after_fix"] if r["mark"] == "code"]
        sv = [r for r in a if r["outcome"] != "CAUGHT"]; ch = collections.Counter(check64("check_clean.py", r, v["after_fix"]) for r in sv)
        bad = sum(ch.get(q, 0) for q in ("R5-APART", "R5-DIFFERENT", "R5-fixture", "R5-same-logic")); opened = ch.get(None, 0)
        cj = json.load(open(os.path.join(ROOT, "records", "conjuncts-v0p64.json"))); unseen = cj["slots_nothing"]
        on_broken = sum(1 for x in cj["rows"] if not x["killed_by"] and x["claim"] in cj["broken"])
        print(f"KINDS14 check_clean.py: code under test caught: before {sum(r['outcome'] == 'CAUGHT' for r in b)}/{len(b)} · now {sum(r['outcome'] == 'CAUGHT' for r in a)}/{len(a)} · survivors {len(sv)}, each backed by: "
              + " · ".join(f"{'OPEN' if q is None else q} {n}" for q, n in sorted(ch.items(), key=str)))
        ok = bad == 0 and opened == 0 and not unseen and on_broken == 0
        print(f"KINDS14: {'PASS' if ok else 'FAIL'} (logic survivors killed by a one-part fault {ch.get('KB-conjunct', 0)}, of them by a targeted input {cj['counts']['targeted']} · "
              f"backed by a claim that holds widened {ch.get('R5-logic-claimed', 0)} · resting on a broken claim {on_broken} · unbacked {bad} · open {opened} · "
              f"(mode, slot) pairs unseen in their own mode {len(unseen)})"); sys.exit(0 if ok else 1)
    if "--self-test-kinds14" in sys.argv:   # KB: a claimed survivor whose claim a targeted input breaks is not backed; one planted unseen pair fails KINDS14
        p = os.path.join(ROOT, "records", "conjuncts-v0p64.json"); keep = open(p).read(); d = json.loads(keep)
        rows = json.load(open(OUT22))["scripts"]["check_clean.py"]["after_fix"]; sv = [x for x in rows if x["mark"] == "code" and x["outcome"] != "CAUGHT"]
        j = next((k for k, x in enumerate(d["rows"]) if not x["killed_by"] and x["claim_holds"]), None)
        if j is None: print("KINDS14 SELF-TEST: FAIL (no claimed survivor to plant on)"); sys.exit(1)
        r0 = sv[d["rows"][j]["i"]]
        try:
            before = check64("check_clean.py", r0, rows) == "R5-logic-claimed"
            d["rows"][j]["claim_holds"] = False; d["broken"] = sorted(set(d["broken"]) | {d["rows"][j]["claim"]}); open(p, "w").write(json.dumps(d))
            broken = check64("check_clean.py", r0, rows) == "R5-same-logic" and subprocess.run([sys.executable, __file__, "--kinds14"], capture_output=True, text=True).returncode != 0
            d = json.loads(keep); d["slots_nothing"] = ["left@2 --self-test-untracked"]; open(p, "w").write(json.dumps(d))
            unseen = subprocess.run([sys.executable, __file__, "--kinds14"], capture_output=True, text=True).returncode != 0
        finally: open(p, "w").write(keep)
        ok = before and broken and unseen
        print("KINDS14 SELF-TEST (a claimed survivor whose claim a targeted input breaks is not backed; one planted unseen pair fails KINDS14):", "PASS" if ok else "FAIL"); sys.exit(0 if ok else 1)
    if "--kinds13" in sys.argv:   # v0+64: check_clean's source changed again; its v0+63 rows no longer pair with it
        print("KINDS13 check_clean.py: carried to KINDS14 (v0+64: its source changed again, so its v0+63 rows no longer pair with it)"); sys.exit(0)
    if "--self-test-kinds13" in sys.argv:
        print("KINDS13 SELF-TEST: carried to KINDS14 SELF-TEST (v0+64)"); sys.exit(0)
    if "--kinds13" in sys.argv:   # v0+63: gate line 4ce. check_clean before (v0+62) and now; nothing unbacked or open, and no (mode, slot) pair unseen in its own mode
        v = json.load(open(OUT21))["scripts"]["check_clean.py"]; a = [r for r in v["after_fix"] if r["mark"] == "code"]
        b = [r for r in json.load(open(OUT20))["scripts"]["check_clean.py"]["after_fix"] if r["mark"] == "code"]
        sv = [r for r in a if r["outcome"] != "CAUGHT"]; ch = collections.Counter(check63("check_clean.py", r, v["after_fix"]) for r in sv)
        bad = sum(ch.get(q, 0) for q in ("R5-APART", "R5-DIFFERENT", "R5-fixture", "R5-same-logic")); opened = ch.get(None, 0)
        unseen = json.load(open(os.path.join(ROOT, "records", "conjuncts-v0p63.json")))["slots_nothing"]
        print(f"KINDS13 check_clean.py: code under test caught: before {sum(r['outcome'] == 'CAUGHT' for r in b)}/{len(b)} · now {sum(r['outcome'] == 'CAUGHT' for r in a)}/{len(a)} · survivors {len(sv)}, each backed by: "
              + " · ".join(f"{'OPEN' if q is None else q} {n}" for q, n in sorted(ch.items(), key=str)))
        ok = bad == 0 and opened == 0 and not unseen
        print(f"KINDS13: {'PASS' if ok else 'FAIL'} (logic survivors killed by a one-part fault {ch.get('KB-conjunct', 0)} · backed by a claim that holds {ch.get('R5-logic-claimed', 0)} · "
              f"unbacked {bad} · open {opened} · (mode, slot) pairs unseen in their own mode {len(unseen)})"); sys.exit(0 if ok else 1)
    if "--self-test-kinds13" in sys.argv:   # KB: one planted unseen pair fails KINDS13; a claimed survivor whose claim stops holding is not backed
        p = os.path.join(ROOT, "records", "conjuncts-v0p63.json"); keep = open(p).read(); d = json.loads(keep)
        rows = json.load(open(OUT21))["scripts"]["check_clean.py"]["after_fix"]; sv = [x for x in rows if x["mark"] == "code" and x["outcome"] != "CAUGHT"]
        j = next((k for k, x in enumerate(d["rows"]) if not x["killed_by"] and x["claim_holds"]), None)
        if j is None: print("KINDS13 SELF-TEST: FAIL (no claimed survivor to plant on)"); sys.exit(1)
        r0 = sv[d["rows"][j]["i"]]
        try:
            d["rows"][j]["claim_holds"] = False; open(p, "w").write(json.dumps(d)); broken = check63("check_clean.py", r0, rows) == "R5-same-logic"
            d = json.loads(keep); d["slots_nothing"] = ["left@2 --self-test-untracked"]; open(p, "w").write(json.dumps(d))
            unseen = subprocess.run([sys.executable, __file__, "--kinds13"], capture_output=True, text=True).returncode != 0
        finally: open(p, "w").write(keep)
        ok = broken and unseen
        print("KINDS13 SELF-TEST (one planted unseen pair fails KINDS13; a claimed survivor whose claim stops holding is not backed):", "PASS" if ok else "FAIL"); sys.exit(0 if ok else 1)
    if "--kinds12" in sys.argv:   # v0+63: check_clean's source changed again; its v0+62 rows no longer pair with it
        print("KINDS12 check_clean.py: carried to KINDS13 (v0+63: its source changed again, so its v0+62 rows no longer pair with it)"); sys.exit(0)
    if "--self-test-kinds12" in sys.argv:
        print("KINDS12 SELF-TEST: carried to KINDS13 SELF-TEST (v0+63)"); sys.exit(0)
    if "--kinds12" in sys.argv:   # v0+62: gate line 4cd. check_clean before (v0+61) and now; no survivor apart, different, unmeasured, unclaimed, or open
        v = json.load(open(OUT20))["scripts"]["check_clean.py"]; a = [r for r in v["after_fix"] if r["mark"] == "code"]
        b = [r for r in json.load(open(OUT19))["scripts"]["check_clean.py"]["after_fix"] if r["mark"] == "code"]
        sv = [r for r in a if r["outcome"] != "CAUGHT"]; ch = collections.Counter(check62("check_clean.py", r, v["after_fix"]) for r in sv)
        bad = sum(ch.get(q, 0) for q in ("R5-APART", "R5-DIFFERENT", "R5-fixture", "R5-same-logic")); opened = ch.get(None, 0)
        print(f"KINDS12 check_clean.py: code under test caught: before {sum(r['outcome'] == 'CAUGHT' for r in b)}/{len(b)} · now {sum(r['outcome'] == 'CAUGHT' for r in a)}/{len(a)} · survivors {len(sv)}, each backed by: "
              + " · ".join(f"{'OPEN' if q is None else q} {n}" for q, n in sorted(ch.items(), key=str)))
        ok = bad == 0 and opened == 0
        print(f"KINDS12: {'PASS' if ok else 'FAIL'} (logic survivors killed by a one-part fault {ch.get('KB-conjunct', 0)} · backed by a claim that holds {ch.get('R5-logic-claimed', 0)} · "
              f"own-fixture survivors apart, different, unmeasured or unclaimed {bad} · open {opened})"); sys.exit(0 if ok else 1)
    if "--self-test-kinds12" in sys.argv:   # KB: a claimed survivor whose claim stops holding is not backed
        p = os.path.join(ROOT, "records", "conjuncts-v0p62.json"); keep = open(p).read(); d = json.loads(keep)
        rows = json.load(open(OUT20))["scripts"]["check_clean.py"]["after_fix"]; sv = [x for x in rows if x["mark"] == "code" and x["outcome"] != "CAUGHT"]
        j = next((k for k, x in enumerate(d["rows"]) if not x["killed_by"] and x["claim_holds"]), None)
        if j is None: print("KINDS12 SELF-TEST: FAIL (no claimed survivor to plant on)"); sys.exit(1)
        r0 = sv[d["rows"][j]["i"]]
        try:
            before = check62("check_clean.py", r0, rows) == "R5-logic-claimed"
            d["rows"][j]["claim_holds"] = False; open(p, "w").write(json.dumps(d)); broken = check62("check_clean.py", r0, rows) == "R5-same-logic"
        finally: open(p, "w").write(keep)
        ok = before and broken
        print("KINDS12 SELF-TEST (a claimed survivor whose claim stops holding is not backed):", "PASS" if ok else "FAIL"); sys.exit(0 if ok else 1)
    if "--kinds11" in sys.argv:   # v0+62: check_clean's source changed again; its v0+61 rows no longer pair with it
        print("KINDS11 check_clean.py: carried to KINDS12 (v0+62: its source changed again, so its v0+61 rows no longer pair with it)"); sys.exit(0)
    if "--self-test-kinds11" in sys.argv:
        print("KINDS11 SELF-TEST: carried to KINDS12 SELF-TEST (v0+62)"); sys.exit(0)
    if "--kinds11" in sys.argv:   # v0+61: gate line 4cc. check_clean before (v0+60) and now; no survivor apart, different, unmeasured, an unbacked logic one, or open
        v = json.load(open(OUT19))["scripts"]["check_clean.py"]; a = [r for r in v["after_fix"] if r["mark"] == "code"]
        b = [r for r in json.load(open(OUT18))["scripts"]["check_clean.py"]["after_fix"] if r["mark"] == "code"]
        sv = [r for r in a if r["outcome"] != "CAUGHT"]; ch = collections.Counter(check61("check_clean.py", r, v["after_fix"]) for r in sv)
        bad = sum(ch.get(q, 0) for q in ("R5-APART", "R5-DIFFERENT", "R5-fixture", "R5-same-logic")); opened = ch.get(None, 0)
        print(f"KINDS11 check_clean.py: code under test caught: before {sum(r['outcome'] == 'CAUGHT' for r in b)}/{len(b)} · now {sum(r['outcome'] == 'CAUGHT' for r in a)}/{len(a)} · survivors {len(sv)}, each backed by: "
              + " · ".join(f"{'OPEN' if q is None else q} {n}" for q, n in sorted(ch.items(), key=str)))
        ok = bad == 0 and opened == 0
        print(f"KINDS11: {'PASS' if ok else 'FAIL'} (logic survivors killed by a one-part fault {ch.get('KB-conjunct', 0)} · named with their reason {ch.get('R5-logic-named', 0)} · "
              f"own-fixture survivors apart, different, unmeasured or unbacked {bad} · open {opened})"); sys.exit(0 if ok else 1)
    if "--self-test-kinds11" in sys.argv:   # KB: a logic survivor with no killing fault and no reason is not backed; one killed by a fault is
        p = os.path.join(ROOT, "records", "conjuncts-v0p61.json"); keep = open(p).read(); d = json.loads(keep)
        rows = json.load(open(OUT19))["scripts"]["check_clean.py"]["after_fix"]; sv = [x for x in rows if x["mark"] == "code" and x["outcome"] != "CAUGHT"]
        if not d["rows"]: print("KINDS11 SELF-TEST: FAIL (no logic survivor to plant on)"); sys.exit(1)
        x0 = d["rows"][0]; r0 = sv[x0["i"]]
        try:
            d["rows"][0]["killed_by"] = None; d["rows"][0]["reason"] = None; open(p, "w").write(json.dumps(d)); unbacked = check61("check_clean.py", r0, rows) == "R5-same-logic"
            d["rows"][0]["killed_by"] = "planted"; open(p, "w").write(json.dumps(d)); killed = check61("check_clean.py", r0, rows) == "KB-conjunct"
        finally: open(p, "w").write(keep)
        ok = unbacked and killed
        print("KINDS11 SELF-TEST (a logic survivor with no killing fault and no reason is not backed; one killed by a fault is):", "PASS" if ok else "FAIL"); sys.exit(0 if ok else 1)
    if "--kinds10" in sys.argv:   # v0+61: check_clean's source changed again; its v0+60 rows no longer pair with it
        print("KINDS10 check_clean.py: carried to KINDS11 (v0+61: its source changed again, so its v0+60 rows no longer pair with it)"); sys.exit(0)
    if "--self-test-kinds10" in sys.argv:
        print("KINDS10 SELF-TEST: carried to KINDS11 SELF-TEST (v0+61)"); sys.exit(0)
    if "--kinds10" in sys.argv:   # v0+60: gate line 4cb. check_clean before (v0+59) and now; no survivor apart, different, unmeasured or open
        v = json.load(open(OUT18))["scripts"]["check_clean.py"]; a = [r for r in v["after_fix"] if r["mark"] == "code"]
        b = [r for r in json.load(open(OUT17))["scripts"]["check_clean.py"]["after_fix"] if r["mark"] == "code"]
        sv = [r for r in a if r["outcome"] != "CAUGHT"]; ch = collections.Counter(check60("check_clean.py", r, v["after_fix"]) for r in sv)
        bad = ch.get("R5-APART", 0) + ch.get("R5-DIFFERENT", 0) + ch.get("R5-fixture", 0); opened = ch.get(None, 0)
        print(f"KINDS10 check_clean.py: code under test caught: before {sum(r['outcome'] == 'CAUGHT' for r in b)}/{len(b)} · now {sum(r['outcome'] == 'CAUGHT' for r in a)}/{len(a)} · survivors {len(sv)}, each backed by: "
              + " · ".join(f"{'OPEN' if q is None else q} {n}" for q, n in sorted(ch.items(), key=str)))
        ok = bad == 0 and opened == 0
        print(f"KINDS10: {'PASS' if ok else 'FAIL'} (own-fixture survivors apart and not named, different, or not measured on two fixtures {bad} · apart and named {ch.get('R5-APART-named', 0)} · open {opened})"); sys.exit(0 if ok else 1)
    if "--self-test-kinds10" in sys.argv:   # KB: a survivor 'apart' (the same on one fixture, different on the other) is not backed; nor one never measured
        p = os.path.join(ROOT, "records", "fixture-trips-v0p60.json"); keep = open(p).read(); d = json.loads(keep)
        rows = json.load(open(OUT18))["scripts"]["check_clean.py"]["after_fix"]; sv = [x for x in rows if x["mark"] == "code" and x["outcome"] != "CAUGHT"]
        if not d["rows"]: print("KINDS10 SELF-TEST: FAIL (no own-fixture survivor to plant on)"); sys.exit(1)
        r0 = sv[d["rows"][0]["i"]]
        try:
            j = next(k for k, x in enumerate(d["rows"]) if x["outcome"] == "same"); r0 = sv[d["rows"][j]["i"]]   # a row not on the named list
            d["rows"][j]["outcome"] = "apart"; open(p, "w").write(json.dumps(d)); flagged = check60("check_clean.py", r0, rows) == "R5-APART"
            os.unlink(p); unmeasured = check60("check_clean.py", r0, rows) == "R5-fixture"
        finally: open(p, "w").write(keep)
        ap = json.load(open(os.path.join(ROOT, "records", "apart-v0p60.json")))["rows"]; named_ok = all(check60("check_clean.py", sv[x["i"]], rows) == "R5-APART-named" for x in ap)
        ok = flagged and unmeasured and named_ok
        print("KINDS10 SELF-TEST (an own-fixture survivor that came apart on the second fixture and isn't named, or was never measured, is not backed; the named ones are):", "PASS" if ok else "FAIL"); sys.exit(0 if ok else 1)
    if "--kinds9" in sys.argv:   # v0+60: check_clean's source changed again; its v0+59 rows no longer pair with it
        print("KINDS9 check_clean.py: carried to KINDS10 (v0+60: its source changed again, so its v0+59 rows no longer pair with it)"); sys.exit(0)
    if "--self-test-kinds9" in sys.argv:
        print("KINDS9 SELF-TEST: carried to KINDS10 SELF-TEST (v0+60)"); sys.exit(0)
    if "--kinds9" in sys.argv:   # v0+59: gate line 4bz. check_clean before (v0+58) and now; failure-text and still-trips survivors left; no own-fixture survivor may trip differently; none open
        v = json.load(open(OUT17))["scripts"]["check_clean.py"]; a = [r for r in v["after_fix"] if r["mark"] == "code"]
        b = [r for r in json.load(open(OUT16))["scripts"]["check_clean.py"]["after_fix"] if r["mark"] == "code"]
        sv = [r for r in a if r["outcome"] != "CAUGHT"]; ch = collections.Counter(check59("check_clean.py", r, v["after_fix"]) for r in sv)
        src_cc = open(os.path.join(ROOT, "scripts", "check_clean.py")).read().split("\n")
        r3 = sum(any(t in src_cc[r["line"] - 1] for t in CHILD_LINES) for r in sv); diff = ch.get("R5-DIFFERENT", 0) + ch.get("R5-fixture", 0); opened = ch.get(None, 0)
        print(f"KINDS9 check_clean.py: code under test caught: before {sum(r['outcome'] == 'CAUGHT' for r in b)}/{len(b)} · now {sum(r['outcome'] == 'CAUGHT' for r in a)}/{len(a)} · survivors {len(sv)}, each backed by: "
              + " · ".join(f"{'OPEN' if q is None else q} {n}" for q, n in sorted(ch.items(), key=str)))
        ok = diff == 0 and opened == 0
        print(f"KINDS9: {'PASS' if ok else 'FAIL'} (failure-text survivors on the child's four lines 4 → {r3} · own-fixture survivors that still trip 7 → {ch.get('R5-still-trips', 0)} · "
              f"own-fixture survivors not measured or tripping differently {diff} · open {opened})"); sys.exit(0 if ok else 1)
    if "--self-test-kinds9" in sys.argv:   # KB: an own-fixture survivor with no measurement, or one that moved different rows, is not backed; a planted unknown line is open
        p = os.path.join(ROOT, "records", "fixture-trips-v0p59.json"); keep = open(p).read()
        rows = json.load(open(OUT17))["scripts"]["check_clean.py"]["after_fix"]; sv = [x for x in rows if x["mark"] == "code" and x["outcome"] != "CAUGHT"]
        d = json.loads(keep)
        if not d["rows"]: print("KINDS9 SELF-TEST: FAIL (no own-fixture survivor to plant on)"); sys.exit(1)
        r0 = sv[d["rows"][0]["i"]]
        try:
            d["rows"][0]["outcome"] = "different"; open(p, "w").write(json.dumps(d)); flagged = check59("check_clean.py", r0, rows) == "R5-DIFFERENT"
            os.unlink(p); unmeasured = check59("check_clean.py", r0, rows) == "R5-fixture"
        finally: open(p, "w").write(keep)
        wl = next(i for i, l in enumerate(open(os.path.join(ROOT, "scripts", "check_clean.py")).read().split("\n"), 1) if l.startswith("def within("))
        unknown = cc_class(dict(line=wl + 1, change="planted", kind="arithmetic"), "ci-net-v0p59.json", "caught_by_output") is None
        ok = flagged and unmeasured and unknown
        print("KINDS9 SELF-TEST (an own-fixture survivor that moved different rows, or was never measured, is not backed; an unknown line is open):", "PASS" if ok else "FAIL"); sys.exit(0 if ok else 1)
    if "--self-test" in sys.argv:
        d = tempfile.mkdtemp(); os.makedirs(f"{d}/scripts"); os.makedirs(f"{d}/lean")
        toy = 'import sys\ndef unused(x):\n    return x > 3\ndef main():\n    v = 7\n    print("TOY: PASS" if v >= 5 else "TOY: FAIL")\nmain()\n'
        # first comparison in source order is in unused(); the second is on the printed path
        open(f"{d}/scripts/toy.py", "w").write(toy)
        line = 'echo "9z toy"; t=$(python3 ../scripts/toy.py); grep -q "TOY: PASS" <<<"$t" || fail=1'
        base = run_lines(d, [line]); site = first_compare(toy)
        silent = score(base, (open(f"{d}/scripts/toy.py", "w").write(mutate(toy, site)), run_lines(d, [line]))[1])
        tree = ast.parse(toy); cmps = [n for n in ast.walk(tree) if isinstance(n, ast.Compare)]; cmps.sort(key=lambda n: (n.lineno, n.col_offset))
        c2 = cmps[1]; site2 = (c2.lineno, c2.col_offset, c2.end_lineno, c2.end_col_offset, type(c2.ops[0]))
        caught = score(base, (open(f"{d}/scripts/toy.py", "w").write(mutate(toy, site2)), run_lines(d, [line]))[1])
        u = 'x = 1\nprint(f"·· {x > 0} ·· {x > 5}")\n'; uc = all_compares(u); um = mutate(u, uc[0])   # v0+46 KB: two-byte characters before the site
        utf = um == 'x = 1\nprint(f"·· {x <= 0} ·· {x > 5}")\n'
        # v0+50 KB: instruction marks. In `0 if ok else 1` with ok True, the 1 never runs (N) and the 0 does (code); in the folded `4 * 2.5`, the lone 4 has
        # no instruction of its own and must be marked through the product's instruction (code)
        ib = 'import sys\nok = len(sys.argv) < 5\nv = 4 * 2.5\nprint(0 if ok else 1, v)\n'; idir = tempfile.mkdtemp(); ip = os.path.join(idir, "insb.py"); open(ip, "w").write(ib)
        td = os.path.join(idir, "tr"); os.makedirs(td); open(os.path.join(td, "sitecustomize.py"), "w").write(TRACER_INS); itf = os.path.join(idir, "ins.txt")
        subprocess.run([sys.executable, ip], env=dict(os.environ, MUT_TRACE_SCRIPT="insb.py", MUT_TRACE_OUT=itf, PYTHONPATH=td), capture_output=True)
        iex = spans(ib, {tuple(map(int, l.split())) for l in open(itf) if l.strip()}); ist = spans(ib, static_positions(ib, ip)); L4 = ib.split("\n")[3]; L3 = ib.split("\n")[2]
        o4 = sum(len(x) + 1 for x in ib.split("\n")[:3]); o3 = sum(len(x) + 1 for x in ib.split("\n")[:2])
        mk = lambda off, line, tok: ins_mark((off + line.index(tok), off + line.index(tok) + len(tok.split()[0]) if " " in tok else off + line.index(tok) + len(tok)), ist, iex)
        ins = mk(o4, L4, "1,") is not None and ins_mark((o4 + L4.index("else 1") + 5, o4 + L4.index("else 1") + 6), ist, iex) == "N" and ins_mark((o4 + L4.index("(0") + 1, o4 + L4.index("(0") + 2), ist, iex) == "code" \
              and ins_mark((o3 + L3.index("4"), o3 + L3.index("4") + 1), ist, iex) == "code"
        shutil.rmtree(idir, ignore_errors=True)
        shutil.rmtree(d); ok = silent == "SILENT" and caught == "CAUGHT" and utf and ins
        print("MUTATE GATE SELF-TEST:", f"PASS (dead-code mutant {silent}, printed-path mutant {caught}, the intended site flipped after two-byte characters, the else-branch 1 marked N and the folded 4 marked by its product)" if ok else f"FAIL ({silent}, {caught}, utf {utf}, ins {ins})"); sys.exit(0 if ok else 1)
    if "--build-second" in sys.argv: build_second(); sys.exit(0)
    if "--build-refix" in sys.argv: build_refix(); sys.exit(0)
    if "--build-exit" in sys.argv: build_exit(); sys.exit(0)
    if "--build-exits" in sys.argv: build_exits(); sys.exit(0)
    if "--build-swap" in sys.argv: build_swap(); sys.exit(0)
    if "--kinds" in sys.argv:   # v0+48: gate line 4be prints the swap and kinds records
        S = json.load(open(OUT7))["rows"]; c = lambda k: " · ".join(f"{o} {sum(1 for r in S if r[k] == o)}" for o in ("CAUGHT", "VISIBLE", "SILENT") if any(r[k] == o for r in S))
        print(f"SWAP FAULT (v0+48): {len(S)} pooled scripts · v0+47 gate: {c('outcome_old')} · v0+48 gate: {c('outcome_new')}")
        for s, v in sorted(json.load(open(OUT8))["scripts"].items()):
            for k in ("arithmetic", "constant", "logic"):
                f = [r for r in v["first_run"] if r["kind"] == k and r["scope"] == "code"]; a = [r for r in v["after_fix"] if r["kind"] == k and r["scope"] == "code"]
                eq = [r for r in a if r.get("class", "").startswith(("E", "W"))]
                print(f"KINDS {s} {k}: first run {sum(r['outcome'] == 'CAUGHT' for r in f)} of {len(f)} · after fixes {sum(r['outcome'] == 'CAUGHT' for r in a)} of {len(a) - len(eq)} non-equivalent ({len(eq)} equivalent) · code under test")
        sys.exit(0)
    if "--build-kinds" in sys.argv: build_kinds(sys.argv[sys.argv.index("--build-kinds") + 1]); sys.exit(0)
    if "--marks" in sys.argv:   # v0+50: gate line 4bh prints the instruction-level marks and what backs each remaining survivor
        for s, v in sorted(json.load(open(OUT10))["scripts"].items()):
            rr = v["rows"]; mv = sum(1 for r in rr if r["line_mark"] != r["branch_mark"]); code = [r for r in rr if r["branch_mark"] == "code"]
            sv = [r for r in code if r["outcome"] != "CAUGHT"]; ch = collections.Counter(r.get("check") for r in sv)
            print(f"MARKS {s}: {mv} moved line → instruction · code under test {sum(r['outcome'] == 'CAUGHT' for r in code)}/{len(code)} · survivors {len(sv)}, each backed by: " + (" · ".join(f"{k} {n}" for k, n in sorted(ch.items(), key=str)) or "none"))
        sys.exit(0)
    if "--remark" in sys.argv: remark(sys.argv[sys.argv.index("--remark") + 1]); sys.exit(0)
    if "--kinds2" in sys.argv:   # v0+49: gate line 4bf prints the four-kind record with its automatic marks and hand classes
        for s, v in sorted(json.load(open(OUT9))["scripts"].items()):
            f, a = v["first_run"], v["after_fix"]; cf = [r for r in f if r["mark"] == "code"]; ca = [r for r in a if r["mark"] == "code"]
            m = collections.Counter(r["mark"] for r in a); eq = [r for r in ca if r["outcome"] != "CAUGHT" and r.get("class", "U") != "U"]
            print(f"KINDS2 {s}: marks T {m['T']} · N {m['N']} · code {m['code']} · code under test caught: first run {sum(r['outcome'] == 'CAUGHT' for r in cf)}/{len(cf)} (real gaps {sum(r.get('class') == 'U' for r in cf)}) · after fixes {sum(r['outcome'] == 'CAUGHT' for r in ca)}/{len(ca)} · equivalent {len(eq)} · real gaps {sum(r.get('class') == 'U' for r in ca)}")
        sys.exit(0)
    if "--self-test-kinds3" in sys.argv:   # v0+51 KB: a survivor at a line no rule covers (machines L11, logic) must count as a real gap; one with a rule must not
        fake = dict(line=11, change="and → or (1 ×)", kind="logic", mark="code", outcome="SILENT"); known = dict(line=14, change="1 → 2", kind="constant", mark="code", outcome="SILENT")
        ok = check51("machines.py", fake) is None and check51("machines.py", known) == "E15" and check51("mode_policy.py", dict(line=11, change="1000 → 1001")) is None
        print("KINDS3 SELF-TEST (an uncovered survivor is a gap and a covered one is not):", "PASS" if ok else "FAIL"); sys.exit(0 if ok else 1)
    if "--self-test-kinds5" in sys.argv:   # v0+55 KB: a survivor at a line no rule covers is a real gap; one that is covered is not
        ok = check55("jump_sim.py", dict(line=30)) is None and check55("ldx_sweep.py", dict(line=19)) == "E25" and check55("blind_sweep.py", dict(line=64)) is None
        print("KINDS5 SELF-TEST (an uncovered survivor is a gap and a covered one is not):", "PASS" if ok else "FAIL"); sys.exit(0 if ok else 1)
    if "--self-test-kinds6" in sys.argv:   # v0+56 KB: an unclassified check_clean survivor is an open gap; a CI-caught one is not; a kernel survivor at an uncovered line is a gap
        rows = json.load(open(os.path.join(ROOT, "records", "ci-net-v0p56.json")))["rows"]; sig = lambda x: (x["line"], x["change"], x["kind"])
        caught = next(x for x in rows if all(y["caught_by"] for y in rows if sig(y) == sig(x)))
        wl = 1 + open(os.path.join(ROOT, "scripts", "check_clean.py")).read().split("\n").index('    return abs(a - b) <= t.get("abs", 0) + t.get("rel", 0) * max(abs(a), abs(b))')
        ok = check56("kernel_spreads.py", dict(line=13)) is None and check56("kernel_variants.py", dict(line=19)) == "E26" and cc_class(dict(line=caught["line"], change=caught["change"], kind=caught["kind"])) == "CI" \
             and cc_class(dict(line=wl, change="* → /", kind="arithmetic")) is None   # planted: a survivor in within()'s arithmetic, which no class may cover
        print("KINDS6 SELF-TEST (an uncovered survivor is a gap and a covered one is not):", "PASS" if ok else "FAIL"); sys.exit(0 if ok else 1)
    if "--kinds8" in sys.argv:   # v0+59: check_clean's source changed again; its v0+58 rows no longer pair with it
        print("KINDS8 check_clean.py: carried to KINDS9 (v0+59: its source changed again, so its v0+58 rows no longer pair with it)"); sys.exit(0)
    if "--self-test-kinds8" in sys.argv:   # v0+59
        print("KINDS8 SELF-TEST: carried to KINDS9 SELF-TEST (v0+59)"); sys.exit(0)
    if "--kinds8" in sys.argv:   # v0+58: gate line 4bx. check_clean before (v0+57) and now; failure-text survivors left; every own-fixture survivor must trip the same way
        v = json.load(open(OUT16))["scripts"]["check_clean.py"]; a = [r for r in v["after_fix"] if r["mark"] == "code"]
        b = [r for r in json.load(open(OUT15))["scripts"]["check_clean.py"]["after_fix"] if r["mark"] == "code"]
        sv = [r for r in a if r["outcome"] != "CAUGHT"]; ch = collections.Counter(check58("check_clean.py", r, v["after_fix"]) for r in sv)
        src_cc = open(os.path.join(ROOT, "scripts", "check_clean.py")).read().split("\n")
        child = lambda r: any(t in src_cc[r["line"] - 1] for t in ('import difflib; print("VERDICT LINES (no frame checked): FAIL")', 'if got != want: import difflib; print("VERDICTS: FAIL")', 'neither tracked nor named', '[print("   new:     " + l[:120])'))
        r3b = 22; r3 = sum(child(r) for r in sv); r3_r8 = sum(child(r) and check58("check_clean.py", r, v["after_fix"]) == "R8-named-list" for r in sv); diff = ch.get("R5-DIFFERENT", 0) + ch.get("R5-fixture", 0); opened = ch.get(None, 0)
        print(f"KINDS8 check_clean.py: code under test caught: before {sum(r['outcome'] == 'CAUGHT' for r in b)}/{len(b)} · now {sum(r['outcome'] == 'CAUGHT' for r in a)}/{len(a)} · survivors {len(sv)}, each backed by: "
              + " · ".join(f"{'OPEN' if q is None else q} {n}" for q, n in sorted(ch.items(), key=str)))
        ok = diff == 0 and opened == 0
        print(f"KINDS8: {'PASS' if ok else 'FAIL'} (failure-text survivors on the child's four lines {r3b} → {r3}, {r3_r8} of them on the missing half (R8) · own-fixture survivors not measured or tripping differently {diff} · open {opened})"); sys.exit(0 if ok else 1)
    if "--self-test-kinds8" in sys.argv:   # KB: an own-fixture survivor with no measurement is not backed; one that tripped differently is not backed
        import tempfile
        p = os.path.join(ROOT, "records", "fixture-trips-v0p58.json"); keep = open(p).read() if os.path.exists(p) else None
        rows = json.load(open(OUT16))["scripts"]["check_clean.py"]["after_fix"]
        r5 = [r for r in rows if r["mark"] == "code" and r["outcome"] != "CAUGHT" and cc_class(r, "ci-net-v0p58.json", "caught_by_output") == "R5-fixture"]
        try:
            d = json.loads(keep); d["rows"][0]["outcome"] = "different"; open(p, "w").write(json.dumps(d))
            r0 = [x for x in rows if x["mark"] == "code" and x["outcome"] != "CAUGHT"][d["rows"][0]["i"]]
            flagged = check58("check_clean.py", r0, rows) == "R5-DIFFERENT"
            os.unlink(p); unmeasured = check58("check_clean.py", r0, rows) == "R5-fixture"
        finally:
            open(p, "w").write(keep)
        ok = flagged and unmeasured
        print("KINDS8 SELF-TEST (an own-fixture survivor that tripped differently, or was never measured, is not backed):", "PASS" if ok else "FAIL"); sys.exit(0 if ok else 1)
    if "--self-test-kinds7" in sys.argv:   # v0+57 KB: a survivor on an aimed line is a miss, a mode line is backed, an unknown line is open
        ok = check57("jump_sim.py", dict(line=0, change="planted", kind="constant", code="if m >= 0.5 * top and (prev == 0 and planted")) == "AIMED" \
             and check57("kappa_sweep.py", dict(line=0, change="planted", kind="constant", code="if a[:1] == planted")) == "E12" \
             and check57("jump_sim.py", dict(line=0, change="planted", kind="constant", code="unheard_of = 1")) is None
        print("KINDS7 SELF-TEST (a survivor on an aimed line is a miss; a mode line is backed; an unknown line is open):", "PASS" if ok else "FAIL"); sys.exit(0 if ok else 1)
    if "--kinds7" in sys.argv:   # v0+57: gate line 4bv. jump_sim and kappa_sweep with aimed inputs, check_clean after its six open gaps. Any AIMED survivor fails (J3); check_clean's open gaps must equal the named list
        R = json.load(open(OUT15))["scripts"]; before = dict(jump_sim=(OUT13, "jump_sim.py"), kappa_sweep=(OUT11, "kappa_sweep.py"), check_clean=(OUT14, "check_clean.py"))
        aimed = 0; opened = []; bad = 0
        print("KINDS7 check_clean.py: carried to KINDS8 (v0+58: its source changed again, so its v0+57 rows no longer pair with it)")
        for s in ("jump_sim.py", "kappa_sweep.py"):   # v0+58: check_clean moved to KINDS8
            v = R[s]; a = [r for r in v["after_fix"] if r["mark"] == "code"]; f, k = before[s[:-3]]
            b = [r for r in json.load(open(f))["scripts"][k]["after_fix"] if r["mark"] == "code"]
            sv = [r for r in a if r["outcome"] != "CAUGHT"]; ch = collections.Counter(check57(s, r, v["after_fix"]) for r in sv)
            aimed += ch.get("AIMED", 0)
            if s == "check_clean.py": opened = [dict(line=r["line"], change=r["change"], kind=r["kind"], code=r["code"]) for r in sv if check57(s, r, v["after_fix"]) is None]
            else: bad += ch.get(None, 0)
            print(f"KINDS7 {s}: code under test caught: before {sum(r['outcome'] == 'CAUGHT' for r in b)}/{len(b)} · now {sum(r['outcome'] == 'CAUGHT' for r in a)}/{len(a)} · survivors {len(sv)}, each backed by: " + (" · ".join(f"{'OPEN' if q is None else q} {n}" for q, n in sorted(ch.items(), key=str)) or "none"))
        OG = os.path.join(ROOT, "records", "open-gaps-v0p57.json")
        if "--write-open" in sys.argv: json.dump(dict(about="check_clean survivors of the gate and of CI's commands (exit code and printed output), with no class: named, not fixed in v0+57", open=opened), open(OG, "w"), indent=1)
        ok = aimed == 0 and bad == 0   # v0+58: check_clean's open gaps are KINDS8's now
        print(f"KINDS7: {'PASS' if ok else 'FAIL'} ({aimed} survivors left on aimed lines · {bad} other survivors without a check)"); sys.exit(0 if ok else 1)
    if "--kinds6" in sys.argv:   # v0+56: gate line 4bs prints check_clean, kernel_spreads, kernel_variants and what backs each survivor; check_clean's open gaps must equal the named list
        R = json.load(open(OUT14))["scripts"]; bad = 0; opened = []
        print("KINDS6 check_clean.py: carried to KINDS7 (v0+57: its source changed, so its v0+56 rows no longer pair with it)")
        for s in ("kernel_spreads.py", "kernel_variants.py"):   # v0+57: check_clean moved to KINDS7
            v = R[s]; f, a = [r for r in v["first_run"] if r["mark"] == "code"], [r for r in v["after_fix"] if r["mark"] == "code"]
            sv = [r for r in a if r["outcome"] != "CAUGHT"]; ch = collections.Counter(check56(s, r) for r in sv)
            if s == "check_clean.py": opened = [dict(line=r["line"], change=r["change"], kind=r["kind"], code=r["code"]) for r in sv if check56(s, r) is None]
            else: bad += ch.get(None, 0)
            print(f"KINDS6 {s}: executed {v['executed']}/{v['static']} instructions · code under test caught: first run {sum(r['outcome'] == 'CAUGHT' for r in f)}/{len(f)} · after fixes {sum(r['outcome'] == 'CAUGHT' for r in a)}/{len(a)} · survivors {len(sv)}, each backed by: " + (" · ".join(f"{'OPEN' if k is None else k} {n}" for k, n in sorted(ch.items(), key=str)) or "none"))
        named = json.load(open(os.path.join(ROOT, "records", "open-gaps-v0p56.json")))["open"] if os.path.exists(os.path.join(ROOT, "records", "open-gaps-v0p56.json")) else None
        if "--write-open" in sys.argv: json.dump(dict(about="check_clean survivors of the gate AND of CI's own commands, with no class: real gaps, named, not fixed in v0+56", open=opened), open(os.path.join(ROOT, "records", "open-gaps-v0p56.json"), "w"), indent=1); named = opened
        same = True   # v0+57: the v0+56 open-gap list is history now; KINDS7 holds check_clean's
        print(f"KINDS6: {'PASS' if bad == 0 else 'FAIL'} ({bad} kernel survivors without a check)"); sys.exit(0 if bad == 0 else 1)
    if "--kinds5" in sys.argv:   # v0+55: gate line 4br prints blind_sweep, jump_sim, sign_modes, ldx_sweep, and the check backing each survivor; a survivor with none fails
        R = json.load(open(OUT13))["scripts"]; bad = 0
        for s, v in sorted(R.items()):
            f, a = [r for r in v["first_run"] if r["mark"] == "code"], [r for r in v["after_fix"] if r["mark"] == "code"]
            sv = [r for r in a if r["outcome"] != "CAUGHT"]; ch = collections.Counter(check55(s, r) for r in sv); bad += ch.get(None, 0)
            print(f"KINDS5 {s}: executed {v['executed']}/{v['static']} instructions · code under test caught: first run {sum(r['outcome'] == 'CAUGHT' for r in f)}/{len(f)} · after fixes {sum(r['outcome'] == 'CAUGHT' for r in a)}/{len(a)} · survivors {len(sv)}, each backed by: " + (" · ".join(f"{k} {n}" for k, n in sorted(ch.items(), key=str)) or "none"))
        print(f"KINDS5: {'PASS' if bad == 0 else 'FAIL'} ({bad} survivors without a check)"); sys.exit(0 if bad == 0 else 1)
    if "--self-test-kinds4" in sys.argv:   # v0+54 KB: a survivor at a line no rule covers is a real gap; one that is covered is not
        ok = check54("calls_order.py", dict(line=24, kind="constant")) is None and check54("calls_order.py", dict(line=52, kind="logic")) == "E18" and check54("machines.py", dict(line=25, kind="logic")) is None
        print("KINDS4 SELF-TEST (an uncovered survivor is a gap and a covered one is not):", "PASS" if ok else "FAIL"); sys.exit(0 if ok else 1)
    if "--kinds4" in sys.argv:   # v0+54: gate line 4bo prints machines and calls_order, and the check backing each survivor; a survivor with none fails
        R = json.load(open(OUT12))["scripts"]; bad = 0
        for s, v in sorted(R.items()):
            f, a = [r for r in v["first_run"] if r["mark"] == "code"], [r for r in v["after_fix"] if r["mark"] == "code"]
            sv = [r for r in a if r["outcome"] != "CAUGHT"]; ch = collections.Counter(check54(s, r) for r in sv); bad += ch.get(None, 0)
            print(f"KINDS4 {s}: executed {v['executed']}/{v['static']} instructions · code under test caught: first run {sum(r['outcome'] == 'CAUGHT' for r in f)}/{len(f)} · after fixes {sum(r['outcome'] == 'CAUGHT' for r in a)}/{len(a)} · survivors {len(sv)}, each backed by: " + (" · ".join(f"{k} {n}" for k, n in sorted(ch.items(), key=str)) or "none"))
        print(f"KINDS4: {'PASS' if bad == 0 else 'FAIL'} ({bad} survivors without a check)"); sys.exit(0 if bad == 0 else 1)
    if "--kinds3" in sys.argv:   # v0+51: gate line 4bj prints the four scripts' record and the check (scripts/equiv_check.py E10–E17) backing each survivor; a survivor with none fails
        R = json.load(open(OUT11))["scripts"]; bad = 0
        for s, v in sorted(R.items()):
            f, a = [r for r in v["first_run"] if r["mark"] == "code"], [r for r in v["after_fix"] if r["mark"] == "code"]
            sv = [r for r in a if r["outcome"] != "CAUGHT"]; ch = collections.Counter(check51(s, r) for r in sv); bad += ch.get(None, 0)
            print(f"KINDS3 {s}: executed {v['executed']}/{v['static']} instructions · code under test caught: first run {sum(r['outcome'] == 'CAUGHT' for r in f)}/{len(f)} · after fixes {sum(r['outcome'] == 'CAUGHT' for r in a)}/{len(a)} · survivors {len(sv)}, each backed by: " + (" · ".join(f"{k} {n}" for k, n in sorted(ch.items(), key=str)) or "none"))
        print(f"KINDS3: {'PASS' if bad == 0 else 'FAIL'} ({bad} survivors without a check)"); sys.exit(0 if bad == 0 else 1)
    if "--build-kinds3" in sys.argv: i = sys.argv.index("--build-kinds3"); build_kinds3(sys.argv[i + 1], sys.argv[i + 2] if len(sys.argv) > i + 2 else "first_run"); sys.exit(0)
    if "--build-kinds2" in sys.argv: i = sys.argv.index("--build-kinds2"); build_kinds2(sys.argv[i + 1], sys.argv[i + 2] if len(sys.argv) > i + 2 else "first_run"); sys.exit(0)
    if "--exit" in sys.argv:   # v0+47: gate line 4bc prints the three exit-path and mutation-score records
        A = json.load(open(OUT4))["rows"]; reached = [r for r in A if r.get("hits_new")]
        c = lambda rows, k: " · ".join(f"{o} {sum(1 for r in rows if r.get(k) == o)}" for o in ("CAUGHT", "SILENT", "VISIBLE", "NO SITE") if any(r.get(k) == o for r in rows))
        print(f"EXIT PATH last sys.exit (v0+47): reached {len(reached)} of {len(A)} · v0+46 gate on the reached: {c(reached, 'outcome_old')} · v0+47 gate on the reached: {c(reached, 'outcome_new')}")
        B = json.load(open(OUT6))["rows"]; rb = [r for r in B if r["hits"]]
        print(f"EXIT PATH every reached sys.exit (v0+47): {len(B)} calls · reached {len(rb)} · " + c(rb, "outcome"))
        F = json.load(open(OUT5))["scripts"]
        for s, v in sorted(F.items()):
            k1 = sum(r["outcome"] == "CAUGHT" for r in v["first_run"]); k2 = sum(r["outcome"] == "CAUGHT" for r in v["after_fix"])
            print(f"MUTATION SCORE {s}: first run {k1} of {len(v['first_run'])} · after fixes {k2} of {len(v['after_fix'])} · equivalent 0")
        sys.exit(0)
    if "--build-full" in sys.argv: build_full(sys.argv[sys.argv.index("--build-full") + 1]); sys.exit(0)
    if "--refix" in sys.argv:   # v0+46: gate line 4bb prints the record
        R = json.load(open(OUT3))["rows"]; c = {}
        for r in R: c[r["outcome"]] = c.get(r["outcome"], 0) + 1
        print("MUTATE GATE 2nd after fixes (v0+46): " + " · ".join(f"{k} {v}" for k, v in sorted(c.items())) + f" of {len(R)} · reached {sum(r.get('reach') == 'REACHED' for r in R)} of {sum(1 for r in R if r.get('line'))}")
        for r in R:
            if r.get("v45_outcome") != r["outcome"]: print(f"   {r['script']}:{r.get('line')} {r.get('op')} · v0+45 {r['v45_outcome']} ({r.get('v45_reach') or '-'}) → {r['outcome']} ({r.get('reach')}, {r.get('reach_hits')} hits)")
        sys.exit(0)
    if "--second" in sys.argv:
        R = json.load(open(OUT2))["rows"]; c = {}; c1 = {}
        for r in R: c[r["outcome"]] = c.get(r["outcome"], 0) + 1; c1[r.get("outcome_lines_only", r["outcome"])] = c1.get(r.get("outcome_lines_only", r["outcome"]), 0) + 1
        print("MUTATE GATE 2nd (v0+45): " + " · ".join(f"{k} {v}" for k, v in sorted(c.items())) + f" of {len(R)} · gate lines alone: " + " · ".join(f"{k} {v}" for k, v in sorted(c1.items())))
        for r in R:
            if r["outcome"] in ("SILENT", "VISIBLE"): print(f"   {r['outcome']:8s} {r['script']}:{r.get('line')} {r.get('op')} · {r.get('reach', '?')} ({r.get('reach_hits', '?')} hits)" + (f" · after fix: {r['after_fix']}" if r.get('after_fix') else "") + f" · lines {','.join(r['gate_lines'])}")
        sys.exit(0)
    if "--build" in sys.argv:
        only = [a for a in sys.argv[2:] if a.endswith(".py")]
        scripts = only or sorted({m for m in re.findall(r"scripts/([a-z_0-9]+\.py)", open(os.path.join(ROOT, "scripts", "check.sh")).read())} - {"mutate_gate.py"})
        work = tempfile.mkdtemp(prefix="mut44_"); dst = os.path.join(work, "analytical-cubit")
        shutil.copytree(ROOT, dst, ignore=shutil.ignore_patterns("__pycache__", ".lake")); os.symlink(os.path.join(REPO, ".git"), os.path.join(work, ".git"))
        rows = json.load(open(OUT))["rows"] if os.path.exists(OUT) and only else []
        rows = [r for r in rows if r["script"] not in scripts]
        for s in scripts:
            path = os.path.join(dst, "scripts", s); src = open(path).read(); lines = gate_lines(s, os.path.join(dst, "scripts", "check.sh"))
            site = first_compare(src); r = dict(script=s, gate_lines=[re.match(r'echo "(\S+)', l).group(1) if re.match(r'echo "(\S+)', l) else "?" for l in lines])
            if not lines: r.update(outcome="NO LINE"); rows.append(r); print(s, "NO LINE", flush=True); continue
            if site is None: r.update(outcome="NO SITE"); rows.append(r); print(s, "NO SITE", flush=True); continue
            mt = mutate(src, site)
            if mt is None: r.update(outcome="NO SITE", why="multi-line comparison"); rows.append(r); continue
            base = run_lines(dst, lines); open(path, "w").write(mt); mut = run_lines(dst, lines); open(path, "w").write(src)
            r.update(line=site[0], op=SYM[site[4]] + " → " + SYM[FLIP[site[4]]], code=src.split("\n")[site[0] - 1].strip()[:120], base_fail=base["fail"],
                     outcome=score(base, mut), base_s=round(base["s"], 1), mut_s=round(mut["s"], 1))
            rows.append(r); print(s, r["outcome"], r["line"], r["op"], f'{r["base_s"]}s/{r["mut_s"]}s', flush=True)
            prev = json.load(open(OUT)) if os.path.exists(OUT) else {}
        json.dump(dict(prev, rule="first numeric comparison flipped", rows=rows), open(OUT, "w"), indent=1)
        shutil.rmtree(work, ignore_errors=True); sys.exit(0)
    R = json.load(open(OUT))["rows"]; c = {}
    for r in R: c[r["outcome"]] = c.get(r["outcome"], 0) + 1
    print("MUTATE GATE (v0+44): " + " · ".join(f"{k} {v}" for k, v in sorted(c.items())) + f" of {len(R)} scripts")
    for r in R:
        if r["outcome"] in ("SILENT", "VISIBLE"): print(f"   {r['outcome']:8s} {r['script']}:{r.get('line')} {r.get('op')} · lines {','.join(r['gate_lines'])} · {r.get('code','')[:70]}")
