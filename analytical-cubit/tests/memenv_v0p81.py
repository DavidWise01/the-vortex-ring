#!/usr/bin/env python3
"""v0+81 · gate line 4dj: the gate's memory environment, declared and checked. The gate declares what it expects in GATE_MEMORY:
"pair" (MALLOC_TRIM_THRESHOLD_=268435456 and MALLOC_MMAP_THRESHOLD_=67108864, nothing else) or "defaults" (no MALLOC_* variable
and no GLIBC_TUNABLES). Unset means "defaults". The line fails on any mismatch, so an environment nobody printed can't stand in
for a baseline again (tombstone 144). Its known-bad: the opposite declaration, judged against the same environment, must fail.
  memenv_v0p81.py               the verdict (exit 1 on a mismatch)"""
import os, sys
PAIR = {"MALLOC_TRIM_THRESHOLD_": "268435456", "MALLOC_MMAP_THRESHOLD_": "67108864"}
WANT = {"pair": PAIR, "defaults": {}}


def found(env): return {k: v for k, v in env.items() if k.startswith("MALLOC_") or k == "GLIBC_TUNABLES"}
def matches(decl, env): return decl in WANT and found(env) == WANT[decl]


def main():
    decl = os.environ.get("GATE_MEMORY", "defaults"); f = found(os.environ)
    other = {"pair": "defaults", "defaults": "pair"}.get(decl, "defaults")
    ok = matches(decl, os.environ); kb = not matches(other, os.environ)
    print(f"MEMENV81 KNOWN-BAD v0+81 (the opposite memory declaration, judged against this gate's environment): {'PASS' if ok and kb else 'FAIL'} · "
          f"this gate's declared memory settings match what it runs with: {'yes' if ok else 'no'} · the opposite declaration rejected: {'yes' if kb else 'no'}")
    print(f"MEMENV81 reading (v0+81, not pinned): declared {decl}{' (GATE_MEMORY unset)' if 'GATE_MEMORY' not in os.environ else ''} · found "
          + (" · ".join(f"{k}={v}" for k, v in sorted(f.items())) if f else "no GLIBC_TUNABLES, no MALLOC_* variable"))
    return 0 if ok and kb else 1


if __name__ == "__main__":
    sys.exit(main())
