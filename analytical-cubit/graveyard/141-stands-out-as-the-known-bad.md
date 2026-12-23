# 141 · "stands out" as the known-bad's test

**WHAT IT WAS.** The known-bad of gate line 4db (v0+77): with the bare yardstick 4cx's scale in place of the call measured in context, 4d must *stand out*, on every stored job whose in-context ratio is at least twice the bare one. "Stands out" means past 20 s, past 10%, and past the line's own spread.

**KILLED BY.** Run 51453433653's job B (Xeon 6975P-C). The bare forecast for 4d was 30.8 s against 50.4 measured: a miss of 63.5%, the same failure as on every other job. But 4d was over by 19.6 s, and the floor is 20 s, so it did not "stand out" and the known-bad printed FAIL. Call H7 broke as written.

**CAUSE.** The 20 s floor exists so that short lines' noise isn't called slow. A known-bad asks a different question: is this yardstick wrong? A 63.5% miss answers it; the floor hid it, because 4d is a short line on a fast machine.

**REPLACED BY.** The miss itself: with the bare scale, 4d's forecast must miss by more than 25%. On the four stored jobs with 4cx it misses by +73.9%, +73.3%, +76.1% and +63.5%; the in-context forecast misses the same four by +4.8%, +8.7%, −8.5% and +3.4%.

**WHY IT'S KEPT.** A known-bad should test the property it stands for, not a threshold built for something else. Changed after the CI result, and said so in the calls file and the script.
