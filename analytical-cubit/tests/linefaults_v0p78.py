#!/usr/bin/env python3
"""v0+78 · page faults on every gate line.

With KIND72_OUT set for the whole gate, every Python process writes its exit time, CPU and (v0+78) minor and major faults.
Known-bad (v0+78b): the planted line 4dd must be credited with its planted faults, 256 × 4096 = 1,048,576, plus at most 1% more
(Python's own start-up), here and on every job. (It was "4dd tops the ranking"; on the runners each of its faults costs more CPU,
so 4dd fell to fourth while being credited exactly: tombstone 143.)
Each process belongs to the gate line whose window [its header, the next header) holds its exit time. A line's faults per
CPU-second = its processes' minor faults / their CPU. Lines with under 0.5 s of process CPU are not ranked.
4ai and 4d keep their own hook files; their PROCTIME summary appends them to the whole-gate file (KIND78_ALL).
  linefaults_v0p78.py --plant             gate line 4dd: 256 fresh 16 MB mmaps, each written one byte per 4 KB page (known-bad)
  linefaults_v0p78.py --emit FILE         the hook's records as HOOK78 lines, for the CI log (a workflow step after the gate)
  linefaults_v0p78.py --local TS HOOK     a whole-gate hook file here, with ts_tee's log: records/linefaults-local-v0p78.json
  linefaults_v0p78.py --harvest RUN       every job's HOOK78 lines and header times: records/linefaults-ci-v0p78.json
  linefaults_v0p78.py                     the records: the ranking, the planted line's place, lines more than 10x here (gate 4de)
"""
import json, mmap, os, re, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); AC = os.path.dirname(HERE); sys.path.insert(0, HERE)
import ci_time_v0p71 as CT
LOCAL = os.path.join(AC, "records", "linefaults-local-v0p78.json"); CIREC = os.path.join(AC, "records", "linefaults-ci-v0p78.json")
HEAD = re.compile(r"^(\d+[a-z]*) ")
MIN_CPU = 0.5


def epoch(t):
    import datetime
    return t.replace(tzinfo=datetime.timezone.utc).timestamp() if isinstance(t, datetime.datetime) else float(t)


def windows(pairs):
    pairs = [(epoch(t), x) for t, x in pairs]
    hs = [(t, HEAD.match(x).group(1)) for t, x in pairs if HEAD.match(x)]
    end = next((t for t, x in pairs if x.startswith("GATE: ")), hs[-1][0] + 1e6)
    return [(t, hs[i + 1][0] if i + 1 < len(hs) else end, lid) for i, (t, lid) in enumerate(hs)]


def assign(wins, procs):
    out = {}
    for ex, cpu, mn, mj in procs:
        lid = next((l for a, b, l in wins if a <= ex < b), None)
        if lid is None: continue
        d = out.setdefault(lid, dict(cpu=0.0, minor=0, major=0, procs=0)); d["cpu"] += cpu; d["minor"] += mn; d["major"] += mj; d["procs"] += 1
    for d in out.values(): d["cpu"] = round(d["cpu"], 3); d["fpc"] = round(d["minor"] / d["cpu"], 1) if d["cpu"] > 0 else 0.0
    return out


def hook_procs(path):
    ps = []
    for l in open(path):
        p = l.split()
        if len(p) >= 15: ps.append((float(p[0]), float(p[7]), int(p[13]), int(p[14])))
    return ps


def ranking(lines):
    r = sorted(((d["fpc"], l) for l, d in lines.items() if d["cpu"] >= MIN_CPU), reverse=True)
    return [l for _, l in r]


