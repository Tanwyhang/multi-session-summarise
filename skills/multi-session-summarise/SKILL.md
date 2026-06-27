---
name: multi-session-summarise
description: Use this skill whenever the user asks to summarise Opencode sessions, multi-project agent work, concurrent coding sessions, latest agent messages, or "what are my agents doing". This skill is Opencode-first and focuses on latest messages across all matching sessions, grouped by project, rather than relying on stale session titles or the single newest session. Also use it for Claude Code or other agentic coding frameworks when transcript/session logs need to be summarised across multiple projects.
---

# Multi-Session Summarise

Summarise the newest intent across multiple projects and concurrent agent sessions. The key principle is simple: **session title is metadata; latest messages are ground truth**.

## When To Use

Use this skill when the user asks for any of these:

- Latest Opencode session changes.
- Multi-project status across agents.
- Last N messages per project.
- A management brief for several coding sessions running at once.
- A correction like “don’t check latest session, check latest messages.”
- Cross-framework summaries for Claude Code, Codex-style agents, or other agentic CLIs.

## Core Method

1. Find the session/transcript store.
2. Identify relevant project paths or infer them from session directories.
3. Extract user-facing text messages from all matching sessions.
4. Sort by actual message timestamp, not session updated time alone.
5. Group by project path/name.
6. Pull the latest 5 messages per project by default.
7. Summarise newest intent, current state, blockers, and likely next action.

Do not summarise only the latest session per project unless the user explicitly asks for that. Concurrent agents often leave important newer intent in a different session.

## Opencode Workflow

If this skill was installed with `npx skills add`, follow the method in this file first. If a cloned repository or package checkout is available, prefer the Node CLI because it is npx-native and has no npm dependencies:

```bash
node bin/multi-session-summarise.js \
  --project ProjectAlpha=/path/to/project-alpha \
  --project ProjectBeta=/path/to/project-beta \
  --limit 5
```

The installable skill also includes a Python fallback helper inside the skill directory:

```text
scripts/multi_session_summarise.py
```

Example fallback command from the installed skill directory:

```bash
python scripts/multi_session_summarise.py \
  --project ProjectAlpha=/path/to/project-alpha \
  --project ProjectBeta=/path/to/project-beta \
  --project ProjectGamma=/path/to/project-gamma \
  --project ProjectDelta=/path/to/project-delta \
  --limit 5
```

Users can install this skill with:

```bash
npx skills add Tanwyhang/multi-session-summarise --skill multi-session-summarise -a opencode
```

Or use it once without installing:

```bash
npx skills use Tanwyhang/multi-session-summarise@multi-session-summarise
```

Default Opencode DB:

```text
~/.local/share/opencode/opencode.db
```

Use read-only access. Never modify the Opencode DB.

## Output Shape

For each project, report:

```markdown
**ProjectName**
Newest intent: [one sentence]

- [latest message context]
- [second latest message context]
- [third latest message context]
- [fourth latest message context]
- [fifth latest message context]

Status: [done / in progress / blocked / needs verification]
Next action: [if obvious]
```

Keep summaries compact but include enough context for multi-project management.

## Interpretation Rules

- Treat direct user messages as the strongest intent signal.
- Treat assistant progress messages as current execution state.
- Treat tool messages as verification/deployment evidence.
- If a newer audit says issues remain, do not report an earlier “completed” message as final.
- If deployment status later becomes Ready, update the state accordingly.
- If messages conflict, mention the conflict and prefer the newest timestamp.
- Redact secrets, tokens, keys, passwords, cookies, and authorization headers.

## Cross-Agent Adaptation

For Claude Code or other frameworks, map their transcript format into the same fields:

- `project`: repo path or workspace name.
- `created`: message timestamp.
- `session_title`: optional session/thread label.
- `text`: user/assistant message text.

Then apply the same grouping and last-N summarisation method.

## Common Mistakes To Avoid

- Do not use only the latest session title.
- Do not ignore parallel subagent sessions.
- Do not hide the fact that work is still in plan/audit mode.
- Do not claim code is deployed unless a later message or tool output verifies deployment.
- Do not print raw secrets from transcripts.
