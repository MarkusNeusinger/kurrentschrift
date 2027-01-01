### Security

- **A forgotten patch no longer takes a test to the production database or
  the live API.** There is no local database: the author's `.env` names the shared
  one, `api.main` loads that file on import, and a cloud session exports the
  live API with its admin token. Only a patch in each test kept the suite away
  from both, so a test that forgot one would have read or written real data
  on one machine and stayed green in CI. `tests/production_guard.py` now runs
  before anything else is imported. It blanks every variable that names a
  production resource or carries a key to one, which keeps the `.env` out as
  well, and it refuses every connection the test process tries to open,
  loopback included, because a local dev server writes the shared database
  too. A refusal that a thread, a background task or a fixture swallows still
  turns the run red. A child process has the blanked variables only. A run in a checkout
  with a decoy `.env` and decoy exports pins it.

### Fixed

- **Two ways a test could turn red without a cause are closed.** pytest pins
  the BLAS threads to one, as every solver measurement already does, because
  the chain solve is not reproducible across thread counts. The solver test
  that allowed ten seconds of wall clock is now bounded by its iteration
  count, with the clock at 30 seconds only as a backstop.
