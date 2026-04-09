#!/usr/bin/env python3
"""
Stuck-loop detector — fires on PostToolUse for Edit/Write/MultiEdit.
Tracks recent file edits in a rolling log and warns when the same file
is edited too many times in a short window (likely a fix loop).
"""
import os
import json
import time
from collections import Counter
from pathlib import Path

LOG_PATH = Path("/tmp/.claude-edit-log")
WINDOW = 15          # look at last N edits
THRESHOLD = 4        # same file edited >= this many times = loop
MAX_LOG_LINES = 100  # cap log size

# ── Parse tool input to get the file path ───────────────────────────────────
tool_input_raw = os.environ.get("CLAUDE_TOOL_INPUT", "{}")
try:
    tool_input = json.loads(tool_input_raw)
    file_path = tool_input.get("file_path", "")
except (json.JSONDecodeError, AttributeError):
    raise SystemExit(0)

if not file_path:
    raise SystemExit(0)

# ── Append to rolling log ────────────────────────────────────────────────────
entry = f"{time.time():.0f} {file_path}"
try:
    existing = LOG_PATH.read_text().splitlines() if LOG_PATH.exists() else []
except OSError:
    existing = []

lines = (existing + [entry])[-MAX_LOG_LINES:]
try:
    LOG_PATH.write_text("\n".join(lines) + "\n")
except OSError:
    raise SystemExit(0)

# ── Check for loops in the last WINDOW edits ────────────────────────────────
recent = [ln.split(" ", 1)[1] for ln in lines[-WINDOW:] if " " in ln]
counts = Counter(recent)
repeated = [(f, n) for f, n in counts.items() if n >= THRESHOLD]

if repeated:
    worst_file, worst_count = max(repeated, key=lambda x: x[1])
    print(
        f"\n⚠️  **Loop detected**: `{os.path.basename(worst_file)}` "
        f"has been edited {worst_count} times in the last {len(recent)} operations.\n\n"
        "This may indicate a stuck fix loop. Before continuing:\n"
        "- Step back and re-read the actual error message from scratch\n"
        "- Check if a different file is the real root cause\n"
        "- Consider `/gsd:debug` for a structured hypothesis → test → fix approach\n"
        "- Run the full test suite to get a clear picture of what's actually failing\n"
    )
