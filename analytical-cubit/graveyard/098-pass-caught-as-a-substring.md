# 098 · gate line 4af's `grep -q "PASS (caught)"` (v0+24 to v0+53)
WHAT IT WAS: how 4af confirmed machines' --self-test-check: some line of its output contains "PASS (caught)".
KILLED BY: mutation (v0+54, machines L37, VISIBLE): with the self-test-check broken to print FAIL, the gate still passed.
CAUSE: in v0+52 I added the window self-test to the same output, and its line also says "PASS (caught)". From then on, either line could satisfy the grep, so a FAIL in one was hidden by the other.
REPLACED BY: each self-test line pinned exactly (grep -qxF); MACHINES CHECK keeps a pattern pin, since its run count grows.
WHY IT'S KEPT: A substring check gets weaker every time a line is added next to it, and nothing in the old line says so. It was my own addition that weakened it, and only breaking the code on purpose showed it.
