#!/usr/bin/env node
import { spawnSync } from "node:child_process";
import { existsSync } from "node:fs";
import { dirname, resolve } from "node:path";
import { fileURLToPath } from "node:url";

const DEFAULT_DB = "~/.local/share/opencode/opencode.db";

function usage() {
  return `multi-session-summarise

Summarise latest Opencode text messages across concurrent sessions, grouped by project.

Usage:
  multi-session-summarise [options]

Options:
  --db PATH              Opencode SQLite DB path (default: ${DEFAULT_DB})
  --project Name=PATH    Project mapping; repeat for multiple projects
  --limit N              Messages per project (default: 5)
  --since VALUE          Epoch milliseconds or ISO datetime
  --json                 Emit JSON instead of Markdown
  --no-redact            Disable default secret redaction
  --help                 Show this help

Examples:
  multi-session-summarise --project App=/path/to/app --project API=/path/to/api --limit 5
  npx github:Tanwyhang/multi-session-summarise --project App=/path/to/app --limit 5
`;
}

function parseArgs(argv) {
  const args = { db: DEFAULT_DB, projects: [], limit: 5, json: false, noRedact: false, since: null };
  for (let i = 0; i < argv.length; i += 1) {
    const arg = argv[i];
    const next = () => {
      i += 1;
      if (i >= argv.length) throw new Error(`${arg} requires a value`);
      return argv[i];
    };
    if (arg === "--help" || arg === "-h") {
      args.help = true;
    } else if (arg === "--db") {
      args.db = next();
    } else if (arg === "--project") {
      args.projects.push(parseProject(next()));
    } else if (arg === "--limit") {
      args.limit = Number.parseInt(next(), 10);
    } else if (arg === "--since") {
      args.since = parseSince(next());
    } else if (arg === "--json") {
      args.json = true;
    } else if (arg === "--no-redact") {
      args.noRedact = true;
    } else {
      throw new Error(`unknown argument: ${arg}`);
    }
  }
  if (!Number.isInteger(args.limit) || args.limit < 1) throw new Error("--limit must be a positive integer");
  return args;
}

function parseProject(raw) {
  const index = raw.indexOf("=");
  if (index <= 0) throw new Error("--project must use Name=/absolute/path");
  return { name: raw.slice(0, index).trim(), path: expandHome(raw.slice(index + 1).trim()).replace(/\/$/, "") };
}

function parseSince(raw) {
  if (/^\d+$/.test(raw)) return Number.parseInt(raw, 10);
  const parsed = Date.parse(raw);
  if (Number.isNaN(parsed)) throw new Error("--since must be epoch milliseconds or ISO datetime");
  return parsed;
}

function expandHome(value) {
  if (value === "~") return process.env.HOME || value;
  if (value.startsWith("~/")) return `${process.env.HOME || "~"}${value.slice(1)}`;
  return value;
}

function shellQuote(value) {
  return `'${String(value).replaceAll("'", "''")}'`;
}

function redact(text) {
  return text
    .replace(/(api[_-]?key|token|secret|password|passwd|authorization)(\s*[:=]\s*)([^\s,;]+)/gi, "$1$2[REDACTED]")
    .replace(/(bearer\s+)[a-z0-9._-]+/gi, "$1[REDACTED]")
    .replace(/sb_[A-Za-z0-9_-]{20,}/g, "[REDACTED]")
    .replace(/sk-[A-Za-z0-9_-]{20,}/g, "[REDACTED]");
}

function commandExists(command) {
  const result = spawnSync("sh", ["-c", `command -v ${command}`], { encoding: "utf8" });
  return result.status === 0;
}

function buildProjectCase(projects) {
  if (!projects.length) return { sql: "s.directory", where: "s.directory is not null and s.directory != ''" };
  const clauses = projects.map((project) => {
    const path = shellQuote(project.path);
    const childPath = shellQuote(`${project.path}/%`);
    const name = shellQuote(project.name);
    return `when s.directory = ${path} or s.directory like ${childPath} then ${name}`;
  });
  const caseSql = `case ${clauses.join(" ")} else null end`;
  return { sql: caseSql, where: `(${caseSql}) is not null` };
}