def main(a):
    if a == ["--plant"]:
        for _ in range(256):
            m = mmap.mmap(-1, 16 << 20)
            for off in range(0, 16 << 20, 4096): m[off] = 1
            m.close()
        print("LINEFAULTS PLANT v0+78: 256 fresh 16 MB mmaps, each written one byte per 4 KB page: done"); return 0
    if a[:1] == ["--emit"]:
        for l in open(a[1]):
            p = l.split()
            if len(p) >= 15: print(f"HOOK78 {p[0]} {p[7]} {p[13]} {p[14]} {os.path.basename(p[3])}")
        return 0
    if a[:1] == ["--local"]:
        pairs = [(CT.ts(l[:27]), l[28:].rstrip("\n")) for l in open(a[1]) if len(l) > 28]
        lines = assign(windows(pairs), hook_procs(a[2]))
        json.dump(dict(about="v0+78: the hooked gate here, every Python process assigned to its line by exit time", lines=lines), open(LOCAL, "w"), indent=1)
        print(f"wrote {LOCAL}: {len(lines)} lines, {sum(d['procs'] for d in lines.values())} processes"); return 0
    if a[:1] == ["--harvest"]:
        log = subprocess.run(["gh", "run", "view", a[1], "--log"], capture_output=True, text=True, cwd=AC).stdout.split("\n"); rec = dict(run=a[1], jobs={})
        for job in sorted({l.split("\t")[0] for l in log if "\t" in l}):
            pairs, procs = [], []; cpu = "?"
            for l in log:
                p = l.split("\t")
                if len(p) < 3 or p[0] != job: continue
                s = p[2].lstrip("\ufeff"); x = s[29:]
                if x.startswith("HOOK78 "):
                    q = x.split(); procs.append((float(q[1]), float(q[2]), int(q[3]), int(q[4])))
                else: pairs.append((CT.ts(s[:28].rstrip("Z")[:26] + "Z"), x))
                if "FINGERPRINT cpu: " in x: cpu = x.split("FINGERPRINT cpu: ")[1].split(" · ")[0]
            i0 = next((k for k, (_, x) in enumerate(pairs) if x.startswith("1 compile:")), None)
            if i0 is None or not procs: continue
            rec["jobs"][job] = dict(cpu=cpu, lines=assign(windows(pairs[i0:]), procs))
        json.dump(rec, open(CIREC, "w"), indent=1); a = []
    if a == [] and not os.path.exists(LOCAL):
        print("LINEFAULTS v0+78: no local record yet (it is written from a hooked gate's log, after the gate)"); return 0
    if a == []:
        PL = 256 * 4096; cred = lambda L: L.get("4dd", {}).get("minor", 0); fits = lambda L: PL <= cred(L) <= 1.01 * PL
        loc = json.load(open(LOCAL))["lines"]; rk = ranking(loc); ok = fits(loc)
        print(f"LINEFAULTS v0+78: here, {len(loc)} lines · 4dd credited {cred(loc)} · the ranking by faults per CPU-second (lines with 0.5 s of CPU or more): "
              + ", ".join(f"{l} {loc[l]['fpc']:.0f}" for l in rk[:6]))
        if os.path.exists(CIREC):
            ci = json.load(open(CIREC))
            for job, j in sorted(ci["jobs"].items()):
                L = j["lines"]; r = ranking(L); ok &= fits(L)
                ratio = sorted(((L[l]["fpc"] / max(loc[l]["fpc"], 1.0), l) for l in L if l in loc and L[l]["cpu"] >= MIN_CPU and loc[l]["cpu"] >= MIN_CPU), reverse=True)
                big = [f"{l} {x:.0f}x" for x, l in ratio if x > 10]
                print(f"   run {ci['run']} {job} ({j['cpu']}): 4dd credited {cred(L)} · top {', '.join(f'{l} {L[l][chr(102) + chr(112) + chr(99)]:.0f}' for l in r[:4])} · "
                      f"more than 10x here: {len(big)}{' (' + ', '.join(big[:12]) + ')' if big else ''}")
        print(f"LINEFAULTS KNOWN-BAD v0+78: {'PASS' if ok else 'FAIL'} · the planted line 4dd is credited with its 1048576 planted faults, within 1%, here and on every stored job")
        return 0 if ok else 1
    print(__doc__); return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
