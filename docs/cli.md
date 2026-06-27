# CLI Usage

The primary executable is a dependency-free Node CLI:

```bash
node bin/multi-session-summarise.js --help
```

Run directly from GitHub with npx:

```bash
npx github:Tanwyhang/multi-session-summarise --help
```

After npm publication:

```bash
npx multi-session-summarise --help
```

## Runtime Strategy

The Node CLI intentionally avoids npm SQLite dependencies for portability.

1. It uses the system `sqlite3` CLI when available.
2. If `sqlite3` is unavailable, it tries the bundled Python fallback.
3. If neither exists, it prints a clear error and points users to the SQL docs.

This is more environment-agnostic than a native Node SQLite package, which can require prebuilt binaries or compilation.

## Example

```bash
npx github:Tanwyhang/multi-session-summarise \
  --project ProjectAlpha=/path/to/project-alpha \
  --project ProjectBeta=/path/to/project-beta \
  --limit 5
```

## JSON Output

```bash
npx github:Tanwyhang/multi-session-summarise --limit 3 --json
```
