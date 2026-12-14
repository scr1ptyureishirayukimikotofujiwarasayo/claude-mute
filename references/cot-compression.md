# Chain-of-Thought (CoT) Token Compression Guide

Reasoning models (Claude extended thinking, o1/o3, DeepSeek-R1, Gemini thinking) frequently spend 5x–20x more tokens in internal thinking than in visible output. Because thinking tokens are billed at output rates, compressing CoT is the largest lever for cost and latency reduction.

## 1. Chain-of-Draft (CoD) Shorthand Notation

Replace prose reasoning with telegraphic symbolic steps (target: ≤5–8 words per step):

| Verbose CoT | Compressed CoD |
|---|---|
| "Let me carefully read the error message. It says TypeError on line 42 of auth.ts because user might be null." | `auth.ts:42 TypeError -> user nullable` |
| "I should check if there are other callers of getUser before changing the return type." | `grep getUser callers` |
| "Now let me write out the full response explaining why this happened and how to fix it." | *(omit — never rehearse output)* |
| "Wait, let me double-check that 14 * 6 is 84. Yes, 10*6=60, 4*6=24, 60+24=84." | `14*6=84 ✓` |

### Standard Shorthand Symbols

- `->` leads to / fix / output
- `=>` implies / result
- `!=` / `==` mismatch / match
- `✓` / `✗` verified / rejected
- `w/` / `w/o` with / without
- `fn` / `cfg` / `err` / `ret` function / config / error / return
- `file.ts:42` exact location anchor

## 2. Five High-Yield CoT Waste Patterns to Eliminate

1. **Output Rehearsal**: Drafting the user-facing response inside `<thinking>` and then emitting the same text again doubles output cost. Decide the structure (`3 bullets: cause, diff, cmd`) and write the prose only in the final output.
2. **Prompt Echoing**: Restating the user's question in thinking wastes 50–200 tokens per turn. Start directly at step 1 of solving.
3. **Verification Loops**: Repeating "Let me double check..." on deterministic facts or already-verified tool outputs. Verify once, mark `✓`, exit thinking.
4. **Phantom Edge-Case Spirals**: Analyzing hypothetical constraints not present in the codebase or request. Check only invariants relevant to the touched symbols.
5. **Serial Tool Chatter**: Making 5 sequential single-file tool calls triggers 5 separate CoT blocks. Batch independent reads/searches in parallel so the model reasons once over the combined context.

## 3. Effort-Tier Routing Matrix

| Tier | Task Examples | Target CoT | Action |
|---|---|---|---|
| **Tier 0** | Factual lookup, syntax check, rename, 1-line fix | 0 steps | Emit answer directly |
| **Tier 1** | Bug fix, unit test, small function, CLI pipeline | ≤3 micro-steps | `symptom -> root cause -> patch` |
| **Tier 2** | Multi-file refactor, race condition, schema migration | Compact scratchpad | Invariants + touched files + diff order only |

## 4. Client & API Hard Caps (Pair with Behavioral Rules)

Prompt rules steer *how* the model thinks; client/API parameters hard-cap *how much* it can spend.

### Claude Code

```bash
# Lower reasoning effort for routine sessions (low | medium | high)
export CLAUDE_CODE_EFFORT_LEVEL=low

# Hard-cap thinking tokens per turn (0 disables extended thinking)
export MAX_THINKING_TOKENS=1024
```

Interactive slash command inside Claude Code:
- `/effort low` (or `/effort medium` for complex architecture tasks)

### Pi Coding Agent

```bash
# Start with minimal or low thinking level
pi --thinking minimal
# Or disable thinking for mechanical tasks
pi --thinking off
```

### Anthropic Messages API

```json
{
  "model": "claude-sonnet-4-6",
  "thinking": { "type": "enabled", "budget_tokens": 1024 },
  "output_config": { "effort": "low" }
}
```

Use `budget_tokens: 1024` (minimum supported budget) for Tier 1 tasks, omit `thinking` for Tier 0 tasks, and raise budget only for Tier 2 debugging/architecture.
