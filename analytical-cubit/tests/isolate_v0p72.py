#!/usr/bin/env python3
"""v0+72: v0+71's isolation search, with the stamp's tick closed (call H5). A write in the same clock tick as the stamp is not newer
than it, so `find -newer` would miss it. Now, after the stamp is touched, a probe file is rewritten every millisecond until its time is
past the stamp's; only then does the line start.
  isolate_v0p72.py               the six gate lines, each after the wait (gate line 4cq)
  isolate_v0p72.py --self-test   known-bad: straight after the wait, `touch` on a fixed /tmp path (no bash before it), 20 times: named
                                 20 of 20. The same 20 without the wait are counted too, as the old way's misses"""
import os, shutil, subprocess, sys, tempfile, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import isolate_v0p71 as I
M = I.M; PLANT = "/tmp/isolate_planted_v0p72"
def past(st, d):
    """rewrite a probe in d until its time is past the stamp's; returns the tries"""
    t0, p, n = os.stat(st).st_mtime_ns, os.path.join(d, "probe"), 0
    while True:
        n += 1; open(p, "w").close()
        if os.stat(p).st_mtime_ns > t0: return n
        time.sleep(0.001)
def search(st, own):
    skip = ["/tmp/claude-*", "/root/.claude*", "/root/.ccr*"]
    cmd = ["find", "/tmp", "/root", I.REPO, "("] + sum((["-path", p, "-o"] for p in skip + list(own) + [o + "/*" for o in own]), [])[:-1] + [")", "-prune", "-o", "-newer", st, "-print"]
    return [p for p in subprocess.run(cmd, capture_output=True, text=True).stdout.split("\n") if p and p not in own]
def run_one(line, wait=True):
    work, dst, _ = M.workdir("iso72_"); td = tempfile.mkdtemp(prefix="iso72t_"); hd = tempfile.mkdtemp(prefix="iso72h_"); st = os.path.join(td, "stamp"); open(st, "w").close()
    if wait: past(st, td)
    keep = dict(M.ENV); M.ENV.update(TMPDIR=td, HOME=hd)
    try: r = M.run_lines(dst, [line])
    finally: M.ENV.clear(); M.ENV.update(keep)
    out = search(st, (work, td, hd))
    for o in (work, td, hd): shutil.rmtree(o, ignore_errors=True)
    return dict(fail=r["fail"], outside=out)
def instant(wait):
    """the hardest write: touch a fixed /tmp path straight after the stamp (and the wait), no bash in between"""
    td = tempfile.mkdtemp(prefix="iso72k_"); st = os.path.join(td, "stamp"); open(st, "w").close()
    if wait: past(st, td)
    subprocess.run(["touch", PLANT]); out = search(st, (td,)); shutil.rmtree(td, ignore_errors=True); os.remove(PLANT); return PLANT in out
if __name__ == "__main__":
    lines = M.ordered(M.gate_lines("check_clean.py", os.path.join(I.AC, "scripts", "check.sh")))
    if sys.argv[1:] == ["--self-test"]:
        new = sum(instant(True) for _ in range(20)); old = sum(instant(False) for _ in range(20)); ok = new == 20
        print(f"ISOLATE SELF-TEST v0+72 (a fixed /tmp touch straight after the stamp, 20 times): {'PASS' if ok else 'FAIL'} · after the wait, named {new} of 20 · "
              f"without the wait (v0+71's way), named {'all 20' if old == 20 else 'fewer than 20'}"); sys.exit(0 if ok else 1)
    res = [(I.lab(l), run_one(l)) for l in lines]; bad = [(n, r) for n, r in res if r["outside"] or r["fail"]]
    print(f"ISOLATE v0+72: {'PASS' if not bad else 'FAIL'} · the six gate lines, each after the stamp's tick has passed, alone in its own copy, TMPDIR and HOME · paths written outside them: "
          + " · ".join(f"{n} {len(r['outside'])}" for n, r in res) + (" · named: " + "; ".join(f"{n}: {', '.join(r['outside'][:4])}" for n, r in bad if r["outside"]) if bad else "")); sys.exit(0 if not bad else 1)   # v0+72, after CI: the paths, when any (4bi wrote one on an EPYC 9V45 runner, unnamed)
