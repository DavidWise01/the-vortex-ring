# 097 · calls_order.py --witness --live, first run (v0+54)
WHAT IT WAS: the live comparison of GitHub's push log with records/push-witness.json.
KILLED BY: me, reading its output: "WITNESS LIVE: matches the record (0 pushes read from GitHub)".
CAUSE: the harvest asked `gh repo view` for the repository's name, and that goes through GraphQL, which this environment refuses. The name came back empty, the API call failed, zero pushes were read and an empty record was written. The live compare then read zero again, and nothing equals nothing.
REPLACED BY: the slug read from the git remote; a harvest that reads no pushes exits 1 and writes nothing. The real harvest reads 152.
WHY IT'S KEPT: It's the oldest failure in this repo in a new place: a check whose good news is silence. Only the offline check caught it (v0p54 marked WRONG), because it expected a held entry that an empty read couldn't give.
