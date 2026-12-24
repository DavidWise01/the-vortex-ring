#!/usr/bin/env python3
"""v0+79 · the trim switch: does keeping the freed top of glibc's heap take 4d's fresh pages away?

v0+77's fault counter on 4d's copy, each in a fresh process whose environment has every MALLOC_* variable removed first (glibc's
defaults), then the variant's own:
  default   nothing: glibc's defaults, as on the runners
  trim256   MALLOC_TRIM_THRESHOLD_=268435456 alone (as called in H2). Setting it also stops glibc adjusting its mmap threshold, so
            1.6 MB arrays become fresh mmaps every call: found here before the gate, see the calls file
  pair      MALLOC_TRIM_THRESHOLD_=268435456 and MALLOC_MMAP_THRESHOLD_=67108864: the pair this sandbox's harness sets for every process
  trim0     known-bad: MALLOC_TRIM_THRESHOLD_=0 alone: trapezoid's two temporaries fresh every call: at least 1.8 × the probe (one fresh
            1.6 MB array on the same machine, v0+78's probe)
  bare      the bare loop, as the reference
and the environment glibc reads: GLIBC_TUNABLES and every MALLOC_* variable (unpinned).
  trim_v0p79.py                 one pinned verdict line, five lines not pinned (gate 4df)
  trim_v0p79.py --local         once here: records/trim-local-v0p79.json
  trim_v0p79.py --harvest RUN   every job's lines: records/trim-ci-v0p79.json, then --check
  trim_v0p79.py --check         the records against the calls (H1–H3)
"""
import json, os, re, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); AC = os.path.dirname(HERE); sys.path.insert(0, HERE)
import faults_v0p78 as F8
LOCAL = os.path.join(AC, "records", "trim-local-v0p79.json"); CIREC = os.path.join(AC, "records", "trim-ci-v0p79.json")
VAR = {"default": {}, "trim256": dict(MALLOC_TRIM_THRESHOLD_="268435456"), "pair": dict(MALLOC_TRIM_THRESHOLD_="268435456", MALLOC_MMAP_THRESHOLD_="67108864"),
       "trim0": dict(MALLOC_TRIM_THRESHOLD_="0")}


def run(part, extra):
    """F8.run with every MALLOC_* variable removed from the environment first"""
    import faults_v0p77 as F7
    base = {k: v for k, v in os.environ.items() if not k.startswith("MALLOC_")}
    r = subprocess.run([sys.executable, F7.__file__, "--part", part], capture_output=True, text=True, cwd=os.path.join(AC, "scripts"), env=dict(base, **F7.GATE_ENV, **extra))
    return json.loads(r.stdout)
TL = re.compile(r"TRIM79 (default|trim256|pair|trim0|bare) \(v0\+79, not pinned\): calls (\d+) · wall ([\d.]+) ms/call · user ([\d.]+) ms/call · system ([\d.]+) ms/call · minor faults ([\d.]+)/call")


def env_line():
    v = {k: os.environ[k] for k in sorted(os.environ) if k == "GLIBC_TUNABLES" or k.startswith("MALLOC_")}
    return "TRIM79 environment (v0+79, not pinned): " + (" · ".join(f"{k}={x}" for k, x in v.items()) if v else "no GLIBC_TUNABLES, no MALLOC_* variable")


def text(name, a):
    return F8.text(name, a).replace("FAULTS78", "TRIM79").replace("v0+78", "v0+79")


def parse(txt):
    out = {m.group(1): dict(n=int(m.group(2)), wall_ms=float(m.group(3)), user_ms=float(m.group(4)), system_ms=float(m.group(5)), minor_per=float(m.group(6))) for m in TL.finditer(txt)}
    e = re.search(r"TRIM79 environment \(v0\+79, not pinned\): (.*)", txt); p = re.search(r"TRIM79 probe \(v0\+79, not pinned\): one fresh 1.6 MB array: (\d+) faults", txt)
    if e: out["env"] = e.group(1).strip()
    if p: out["probe"] = int(p.group(1))
    return out


