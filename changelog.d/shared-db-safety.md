### Security

- **A git worktree no longer reads the main checkout's `.env`.** The API, the
  Alembic environment and four tools (`tools.dbsnapshot`, `tools.eigenhand` and
  both `export_fixtures`) called `load_dotenv()` without a path, which walks up
  the directory tree from the calling file. In a worktree nested in the main
  checkout without a `.env` of its own, that walk reached the main checkout's
  file and loaded its `DATABASE_URL` — the shared production database — and the
  real `ADMIN_TOKEN` into a local server, a migration or a fixture export that
  never asked for them. Every reader now names `<checkout root>/.env`, and
  `core/config.py`'s `env_file` points at that same file instead of one relative
  to the working directory. A missing file is still skipped, so Cloud Run and CI
  are unchanged, and an exported variable still wins over the file. **Working
  in a worktree against the shared database on purpose now needs an explicit
  `export DATABASE_URL=…`** — and `ADMIN_TOKEN` / `KURRENTSCHRIFT_ARCHIVE` for
  the snapshot and own-hand tools — or the main checkout. The new
  `tests/test_dotenv_path.py` scans every tree a process starts from for a
  reader that could reach another `.env`, and imports `api.main` from a
  worktree-shaped copy below a decoy `.env` to prove it ends up with no
  database. The same fix as anyplot#12105, which closed this trap after two
  delegated sessions there reached production through it.
- **The verify skills no longer answer a stale schema with a migration.**
  `/verify-api` and `/verify-frontend` said „if the schema is stale: `uv run
  alembic upgrade head`", behind a preflight that passed exactly when the
  target WAS the shared database — DDL from a branch's unreviewed revision,
  run against production. A stale schema now means the branch carries a
  revision the deploy job has not run: do not migrate. Reads run against the
  deployed schema, a flow that needs the new one runs on the throwaway stack
  (`/verify-frontend` §1b), and the shared database gets DDL only from the
  `kurrentschrift-migrate` job; the `/verify-api` preflight now reads
  `user=kurrentschrift db=kurrentschrift` as a stop for any DDL.
  `tests/test_agent_instructions.py` pins that no agent file outside
  `/verify-migrations` and the throwaway recipe pairs a stale schema with
  `alembic upgrade head`.
