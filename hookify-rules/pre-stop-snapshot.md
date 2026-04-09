---
name: pre-stop-snapshot
enabled: true
event: stop
pattern: .*
action: warn
---

**Before ending this session:**

If substantive work was done (code written, bugs fixed, plans made), run `/snapshot` or `/gsd:pause-work` to write HANDOFF.md before stopping.

Ask yourself:
- Did I make any code changes that aren't committed yet?
- Is there a phase in progress that needs a state snapshot?
- Would the next session know exactly where to pick up?

If yes to any of these — run `/snapshot` now.
If this was a read-only or trivial session — you may proceed.
