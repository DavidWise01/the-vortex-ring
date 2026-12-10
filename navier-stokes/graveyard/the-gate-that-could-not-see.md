# TOMBSTONE: the first gate (scripts/check.sh step 3, v0, 2026-12-10)
- WHAT IT WAS: listed theorem names from the source with grep and asked Lean for each one's axioms.
- KILLED BY: its own known-bad. A fake axiom placed outside the namespace passed: the grep list never asked about it. GATE: PASS on a cheating file.
- CAUSE: it trusted a list built from text instead of asking the compiled module what it contains.
- REPLACED BY: step 3a (any `axiom` line in source fails) and 3b (Lean walks every theorem in the compiled module, any name, any namespace). Both known-bads now fail: fake axiom, hidden sorry.
- WHY IT'S KEPT: an alarm that never rang was tested by making it ring.
