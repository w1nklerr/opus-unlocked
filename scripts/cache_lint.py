#!/usr/bin/env python3
"""Find common causes of missed prompt-cache hits and wasted spend in Claude API code.

Usage: python3 scripts/cache_lint.py [path ...]   (default: current directory)

Heuristic and line based: it points at lines worth a look, it does not prove a
bug. Scans .py, .ts, .tsx, .js, .mjs, .cjs files that call the Messages API.
"""
import os
import re
import sys

EXT = {".py", ".ts", ".tsx", ".js", ".mjs", ".cjs"}
SKIP_DIRS = {"node_modules", ".git", "dist", "build", ".venv", "venv", "__pycache__", ".next"}
CALLS = re.compile(r"messages\.(create|stream|parse)\b|messages/batches|/v1/messages")
PROMPTISH = re.compile(r"system|prompt|instructions", re.I)
VOLATILE = [
    (re.compile(r"datetime\.(now|utcnow|today)\(|time\.time\(|Date\.now\(|new Date\("),
     "time value in a prompt: every request gets a different prefix, so the cache never hits. "
     "Move it after the last cache breakpoint, for example into the latest user message."),
    (re.compile(r"uuid\d?\(|randomUUID\(|random\.|Math\.random\("),
     "random value in a prompt: the prefix changes every request. Keep it out of system and tools."),
    (re.compile(r"json\.dumps\((?![^)]*sort_keys\s*=\s*True)"),
     "json.dumps without sort_keys=True in a prompt: key order can change between runs and break the prefix."),
]
RULES = [
    (re.compile(r"budget_tokens"),
     "budget_tokens is rejected with a 400 on Opus 5.6; use thinking {type: adaptive} with output_config.effort."),
    (re.compile(r"\btemperature\b|\btop_p\b|\btop_k\b"),
     "sampling parameters are rejected on Opus 5.6; remove them."),
    (re.compile(r"[\"']type[\"']\s*:\s*[\"']disabled[\"']|type\s*=\s*[\"']disabled[\"']"),
     "thinking cannot be disabled on Opus 5.6 (400); lower output_config.effort instead."),
]


def files(paths):
    for root in paths:
        if os.path.isfile(root):
            yield root
            continue
        for d, dirs, names in os.walk(root):
            dirs[:] = [x for x in dirs if x not in SKIP_DIRS]
            for n in names:
                if os.path.splitext(n)[1] in EXT:
                    yield os.path.join(d, n)


def lint(path):
    try:
        text = open(path, encoding="utf-8", errors="replace").read()
    except OSError:
        return []
    if not CALLS.search(text):
        return []
    out = []
    lines = text.splitlines()
    for i, line in enumerate(lines, 1):
        window = " ".join(lines[max(0, i - 3):i])
        if PROMPTISH.search(window):
            for rx, msg in VOLATILE:
                if rx.search(line):
                    out.append((i, msg))
        for rx, msg in RULES:
            if rx.search(line):
                out.append((i, msg))
    if "cache_control" not in text:
        out.append((0, "no cache_control in this file: a long, stable system prompt or tool list "
                       "is read at a tenth of the price or less when cached. Add a breakpoint after it."))
    if "effort" not in text:
        out.append((0, "no output_config.effort: Opus 5.6 defaults to medium. Set it per route; "
                       "low for simple routes, high for hard ones."))
    return out


def main():
    paths = sys.argv[1:] or ["."]
    total = 0
    for path in files(paths):
        found = lint(path)
        for line, msg in found:
            where = f"{path}:{line}" if line else path
            print(f"{where}: {msg}")
        total += len(found)
    print(f"\n{total} finding(s)." if total else "No findings.")


if __name__ == "__main__":
    main()
