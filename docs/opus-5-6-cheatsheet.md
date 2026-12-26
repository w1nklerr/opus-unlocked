# Claude Opus 5.6 cheat sheet

Facts as of December 2026, from Anthropic's API documentation. Prices and limits change; check the [pricing page](https://www.anthropic.com/pricing) before you plan a budget on them.

## The model

| | |
|---|---|
| Model ID | `claude-opus-5-6` |
| Context window | 1M tokens |
| Max output | 128K tokens (stream above about 16K) |
| Input / output | $4 / $20 per million tokens |
| Cache reads | $0.20 per million tokens |
| Batches | half price, results within 24 hours |

## What changed from older Claude models

- Thinking is always on. `{type: "disabled"}` and `budget_tokens` return a 400. Control depth with `output_config.effort`.
- Effort defaults to `medium`, not `high`. Set it explicitly on every route.
- `temperature`, `top_p` and `top_k` return a 400.
- No assistant prefill. Use structured outputs (`output_config.format`) or an instruction for the format.
- Forced tool use (`tool_choice` `any` or `tool`) returns a 400. Use `auto` with `strict: true` and name the tool in the prompt.
- Thinking blocks are tied to the model and the conversation. Keep histories append-only and pass blocks back unchanged.

## Spending fewer tokens

In order of what usually saves the most for the least effort:

1. **Cache the stable prefix.** Tools, then system prompt, then messages are hashed as one prefix. Keep the stable part first, put timestamps and per-request data after the last `cache_control` breakpoint, and check `usage.cache_read_input_tokens` is above zero on the second request. `scripts/cache_lint.py` finds the usual causes of misses.
2. **Pick effort per route.** `low` for classification, extraction and small edits; `medium` as the default; `high` for hard reasoning and long agent runs. Lower effort also means fewer tool calls and shorter replies.
3. **Trim what goes in every request.** Long system prompts and always-loaded instructions are paid for on every call. In Claude Code, run `/token-audit`.
4. **Keep long sessions small.** Context editing (beta) clears old tool results; compaction (beta) summarizes old turns when the context passes a threshold. In Claude Code, `/compact` or a fresh session does the same job by hand.
5. **Batch what can wait.** The Message Batches API is half price.
6. **Count before you send.** `POST /v1/messages/count_tokens` returns the input size for free.

Judge cost per finished task, not per request: a cheaper request that needs three retries is not cheaper.

## Prompting

- Give the whole task at the start: goal, context, constraints, and how you will judge it done.
- Write calm, plain instructions. Capitals and "CRITICAL" make the model over-apply a rule.
- Say what to do rather than listing what not to do.
- Ask it to verify where verification is cheap: run the tests, render the page, recompute the number.
- Set length and format in the prompt; effort barely changes reply length.

`/sharpen` applies these to any rough request.
