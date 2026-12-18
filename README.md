# claude-mute

A single aggressive token-saving mode for Agent Skills. It minimizes visible output and reasoning while preserving technical accuracy.

## Install

```sh
mkdir -p ~/.claude/skills
cp -r "/home/scr1pt/Desktop/claude mute" ~/.claude/skills/claude-mute
```

For Pi or other Agent Skills clients, copy the directory to `~/.agents/skills/claude-mute` or the client's skills directory.

## Usage

Load `claude-mute` to enable it.

- `/mute` — toggle.
- `/mute on` — enable.
- `/mute off`, `/unmute`, or `stop mute` — disable.

Coding responses contain only code, diffs, or commands unless a short note is essential. Other responses use the fewest words possible. Security/data-loss warnings and explicit requests for detail use normal prose.
