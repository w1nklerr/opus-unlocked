---
name: sharpen
description: Rewrite a rough request into a clear, complete prompt before any work starts. Use when the user types /sharpen, asks to improve or rewrite a prompt, or gives a short, vague request for a large task and asks for help phrasing it.
argument-hint: <rough request> [--run]
allowed-tools: [Read, Glob, Grep]
---

# Sharpen

The user's rough request: $ARGUMENTS

Turn it into a prompt that a strong model can finish in one pass without guessing. The goal is a better result with fewer turns, so fewer tokens overall: a vague request costs more in follow-ups than a clear one costs to write.

## Steps

1. Read the request and, when it is about this repository, look at just enough of the project (file tree, README, the files the request names) to fill in facts the user left out. Do not read whole directories.
2. Find what is missing. Check, in this order:
   - Goal: what the finished thing does, and for whom.
   - Context: stack, existing code, constraints that already exist.
   - Scope: what is in and what is explicitly out.
   - Done: how the user will judge it finished (tests pass, page renders, numbers match).
   - Output: what to hand back (files, a diff, a short report).
3. If something is missing and you cannot infer it from the project, ask at most three short questions, all in one message, and stop. Ask only what changes the result. Pick a sensible default for everything else and say so in the prompt.
4. Write the sharpened prompt.

## How the prompt should read

- Plain sentences, in the user's language. State the task first, then context, then constraints, then what done means.
- Give the whole task up front. Opus 5.6 does its best work when it sees the full picture at the start instead of receiving it piece by piece.
- Say what to do, not only what to avoid. One clear instruction beats three warnings.
- No shouting. Capitals, "CRITICAL" and "you MUST" make current models over-apply a rule; a calm sentence works better.
- Keep facts the user gave exactly as given: names, numbers, versions, paths.
- Ask for verification where it is cheap: run the tests, open the page, check the numbers.
- Leave out anything that does not change the result. A longer prompt is not a better prompt.

## Output

Show the result like this:

```
Sharpened prompt
----------------
<the prompt>

Defaults I chose
----------------
- <each assumption, one line>
```

If the arguments contain `--run`, skip the display and carry out the sharpened prompt directly, stating the defaults in one line first. Otherwise end by asking whether to run it.
