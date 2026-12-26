---
name: statusline
description: Install the opus-unlocked status line, which shows the model, the context in use and the session cost. Use when the user types /statusline or asks to see token use or cost while they work.
allowed-tools: [Read, Bash, Edit]
---

# Install the status line

The status line shows, for example:

```
Opus 5.6 · ctx 84k · $1.92 · opus-unlocked
```

- `ctx`: tokens the last request sent, read from the session transcript (input plus cache reads and writes). When it climbs past a few hundred thousand, `/compact` or a fresh session is usually cheaper than going on.
- `$`: the cost Claude Code reports for this session. On a subscription plan it is what the same use would cost on the API, not a charge.

## Steps

1. Copy the script to a stable place, because the plugin folder changes with each version:

```bash
mkdir -p ~/.claude && cp "${CLAUDE_PLUGIN_ROOT}/statusline/statusline.py" ~/.claude/opus-unlocked-statusline.py
```

   If `CLAUDE_PLUGIN_ROOT` is empty, find the script with `find ~/.claude/plugins -path '*opus-unlocked*/statusline/statusline.py' | head -1`.

2. Read `~/.claude/settings.json` (create it as `{}` if it does not exist). If it already has a `statusLine`, show it to the user and ask before you replace it.
3. Set:

```json
"statusLine": { "type": "command", "command": "python3 ~/.claude/opus-unlocked-statusline.py" }
```

   On Windows use `python` instead of `python3` if that is what runs Python there.

4. Tell the user it appears after their next message.
