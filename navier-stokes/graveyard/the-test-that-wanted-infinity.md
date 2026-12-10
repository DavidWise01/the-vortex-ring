# the-test-that-wanted-infinity  (v0+4, 2026-12-10)
WHAT IT WAS   tests/carrying.py check 2: the steepest slope at t = 0.95 must be within 8% of 1/(1−t) = 20, on 256 points.
KILLED BY     The test failing (12.97), then a resolution study: 12.97 / 16.15 / 18.37 on 256 / 512 / 1024 points.
CAUSE         A grid with spacing h cannot show a slope much above ~1/h. Near the blow-up time the physics runs
              away from what the instrument can resolve. The threshold asked the instrument for the physics.
REPLACED BY   Match where resolved (t = 0.8, within 3%); near t = 1 demand only that doubling the grid moves closer.
WHY IT'S KEPT Changing a test after it fails is the move most likely to hide a real fault. This one is recorded
              with the numbers that justified it, so anyone can check that the physics was right and the test wrong.
