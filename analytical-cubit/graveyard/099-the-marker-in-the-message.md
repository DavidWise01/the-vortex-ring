# 099 · the v0+54 work commit's message (ed9a65b)
WHAT IT WAS: a commit message that described the calls push as "pushed alone" followed by the bracketed skip marker, quoting it.
KILLED BY: CI, by not running. No dot-gate run exists for ed9a65b; only the Pages build ran.
CAUSE: GitHub skips a push's workflows when the head commit's message contains the marker anywhere: a substring match, like 098's. Quoting it is the same as using it.
REPLACED BY: a follow-up commit, with the marker kept out of its message, carrying the refreshed witness record, so CI runs on the full v0+54 work.
WHY IT'S KEPT: The marker did its job twice this turn, once on purpose and once by accident. Any message that talks about the marker has to describe it without writing it.
