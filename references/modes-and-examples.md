# Modes & Before/After Examples

## Mode Selection Guide

Each mode has an `on`/`off` toggle. Enabling a mode switches off any previously active mode; disabling the active mode restores normal verbosity.

- **`lite`** (`/mute lite on` | `/mute lite off`) — Keep normal grammar, strip filler, greetings, hedging, and CoT rehearsal. Best for team-readable answers or nuanced explanations.
- **`mute`** *(default)* (`/mute on` | `/mute off`, or `/mute mute on|off`) — Telegraphic fragments + Chain-of-Draft CoT (≤5–8 words/step). Best daily driver for coding and debugging.
- **`ultra`** (`/mute ultra on` | `/mute ultra off`) — Symbolic fragments (`->`, `!=`, `✓/✗`) + Tier-0 direct output. Best for rapid iteration and high-volume agent loops.
- **`code`** (`/mute code on` | `/mute code off`) — Code/diff/command only with at most a 1-line note. Zero prose in CoT or output.
- **Global off** (`/unmute` or `stop mute`) — Turn off whichever mode is currently active and restore normal verbosity.

---

## Example 1: Debugging a Crash

**Prompt:** "Why is `POST /api/login` throwing 500 when `email` is missing?"

### Baseline (Verbose — ~185 CoT tokens + ~115 output tokens = ~300 tokens)

**CoT:**
> Let me look at the user's question. They are asking why POST /api/login throws a 500 error when email is missing. Looking at `routes/auth.ts` line 28, we call `req.body.email.toLowerCase()`. If `email` is undefined, calling `.toLowerCase()` throws a TypeError, which isn't caught so Express returns a 500 Internal Server Error. To fix this, we should validate `req.body.email` before calling `.toLowerCase()` and return a 400 Bad Request. Let me explain this clearly and provide the corrected code snippet.

**Output:**
> Great question! The 500 error happens because `routes/auth.ts` calls `req.body.email.toLowerCase()` on line 28 without checking if `email` exists first. When `email` is missing, `req.body.email` is `undefined`, causing an uncaught `TypeError` that Express turns into a 500 response. To fix this, validate `email` upfront and return a `400` status:
> ```ts
> const email = typeof req.body?.email === "string" ? req.body.email.trim().toLowerCase() : "";
> if (!email) return res.status(400).json({ error: "email required" });
> ```
> Let me know if you'd like me to add schema validation with Zod!

### `lite` (~35 CoT + ~55 output = ~90 tokens, -70%)

**CoT:**
> `routes/auth.ts:28` calls `req.body.email.toLowerCase()` on undefined -> uncaught TypeError -> 500. Fix: guard string + return 400.

**Output:**
> `routes/auth.ts:28` calls `.toLowerCase()` on `undefined`, throwing an uncaught `TypeError` (500). Validate `email` first:
> ```ts
> const email = typeof req.body?.email === "string" ? req.body.email.trim().toLowerCase() : "";
> if (!email) return res.status(400).json({ error: "email required" });
> ```

### `mute` *(default)* (~18 CoT + ~42 output = ~60 tokens, -80%)

**CoT:**
> `auth.ts:28` `email.toLowerCase()` on undef -> 500. Guard -> 400.

**Output:**
> `routes/auth.ts:28`: `email` undefined -> `.toLowerCase()` throws uncaught `TypeError` (500).
> ```ts
> const email = typeof req.body?.email === "string" ? req.body.email.trim().toLowerCase() : "";
> if (!email) return res.status(400).json({ error: "email required" });
> ```

### `ultra` (~8 CoT + ~34 output = ~42 tokens, -86%)

**CoT:**
> `auth.ts:28` undef->500. Fix: 400.

**Output:**
> `routes/auth.ts:28` `email==undef -> TypeError(500)`:
> ```ts
> const email = typeof req.body?.email === "string" ? req.body.email.trim().toLowerCase() : "";
> if (!email) return res.status(400).json({ error: "email required" });
> ```

### `code` (~6 CoT + ~28 output = ~34 tokens, -89%)

**CoT:**
> `auth.ts:28` guard->400.

**Output:**
> ```ts
> // routes/auth.ts:28
> const email = typeof req.body?.email === "string" ? req.body.email.trim().toLowerCase() : "";
> if (!email) return res.status(400).json({ error: "email required" });
> ```

---

## Example 2: Auto-Clarity Exemption (Destructive Command)

**Prompt:** "How do I reset my local git branch to match origin/main?"

Even in `ultra` mode, destructive data-loss risk triggers full clarity:

> **Warning:** `git reset --hard` permanently discards uncommitted local changes and untracked edits to tracked files. Commit or stash first (`git stash -u`) if you need them.
> ```bash
> git fetch origin
> git reset --hard origin/main
> ```
