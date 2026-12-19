#!/usr/bin/env python3
"""v0+32: records/superseded.json retires old verdicts without editing them. --check (gate line 4al): every entry's old and new tag must be
a verdict its scorer prints (a scored/say/verdict call with that tag), no replacement may itself be superseded (no chains), and no old
tag may appear twice. Prints the live count = verdict lines − entries. --self-test: a bogus tag and a chain must each FAIL."""
import json, math, os, re, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STAKE_MIN = 0.1
def load(): return json.load(open(os.path.join(ROOT, "records", "superseded.json")))["entries"]
def prints(scorer, tag):
    p = os.path.join(ROOT, "tests", scorer + ".py")
    return os.path.exists(p) and re.search(r'\b(?:say|scored|verdict)\(\s*"' + re.escape(tag) + r'"', open(p).read()) is not None
def problems(E):
    bad = []; olds = [e["old"] for e in E]
    for e in E:
        for side in ("old", "new"):
            s, t = e[side].split(":")
            if not prints(s, t): bad.append(f"{e[side]} is not a verdict its scorer prints")
        if e["new"] in olds: bad.append(f"{e['old']} → {e['new']}, which is itself superseded (a chain)")
        k = e.get("kind")   # v0+34: every retirement says why; a round-off retirement must show the drift wins (stake > 0.1)
        if k not in ("round-off", "method"): bad.append(f"{e['old']} has no kind (round-off or method)")
        if k == "round-off" and not (isinstance(e.get("stake"), (int, float)) and e["stake"] > STAKE_MIN): bad.append(f"{e['old']} is a round-off retirement without a stake > {STAKE_MIN}")
    if len(set(olds)) != len(olds): bad.append("an old tag is listed twice")
    return bad
def superseded_keys(): return {tuple(e["old"].split(":")) for e in load()}
if __name__ == "__main__":
    if sys.argv[1:] == ["--self-test"]:
        # v0+48: each case asserts ITS OWN message (the bogus tag used to trip the no-kind rule too, which masked the tag check), and the
        # checks are a counted list: an `ok = ok and …` chain could lose a check silently (and → or kept it True); now a lost check changes the count
        E = load(); has = lambda bad, s: any(s in b for b in bad)
        base = {"old": "run_calls_v5:S1", "new": "run_calls_v33:S1x"}   # v0+34 R2: low stake, no stake, no kind must each fail
        checks = [not problems(E),
                  has(problems(E + [{"old": "run_calls_v14:A1", "new": "run_calls_v30:NOPE", "kind": "method"}]), "run_calls_v30:NOPE is not a verdict its scorer prints"),
                  has(problems(E[:1] + [{"old": "run_calls_v30:A1s", "new": "run_calls_v30:A4s", "kind": "method"}]), "which is itself superseded (a chain)"),
                  has(problems([dict(base, kind="round-off", stake=0.05)]), "without a stake"),
                  has(problems([dict(base, kind="round-off")]), "without a stake"),
                  has(problems([dict(base)]), "has no kind"),
                  problems([dict(base, kind="round-off", stake=42.3)]) == [],
                  has(problems([dict(base, kind="round-off", stake=0.1)]), "without a stake"),                      # v0+49: exactly at STAKE_MIN is refused (the rule is >)
                  problems([dict(base, kind="round-off", stake=math.nextafter(0.1, 1))]) == []]                   # the next float above it is accepted
        ok = all(checks)
        print("SUPERSEDED SELF-TEST (bogus tag, chain, low stake, no stake, no kind):", ("PASS (both caught)" if ok else "FAIL") + f" · {sum(checks)} of {len(checks)} checks"); sys.exit(0 if ok else 1)
    E = load(); bad = problems(E)
    n = len([w for w in open(os.path.join(ROOT, "records", "verdicts.txt")).read().split("\n") if w])
    for b in bad: print("   " + b)
    nr = sum(e.get("kind") == "round-off" for e in E)
    print(f"SUPERSEDED: {'PASS' if not bad else 'FAIL'} ({len(E)} retired: {len(E) - nr} method, {nr} round-off with stake > {STAKE_MIN} · lines stay printed · verdict lines {n} · live {n - len(E)})")
    sys.exit(0 if not bad else 1)
