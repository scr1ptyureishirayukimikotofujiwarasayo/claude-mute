# claude-mute

An Agent Skill (compatible with Claude Code, Pi, Cursor, and Codex) named after **Claude from GTA III**—the iconic mute protagonist who never utters a wasted word and simply executes the job. Suppresses verbose LLM output **and** compresses internal Chain-of-Thought (CoT) reasoning tokens by 60–80% while keeping full technical accuracy.

Inspired by `caveman`-style telegraphic output compression and GTA III's silent-protagonist ethos, extended with Chain-of-Draft (CoD) thinking rules, anti-rehearsal constraints, effort-tier routing, and client thinking-budget settings.

## Structure

```text
claude mute/
├── SKILL.md                         # Compact core skill (~500 tokens when loaded)
├── README.md                        # Install & usage guide
├── references/
│   ├── cot-compression.md           # CoD notation, waste patterns, API/CLI caps
│   └── modes-and-examples.md        # Before/after CoT + output examples per mode
└── scripts/
    └── token_bench.py               # Dependency-free token & cost savings estimator
```

## Install

Use the portable directory name `claude-mute` when installing into a skills directory:

### Claude Code
```bash
mkdir -p ~/.claude/skills
cp -r "/home/scr1pt/Desktop/claude mute" ~/.claude/skills/claude-mute
```

### Pi / Agent Skills (`~/.agents/skills` or `~/.pi/agent/skills`)
```bash
mkdir -p ~/.pi/agent/skills
cp -r "/home/scr1pt/Desktop/claude mute" ~/.pi/agent/skills/claude-mute
```

## Usage

Invoke directly or let the model auto-load when asked to cut verbosity/tokens:

- `/skill:claude-mute` (Pi) or `/claude-mute` (Claude Code)
- Toggle any mode `on` or `off`:
  - `/mute lite on` / `/mute lite off`
  - `/mute on` / `/mute off` (or `/mute mute on` / `/mute mute off`)
  - `/mute ultra on` / `/mute ultra off`
  - `/mute code on` / `/mute code off`
- Global disable: `/unmute` or `stop mute`

## Recommended Companion Env Vars (Hard CoT Cap)

Pair the behavioral CoT compression in `SKILL.md` with hard client/API caps:

```bash
# Claude Code
export CLAUDE_CODE_EFFORT_LEVEL=low
export MAX_THINKING_TOKENS=1024

# Pi
pi --thinking minimal
```

## Benchmark

Run the included estimator on the built-in sample or a custom JSON transcript:

```bash
python3 scripts/token_bench.py
python3 scripts/token_bench.py --price 15.0 --json
```
