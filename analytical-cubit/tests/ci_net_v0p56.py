#!/usr/bin/env python3
"""v0+56: the second net. check_clean's gate lines run 10 of its modes; CI's post-gate steps run 15 commands (the workflow, lines 48-64).
A check_clean mutant that survives the gate may still be caught by CI. This runs each surviving mutant (records/mutants-v0p56-kinds.json)
through CI's commands, in a clean checkout of HEAD, against a real gate log, and records which command (if any) catches it.
  ci_net_v0p56.py LOG          write records/ci-net-v0p56.json (LOG: a real gate log whose verdicts match records/verdicts.txt at HEAD)
  ci_net_v0p56.py --print      the summary line (gate line 4bs)"""
import json, os, re, subprocess, sys, tempfile, shutil
HERE = os.path.dirname(os.path.abspath(__file__)); AC = os.path.dirname(HERE); sys.path.insert(0, os.path.join(AC, "scripts"))
OUT = os.path.join(AC, "records", "ci-net-v0p56.json")
def ci_commands(log):
    """CI's check_clean commands, read from the workflow, not typed here"""
    wf = open(os.path.join(AC, "..", ".github", "workflows", "analytical-cubit-gate.yml")).read()
    cmds = [l.split("#")[0].split() for l in wf.split("\n") if "analytical-cubit/scripts/check_clean.py" in l]
    return [[a.replace("/tmp/gate.log", log) for a in c[2:]] for c in cmds]
if __name__ == "__main__":
    if sys.argv[1:] == ["--print"]:
        d = json.load(open(OUT)); c = d["caught_by"]
        print(f"CI NET check_clean.py: {d['survivors']} gate survivors run through CI's {d['commands']} check_clean commands · caught by CI {sum(c.values())} "
              f"({' · '.join(f'{k} {v}' for k, v in sorted(c.items()))}) · survive both {d['survive_both']} · base runs exit 0 on all {d['commands']}: {d['base_ok']}")
        sys.exit(0)
    import mutate_gate as M
    log = os.path.abspath(sys.argv[1]); wt = tempfile.mkdtemp(prefix="cinet56_")
    subprocess.run(["git", "-C", os.path.join(AC, ".."), "worktree", "add", "--detach", wt, "HEAD"], capture_output=True, check=True)
    try:
        ROOTLINE = 'ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")'
        src = open(os.path.join(AC, "scripts", "check_clean.py")).read(); assert src.count(ROOTLINE) == 1   # the script under test is this tree's; the records it reads are HEAD's
        pin = lambda s: s.replace(ROOTLINE, f'ROOT = {os.path.join(wt, "analytical-cubit")!r}')
        e = json.load(open(os.path.join(AC, "records", "mutants-v0p56-kinds.json")))["scripts"]["check_clean.py"]; rows = e.get("after_fix") or e["first_run"]
        muts = M.kind_mutants(src) + M.float_mutants(src); assert len(rows) == len(muts) and all(r["line"] == m[4] and r["change"] == m[5] for r, m in zip(rows, muts))
        cmds = ci_commands(log); scratch = tempfile.mkdtemp(prefix="cinet56s_"); f = os.path.join(scratch, "check_clean.py")
        def run(text):
            open(f, "w").write(text); rcs = []
            for c in cmds:
                try: rcs.append(subprocess.run([sys.executable, f, *c], capture_output=True, text=True, timeout=120).returncode)
                except subprocess.TimeoutExpired: rcs.append("timeout")
            return rcs
        base = run(pin(src)); out = []; caught = {}
        for r, m in zip(rows, muts):
            if r.get("mark") != "code" or r["outcome"] == "CAUGHT": continue
            rcs = run(pin(M.apply_kind(src, m))); hit = next((" ".join(c[:1]) or "(no args)" for c, a, b in zip(cmds, base, rcs) if a != b), None)
            out.append(dict(line=r["line"], change=r["change"], kind=r["kind"], caught_by=hit)); caught[hit] = caught.get(hit, 0) + 1 if hit else caught.get(hit, 0)
        cb = {k: v for k, v in caught.items() if k}
        json.dump(dict(log=os.path.basename(log), commands=len(cmds), base=base, base_ok=all(x == 0 for x in base), survivors=len(out),
                       caught_by=cb, survive_both=sum(1 for o in out if not o["caught_by"]), rows=out), open(OUT, "w"), indent=1)
        shutil.rmtree(scratch, ignore_errors=True); print(f"wrote {OUT}: base {base}")
    finally:
        subprocess.run(["git", "-C", os.path.join(AC, ".."), "worktree", "remove", "--force", wt], capture_output=True)
