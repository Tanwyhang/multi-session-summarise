# Install With `npx skills`

This repository follows the open Agent Skills layout. The skill is discoverable at:

```text
skills/multi-session-summarise/SKILL.md
```

## List Skills

```bash
npx skills add Tanwyhang/multi-session-summarise --list
```

## Install For Opencode

Project-local install:

```bash
npx skills add Tanwyhang/multi-session-summarise \
  --skill multi-session-summarise \
  --agent opencode
```

Global install:

```bash
npx skills add Tanwyhang/multi-session-summarise \
  --skill multi-session-summarise \
  --agent opencode \
  --global
```

## Install For Multiple Agents

```bash
npx skills add Tanwyhang/multi-session-summarise \
  --skill multi-session-summarise \
  --agent opencode \
  --agent claude-code \
  --agent codex
```

## Use Without Installing

Print a prompt for the skill:

```bash
npx skills use Tanwyhang/multi-session-summarise@multi-session-summarise
```

Start a supported agent with the generated prompt:

```bash
npx skills use Tanwyhang/multi-session-summarise \
  --skill multi-session-summarise \
  --agent opencode
```

## Bundled Script

The skill includes this Python fallback resource:

```text
skills/multi-session-summarise/scripts/multi_session_summarise.py
```

After install, agents can read or run the bundled script from the installed skill directory when filesystem access is available.

For direct CLI usage, the repository also exposes an npx-native Node binary:

```bash
npx github:Tanwyhang/multi-session-summarise --help
```

The Node CLI has no npm dependencies. It prefers the system `sqlite3` command for read-only Opencode DB access and falls back to the bundled Python helper if `sqlite3` is unavailable.

## Direct Skill URL

The direct path form is also supported:

```bash
npx skills add https://github.com/Tanwyhang/multi-session-summarise/tree/main/skills/multi-session-summarise
```
