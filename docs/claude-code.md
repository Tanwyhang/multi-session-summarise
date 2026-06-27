# Claude Code Compatibility

This repository is Opencode-first, but the summarisation method works for Claude Code and similar transcript-based agents.

## Method

Normalize transcript entries into this shape:

```json
{
  "project": "ProjectAlpha",
  "created": "2026-06-27T18:03:13+08:00",
  "session_title": "optional thread label",
  "role": "user|assistant|tool",
  "text": "message text"
}
```

Then:

1. Filter for user-facing text messages.
2. Sort by `created` descending.
3. Group by `project`.
4. Take the latest 5 messages per project.
5. Summarise newest intent, current status, blockers, and next action.

## Skill Usage

Install `skills/multi-session-summarise/SKILL.md` into a Claude-compatible skills folder. The skill tells the agent to prefer latest messages over session names and includes the output format.

## Notes

- Claude Code transcript locations can vary by installation and version.
- Do not assume a single active conversation is the whole truth.
- Include subagent messages when they carry project-specific findings.
- Keep deployment/build claims tied to tool evidence.
