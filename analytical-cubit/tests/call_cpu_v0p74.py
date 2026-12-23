"""v0+74 · calls that hold on whatever machine CI assigns.

Before the calls are written, list the CPU models CI has assigned (records/machines.json, every job read since the pin).
A call that names a machine must say "on any job where", so a draw without that machine scores "not drawn", not a miss.
A call that names a CPU model never seen in a past job is refused at call time: it could not be drawn on purpose.

  python3 tests/call_cpu_v0p74.py --list          the models seen, with job counts
  python3 tests/call_cpu_v0p74.py [CALLS.md]      check a calls file (default records/calls-v0p74.md)
  python3 tests/call_cpu_v0p74.py --self-test     known-bads: an unseen model, and a machine named without "on any job where"
"""
import json, os, re, sys, tempfile, collections

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
MACH = os.path.join(ROOT, "records", "machines.json")
CPU_RE = re.compile(r"\b(EPYC|Xeon)(?:\(R\))?\s+(?:Platinum\s+)?([0-9][0-9A-Za-z]*(?:-[A-Z]\b)?)", re.I)


def short(name):
    m = CPU_RE.search(name)
    return (m.group(1).upper() if m.group(1).upper() == "EPYC" else "Xeon") + " " + m.group(2).upper() if m else None


def seen():
    runs = json.load(open(MACH))["runs"]
    c = collections.Counter(short(r["cpu"]) for r in runs if r.get("cpu"))
    c.pop(None, None)
    return c, len(runs)


def call_rows(text):
    """the Calls table only: rows '| ID | call |' between '## Calls' and the next heading"""
    rows, inside = [], False
    for i, ln in enumerate(text.splitlines(), 1):
        if ln.startswith("## Calls"): inside = True; continue
        if inside and ln.startswith("#"): break
        if inside and ln.startswith("| ") and not ln.startswith("| #") and not ln.startswith("|---"):
            cid = ln.split("|")[1].strip()
            rows.append((i, cid, ln))
    return rows


def check(text, models):
    refused, named = [], 0
    for i, cid, ln in call_rows(text):
        found = [short(m.group(0)) for m in CPU_RE.finditer(ln)]
        if not found: continue
        named += 1
        for f in found:
            if f not in models: refused.append(f"{cid} (line {i}): {f} never seen in a past job")
        if "on any job where" not in ln: refused.append(f"{cid} (line {i}): names {found[0]} without 'on any job where'")
    return named, refused


def main(argv):
    models, njobs = seen()
    if "--list" in argv:
        print(f"CPU MODELS v0+74: {len(models)} seen in {njobs} jobs · " + " · ".join(f"{m} {n}" for m, n in models.most_common()))
        return 0
    if "--self-test" in argv:
        base = "## Calls\n| # | call |\n|---|---|\n| C1 | on any job where the CPU is an EPYC 7763, 4d's CI/local CPU ratio exceeds 1.5 |\n"
        bad1 = base + "| C9 | on any job where the CPU is an EPYC 9999, every line fits |\n"
        bad2 = base + "| C8 | runner A, an EPYC 7763, will be slow on 4d |\n"
        _, r0 = check(base, models)
        _, r1 = check(bad1, models)
        _, r2 = check(bad2, models)
        ok = not r0 and len(r1) == 1 and "C9" in r1[0] and "never seen" in r1[0] and len(r2) == 1 and "C8" in r2[0] and "without" in r2[0]
        print(f"CALL CPUS SELF-TEST v0+74: {'PASS' if ok else 'FAIL'} · a seen model, phrased: refused {len(r0)} · an unseen model (EPYC 9999): refused, by line ({r1[0] if r1 else 'nothing'}) · a seen model named without 'on any job where': refused, by line ({r2[0] if r2 else 'nothing'})")
        return 0 if ok else 1
    path = next((a for a in argv if not a.startswith("--")), os.path.join(ROOT, "records", "calls-v0p74.md"))
    named, refused = check(open(path).read(), models)
    ok = not refused
    print(f"CALL CPUS v0+74: {'PASS' if ok else 'FAIL'} · {os.path.basename(path)} · calls naming a machine {named} · refused {len(refused)}" + ("" if ok else " · " + " · ".join(refused)))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
