#!/usr/bin/env python3
"""
Context loader hook — fires on UserPromptSubmit.
1. Injects HANDOFF.md (working memory) from CWD if present.
2. Detects project keywords → injects that project's CLAUDE.md.
3. Nudges toward parallel agents when multiple independent tasks detected.

Install: add to ~/.claude/settings.json under hooks.UserPromptSubmit
See README for full setup instructions.
"""
import os
import re
from pathlib import Path

HOME = Path.home()
prompt = os.environ.get("CLAUDE_USER_PROMPT", "").lower()

if not prompt:
    raise SystemExit(0)

# ── Working memory (always inject if present) ────────────────────────────────
# Reads HANDOFF.md from the current working directory (written by /gsd:pause-work).
state_path = Path.cwd() / "HANDOFF.md"
if state_path.is_file():
    try:
        state = state_path.read_text().strip()
        if state:
            print("## Working memory (HANDOFF.md)\n")
            print(state)
            print()
    except OSError:
        pass

# ── Project keyword → context files ─────────────────────────────────────────
# Edit PROJECT_MAP to match your own project names and paths.
# Only files that actually exist will be loaded (checked before injection).
PROJECTS_DIR = HOME / "Desktop" / "Claude Projects"

PROJECT_MAP: dict[str, list[Path]] = {
    # keyword        : [path to CLAUDE.md or any context file]
    "overlaygen"     : [PROJECTS_DIR / "overlaygen" / "CLAUDE.md"],
    "premiere"       : [PROJECTS_DIR / "overlaygen" / "CLAUDE.md"],
    "obsidian"       : [PROJECTS_DIR / "obsidian-processor" / "CLAUDE.md"],
    "obsidian-processor": [PROJECTS_DIR / "obsidian-processor" / "CLAUDE.md"],
    "n8n"            : [PROJECTS_DIR / "n8n creator" / "CLAUDE.md"],
    "notion"         : [PROJECTS_DIR / "n8n creator" / "CLAUDE.md"],
    "pac"            : [PROJECTS_DIR / "PAC" / "CLAUDE.md"],
}

MAX_CHARS_PER_FILE = 2500

loaded: list[str] = []
seen: set[Path] = set()

for keyword, paths in PROJECT_MAP.items():
    if keyword in prompt:
        for path in paths:
            if path in seen or not path.is_file():
                continue
            try:
                content = path.read_text()
                if len(content) > MAX_CHARS_PER_FILE:
                    content = content[:MAX_CHARS_PER_FILE] + "\n… [truncated]"
                loaded.append(f"### Context: `{path}`\n\n{content}")
                seen.add(path)
            except OSError:
                pass

if loaded:
    print("## Auto-loaded project context\n")
    print("\n\n---\n\n".join(loaded))
    print()

# ── Parallel agent nudge ─────────────────────────────────────────────────────
# Detects prompts with multiple independent tasks and suggests parallel agents.
PARALLEL_SIGNALS = [
    r"\band also\b",
    r"\bas well as\b",
    r"\bsimultaneously\b",
    r"\bat the same time\b",
    r"\bboth\b.*\band\b",
    r"^\s*[-*]\s+.+\n\s*[-*]\s+",    # 2+ bullet points
    r"^\s*\d+\.\s+.+\n\s*\d+\.\s+",  # numbered list with ≥2 items
    r"\b(step 1|task 1|first.*then.*and)\b",
]

if any(re.search(p, prompt, re.MULTILINE) for p in PARALLEL_SIGNALS):
    print(
        "## Parallel agent opportunity\n"
        "This prompt appears to contain multiple independent tasks. "
        "If they don't depend on each other, consider using "
        "`superpowers:dispatching-parallel-agents` to run them simultaneously.\n"
    )
