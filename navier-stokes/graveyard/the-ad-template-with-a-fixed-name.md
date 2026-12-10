# the-ad-template-with-a-fixed-name  (v0+4, 2026-12-10)
WHAT IT WAS   Per-issue ad scripts copied from the last one, each opening a named source ad and replacing old wording.
KILLED BY     Two breaks in one turn: a rename hit the source file name; a list check matched words already replaced.
              Then an empty filename sent a command to wait on stdin. Twice.
CAUSE         Each script carried the previous issue's exact sentences as search keys.
REPLACED BY   ads/make_ad.py: newest ad on disk, 9 structural slots, a spec of fields, refuses on any gap.
WHY IT'S KEPT A tool that has to know what it said last time will break on what it said last time.
