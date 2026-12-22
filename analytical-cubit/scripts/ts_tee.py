#!/usr/bin/env python3
"""v0+71: pass the gate's output through unchanged, and write each line with an ISO time in front to the file named, as GitHub's log
does in CI, so a gate line's local time is the gap between its header and the next one.  bash scripts/check.sh | ts_tee.py OUT > log"""
import datetime, sys
with open(sys.argv[1], "w") as f:
    for line in sys.stdin:
        sys.stdout.write(line); sys.stdout.flush()
        f.write(datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%fZ") + " " + line); f.flush()
