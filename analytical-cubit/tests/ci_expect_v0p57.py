#!/usr/bin/env python3
"""v0+57: CI reads output, not only exit codes. Every check_clean command in the workflow (read from the workflow, not typed here) is run,
and its exit code and printed lines are compared with records/ci-expect-v0p57.json. Two things are normalised, by rule, before comparing:
the real log's file name (→ <LOG>) and temporary paths (→ <TMP>). Nothing else is.
  ci_expect_v0p57.py LOG               CI: compare; exit 1 on any difference, naming the command and the first differing line
  ci_expect_v0p57.py --write LOG       write the record (run in a clean checkout of the commit being recorded)
  ci_expect_v0p57.py --self-test LOG   known-bad: a copy of check_clean with one word changed in one printed message must pass every
                                       exit-code check and fail this one; the unchanged copy must pass both
  ci_expect_v0p57.py --cover           the record holds exactly the workflow's commands (gate line 4bu), with its own known-bad"""
import json, os, re, subprocess, sys, tempfile, shutil
HERE = os.path.dirname(os.path.abspath(__file__)); AC = os.path.dirname(HERE)
REC = os.path.join(AC, "records", "ci-expect-v0p57.json"); WF = os.path.join(AC, "..", ".github", "workflows", "analytical-cubit-gate.yml")
def commands():
    out = []
    for l in open(WF).read().split("\n"):
        if "analytical-cubit/scripts/check_clean.py" in l: out.append(l.split("#")[0].split()[2:])
    return out
def key(c): return " ".join(c).replace("/tmp/gate.log", "<LOG>")
def norm(text, log):
    text = text.replace(os.path.basename(log), "<LOG>") if log else text
    return [re.sub(r"/tmp/[A-Za-z0-9_.-]+", "<TMP>", l) for l in text.rstrip("\n").split("\n")]
def run_all(script, log):
    got = {}
    for c in commands():
        a = [x.replace("/tmp/gate.log", log) for x in c]
        r = subprocess.run([sys.executable, script, *a], capture_output=True, text=True, timeout=300)
        got[key(c)] = dict(exit=r.returncode, out=norm(r.stdout, log))
    return got
def compare(got, want):
    bad = []
    for k in sorted(set(got) | set(want)):
        g, w = got.get(k), want.get(k)
        if g is None or w is None: bad.append(f"{k}: {'not run' if g is None else 'no expectation'}"); continue
        if g["exit"] != w["exit"]: bad.append(f"{k}: exit {g['exit']}, expected {w['exit']}")
        elif g["out"] != w["out"]:
            i = next((j for j, (x, y) in enumerate(zip(g["out"], w["out"])) if x != y), min(len(g["out"]), len(w["out"])))
            bad.append(f"{k}: line {i + 1} differs: {(g['out'][i] if i < len(g['out']) else '<none>')[:90]!r}")
    return bad
CC = os.path.join(AC, "scripts", "check_clean.py")
if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["--cover"]:
        want = json.load(open(REC))["commands"]; have = {key(c) for c in commands()}
        ok = set(want) == have
        missing = sorted(have)[1:]; kb = set(want) != set(missing)   # known-bad: one command left out of the list must not cover
        print(f"CI EXPECT COVER: {'PASS' if ok and kb else 'FAIL'} ({len(have)} workflow commands, {len(want)} expected · one command dropped from the list is caught: {kb})")
        sys.exit(0 if ok and kb else 1)
    if a[:1] == ["--write"]:
        log = os.path.abspath(a[1]); got = run_all(CC, log)
        json.dump(dict(about="v0+57: each CI check_clean command's exit code and printed lines, normalised (<LOG> for the log's name, <TMP> for temporary paths)", commands=got), open(REC, "w"), indent=1)
        print(f"wrote {REC}: {len(got)} commands, exits {sorted({v['exit'] for v in got.values()})}"); sys.exit(0)
    if a[:1] == ["--self-test"]:
        log = os.path.abspath(a[1]); want = json.load(open(REC))["commands"]
        src = open(CC).read(); OLD, NEW = 'print("REPORT: no number moved")', 'print("REPORT: no number changed")'
        assert src.count(OLD) == 1, "the planted message's text moved"
        d = tempfile.mkdtemp(); sc = os.path.join(AC, "scripts", "_cc_ci_expect_kb.py")
        try:
            open(sc, "w").write(src.replace(OLD, NEW)); bad_run = run_all(sc, log)
            open(sc, "w").write(src); good_run = run_all(sc, log)
        finally:
            os.unlink(sc); shutil.rmtree(d, ignore_errors=True)
        exits_same = all(bad_run[k]["exit"] == want[k]["exit"] for k in want); caught = compare(bad_run, want); control = compare(good_run, want)
        ok = exits_same and len(caught) == 1 and "--report" in caught[0] and control == []
        print(f"CI EXPECT SELF-TEST (one word changed in one printed message): {'PASS' if ok else 'FAIL'} · every exit code unchanged: {exits_same} · output check names {len(caught)} command"
              f"{': ' + caught[0][:70] if caught else ''} · the unchanged copy differs on {len(control)}")
        sys.exit(0 if ok else 1)
    log = os.path.abspath(a[0]); bad = compare(run_all(CC, log), json.load(open(REC))["commands"])
    for b in bad: print("   " + b)
    print(f"CI EXPECT: {'PASS' if not bad else 'FAIL'} ({len(commands())} check_clean commands, exit code and every printed line compared; {len(bad)} differ)")
    sys.exit(0 if not bad else 1)
