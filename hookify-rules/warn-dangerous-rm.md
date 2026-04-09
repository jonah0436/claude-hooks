---
name: warn-dangerous-rm
enabled: true
event: bash
pattern: rm\s+-rf
action: warn
---

**Dangerous rm -rf detected**

You're about to run a recursive delete. Before proceeding:

- Verify the exact path is what you intend — no typos, no wrong directory
- Check you are NOT in a home directory or project root unless intentional
- Consider using `trash` instead of `rm -rf` if available (reversible)

If this is intentional and you've verified the path, you may proceed.
