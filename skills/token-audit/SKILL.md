---
name: token-audit
description: Find what costs tokens on every request in this project and propose cuts. Use when the user types /token-audit, asks why sessions are expensive or fill up fast, or asks to slim down CLAUDE.md, rules, skills or settings.
argument-hint: [--apply]
allowed-tools: [Read, Glob, Grep, Bash, Edit]
---

# Token audit

Everything in CLAUDE.md, imported rule files and always-loaded instructions is sent with every request in the session. A few hundred unneeded lines there cost more over a week than any single large task. This audit finds that weight and proposes cuts without losing anything the project needs.

Arguments: $ARGUMENTS

## 1. Inventory

Measure each file that loads into every session, with `wc -c` (about 4 characters per token in English, fewer in other languages and code):

- `CLAUDE.md` and `CLAUDE.local.md` in the project root and parent directories, and `~/.claude/CLAUDE.md`
- files they import with `@path`
- `.claude/rules/` and any other rule files the project uses
- `.claude/settings.json`, `.claude/settings.local.json`: check for a `permissions.deny` list
- the descriptions of skills and commands under `.claude/` (their descriptions load every session; their bodies load only when used)

Report a table: file, characters, estimated tokens.

## 2. Findings

Go through the instruction files and mark each passage with one finding:

| Finding | What it looks like |
|---|---|
| Duplicate | The same rule in two files, or twice in one file |
| Stale | Names a file, script, command or dependency that no longer exists (check with Glob and Grep before you say so) |
| Obvious | Tells the model something it does by default ("write clean code", "be helpful") |
| Shouting | Capitals, "CRITICAL", "MUST", repeated warnings; current models over-apply these, so a calm sentence is better and shorter |
| Conflict | Two rules that cannot both hold |
| Reference dump | Long reference material (API tables, full style guides) that belongs in a separate file read on demand |
| Noise read | Large generated or vendored paths the model may read (build output, `node_modules`, lock files, logs, data dumps) with no `permissions.deny` entry |

Do not mark as cruft: project-specific commands, paths, conventions, safety rules, and anything the user wrote about how they want to be worked with. When unsure, keep it and say why.

## 3. Proposal

- A diff for each instruction file: removals, merges, rewrites of shouted rules into plain sentences, and long references moved into `docs/` with a one-line pointer.
- A `permissions.deny` block for noise paths, for example:

```json
{
  "permissions": {
    "deny": ["Read(./node_modules/**)", "Read(./dist/**)", "Read(./**/*.log)"]
  }
}
```

- The total before and after, in characters and estimated tokens.

Apply the edits only when the arguments contain `--apply` or the user says yes. Never delete a file; move content instead.
