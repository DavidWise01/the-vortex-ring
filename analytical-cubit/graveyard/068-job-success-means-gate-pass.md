# 068 · "the CI job passed, so the gate passed in CI" (v0+35 to v0+43, 17 runs)
WHAT IT WAS: Every v0+NNb section recorded "CI <run> PASS" from the jobs' conclusion: success on both jobs.
KILLED BY: reading the log of the one run that did fail (50327748393, the stray cache files) and finding `GATE: FAIL` in it, then in every run back to v0+35.
CAUSE: The gate step was `bash check.sh | tee /tmp/gate.log` without pipefail, so the step took tee's exit status. And line 4ao has imported mpmath since v0+35, which the workflow never installed. The gate failed, the job didn't notice, and neither did I.
REPLACED BY: pipefail on the gate step, a known-bad (`false | tee` must fail the step), an explicit last-line check for `GATE: PASS`, and mpmath pinned in the install. A run counts as CI PASS only with all four.
WHY IT'S KEPT: For eight rounds "CI PASS" was a claim about the job, not the gate. The verdict and value checks did run and pass every time, so the numbers stand. Line 4ao itself never ran in CI.
