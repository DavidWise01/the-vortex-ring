#!/usr/bin/env python3
"""v0+35: v0+21b's S2 and S3 compare round-off spreads BETWEEN forced BLAS kernels. Long double can't test them (it would change what
they measure), so the second way is a second CPU: the gate prints their operands at full precision with this machine's CPU model, and
--compare reads two CI job logs and records whether every operand changed by < 1% of the verdict's binding bar.
  kernel_spreads.py                      print "KERNEL SPREADS cpu=… S2=… S3=…" from records/results-v0p21b.json (gate line 4ao)
  kernel_spreads.py --compare LOG LOG    write records/kernel-spreads-v0p35.json
  kernel_spreads.py --self-test          a planted 2% change must not clear; identical values must"""
import json, math, os, re, sys, platform
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); REC = os.path.join(ROOT, "records")
# v0+56: the bars are read from the record, not typed. They were typed as 3.2196e-14 and 1.6267e-12; the record's S3 bar is 1.6269208…e-12
# (a transcription slip since v0+35, found by v0+56's mutation pass; it moved the 1% line by 0.01%, no verdict changed). Graveyard 102.
BAR = {r["tag"]: r["bar"] for r in json.load(open(os.path.join(REC, "drift-inputs-v0p35.json")))["rows"] if r["scorer"] == "run_calls_v21b" and r["tag"] in ("S2", "S3")}
def operands(sp):
    s1 = sp["-16000"]["25.75"]; others = [sp["-16000"][f] for f in ("12.0", "20.0", "26.0")]
    m = lambda E: sorted(sp[E].values())[len(sp[E]) // 2] if len(sp[E]) % 2 else sum(sorted(sp[E].values())[len(sp[E]) // 2 - 1:len(sp[E]) // 2 + 1]) / 2
    return {"S2": [s1] + others, "S3": [m("-4000"), m("-16000")]}
def cpu():
    try:
        for l in open("/proc/cpuinfo"):
            if l.startswith("model name"): return l.split(":", 1)[1].strip()
    except OSError: pass
    return platform.processor() or "unknown"
def compare(a, b):
    out = {}
    for t in ("S2", "S3"):
        ch = max(abs(x - y) for x, y in zip(a[t], b[t])); out[t] = dict(change=ch, bar=BAR[t], cleared=ch < 0.01 * BAR[t])
    return out
if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["--self-test"]:
        x = {"S2": [1e-15, 2e-14], "S3": [1e-13, 2e-13]}; y = {"S2": [1e-15, 2e-14 + 0.02 * BAR["S2"]], "S3": [1e-13, 2e-13]}
        ok = compare(x, x)["S2"]["cleared"] and not compare(x, y)["S2"]["cleared"]
        # v0+56: the 1% line itself, from both sides — a change of exactly 1% of the bar is not cleared (strict <), one float below it is
        z = {"S2": [0.0], "S3": [0.0]}; at = 0.01 * BAR["S2"]; below = math.nextafter(at, 0.0)
        edge = not compare(z, {"S2": [at], "S3": [0.0]})["S2"]["cleared"] and compare(z, {"S2": [below], "S3": [0.0]})["S2"]["cleared"]
        bars = sorted(BAR) == ["S2", "S3"] and all(v > 0 for v in BAR.values())
        c = cpu(); name = bool(c) and not c.startswith("model name") and c == c.strip()   # v0+56: split(":", 1)[0] printed "model name" as the cpu and passed
        ok = ok and edge and bars and name
        print("KERNEL SPREADS SELF-TEST (2% change not cleared, identical cleared, exactly 1% not cleared, one float under 1% cleared, both bars read, a cpu name not its label):", "PASS" if ok else "FAIL"); sys.exit(0 if ok else 1)
    if a[:1] == ["--compare"]:
        got = []
        for f in a[1:3]:
            m = re.search(r"KERNEL SPREADS cpu=(.*?) S2=(\[.*?\]) S3=(\[.*?\])", open(f, errors="replace").read())
            got.append(dict(cpu=m.group(1), S2=json.loads(m.group(2)), S3=json.loads(m.group(3))))
        c = compare(got[0], got[1]); res = {"cpus": [g["cpu"] for g in got], "values": got}
        for t in ("S2", "S3"):
            res[t] = dict(c[t], why=f"second CPU (v0+35): {got[0]['cpu']} vs {got[1]['cpu']}: largest operand change {c[t]['change']:.1e} vs 1% of bar {0.01*BAR[t]:.1e}")
        json.dump(res, open(os.path.join(REC, "kernel-spreads-v0p35.json"), "w"), indent=1)
        print(json.dumps({t: res[t]["why"] + (" · cleared" if res[t]["cleared"] else " · NOT cleared") for t in ("S2", "S3")}, indent=1)); sys.exit(0)
    sp = json.load(open(os.path.join(REC, "results-v0p21b.json")))["spread"]; o = operands(sp)
    print(f"KERNEL SPREADS cpu={cpu()} S2={json.dumps(o['S2'])} S3={json.dumps(o['S3'])}")
