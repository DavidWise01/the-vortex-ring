#!/usr/bin/env python3
"""v0+80 · here on glibc's defaults, and both CI jobs on the pair (calls H2, H4, H5, H6, H7). Not a gate line: it reads timestamped
gate logs and a CI run.
Here: v0+79's local gate ran with this sandbox's pair (MALLOC_TRIM_THRESHOLD_=268435456, MALLOC_MMAP_THRESHOLD_=67108864); v0+80's ran
with both removed. A line's time is header to header (tests/ci_time_v0p71.py).
  H2  4d (defaults) within 25% of the forecast 34.7 + 36,029 × (1.162 − 0.566) ms ≈ 56 s
  H3  known-bad: 4d run alone with the pair kept (--alone SECONDS records it) lands below the forecast's lower edge, so it is a miss
  H4  4cv (defaults) at least 15 s longer than with the pair
  H5  the 23 quiet lines: median ratio (defaults / pair) within 0.9 to 1.1, and none rises by more than 15 s
CI (both jobs on the pair from v0+80): H6 job A's 4d under 0.4 × 65.4 s; H7 on every job 4d ÷ 4cr under 9.
  here_v0p80.py --record PAIR_TS DEFAULTS_TS   records/here-v0p80.json
  here_v0p80.py --alone SECONDS                adds the known-bad run of 4d alone with the pair
  here_v0p80.py --harvest RUN                  adds the CI run's line times
  here_v0p80.py                                the report"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); AC = os.path.dirname(HERE); sys.path.insert(0, HERE)
import ci_time_v0p71 as CT, ci_base_v0p75 as CB
OUT = os.path.join(AC, "records", "here-v0p80.json")
QUIET = ["4aa", "4ad", "4am", "4b", "4cd", "4ce", "4cf", "4ch", "4ci", "4cj", "4ck", "4cl", "4cq", "4ct", "4e", "4f", "4g", "4i", "4j",
         "4l", "4n", "4o", "4z"]
BASE, CALLS, DEF_MS, PAIR_MS = 34.7, 36029, 1.162, 0.566
FORECAST = BASE + CALLS * (DEF_MS - PAIR_MS) / 1000
A79 = 65.4


def lt(p): return {k: round(v, 2) for k, v in CT.times([(CT.ts(l[:27]), l[28:].rstrip("\n")) for l in open(p) if len(l) > 28]).items()}
def load(): return json.load(open(OUT)) if os.path.exists(OUT) else {}


def report(r):
    p, d = r["pair"], r["defaults"]; lo, hi = 0.75 * FORECAST, 1.25 * FORECAST
    print(f"HERE v0+80: 4d with the pair {p['4d']:.1f} s, on glibc's defaults {d['4d']:.1f} s · forecast {FORECAST:.1f} s "
          f"({lo:.1f} to {hi:.1f}): {'H2 held' if lo <= d['4d'] <= hi else 'H2 broke'}")
    if "alone_pair" in r:
        a = r["alone_pair"]; print(f"   known-bad: 4d alone with the pair kept {a:.1f} s: {'a miss, H3 held' if not lo <= a <= hi else 'inside the band, H3 broke'}")
    print(f"   4cv: pair {p['4cv']:.1f} s, defaults {d['4cv']:.1f} s, +{d['4cv'] - p['4cv']:.1f} s: H4 {'held' if d['4cv'] - p['4cv'] >= 15 else 'broke'}")
    rat = sorted((d[l] / p[l], l) for l in QUIET); med = (rat[11][0]); rise = sorted((d[l] - p[l], l) for l in QUIET)
    print(f"   quiet lines {len(rat)}: median ratio {med:.3f} ({rat[11][1]}), lowest {rat[0][1]} {rat[0][0]:.2f}, highest {rat[-1][1]} {rat[-1][0]:.2f} · "
          f"largest rise {rise[-1][1]} {rise[-1][0]:+.1f} s: H5 {'held' if 0.9 <= med <= 1.1 and rise[-1][0] <= 15 else 'broke'}")
    print(f"   other lines that faulted on job A: " + ", ".join(f"{l} {p[l]:.1f} → {d[l]:.1f}" for l in ("4c", "4da", "4ai", "4cp", "4bg") if l in p and l in d))
    print(f"   whole gate: pair {sum(p.values()):.0f} s, defaults {sum(d.values()):.0f} s")
    for j, v in sorted(r.get("ci", {}).get("jobs", {}).items()):
        L = v["lines"]; q = L["4d"] / L["4cr"]
        a = f" · under {0.4 * A79:.1f} s: H6 {'held' if L['4d'] < 0.4 * A79 else 'broke'}" if j == "gate (A)" else ""
        print(f"   run {r['ci']['run']} {j} ({v['cpu']}): 4d {L['4d']:.1f} s{a} · 4d ÷ 4cr {q:.2f}: H7 {'held' if q < 9 else 'broke'} · 4cv {L.get('4cv', 0):.1f} s")


def main(a):
    r = load()
    if a[:1] == ["--record"]:
        r.update(pair=lt(a[1]), defaults=lt(a[2])); json.dump(r, open(OUT, "w"), indent=1); a = []
    elif a[:1] == ["--alone"]:
        r["alone_pair"] = float(a[1]); json.dump(r, open(OUT, "w"), indent=1); a = []
    elif a[:1] == ["--harvest"]:
        r["ci"] = dict(run=a[1], jobs=CB.ci_times(a[1])); json.dump(r, open(OUT, "w"), indent=1); a = []
    if a == []: report(r); return 0
    print(__doc__); return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