def main(a):
    if a == [] or a == ["--local"]:
        r = {k: run("ctx", e) for k, e in VAR.items()}; r["bare"] = run("bare", {}); pb = F8.probe()
        per = r["trim0"]["minor"] / r["trim0"]["n"]; kb = pb >= 50 and per >= 1.8 * pb
        ran = all(r[k]["rc"] == 0 and r[k]["n"] >= 36000 for k in VAR); ok = kb and ran
        lines = [f"TRIM79 KNOWN-BAD v0+79 (MALLOC_TRIM_THRESHOLD_=0 inside 4d's copy: glibc gives its freed heap top back on every free): {'PASS' if ok else 'FAIL'} · "
                 f"at least 1.8 times one fresh 1.6 MB array's faults per trapezoid call: {'yes' if kb else 'NO'} · all four copies of 4d ran to their end: {'yes' if ran else 'NO'}",
                 f"TRIM79 probe (v0+79, not pinned): one fresh 1.6 MB array: {pb:.0f} faults · trapezoid inside 4d with trim 0: {per:.2f} per call ({per / max(pb, 1):.2f} arrays)"]
        lines += [text(k, r[k]) for k in ("default", "trim256", "pair", "trim0", "bare")] + [env_line()]
        print("\n".join(lines))
        if a == ["--local"]: json.dump(dict(about="v0+79: the trim switch here, once", parts=parse("\n".join(lines))), open(LOCAL, "w"), indent=1)
        return 0 if ok else 1
    if a[:1] == ["--harvest"]:
        log = subprocess.run(["gh", "run", "view", a[1], "--log"], capture_output=True, text=True, cwd=AC).stdout.split("\n"); rec = dict(run=a[1], jobs={})
        for job in sorted({l.split("\t")[0] for l in log if "\t" in l}):
            txt = "\n".join(l.split("\t", 2)[2][29:] for l in log if l.startswith(job + "\t") and l.count("\t") >= 2 and "TRIM79" in l)
            cpu = next((l.split("FINGERPRINT cpu: ")[1].split(" · ")[0] for l in log if l.startswith(job + "\t") and "FINGERPRINT cpu: " in l), "?")
            if txt: rec["jobs"][job] = dict(cpu=cpu, parts=parse(txt))
        json.dump(rec, open(CIREC, "w"), indent=1); a = ["--check"]
    if a == ["--check"]:
        out = []; L = json.load(open(LOCAL))["parts"]
        out.append(f"here: {L['env']} · probe {L.get('probe')} · " + " · ".join(f"{k} {L[k]['minor_per']:.2f}/call {L[k]['wall_ms']:.3f} ms" for k in ("default", "trim256", "pair", "trim0", "bare")))
        if os.path.exists(CIREC):
            for job, j in sorted(json.load(open(CIREC))["jobs"].items()):
                p = j["parts"]; h2 = p["trim256"]["minor_per"] < 1 and abs(p["trim256"]["wall_ms"] - p["bare"]["wall_ms"]) <= 0.25 * p["bare"]["wall_ms"]
                pr = p["pair"]; fix = pr["minor_per"] < 1 and abs(pr["wall_ms"] - p["bare"]["wall_ms"]) <= 0.25 * p["bare"]["wall_ms"]
                out.append(f"{job} ({j['cpu']}): {p.get('env')} · default {p['default']['minor_per']:.2f}/call {p['default']['wall_ms']:.3f} ms · trim256 {p['trim256']['minor_per']:.2f}/call, {p['trim256']['wall_ms']:.3f} ms "
                           f"(H2 {'held' if h2 else 'broke'}) · pair {pr['minor_per']:.2f}/call, {pr['wall_ms']:.3f} ms (the fix: {'yes' if fix else 'no'}) · bare {p['bare']['wall_ms']:.3f} ms · trim0 {p['trim0']['minor_per']:.2f}/call, probe {p.get('probe')}")
        print("TRIM79 CHECK v0+79:"); [print("   " + o) for o in out]; return 0
    print(__doc__); return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
