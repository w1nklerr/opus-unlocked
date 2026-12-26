# opus-unlocked

Sharper prompts and fewer wasted tokens for Claude Opus 5.6 in Claude Code.

Most of what a session costs is not the hard part of the task. It is vague requests that need three follow-ups, instruction files that are resent with every message, and large files read whole when ten lines were needed. This plugin goes after those three.

| Part | What it does |
|---|---|
| `/sharpen` | Rewrites a rough request into a complete prompt: goal, context, scope, what done means. Asks at most three questions, only when the answer changes the result. |
| `/token-audit` | Measures what loads into every request (CLAUDE.md, imports, rules, skill descriptions), marks duplicate, stale and shouted instructions, and proposes a slimmer version and a `permissions.deny` list for noise paths. |
| Read guard | A hook that stops whole-file reads of text files over 256 KB and points Claude to Grep or a partial read instead. |
| `/statusline` | Installs a status line with the model, the context in use and the session cost. |
| `scripts/cache_lint.py` | For Claude API code: finds what breaks the prompt cache (timestamps and random values in prompts, unsorted JSON) and settings Opus 5.6 rejects. |
| [Cheat sheet](docs/opus-5-6-cheatsheet.md) | Opus 5.6 prices, limits, API changes and the levers that save the most. |

## Install

In Claude Code:

```
/plugin marketplace add w1nklerr/opus-unlocked
/plugin install opus-unlocked@opus-unlocked
```

Then run `/statusline` once if you want the status line. The hook needs Python 3 on `PATH`.

## Usage

```
/sharpen add dark mode to the settings page
/sharpen write a scraper for product prices --run
/token-audit
/token-audit --apply
```

```bash
python3 scripts/cache_lint.py src/
```

## Configuration

| Variable | Default | Meaning |
|---|---|---|
| `OPUS_UNLOCKED_READ_LIMIT_KB` | `256` | Files above this size cannot be read whole. |

To turn the read guard off, disable the plugin with `/plugin`, or raise the limit.

## Notes

- Token estimates use about four characters per token for English text. Code and other languages use more tokens per character.
- The cost on the status line is the figure Claude Code reports. On a subscription it shows what the same use would cost on the API.
- Every part works with other Claude models too; the defaults and the cheat sheet are tuned for Opus 5.6.

## License

MIT. Community project, not affiliated with or endorsed by Anthropic. Claude and Opus are trademarks of Anthropic, PBC.
