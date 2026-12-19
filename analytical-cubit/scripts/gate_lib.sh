# v0+47: every script a gate line captures runs through x. A non-zero exit prints "EXIT r from …" (inside the capture, so the line shows it)
# and is recorded in $EXF. exok fails if anything was recorded and empties the record; it goes FIRST in each line's test chain so it
# always runs and a failure is never blamed on the next line. x sits inside pipes, so `tail -1` can't hide the code.
: "${EXF:=$(mktemp)}"; export EXF
x() { "$@"; local r=$?; [ "$r" = 0 ] || echo "EXIT $r from ${*: -2}" | tee -a "$EXF"; return 0; }
exok() { if [ -s "$EXF" ]; then : > "$EXF"; return 1; fi; return 0; }
