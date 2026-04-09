#!/usr/bin/env python3
"""
Session evaluator — fires on Stop events.
Reads the session op log written by session-tracker.sh and outputs a brief
performance summary: tool counts, edit/revert ratio, estimated loop risk.
Appends to ~/.claude/session-ratings.jsonl for trend tracking.
"""
import os
import json
import time
from pathlib import Path
from collections import Counter

LOG_PATH = Path("/tmp/.claude-session-ops")
RATINGS_PATH = Path.home() / ".claude" / "session-ratings.jsonl"
EDIT_LOG = Path("/tmp/.claude-edit-log")

# ── Read op log ──────────────────────────────────────────────────────────────
ops: list[str] = []
if LOG_PATH.exists():
    try:
        ops = [ln.strip() for ln in LOG_PATH.read_text().splitlines() if ln.strip()]
    except OSError:
        pass

if not ops:
    raise SystemExit(0)

counts = Counter(ops)
total = sum(counts.values())

# ── Read edit log for loop risk ──────────────────────────────────────────────
edit_lines: list[str] = []
if EDIT_LOG.exists():
    try:
        edit_lines = [ln.split(" ", 1)[1] for ln in EDIT_LOG.read_text().splitlines() if " " in ln]
    except OSError:
        pass

file_counts = Counter(edit_lines)
max_repeats = max(file_counts.values(), default=0)
loop_risk = "high" if max_repeats >= 4 else "medium" if max_repeats >= 3 else "low"

# ── Build rating record ──────────────────────────────────────────────────────
record = {
    "ts": int(time.time()),
    "total_ops": total,
    "tool_breakdown": dict(counts),
    "files_edited": len(file_counts),
    "max_file_repeats": max_repeats,
    "loop_risk": loop_risk,
}

# Append to persistent log
try:
    with RATINGS_PATH.open("a") as f:
        f.write(json.dumps(record) + "\n")
except OSError:
    pass

# ── Print summary ────────────────────────────────────────────────────────────
risk_icon = {"low": "✓", "medium": "⚠", "high": "⚠️"}[loop_risk]

print(f"\n## Session summary")
print(f"- Total tool calls: {total}")
if counts:
    breakdown = ", ".join(f"{k}: {v}" for k, v in sorted(counts.items(), key=lambda x: -x[1])[:5])
    print(f"- Tool breakdown: {breakdown}")
print(f"- Files touched: {len(file_counts)}")
print(f"- Loop risk: {risk_icon} {loop_risk}" + (f" ('{max(file_counts, key=file_counts.get)}' edited {max_repeats}×)" if max_repeats >= 3 else ""))
print(f"- Log: {RATINGS_PATH}")

# Clean up session logs
try:
    LOG_PATH.unlink(missing_ok=True)
    EDIT_LOG.unlink(missing_ok=True)
except OSError:
    pass
