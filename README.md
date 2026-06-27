# Multi-Session Summarise

**Multi-Session Summarise** is an Opencode-first skill and utility for summarising the latest intent across many concurrent AI coding agent sessions. It is designed for multi-project management when several agents are working at once and session titles are no longer enough.

Instead of asking “what is the newest session?”, it asks the better question:

> What are the latest messages across all sessions, grouped by project?

## SEO Keywords

`opencode`, `multi-session`, `session-summary`, `ai-agents`, `claude-code`, `agentic-workflows`, `coding-agent`, `developer-productivity`, `sqlite`, `multi-project`, `AI coding agents`, `agent session summarizer`, `Opencode session summary`, `Claude Code skill`

## Why This Exists

Agentic coding workflows often run multiple sessions at the same time:

- one agent deploying production,
- one agent auditing a feature,
- one agent fixing frontend issues,
- one agent running verification,
- another planning the next change.

If you summarise only the “latest session”, you miss the real state. This skill summarises the **latest messages** across all matching sessions and groups them by project.

## Features

- Opencode-first session summarisation.
- Reads `~/.local/share/opencode/opencode.db` in read-only mode.
- Groups by project path, not session title.
- Pulls the latest 5 messages per project by default.
- Supports explicit project mappings.
- Markdown and JSON output.
- Secret redaction by default.
- Portable method for Claude Code and other agentic coding frameworks.
- Includes an installable agent skill at `skills/multi-session-summarise/SKILL.md`.
- Installable with `npx skills add Tanwyhang/multi-session-summarise --skill multi-session-summarise`.
- Includes an npx-native Node CLI with no npm dependencies.
- Uses the system `sqlite3` CLI first for best active SQLite/WAL compatibility, with Python fallback.

## Quick Start

Install the skill with the open Agent Skills CLI:

```bash
npx skills add Tanwyhang/multi-session-summarise --skill multi-session-summarise -a opencode
```

Install globally for Opencode:

```bash
npx skills add Tanwyhang/multi-session-summarise --skill multi-session-summarise -a opencode -g
```

Use once without installing:

```bash
npx skills use Tanwyhang/multi-session-summarise@multi-session-summarise
```

List available skills in this repository:

```bash
npx skills add Tanwyhang/multi-session-summarise --list
```

Run the standalone utility from a cloned repository:

```bash
node bin/multi-session-summarise.js \
  --project ProjectAlpha=/path/to/project-alpha \
  --project ProjectBeta=/path/to/project-beta \
  --project ProjectGamma=/path/to/project-gamma \
  --project ProjectDelta=/path/to/project-delta \
  --limit 5
```

Run directly through npx from GitHub:

```bash
npx github:Tanwyhang/multi-session-summarise \
  --project ProjectAlpha=/path/to/project-alpha \
  --project ProjectBeta=/path/to/project-beta \
  --limit 5
```

After npm publication, the command becomes:

```bash
npx multi-session-summarise --project ProjectAlpha=/path/to/project-alpha --limit 5
```

JSON output:

```bash
node bin/multi-session-summarise.js --limit 5 --json
```

Custom Opencode database path:

```bash
node bin/multi-session-summarise.js --db ~/.local/share/opencode/opencode.db
```

## Example Output

```markdown
## ProjectAlpha

Newest message: `2026-06-27 18:03:13`

Recent context:
- `18:03:13` `scheduler follow-up`: Updating default scheduler agent copy so future prompts avoid relative date labels.
- `18:02:36` `scheduler follow-up`: Carry selected schedule mode into confirmed booking and preserve online links.
- `18:01:49` `scheduler follow-up`: Tightening scheduler instructions: no “today/tomorrow”; use configured schedule list.

Status: in-progress scheduler behavior update.
```

For a fuller management-brief example with multiple fictional projects, see `examples/management-brief.md`.

## Skill Installation

Recommended install method:

```bash
npx skills add Tanwyhang/multi-session-summarise --skill multi-session-summarise
```

Target specific agents:

```bash
npx skills add Tanwyhang/multi-session-summarise --skill multi-session-summarise -a opencode -a claude-code
```

Manual install is also supported. Copy the skill folder into your agent skills directory:

```bash
cp -R skills/multi-session-summarise ~/.claude/skills/
```

For Opencode setups that support local skills, place `skills/multi-session-summarise/SKILL.md` in the configured skills directory.

The installable skill includes a bundled utility script at:

```text
skills/multi-session-summarise/scripts/multi_session_summarise.py
```

The repository also includes a Node CLI at:

```text
bin/multi-session-summarise.js
```

See `docs/npx-skills.md` for `npx skills add`, `npx skills use`, global installs, and multi-agent examples.

## CLI Options

```text
--db PATH              Opencode SQLite DB path
--project Name=PATH    Project path mapping, repeatable
--limit N              Messages per project, default 5
--since VALUE          Epoch milliseconds or ISO datetime
--json                 Emit JSON instead of Markdown
--no-redact            Disable default secret redaction
```

## Opencode Compatibility

The script expects Opencode's SQLite tables:

- `session`
- `part`

It reads text parts with:

```sql
json_extract(part.data, '$.type') = 'text'
json_extract(part.data, '$.text')
```

See `docs/opencode.md` for SQL templates and troubleshooting.

## Claude Code And Other Agent Frameworks

The summarisation method is framework-agnostic:

1. Extract messages from the framework transcript store.
2. Normalize them to `project`, `created`, `session_title`, `text`.
3. Sort by message timestamp.
4. Group by project.
5. Summarise the last N messages.

See `docs/claude-code.md` and `docs/generic-agent-cli.md`.

## Safety

- Uses read-only SQLite access.
- The Node CLI prefers the system `sqlite3` command because it handles live SQLite databases and WAL files well.
- Redacts common token/key/password patterns by default.
- Does not write to session stores.
- Does not require network access after install.

## License

MIT
