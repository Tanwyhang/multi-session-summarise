# Opencode Usage

Multi-Session Summarise is Opencode-first. It reads Opencode's local SQLite session database and summarises the latest messages across all matching sessions.

## Database Location

Default path:

```text
~/.local/share/opencode/opencode.db
```

Related files such as `opencode.db-wal` and `opencode.db-shm` may exist. The script opens the DB with `mode=ro&immutable=1` and does not write to it.

## Recommended Command

```bash
python scripts/multi_session_summarise.py \
  --project ProjectAlpha=/path/to/project-alpha \
  --project ProjectBeta=/path/to/project-beta \
  --project ProjectGamma=/path/to/project-gamma \
  --project ProjectDelta=/path/to/project-delta \
  --limit 5
```

If `--project` is omitted, the script infers projects from all session directories.

## Manual SQL: Latest Sessions By Project

```sql
select
  s.id,
  s.title,
  s.directory,
  datetime(max(p.time_created) / 1000, 'unixepoch', 'localtime') as latest_part
from session s
join part p on p.session_id = s.id
group by s.id
order by max(p.time_created) desc
limit 30;
```

Use this only for discovery. It is not enough for final summarisation because a single latest session can hide newer messages in other project sessions.

## Manual SQL: Last 5 Messages Per Project

```sql
with scoped as (
  select
    s.id,
    s.title,
    case
      when s.directory like '/path/to/project-alpha/%' then 'ProjectAlpha'
      when s.directory = '/path/to/project-beta' then 'ProjectBeta'
      when s.directory = '/path/to/project-gamma' then 'ProjectGamma'
      when s.directory like '/path/to/project-delta%' then 'ProjectDelta'
    end as project
  from session s
), text_parts as (
  select
    scoped.project,
    scoped.title,
    p.time_created,
    datetime(p.time_created / 1000, 'unixepoch', 'localtime') as created,
    replace(json_extract(p.data, '$.text'), char(10), ' ') as text,
    row_number() over (partition by scoped.project order by p.time_created desc) as rn
  from part p
  join scoped on scoped.id = p.session_id
  where scoped.project is not null
    and json_extract(p.data, '$.type') = 'text'
    and json_extract(p.data, '$.text') is not null
    and length(trim(json_extract(p.data, '$.text'))) > 0
)
select project, created, title, text
from text_parts
where rn <= 5
order by project, time_created desc;
```

## How To Interpret Output

- User text usually defines intent.
- Assistant text usually defines current state.
- Tool output verifies claims such as build passed, deploy ready, pushed to GitHub.
- The newest timestamp wins when older and newer messages conflict.
- If the last messages are plan/audit only, report that work is not implemented yet.

## Troubleshooting

- If no rows are returned, verify project paths match `session.directory`.
- If a project has many subfolders, map the parent path with `--project Name=/parent/path`.
- If text appears stale, increase `--limit` or inspect tool events separately.
- If secrets appear in transcripts, keep redaction enabled.
