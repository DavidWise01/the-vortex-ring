# the-blow-up-posing-as-a-leak  (v0+5, 2026-12-10)
WHAT IT WAS   Known-bad 4 in tests/swirl_carry.py: the centred non-flux form "drifts the total" (drift > 1e-6).
KILLED BY     Reading the number: drift 1.6e4. A leak is small. That was the scheme blowing up.
CAUSE         400 steps of an unstable centred scheme. The known-bad passed for the wrong reason, so it proved nothing
              about conservation.
REPLACED BY   20 small steps, max|Γ| checked < 1.01 (still bounded), drift 1.0e-4: a real leak.
WHY IT'S KEPT A known-bad that makes noise for the wrong reason is as blind as one that stays silent.
