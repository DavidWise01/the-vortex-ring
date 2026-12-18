# 070 · the fault rule's amendment: "skip a comparison if a str constant appears anywhere in an operand" (v0+44)
WHAT IT WAS: written before any mutant ran, to stop `a[:1] == ["--self-test"]` (argument parsing) from being chosen.
KILLED BY: the run: 3 of 16 scripts (kernel_variants, ldx_sweep, norms) came out NO SITE, and 4 others had their chosen line moved without the calls file saying so.
CAUSE: dict-key subscripts (`v["expm_max"]`) contain str constants too. The amendment excluded every comparison that read a record field.
REPLACED BY: rule 2 for the three NO SITE scripts (str constants inside a subscript's key don't count), disclosed in the calls file before those three ran; all three CAUGHT.
WHY IT'S KEPT: Moving the target after seeing it is the thing calls-before-runs exists to prevent. This move happened before results, was disclosed, and still cost four scripts their original site.
