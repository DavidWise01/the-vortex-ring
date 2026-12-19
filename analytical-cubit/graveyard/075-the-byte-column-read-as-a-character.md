# 075 · mutate_gate.py slicing source lines at ast's column offsets (v0+44 to v0+46)
WHAT IT WAS: `mutate` and `seg_of` cut the faulted comparison out of its line with ast's col_offset/end_col_offset.
KILLED BY: the v0+46 refind, which printed norms' comparison as "norm'] > 0):." instead of "v['norm'] > 0".
CAUSE: ast columns count UTF-8 bytes; Python strings index characters. The house style puts "·" (2 bytes) in printed lines, so every "·" before a site shifts the slice one character right.
REPLACED BY: chars(line, bytecol), plus a two-byte known-bad in the harness self-test (the old harness returns no site on it).
WHY IT'S KEPT: It harmed nothing: 1 of 29 recorded faults was on such a line, and the shifted slice happened to hold the same " > ". A tool that measures other tools' blind spots had one of its own, and luck covered it.
