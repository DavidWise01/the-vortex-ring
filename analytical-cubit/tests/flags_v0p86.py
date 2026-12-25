#!/usr/bin/env python3
"""v0+86 · gate line 4ds: which build flags separate the Pythons where numpy reuses its scratch array from those where it doesn't.
Each Python's row: its CONFIG_ARGS and CFLAGS (sysconfig) beside its own operator count, re-measured by v0+85's interp_v0p85.count.
A flag: CONFIG_ARGS split as a shell line, CFLAGS on spaces; `--name=value` and `-Dname=value` give key name its value, a bare token
is "present", a missing key is "absent". A flag SEPARATES when every reusing Python (operator below 2) has one value and every other
Python has one different value. Known-bad planted in the rows: planted-same-v0p86 (one value everywhere) must not be listed; the
reverse, planted-split-v0p86 (its value follows the split), must be.
  flags_v0p86.py                    the gate: this machine's Pythons, then the separation over them plus the CI record if present
  flags_v0p86.py --python P ...     rows for those Pythons only (CI's step)
  flags_v0p86.py --local [--python P ...]   rows into records/flags-local-v0p86.json
  flags_v0p86.py --harvest RUN      rows from a run's log into records/flags-ci-v0p86.json, then --separate
  flags_v0p86.py --separate         the separation over the two records"""
import base64, json, os, re, shlex, shutil, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); AC = os.path.dirname(HERE); sys.path.insert(0, HERE)
import interp_v0p85 as ip
LOCAL = os.path.join(AC, "records", "flags-local-v0p86.json"); CIREC = os.path.join(AC, "records", "flags-ci-v0p86.json")
Q = "import sys, sysconfig, json; print(json.dumps(dict(version=sys.version.split()[0], config_args=sysconfig.get_config_var('CONFIG_ARGS') or '', cflags=sysconfig.get_config_var('CFLAGS') or '')))"


def flags(config_args, cflags):
    f = {}
    try: toks = shlex.split(config_args)
    except ValueError: toks = config_args.split()
    for t in toks + cflags.split():
        m = re.fullmatch(r"(--?[A-Za-z][\w-]*|-D\w+)=(.*)", t, re.S)
        if m: f[m.group(1).lstrip("-").removeprefix("D") if m.group(1).startswith("-D") else m.group(1).lstrip("-")] = m.group(2)
        elif t.startswith("-"): f[t.lstrip("-")] = "present"
    return f


def row(py):
    q = subprocess.run([py, "-c", Q], capture_output=True, text=True)
    if q.returncode or ip.describe(py)["numpy"] is None: return None   # no numpy: no count, so no row
    d = json.loads(q.stdout); d["path"] = py; strace = shutil.which("strace")
    if not strace: return None
    d["operator"] = (ip.count(strace, py, "operator", 1000)[0] - ip.count(strace, py, "operator", 500)[0]) / 500
    d["libpython"] = ip.describe(py)["libpython"]; return d


def separate(rows):
    """rows: list of dicts with operator, config_args, cflags, and an optional 'planted' dict; returns (separating keys, reusing, not)."""
    F = [dict(flags(r["config_args"], r["cflags"]), **r.get("planted", {})) for r in rows]
    reuse = [r["operator"] < 2 for r in rows]; keys = sorted(set().union(*F)); out = []
    for k in keys:
        a = {F[i].get(k, "absent") for i in range(len(rows)) if reuse[i]}; b = {F[i].get(k, "absent") for i in range(len(rows)) if not reuse[i]}
        if len(a) == 1 and len(b) == 1 and a != b: out.append((k, a.pop(), b.pop()))
    return out, sum(reuse), len(rows) - sum(reuse)


def five():
    rows = [dict(r, where="here") for r in json.load(open(LOCAL))["rows"]] if os.path.exists(LOCAL) else []
    seen = {}
    if os.path.exists(CIREC):
        for j, v in sorted(json.load(open(CIREC))["jobs"].items()):
            for r in v["rows"]:
                key = (r["path"], r["version"], r["config_args"], r["cflags"])
                if key not in seen: seen[key] = dict(r, where=f"runners ({j})")
                else: seen[key]["also"] = seen[key].get("also", []) + [(j, r["operator"])]
    return rows + list(seen.values())


