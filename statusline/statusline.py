#!/usr/bin/env python3
"""Claude Code status line: model, context in use, session cost, folder.

Claude Code passes a JSON object on stdin. Context in use is the input side of
the last request (input + cache reads + cache writes), read from the session
transcript. Prints one line; never raises.
"""
import json
import os
import sys

TAIL_BYTES = 2_000_000


def last_context_tokens(path):
    if not path or not os.path.isfile(path):
        return None
    try:
        with open(path, "rb") as f:
            f.seek(0, os.SEEK_END)
            size = f.tell()
            f.seek(max(0, size - TAIL_BYTES))
            lines = f.read().splitlines()
    except OSError:
        return None
    for raw in reversed(lines):
        try:
            entry = json.loads(raw)
        except ValueError:
            continue
        msg = entry.get("message") if isinstance(entry, dict) else None
        usage = msg.get("usage") if isinstance(msg, dict) else None
        if not isinstance(usage, dict):
            continue
        total = sum(int(usage.get(k) or 0) for k in (
            "input_tokens", "cache_read_input_tokens", "cache_creation_input_tokens"))
        if total:
            return total
    return None


def short(n):
    if n >= 1_000_000:
        return f"{n / 1_000_000:.2f}M"
    if n >= 1000:
        return f"{round(n / 1000)}k"
    return str(n)


def main():
    try:
        data = json.load(sys.stdin)
    except ValueError:
        data = {}
    parts = []
    model = (data.get("model") or {}).get("display_name")
    if model:
        parts.append(model.replace("Claude ", ""))
    ctx = last_context_tokens(data.get("transcript_path"))
    if ctx:
        parts.append(f"ctx {short(ctx)}")
    cost = (data.get("cost") or {}).get("total_cost_usd")
    if isinstance(cost, (int, float)):
        parts.append(f"${cost:.2f}")
    folder = (data.get("workspace") or {}).get("current_dir") or data.get("cwd")
    if folder:
        parts.append(os.path.basename(folder.rstrip("/\\")) or folder)
    print(" · ".join(parts) or "opus-unlocked")


if __name__ == "__main__":
    try:
        main()
    except Exception:  # a status line must never break the session
        print("opus-unlocked")
