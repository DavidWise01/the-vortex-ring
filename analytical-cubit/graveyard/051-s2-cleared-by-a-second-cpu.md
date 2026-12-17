# 051 · "v0+21b S2 cleared: bit-identical on a second CPU" (v0+35b C3, stamped LIT; RETRACTED)
WHAT IT WAS: The clearance that emptied the open list in v0+35b.
KILLED BY: v0+36 K2. With numpy's SIMD dispatch unpinned (AVX-512 on this machine), S2's operand moved 2.66e-15. Its clearance threshold, 1% of the bar, is 3.2e-16, so the move is 8.3×. The verdict itself still holds (its slack grew from 9.2e-15 to 1.07e-14).
CAUSE: The "second way" couldn't differ: every CPU ran the same forced kernels with the same numpy dispatch pin. Agreement from a test that cannot disagree is not evidence.
REPLACED BY: S2 reopened by name in the drift screen (records/drift-screen-v0p36.json, "reopened"). S3 survived the real second way (6.7e-16 vs 1.6e-14) and stays cleared.
WHY IT'S KEPT: It is the first retracted LIT in the screen's life. The retraction came from a control (the variant tool), not from a person.
