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

The skill includes this resource:

```text
skills/multi-session-summarise/scripts/multi_session_summarise.py
```

After install, agents can read or run the bundled script from the installed skill directory when filesystem access is available.

## Direct Skill URL

The direct path form is also supported:

```bash
npx skills add https://github.com/Tanwyhang/multi-session-summarise/tree/main/skills/multi-session-summarise
```
