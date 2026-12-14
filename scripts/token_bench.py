#!/usr/bin/env python3
"""Estimate token and cost savings from claude-mute output + CoT compression.

Uses a dependency-free heuristic (~4 chars/token or 1.33x word count, taking max)
so it runs anywhere without external packages.
"""

import argparse
import json
import math
import re
import sys
from pathlib import Path


def estimate_tokens(text: str) -> int:
    if not text.strip():
        return 0
    words = re.findall(r"\S+", text)
    by_chars = math.ceil(len(text) / 4.0)
    by_words = math.ceil(len(words) * 1.33)
    return max(by_chars, by_words)


def compare(base_cot: str, base_out: str, mute_cot: str, mute_out: str, out_price_per_m: float) -> dict:
    b_cot = estimate_tokens(base_cot)
    b_out = estimate_tokens(base_out)
    m_cot = estimate_tokens(mute_cot)
    m_out = estimate_tokens(mute_out)

    b_tot = b_cot + b_out
    m_tot = m_cot + m_out

    def pct(before: int, after: int) -> float:
        return round(((before - after) / before) * 100.0, 1) if before > 0 else 0.0

    saved_tokens = b_tot - m_tot
    saved_usd_per_1k_turns = round((saved_tokens * 1000 / 1_000_000) * out_price_per_m, 4)

    return {
        "baseline": {"cot": b_cot, "output": b_out, "total": b_tot},
        "muted": {"cot": m_cot, "output": m_out, "total": m_tot},
        "reduction_pct": {
            "cot": pct(b_cot, m_cot),
            "output": pct(b_out, m_out),
            "total": pct(b_tot, m_tot),
        },
        "saved_tokens_per_turn": saved_tokens,
        "saved_usd_per_1k_turns": saved_usd_per_1k_turns,
        "output_price_per_1m_usd": out_price_per_m,
    }


SAMPLE = {
    "base_cot": (
        "Let me look at the user's question. They are asking why POST /api/login throws a 500 error "
        "when email is missing. Looking at routes/auth.ts line 28, we call req.body.email.toLowerCase(). "
        "If email is undefined, calling .toLowerCase() throws a TypeError, which isn't caught so Express "
        "returns a 500 Internal Server Error. To fix this, we should validate req.body.email before calling "
        ".toLowerCase() and return a 400 Bad Request. Let me explain this clearly and provide the corrected code snippet."
    ),
    "base_out": (
        "Great question! The 500 error happens because routes/auth.ts calls req.body.email.toLowerCase() "
        "on line 28 without checking if email exists first. When email is missing, req.body.email is undefined, "
        "causing an uncaught TypeError that Express turns into a 500 response. To fix this, validate email upfront "
        "and return a 400 status:\n"
        "const email = typeof req.body?.email === 'string' ? req.body.email.trim().toLowerCase() : '';\n"
        "if (!email) return res.status(400).json({ error: 'email required' });\n"
        "Let me know if you'd like me to add schema validation with Zod!"
    ),
    "mute_cot": "auth.ts:28 email.toLowerCase() on undef -> 500. Guard -> 400.",
    "mute_out": (
        "routes/auth.ts:28: email undefined -> .toLowerCase() throws uncaught TypeError (500).\n"
        "const email = typeof req.body?.email === 'string' ? req.body.email.trim().toLowerCase() : '';\n"
        "if (!email) return res.status(400).json({ error: 'email required' });"
    ),
}


def main() -> int:
    parser = argparse.ArgumentParser(description="Benchmark claude-mute CoT + output token savings.")
    parser.add_argument("--input", type=Path, help="JSON file with base_cot, base_out, mute_cot, mute_out keys")
    parser.add_argument("--price", type=float, default=15.0, help="Output token price in USD per 1M tokens (default: 15.0)")
    parser.add_argument("--json", action="store_true", help="Print raw JSON output")
    args = parser.parse_args()

    data = json.loads(args.input.read_text(encoding="utf-8")) if args.input else SAMPLE
    result = compare(
        data.get("base_cot", ""),
        data.get("base_out", ""),
        data.get("mute_cot", ""),
        data.get("mute_out", ""),
        args.price,
    )

    if args.json:
        print(json.dumps(result, indent=2))
        return 0

    b = result["baseline"]
    m = result["muted"]
    r = result["reduction_pct"]
    print(f"CoT tokens:    {b['cot']:>5} -> {m['cot']:>5}  (-{r['cot']}%)")
    print(f"Output tokens: {b['output']:>5} -> {m['output']:>5}  (-{r['output']}%)")
    print(f"Total tokens:  {b['total']:>5} -> {m['total']:>5}  (-{r['total']}%)")
    print(f"Saved/1k turns at ${result['output_price_per_1m_usd']}/1M: ${result['saved_usd_per_1k_turns']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
