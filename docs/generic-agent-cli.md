# Generic Agent CLI Adapter

Use this adapter model for any coding agent framework that stores sessions as JSONL, SQLite, log files, or transcript directories.

## Adapter Contract

Produce records with these fields:

```json
{
  "project": "Project name or path",
  "timestamp_ms": 1782554593000,
  "created": "2026-06-27 18:03:13",
  "session_title": "optional",
  "role": "user|assistant|tool",
  "text": "message text"
}
```

## Summarisation Algorithm

```text
for each transcript source:
  extract records
  infer project from cwd, repo root, or session metadata
  discard empty text
  redact secrets

sort records by timestamp descending
take N records per project
summarise newest intent and status
```

## Recommended Summary Fields

- Newest intent.
- Last 5 message context.
- Current status.
- Blockers.
- Next action.
- Evidence for deploy/build/push claims.

## Framework Examples

- Opencode: SQLite `session` + `part` tables.
- Claude Code: transcript files or CLI-visible conversation logs.
- Codex-style agents: JSONL conversation logs with cwd metadata.
- Custom orchestrators: event streams with project/worktree IDs.

The framework details change; the timestamp-first grouping method stays the same.
