#!/usr/bin/env python3
"""
Compare-before-write — fires on PreToolUse for Write.
If the target file already exists, shows a brief diff summary so Claude
knows what it's about to overwrite and can reconsider using Edit instead.
"""
import os
import json
import sys
from pathlib import Path

tool_input_raw = os.environ.get("CLAUDE_TOOL_INPUT", "{}")
try:
    tool_input = json.loads(tool_input_raw)
    file_path = tool_input.get("file_path", "")
except (json.JSONDecodeError, AttributeError):
    raise SystemExit(0)

if not file_path:
    raise SystemExit(0)

target = Path(file_path)
if not target.exists():
    # New file — Write is fine, nothing to compare
    raise SystemExit(0)

# ── File exists: warn and show stats ────────────────────────────────────────
try:
    existing = target.read_text(errors="replace")
except OSError:
    raise SystemExit(0)

new_content = tool_input.get("content", "")
existing_lines = existing.splitlines()
new_lines = new_content.splitlines() if new_content else []

print(
    f"\n⚠️  **Write on existing file**: `{file_path}`\n\n"
    f"- Current size: {len(existing_lines)} lines / {len(existing)} chars\n"
    f"- Incoming size: {len(new_lines)} lines / {len(new_content)} chars\n\n"
    "**This will replace the entire file.** "
    "If you only need to change specific lines, use `Edit` instead — "
    "it preserves context and is easier to review.\n\n"
    "Only proceed with `Write` if a full rewrite is genuinely necessary.\n"
)