function buildQuery(args) {
  const projectCase = buildProjectCase(args.projects);
  const sinceClause = args.since == null ? "" : `and p.time_created >= ${Number(args.since)}`;
  return `
with scoped as (
  select s.id, s.title, ${projectCase.sql} as project
  from session s
  where ${projectCase.where}
), text_parts as (
  select scoped.project, scoped.title, scoped.id as session_id, p.time_created,
         datetime(p.time_created / 1000, 'unixepoch', 'localtime') as created,
         replace(json_extract(p.data, '$.text'), char(10), ' ') as text,
         row_number() over (partition by scoped.project order by p.time_created desc) as rn
  from part p
  join scoped on scoped.id = p.session_id
  where json_extract(p.data, '$.type') = 'text'
    and json_extract(p.data, '$.text') is not null
    and length(trim(json_extract(p.data, '$.text'))) > 0
    ${sinceClause}
)
select json_group_array(json_object(
  'project', project,
  'created', created,
  'timestamp_ms', time_created,
  'session_title', title,
  'session_id', session_id,
  'text', text
)) from (
  select project, created, time_created, title, session_id, text
  from text_parts
  where rn <= ${Number(args.limit)}
  order by project, time_created desc
);
`;
}

function runSqlite(args) {
  const db = resolve(expandHome(args.db));
  if (!existsSync(db)) throw new Error(`Opencode DB not found: ${db}`);
  const query = buildQuery(args);
  const result = spawnSync("sqlite3", ["-readonly", db, query], { encoding: "utf8", maxBuffer: 1024 * 1024 * 25 });
  if (result.status !== 0) throw new Error(result.stderr.trim() || "sqlite3 query failed");
  const raw = result.stdout.trim() || "[]";
  return JSON.parse(raw);
}

function renderJson(rows, shouldRedact) {
  const grouped = {};
  for (const row of rows) {
    const project = row.project || "Unknown";
    grouped[project] ||= [];
    grouped[project].push({ ...row, text: shouldRedact ? redact(row.text || "") : row.text || "" });
  }
  return `${JSON.stringify(grouped, null, 2)}\n`;
}

function renderMarkdown(rows, limit, shouldRedact) {
  if (!rows.length) return "No matching Opencode messages found.\n";
  const grouped = new Map();
  for (const row of rows) {
    const project = row.project || "Unknown";
    if (!grouped.has(project)) grouped.set(project, []);
    grouped.get(project).push(row);
  }
  const lines = ["# Multi-Session Summary", "", `Latest ${limit} text messages per project, grouped across all matching sessions.`, ""];
  for (const project of [...grouped.keys()].sort()) {
    const messages = grouped.get(project);
    lines.push(`## ${project}`, "", `Newest message: \`${messages[0].created}\``, "", "Recent context:");
    for (const row of messages) {
      let text = shouldRedact ? redact(row.text || "") : row.text || "";
      text = text.trim();
      if (text.length > 900) text = `${text.slice(0, 897).trimEnd()}...`;
      lines.push(`- \`${row.created}\` \`${row.session_title}\`: ${text}`);
    }
    lines.push("");
  }
  return `${lines.join("\n").trimEnd()}\n`;
}

function runPythonFallback(args) {
  const here = dirname(fileURLToPath(import.meta.url));
  const script = resolve(here, "../scripts/multi_session_summarise.py");
  if (!existsSync(script)) return null;
  const py = commandExists("python3") ? "python3" : commandExists("python") ? "python" : null;
  if (!py) return null;
  const result = spawnSync(py, [script, ...process.argv.slice(2)], { encoding: "utf8", stdio: ["ignore", "pipe", "pipe"] });
  process.stdout.write(result.stdout || "");
  process.stderr.write(result.stderr || "");
  return result.status ?? 1;
}

function main() {
  try {
    const args = parseArgs(process.argv.slice(2));
    if (args.help) {
      process.stdout.write(usage());
      return 0;
    }
    if (!commandExists("sqlite3")) {
      const fallback = runPythonFallback(args);
      if (fallback != null) return fallback;
      throw new Error("sqlite3 CLI not found, and Python fallback is unavailable. Install sqlite3 or run the SQL from docs/opencode.md manually.");
    }
    const rows = runSqlite(args);
    process.stdout.write(args.json ? renderJson(rows, !args.noRedact) : renderMarkdown(rows, args.limit, !args.noRedact));
    return 0;
  } catch (error) {
    process.stderr.write(`error: ${error.message}\n`);
    return 1;
  }
}

process.exitCode = main();
