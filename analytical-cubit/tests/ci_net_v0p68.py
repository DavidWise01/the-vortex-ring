#!/usr/bin/env python3
"""v0+68: rerun on v0+68's source (the sweeps stop early). v0+67: rerun on v0+67's source (an outside-edge probe). v0+66: rerun on v0+66's source (a margin probe in the class sweeps). v0+64: rerun on v0+64's source (two synthetic classes in the class sweeps). v0+63: rerun on v0+63's source (every child run reads every list). v0+62: rerun on v0+62's source (rows checked on every child run). v0+61: rerun on v0+61's source (fixture 2's row checked against the log's table). v0+60: rerun on v0+60's source (each self-test mode has a second planted case). v0+59: rerun on v0+59's source (its self-tests count the rows each plant moved). v0+58: rerun on v0+58's source (its self-tests now read their children's failure text). v0+57: the second net, reading output too (v0+56 compared exit codes only). v0+56: the second net. check_clean's gate lines run 10 of its modes; CI's post-gate steps run 15 commands (the workflow, lines 48-64).
A check_clean mutant that survives the gate may still be caught by CI. This runs each surviving mutant (records/mutants-v0p56-kinds.json)
through CI's commands, in a clean checkout of HEAD, against a real gate log, and records which command (if any) catches it.
  ci_net_v0p56.py LOG          write records/ci-net-v0p56.json (LOG: a real gate log whose verdicts match records/verdicts.txt at HEAD)
  ci_net_v0p56.py --print      the summary line (gate line 4bs)"""
import json, os, re, subprocess, sys, tempfile, shutil
HERE = os.path.dirname(os.path.abspath(__file__)); AC = os.path.dirname(HERE); sys.path.insert(0, os.path.join(AC, "scripts"))
OUT = os.path.join(AC, "records", "ci-net-v0p68.json")
def ci_commands(log):
    """CI's check_clean commands, read from the workflow, not typed here"""
    wf = open(os.path.join(AC, "..", ".github", "workflows", "analytical-cubit-gate.yml")).read()
    cmds = [l.split("#")[0].split() for l in wf.split("\n") if "analytical-cubit/scripts/check_clean.py" in l]
    return [[a.replace("/tmp/gate.log", log) for a in c[2:]] for c in cmds]
if __name__ == "__main__":
    if sys.argv[1:] == ["--print"]:
        d = json.load(open(OUT)); c = d["caught_by"]
        co = d["caught_by_output"]
        print(f"CI NET v0+68 check_clean.py: {d['survivors']} gate survivors through CI's {d['commands']} check_clean commands · by exit code {sum(c.values())} · "
              f"by exit code or printed output {sum(co.values())} (+{sum(co.values()) - sum(c.values())}) · survive both {d['survive_both']} · base exit 0 on all: {d['base_ok']}")
        sys.exit(0)
    import mutate_gate as M
    log = os.path.abspath(sys.argv[1]); wt = tempfile.mkdtemp(prefix="cinet58_")
    subprocess.run(["git", "-C", os.path.join(AC, ".."), "worktree", "add", "--detach", wt, "HEAD"], capture_output=True, check=True)
    try:
        ROOTLINE = 'ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")'
        src = open(os.path.join(AC, "scripts", "check_clean.py")).read(); assert src.count(ROOTLINE) == 1   # the script under test is this tree's; the records it reads are HEAD's
        pin = lambda s: s.replace(ROOTLINE, f'ROOT = {os.path.join(wt, "analytical-cubit")!r}')
        e = json.load(open(os.path.join(AC, "records", "mutants-v0p68-kinds.json")))["scripts"]["check_clean.py"]; rows = e["after_fix"]
        muts = M.kind_mutants(src) + M.float_mutants(src); assert len(rows) == len(muts) and all(r["line"] == m[4] and r["change"] == m[5] for r, m in zip(rows, muts))
        cmds = ci_commands(log); scratch = tempfile.mkdtemp(prefix="cinet58s_"); f = os.path.join(scratch, "check_clean.py")
        import re as _re
        norm = lambda t: [_re.sub(r"/tmp/[A-Za-z0-9_.-]+", "<TMP>", l) for l in t.replace(os.path.basename(log), "<LOG>").rstrip("\n").split("\n")]
        def run(text):
            open(f, "w").write(text); rcs = []
            for c in cmds:
                try: r = subprocess.run([sys.executable, f, *c], capture_output=True, text=True, timeout=120); rcs.append((r.returncode, norm(r.stdout)))
                except subprocess.TimeoutExpired: rcs.append(("timeout", []))
            return rcs
        base = run(pin(src)); out = []; caught = {}; caught_o = {}
        for r, m in zip(rows, muts):
            if r.get("mark") != "code" or r["outcome"] == "CAUGHT": continue
            rcs = run(pin(M.apply_kind(src, m)))
            hit = next((" ".join(c[:1]) or "(no args)" for c, a, b in zip(cmds, base, rcs) if a[0] != b[0]), None)
            hit_o = next((" ".join(c[:1]) or "(no args)" for c, a, b in zip(cmds, base, rcs) if a != b), None)
            out.append(dict(line=r["line"], change=r["change"], kind=r["kind"], caught_by=hit, caught_by_output=hit_o))
            if hit: caught[hit] = caught.get(hit, 0) + 1
            if hit_o: caught_o[hit_o] = caught_o.get(hit_o, 0) + 1
        json.dump(dict(log=os.path.basename(log), commands=len(cmds), base=[b[0] for b in base], base_ok=all(b[0] == 0 for b in base), survivors=len(out),
                       caught_by=caught, caught_by_output=caught_o, survive_both=sum(1 for o in out if not o["caught_by_output"]), rows=out), open(OUT, "w"), indent=1)
        shutil.rmtree(scratch, ignore_errors=True); print(f"wrote {OUT}: base {base}")
    finally:
        subprocess.run(["git", "-C", os.path.join(AC, ".."), "worktree", "remove", "--force", wt], capture_output=True)
