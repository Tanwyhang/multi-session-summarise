#!/usr/bin/env python3
"""Summarise latest Opencode messages across multiple projects and sessions.

This script is intentionally read-only. It opens the Opencode SQLite database
with SQLite's immutable URI mode so agents can inspect concurrent sessions
without mutating session state.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sqlite3
import sys
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterable


DEFAULT_DB = "~/.local/share/opencode/opencode.db"
SECRET_PATTERNS = [
    re.compile(r"(?i)(api[_-]?key|token|secret|password|passwd|authorization)(\s*[:=]\s*)([^\s,;]+)"),
    re.compile(r"(?i)(bearer\s+)[a-z0-9._\-]+"),
    re.compile(r"sb_[A-Za-z0-9_\-]{20,}"),
    re.compile(r"sk-[A-Za-z0-9_\-]{20,}"),
]


@dataclass(frozen=True)
class ProjectRule:
    name: str
    path: str


@dataclass(frozen=True)
class Message:
    project: str
    created: str
    timestamp_ms: int
    session_title: str
    session_id: str
    text: str


def redact(value: str) -> str:
    text = value
    for pattern in SECRET_PATTERNS:
        if pattern.pattern.lower().startswith("(?i)(api"):
            text = pattern.sub(r"\1\2[REDACTED]", text)
        elif "bearer" in pattern.pattern.lower():
            text = pattern.sub(r"\1[REDACTED]", text)
        else:
            text = pattern.sub("[REDACTED]", text)
    return text


def parse_project_rule(raw: str) -> ProjectRule:
    if "=" not in raw:
        raise argparse.ArgumentTypeError("project must use Name=/absolute/path")
    name, path = raw.split("=", 1)
    name = name.strip()
    path = os.path.abspath(os.path.expanduser(path.strip()))
    if not name or not path:
        raise argparse.ArgumentTypeError("project must use Name=/absolute/path")
    return ProjectRule(name=name, path=path.rstrip("/"))


def sqlite_readonly_connection(db_path: Path) -> sqlite3.Connection:
    if not db_path.exists():
        raise FileNotFoundError(f"Opencode DB not found: {db_path}")
    uri = f"file:{db_path}?mode=ro&immutable=1"
    con = sqlite3.connect(uri, uri=True)
    con.row_factory = sqlite3.Row
    return con


def default_project_rules(con: sqlite3.Connection) -> list[ProjectRule]:
    rows = con.execute(
        """
        select distinct directory
        from session
        where directory is not null and directory != ''
        order by directory
        """
    ).fetchall()
    rules: list[ProjectRule] = []
    seen: set[str] = set()
    for row in rows:
        directory = str(row["directory"]).rstrip("/")
        if not directory or directory in seen:
            continue
        seen.add(directory)
        name = Path(directory).name or directory
        parent = Path(directory).parent.name
        if name in {"app", "frontend", "backend"} and parent:
            name = parent
        rules.append(ProjectRule(name=name, path=directory))
    return rules


def build_project_case(rules: Iterable[ProjectRule]) -> tuple[str, list[str]]:
    clauses: list[str] = []
    params: list[str] = []
    for rule in rules:
        clauses.append("when s.directory = ? or s.directory like ? then ?")
        params.extend([rule.path, f"{rule.path}/%", rule.name])
    if not clauses:
        return "s.directory", []
    return "case " + " ".join(clauses) + " else null end", params


def parse_since(value: str | None) -> int | None:
    if not value:
        return None
    raw = value.strip()
    if raw.isdigit():
        return int(raw)
    normalized = raw.replace("Z", "+00:00")
    try:
        dt = datetime.fromisoformat(normalized)
    except ValueError as exc:
        raise argparse.ArgumentTypeError("--since must be epoch milliseconds or ISO datetime") from exc
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return int(dt.timestamp() * 1000)


def load_messages(
    con: sqlite3.Connection,
    rules: list[ProjectRule],
    limit: int,
    since_ms: int | None,
    redact_secrets: bool,
) -> list[Message]:
    project_case, project_params = build_project_case(rules)
    where_since = "and p.time_created >= ?" if since_ms is not None else ""
    params: list[object] = [*project_params, *project_params]
    if since_ms is not None:
        params.append(since_ms)
    params.append(limit)

    rows = con.execute(
        f"""
        with scoped as (
          select
            s.id,
            s.title,
            s.directory,
            {project_case} as project
          from session s
          where ({project_case}) is not null
        ), text_parts as (
          select
            scoped.project,
            scoped.title,
            scoped.id as session_id,
            p.time_created,
            datetime(p.time_created / 1000, 'unixepoch', 'localtime') as created,
            replace(json_extract(p.data, '$.text'), char(10), ' ') as text,
            row_number() over (partition by scoped.project order by p.time_created desc) as rn
          from part p
          join scoped on scoped.id = p.session_id
          where json_extract(p.data, '$.type') = 'text'
            and json_extract(p.data, '$.text') is not null
            and length(trim(json_extract(p.data, '$.text'))) > 0
            {where_since}
        )
        select project, created, time_created, title, session_id, text
        from text_parts
        where rn <= ?
        order by project, time_created desc
        """,
        params,
    ).fetchall()

    messages: list[Message] = []
    for row in rows:
        text = str(row["text"])
        if redact_secrets:
            text = redact(text)
        messages.append(
            Message(
                project=str(row["project"]),
                created=str(row["created"]),
                timestamp_ms=int(row["time_created"]),
                session_title=str(row["title"]),
                session_id=str(row["session_id"]),
                text=text,
            )
        )
    return messages


def render_markdown(messages: list[Message], limit: int) -> str:
    if not messages:
        return "No matching Opencode messages found."

    grouped: dict[str, list[Message]] = {}
    for message in messages:
        grouped.setdefault(message.project, []).append(message)

    lines = ["# Multi-Session Summary", "", f"Latest {limit} text messages per project, grouped across all matching sessions.", ""]
    for project in sorted(grouped):
        project_messages = grouped[project]
        newest = project_messages[0]
        lines.extend([f"## {project}", "", f"Newest message: `{newest.created}`", "", "Recent context:"])
        for message in project_messages:
            text = message.text.strip()
            if len(text) > 900:
                text = text[:897].rstrip() + "..."
            lines.append(f"- `{message.created}` `{message.session_title}`: {text}")
        lines.append("")
    return "\n".join(lines).rstrip() + "\n"


def render_json(messages: list[Message]) -> str:
    grouped: dict[str, list[dict[str, object]]] = {}
    for message in messages:
        grouped.setdefault(message.project, []).append(
            {
                "created": message.created,
                "timestamp_ms": message.timestamp_ms,
                "session_title": message.session_title,
                "session_id": message.session_id,
                "text": message.text,
            }
        )
    return json.dumps(grouped, ensure_ascii=False, indent=2) + "\n"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Summarise latest messages across Opencode sessions by project."
    )
    parser.add_argument("--db", default=DEFAULT_DB, help=f"Opencode SQLite DB path. Default: {DEFAULT_DB}")
    parser.add_argument("--project", action="append", type=parse_project_rule, help="Project rule as Name=/absolute/path. Can be repeated.")
    parser.add_argument("--limit", type=int, default=5, help="Messages per project. Default: 5")
    parser.add_argument("--since", help="Only include messages after epoch milliseconds or ISO datetime.")
    parser.add_argument("--json", action="store_true", help="Emit JSON instead of Markdown.")
    parser.add_argument("--no-redact", action="store_true", help="Disable default secret redaction.")
    args = parser.parse_args(argv)

    if args.limit < 1:
        parser.error("--limit must be at least 1")

    db_path = Path(os.path.expanduser(args.db)).resolve()
    since_ms = parse_since(args.since)

    try:
        con = sqlite_readonly_connection(db_path)
        rules = args.project or default_project_rules(con)
        messages = load_messages(con, rules, args.limit, since_ms, not args.no_redact)
    except Exception as exc:  # pragma: no cover - CLI guardrail
        print(f"error: {exc}", file=sys.stderr)
        return 1
    finally:
        try:
            con.close()  # type: ignore[name-defined]
        except Exception:
            pass

    output = render_json(messages) if args.json else render_markdown(messages, args.limit)
    sys.stdout.write(output)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
