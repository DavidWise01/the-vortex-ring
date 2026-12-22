#!/usr/bin/env python3
"""v0+71: does any of check_clean's six gate lines write outside its own copy? (calls H1, H2.) Each line runs alone in a fresh copy of
the folder, with its own TMPDIR and HOME, after a stamp file is touched. Then find lists every path newer than the stamp under /tmp, /root
and the real repo (its .git included, which the copies share through a link). The line's own copy, TMPDIR and HOME are allowed and only
counted; the harness's folders (/tmp/claude-*, /root/.claude*) are left out, because the harness writes there while anything runs.
  isolate_v0p71.py               the six lines (gate line 4cn)
  isolate_v0p71.py --self-test   known-bad: a planted line that touches a fixed /tmp path is named with the path; 4ay, run beside it, stays clean"""
import os, re, shutil, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); AC = os.path.dirname(HERE); REPO = os.path.dirname(AC); sys.path.insert(0, os.path.join(AC, "scripts"))
argv = sys.argv[:]; sys.argv = [sys.argv[0]]; import mutate_gate as M; sys.argv = argv
PLANT = "/tmp/isolate_planted_v0p71"
lab = lambda l: re.match(r'echo "(\S+)', l).group(1)
def run_one(line):
    work, dst, _ = M.workdir("iso71_"); td = tempfile.mkdtemp(prefix="iso71t_"); hd = tempfile.mkdtemp(prefix="iso71h_"); st = os.path.join(td, "stamp"); open(st, "w").close()
    keep = dict(M.ENV); M.ENV.update(TMPDIR=td, HOME=hd)
    try: r = M.run_lines(dst, [line])
    finally: M.ENV.clear(); M.ENV.update(keep)
    own = (work, td, hd); skip = ["/tmp/claude-*", "/root/.claude*", "/root/.ccr*"]   # the harness and its network proxy write there on their own (v0+71: /root/.ccr-cache-drop)
    cmd = ["find", "/tmp", "/root", REPO, "("] + sum((["-path", p, "-o"] for p in skip + [o for o in own] + [o + "/*" for o in own]), [])[:-1] + [")", "-prune", "-o", "-newer", st, "-print"]
    out = [p for p in subprocess.run(cmd, capture_output=True, text=True).stdout.split("\n") if p and p not in own]
    inside = {o: int(subprocess.run(["bash", "-c", f'find "{o}" -newer "{st}" | wc -l'], capture_output=True, text=True).stdout) for o in own}
    for o in own: shutil.rmtree(o, ignore_errors=True)
    if os.path.exists(PLANT): os.remove(PLANT)
    return dict(fail=r["fail"], outside=out, copy=inside[work], tmp=inside[td] - 0, home=inside[hd])
if __name__ == "__main__":
    lines = M.ordered(M.gate_lines("check_clean.py", os.path.join(AC, "scripts", "check.sh")))
    if sys.argv[1:] == ["--self-test"]:
        p = run_one(f'echo "zz planted: a fixed /tmp write"; touch {PLANT} || fail=1'); c = run_one(lines[0])
        ok = PLANT in p["outside"] and set(p["outside"]) <= {PLANT, "/tmp"} and not c["outside"] and not c["fail"]   # a new entry in /tmp changes /tmp's own time too
        print(f"ISOLATE SELF-TEST (a planted line writes {PLANT}): {'PASS' if ok else 'FAIL'} · the planted line: outside its copy {len(p['outside'])} "
              f"({', '.join(p['outside']) or 'none'}) · {lab(lines[0])} beside it: outside {len(c['outside'])}, its own run passed {not c['fail']}"); sys.exit(0 if ok else 1)
    res = [(lab(l), run_one(l)) for l in lines]; bad = [(n, r) for n, r in res if r["outside"] or r["fail"]]
    print(f"ISOLATE v0+71: {'PASS' if not bad else 'FAIL'} · the six gate lines, each alone in its own copy, TMPDIR and HOME · paths written outside them: "
          + " · ".join(f"{n} {len(r['outside'])}" for n, r in res) + (" · named: " + "; ".join(f"{n}: {', '.join(r['outside'][:3])}" for n, r in bad if r["outside"]) if bad else ""))
    sys.exit(0 if not bad else 1)
