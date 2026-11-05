# Changelog

All notable changes to MemCore. Dates are ISO-8601.

## [Unreleased]

## [0.3.1] - 2026-11-05

### Changed
- The semantic model is unloaded after 10 minutes without a search or an
  embedding (`MEMCORE_EMBED_IDLE`, seconds, `0` keeps it). Each MCP server used
  to keep its own copy for its whole life, so every AI session that had
  searched once held about 1.9 GB of private memory (measured on Windows).
  Once unloaded the process drops to about 0.55 GB. The next search loads the
  model again in the background and lexical search answers meanwhile.
  `embed_status` now reports `model_loaded` and `unload_after_idle_s`.

## [0.3.0] - 2026-11-01

### Added
- MCP server: background embedding. A write resets the entry's vector, and
  until now only `embed-backfill` (run by hand or on a schedule) computed it
  again, so recent and edited entries were invisible to semantic search. A
  read/write server now embeds pending entries a few seconds after a write,
  from any process sharing the database. A lease (`leases` table) keeps a
  single embedder among several servers, so only one loads the model. Starts
  90 s after the server. `MEMCORE_AUTO_EMBED`, `MEMCORE_AUTO_EMBED_DELAY`,
  `MEMCORE_AUTO_EMBED_INTERVAL`.

### Changed
- MCP server: every tool parameter now has a description (schema coverage
  0% -> 100%), every tool carries MCP annotations (read-only / idempotent /
  non-destructive) and a human title, and each description says when to use
  it rather than its neighbours (search vs get vs list vs recent, events vs
  history...). The server also reports its version. Documentation only: the
  code each tool runs is unchanged.

### Fixed
- `search`: a double quote inside a query word (`12"`, `"foo`, `a"b`) made the
  FTS5 query a syntax error, so the lexical search silently returned nothing.
  Quotes are now doubled before each word is wrapped, in both the AND query and
  the OR fallback. Reported by @mattabate (#1).
- `embed_backfill` could mark an entry fresh with the vector of its previous
  text, when another process rewrote the entry while the model was computing.
  The entry is now marked only if it is unchanged since it was read.
- The model lock was created lazily and two threads could each create one,
  loading the 1 GB model twice. It is now created at import.
- `healthcheck` no longer stays red forever after an interrupted run. A run
  killed between "archive" and "restore" (e.g. by a caller's timeout) left the
  probe archived, and every later run failed its first write with
  `entry_archived`. The healthcheck now deletes leftover probes from its own
  throwaway scope before starting.
- `healthcheck` no longer fails when two runs overlap (several sessions, the
  MCP tool and the CLI all test the same store). Every run used the same probe
  name, so one run deleted or archived the other's probe and turned
  `optimistic_conflict`, `archive_restore` or `delete` red (3 out of 3 when
  started together). Each run now uses its own probe names, and only probes
  older than 10 minutes are purged as leftovers.
- README (EN + FR): the MCP server needs the official MCP SDK v2
  (`pip install "mcp>=2,<3"`); the README claimed zero dependencies. The CLI,
  the bridge and the importers still use the standard library only.

### Added
- `glama.json` (maintainer metadata for the Glama MCP directory).
- README (EN + FR): "A setup that works well around it" — the LLM-wiki pattern
  MemCore is the search layer of (Markdown vault + IPCRA/PARA classification +
  schema file + append-only log + periodic lint), tool-agnostic, no personal
  layout prescribed.

## [0.2.0] — 2026-08-31

Second pass. Two adversarial code reviews; every finding fixed.

### Added
- `version` / `--version` / `-V` — print this checkout's version + schema number
  (offline). `check-updates` — an **opt-in** command that asks GitHub for the
  latest release tag and compares; it is the *only* command that ever makes a
  network call, never runs automatically, and sends no token or telemetry.
- README (EN + FR): a "What comes back" block with real JSON output, and an
  "Updating" section (`git pull`; the DB self-migrates on next run).
- **Optional semantic search** — install `sqlite-vec` + `fastembed` and `search`
  blends FTS with vector nearest-neighbours on a multilingual sentence model
  (`paraphrase-multilingual-mpnet-base-v2` by default). Embeddings are computed
  off the write path by `embed-backfill`; `sync` chains it. Not installed → FTS
  only, zero dependencies. New: `embed-backfill`, `embed-status` (CLI),
  `memory_embed_status` (MCP), `search --semantic` / `--hybrid`, env vars
  `MEMCORE_EMBED_MODEL` / `MEMCORE_EMBED_DIM` / `MEMCORE_SEMANTIC`.
- `list` / `memory_list` — browse entries by scope / type / archived state,
  no search query.
- `memory_events` exposed over MCP (was CLI-only); `events --prune-older-than-days`.
- `sync` — incremental Markdown re-import: only files whose mtime changed are
  re-read; identical content just bumps a marker (no FTS churn).
- `PRAGMA user_version` schema versioning (v3); `_migrate` is now a no-op on an
  up-to-date database.
- README: narrative intro, `README.fr.md`, a "Using it well" discipline section.

### Changed
- **Secrets are redacted, not rejected.** A write containing a secret-shaped
  value keeps the note, strips the value, flags it in the result and the audit
  log. The name-based check (a slug containing "token"/"secret") is gone.
- `description` over 500 chars is truncated, not rejected.
- `MEMCORE_BACKUP_PATH` default is now `~/MemCore/backups/` (was machine-specific).
- MCP `memory_search` default is hybrid but non-blocking: the first search of a
  session returns lexical results immediately while the model loads in the
  background; later searches use the vector layer.
- `connect()` only loads the embedding stack when a caller explicitly needs it.

### Fixed
- `import_md.py` no longer aborts the whole re-import when one file trips a
  validation rule — it skips that file and continues.
- The JSONL bridge now returns secret-redaction metadata just like the CLI and
  MCP paths, so orchestrators can report that a value was stripped on write.
- MCP subprocess tests propagate `MEMCORE_DB_PATH` (they no longer touch a real
  database) and now assert on behaviour instead of printing.

## [0.1.0] — 2026-08-28

Initial public code. SQLite + FTS5 store, MCP server, CLI, JSONL bridge.
Provenance/audit log, optimistic-concurrency conflicts, reversible archive,
per-connection read-only / single-scope access control, secret hygiene on
Markdown import.
