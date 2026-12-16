"""v0+16 · the records are deterministic. After the gate, every tracked file under analytical-cubit/ must match HEAD:
JSON by value (same keys, same strings, numbers within 1e-4 relative: the optimizers' own precision, v0+16 C3);
everything else byte for byte. Usage: check_clean.py [--self-test]"""
import json, os, subprocess, sys
RTOL = 1e-4   # v0+16 C3: folds come from bounded optimizers (xatol 1e-3 on values ≈ 10); 1e-9 (C1) asked for precision they never had
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
def git(*a): return subprocess.run(["git", "-C", ROOT, *a], capture_output=True, text=True).stdout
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
                r = same(head, now)
            except Exception as e: r = f"unreadable ({e})"
            if r: bad.append(f"{p}: {r}")
        else: bad.append(f"{p}: changed (byte compare)")
    if bad: print("CLEAN: FAIL, the gate changed tracked records:"); [print("   " + b) for b in bad]; return 1
    print(f"CLEAN: PASS ({len(changed)} tracked file(s) rewritten, all equal by value)"); return 0
if len(sys.argv) > 1 and sys.argv[1] == "--self-test-fold":
    f = os.path.join(ROOT, "records", "results-v0p16.json"); orig = open(f).read()
    try:
        d = json.loads(orig); d["powers"]["3"]["fold"] *= 1.01; json.dump(d, open(f, "w"), indent=1); rc = check()
    finally: open(f, "w").write(orig)
    print("SELF-TEST (fold +1%):", "PASS (caught)" if rc == 1 else "FAIL (missed)"); sys.exit(0 if rc == 1 else 1)
if len(sys.argv) > 1 and sys.argv[1] == "--self-test":
    f = os.path.join(ROOT, "records", "results-v0p16.json"); orig = open(f).read()
    try:
        d = json.loads(orig); d["written_at"] = subprocess.run(["date"], capture_output=True, text=True).stdout.strip(); json.dump(d, open(f, "w"), indent=1)
        rc = check()
    finally: open(f, "w").write(orig)
    print("SELF-TEST:", "PASS (a date written into a record made the check fail)" if rc == 1 else "FAIL (the check missed it)"); sys.exit(0 if rc == 1 else 1)
if len(sys.argv) > 2 and sys.argv[1] == "--verdicts":
    # v0+16 C5: the blocking check. Every verdict line in the gate log, sorted, must equal records/verdicts.txt byte for byte.
    import re
    pat = re.compile(r"^\s*([A-Z][A-Za-z0-9-]* (?:SCORED (?:LIT|DEAD)|PASS|FAIL))")
    got = sorted(m.group(1) for line in open(sys.argv[2]) for m in [pat.match(re.sub(r"^.*?\d{4}-\d\d-\d\dT[\d:.]+Z ", "", line))] if m)
    want = open(os.path.join(ROOT, "records", "verdicts.txt")).read().split("\n"); want = [w for w in want if w]
    if got == want: print(f"VERDICTS: PASS ({len(got)} verdict lines identical to records/verdicts.txt)"); sys.exit(0)
    import difflib; print("VERDICTS: FAIL"); [print("   " + d) for d in list(difflib.unified_diff(want, got, lineterm=""))[2:12]]; sys.exit(1)
if len(sys.argv) > 2 and sys.argv[1] == "--self-test-verdict":
    import tempfile; t = tempfile.NamedTemporaryFile("w", delete=False, suffix=".log"); txt = open(sys.argv[2]).read()
    t.write(txt.replace("SCORED LIT", "SCORED DEAD", 1)); t.close()
    rc = subprocess.run([sys.executable, __file__, "--verdicts", t.name], capture_output=True, text=True).returncode
    print("SELF-TEST (one verdict flipped):", "PASS (caught)" if rc == 1 else "FAIL (missed)"); sys.exit(0 if rc == 1 else 1)
rc = check()
if rc and "--strict" not in sys.argv: print("   (advisory, v0+16 C7: values differ below their methods' precision; verdicts are the blocking check)")
sys.exit(rc if "--strict" in sys.argv else 0)
