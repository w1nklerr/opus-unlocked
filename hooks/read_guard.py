#!/usr/bin/env python3
"""PreToolUse hook: stop whole-file reads of very large text files.

Blocks `Read` without offset/limit, and `cat`/`type` in Bash, when the file is
larger than OPUS_UNLOCKED_READ_LIMIT_KB (default 256). Claude gets the size and
a cheaper way to read it. Anything else passes untouched. Never raises.
"""
import json
import os
import shlex
import sys

LIMIT_KB = int(os.environ.get("OPUS_UNLOCKED_READ_LIMIT_KB", "256") or 256)
SKIP_EXT = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".bmp", ".pdf", ".ipynb", ".svg"}


def too_big(path, cwd):
    if not path:
        return None
    full = os.path.expanduser(path)
    if not os.path.isabs(full):
        full = os.path.join(cwd or os.getcwd(), full)
    if os.path.splitext(full)[1].lower() in SKIP_EXT or not os.path.isfile(full):
        return None
    size = os.path.getsize(full)
    return size if size > LIMIT_KB * 1024 else None


def deny(path, size, via):
    kb = size // 1024
    tokens = size // 4
    reason = (
        f"{path} is {kb} KB, about {tokens:,} tokens, so reading it whole would fill the context. "
        "Search it with Grep first, or read the part you need with Read and offset/limit"
        + (" (or head/tail/sed -n in Bash)" if via == "bash" else "")
        + ". If you really need all of it, read it in chunks and say why."
    )
    print(json.dumps({"hookSpecificOutput": {
        "hookEventName": "PreToolUse",
        "permissionDecision": "deny",
        "permissionDecisionReason": reason,
    }}))


def main():
    data = json.load(sys.stdin)
    tool = data.get("tool_name")
    args = data.get("tool_input") or {}
    cwd = data.get("cwd")
    if tool == "Read":
        if args.get("offset") is not None or args.get("limit") is not None:
            return
        size = too_big(args.get("file_path"), cwd)
        if size:
            deny(args["file_path"], size, "read")
    elif tool == "Bash":
        cmd = args.get("command") or ""
        if any(ch in cmd for ch in "|;&><`$"):
            return  # piped or compound commands usually limit their own output
        try:
            words = shlex.split(cmd)
        except ValueError:
            return
        if not words or os.path.basename(words[0]) not in ("cat", "type"):
            return
        for word in words[1:]:
            if word.startswith("-"):
                continue
            size = too_big(word, cwd)
            if size:
                deny(word, size, "bash")
                return


if __name__ == "__main__":
    try:
        main()
    except Exception:
        pass  # a broken guard must never block work
