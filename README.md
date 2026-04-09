# claude-hooks

A collection of Claude Code hooks and Hookify rules that reduce friction in daily development sessions.

Built from real session data — these address the most common failure modes: full-file rewrites, wrong-project context, stuck fix loops, and lost session state.

---

## What's included

### Hook scripts (`hooks/`)

| Script | Event | What it does |
|--------|-------|-------------|
| `context-loader.py` | `UserPromptSubmit` | Auto-injects `HANDOFF.md` (working memory) + project `CLAUDE.md` by keyword. Nudges parallel agents on multi-task prompts. |
| `compare-before-write.py` | `PreToolUse → Write` | Warns when `Write` targets an existing file. Shows current vs incoming line count. Suggests `Edit` instead. |
| `detect-repetition.py` | `PostToolUse → Edit/Write` | Tracks edits in a rolling `/tmp` log. Warns when the same file is edited 4+ times in 15 ops (stuck loop signal). |
| `evaluate-session.py` | `Stop` | Prints a session summary (tool counts, loop risk). Appends to `~/.claude/session-ratings.jsonl` for trend tracking. |

### Hookify rules (`hookify-rules/`)

Hookify rules are markdown files with YAML frontmatter. Install via the [Hookify plugin](https://github.com/anthropics/claude-plugins-official).

| Rule | Triggers on | Action |
|------|-------------|--------|
| `warn-dangerous-rm.md` | `rm -rf` in any Bash call | warn |
| `warn-force-push.md` | `git push --force` or `-f` | warn |
| `pre-stop-snapshot.md` | Every session end | warn — prompts `/snapshot` or `/gsd:pause-work` |

---

## Setup

### 1. Copy hook scripts

```bash
mkdir -p ~/.claude/hooks
cp hooks/*.py ~/.claude/hooks/
chmod +x ~/.claude/hooks/*.py
```

### 2. Wire hooks into settings.json

Add to `~/.claude/settings.json`:

```json
{
  "hooks": {
    "UserPromptSubmit": [
      {
        "hooks": [{
          "type": "command",
          "command": "python3 ~/.claude/hooks/context-loader.py",
          "timeout": 5
        }]
      }
    ],
    "PreToolUse": [
      {
        "matcher": "Write",
        "hooks": [{
          "type": "command",
          "command": "python3 ~/.claude/hooks/compare-before-write.py",
          "timeout": 5
        }]
      }
    ],
    "PostToolUse": [
      {
        "matcher": "Edit|Write|MultiEdit",
        "hooks": [
          {
            "type": "command",
            "command": "python3 ~/.claude/hooks/detect-repetition.py",
            "timeout": 5
          }
        ]
      }
    ],
    "Stop": [
      {
        "hooks": [{
          "type": "command",
          "command": "python3 ~/.claude/hooks/evaluate-session.py",
          "timeout": 10
        }]
      }
    ]
  }
}
```

### 3. Install Hookify rules

Copy rule files to your project's `.claude/` directory:

```bash
# Per-project
cp hookify-rules/warn-dangerous-rm.md .claude/hookify.warn-dangerous-rm.local.md
cp hookify-rules/warn-force-push.md .claude/hookify.warn-force-push.local.md
cp hookify-rules/pre-stop-snapshot.md .claude/hookify.pre-stop-snapshot.local.md
```

Rules are active immediately — no restart needed.

### 4. Configure context-loader.py

Edit `PROJECT_MAP` in `hooks/context-loader.py` to match your project names and paths:

```python
PROJECT_MAP = {
    "myproject": [Path.home() / "code" / "myproject" / "CLAUDE.md"],
    "frontend":  [Path.home() / "code" / "frontend" / "CLAUDE.md"],
}
```

---

## How the working memory works

The context-loader auto-injects `HANDOFF.md` from your CWD on every prompt. If you use [GSD](https://github.com/obra/superpowers), run `/gsd:pause-work` at the end of each session — it writes `HANDOFF.md`. The next session picks it up automatically.

```
/gsd:pause-work  →  writes HANDOFF.md
next session     →  context-loader injects HANDOFF.md silently
Claude knows where you left off without any prompting
```

---

## Requirements

- Python 3.8+
- `jq` (for JSON validation hook, optional)
- Claude Code with hooks support
- [Hookify plugin](https://github.com/anthropics/claude-plugins-official) (for `.local.md` rules)
