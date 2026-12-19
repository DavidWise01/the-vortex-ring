# v0+47: every script a gate line captures runs through x. A non-zero exit prints "EXIT r from …" (inside the capture, so the line shows it)
# and is recorded in $EXF. exok fails if anything was recorded and empties the record; it goes FIRST in each line's test chain so it
# always runs and a failure is never blamed on the next line. x sits inside pipes, so `tail -1` can't hide the code.
: "${EXF:=$(mktemp)}"; export EXF
x() { "$@"; local r=$?; [ "$r" = 0 ] || echo "EXIT $r from ${*: -2}" | tee -a "$EXF"; return 0; }
exok() { if [ -s "$EXF" ]; then : > "$EXF"; return 1; fi; return 0; }
# v0+48: a pooled line `v=$(a --self-test; a)` is split into one capture per command, so the gate knows which call printed what.
# jn rebuilds the pooled text exactly as $(a; b) would (non-empty captures, newline-joined); stpin ST PL requires the self-test's
# "SELF-TEST" line in the self-test capture and NOT in the plain one (an argument swap makes each call do the other's job).
jn() { local o="" s; for s in "$@"; do [ -n "$s" ] && o+="${o:+$'\n'}$s"; done; printf '%s' "$o"; }
stpin() { grep -q "SELF-TEST" <<<"$1" && ! grep -q "SELF-TEST" <<<"$2"; }