def report(rows):
    if not rows: print("FLAGS86: FAIL · no rows"); return 1
    for r in rows:
        reuse = r["operator"] < 2; agree = all((o < 2) == reuse for _, o in r.get("also", []))
        print(f"FLAGS86 row (v0+86, not pinned): {r['where']} · {r['path']} · Python {r['version']} · libpython {r['libpython']} · operator {r['operator']:.3f}"
              f"{''.join(f', {o:.3f}' for _, o in r.get('also', []))} · {'reuses' if reuse else 'does not reuse'}{'' if agree else ' · THE JOBS DISAGREE'} · "
              f"{len(flags(r['config_args'], r['cflags']))} flags")
    # the known-bad runs on twins: each real row copied to both sides, so no real flag can separate; only the planted split may be listed
    twins = [dict(r, operator=o, planted={"planted-same-v0p86": "on", "planted-split-v0p86": "yes" if o < 2 else "no"}) for r in rows for o in (1.0, 3.0)]
    tsep = [k for k, _, _ in separate(twins)[0]]
    kb = "planted-same-v0p86" not in tsep; rev = "planted-split-v0p86" in tsep; only = tsep == ["planted-split-v0p86"]
    print(f"FLAGS86 KNOWN-BAD v0+86 (each real row copied to both sides: a planted flag with one value everywhere is not listed, the planted split is, and nothing else): "
          f"{'PASS' if kb and rev and only else 'FAIL'} · same-everywhere listed: {'no' if kb else 'yes'} · the planted split listed: {'yes' if rev else 'no'} · "
          f"any real flag listed: {'no' if only or not rev else 'yes'}")
    sep, nr, nn = separate(rows); real = sep
    print(f"FLAGS86 separation (v0+86, not pinned): {len(rows)} Pythons, {nr} reuse, {nn} don't · {len(real)} flag(s) separate them")
    for k, a, b in real: print(f"FLAGS86 separates: {k} · reusing: {a[:70]} · not reusing: {b[:70]}")
    return 0 if kb and rev and only else 1


def main(a):
    if a[:1] == ["--harvest"]:
        log = subprocess.run(["gh", "run", "view", a[1], "--log"], capture_output=True, text=True, cwd=AC).stdout.split("\n"); rec = dict(run=a[1], jobs={})
        for job in sorted({l.split("\t")[0] for l in log if "\t" in l}):
            rs = [json.loads(base64.b64decode(l.split("FLAGS86 data: ")[1].strip())) for l in log if l.startswith(job + "\t") and "FLAGS86 data: " in l]
            if rs: rec["jobs"][job] = dict(rows=rs)
        json.dump(rec, open(CIREC, "w"), indent=1); a = ["--separate"]
    if a == ["--separate"]: return report(five())
    given = [a[i + 1] for i, x in enumerate(a) if x == "--python" and i + 1 < len(a)]
    if any(x not in ("--python", "--local") for x in a if x not in given): print(__doc__); return 2
    if given and "--local" not in a:   # CI's step: rows only, each also as base64 JSON for the harvest
        rs = [r for r in (row(p) for p in given) if r]
        for r in rs: print(f"FLAGS86 runner row: {r['path']} · Python {r['version']} · operator {r['operator']:.3f} · libpython {r['libpython']}"); print("FLAGS86 data: " + base64.b64encode(json.dumps(r).encode()).decode())
        return 0 if len(rs) == len(given) else 1
    pys, seen, rs = ip.CANDIDATES + given, set(), []
    for p in pys:
        if os.path.exists(p) and os.path.realpath(p) not in seen:
            r = row(p)
            if r: seen.add(os.path.realpath(p)); rs.append(r)
    if "--local" in a: json.dump(dict(rows=rs), open(LOCAL, "w"), indent=1)   # only with --local
        # the gate (no arguments): this machine's rows, plus the CI record when it exists, so the gate never writes
    rows = [dict(r, where="here") for r in rs]
    if os.path.exists(CIREC): rows += [r for r in five() if r["where"] != "here"]
    return report(rows)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
