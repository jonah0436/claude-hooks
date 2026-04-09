---
name: warn-force-push
enabled: true
event: bash
pattern: git\s+push.*--force|git\s+push.*-f\b
action: warn
---

**Force push detected**

Force pushing rewrites remote history and can destroy teammates' work (or your own if branches diverge unexpectedly).

Before proceeding:

- Is this a personal/feature branch that no one else has checked out?
- Have you confirmed there are no commits on the remote you haven't pulled?
- Are you sure you don't want `--force-with-lease` instead? (safer — fails if remote has new commits)

If pushing to main or master: **stop and reconsider entirely.**
