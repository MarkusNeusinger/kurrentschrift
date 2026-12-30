### Changed

- **The Python packages that Dependabot passed over are current again.**
  uvicorn 0.52.1 → 0.58.0, SQLAlchemy 2.0.52 → 2.0.59, PyJWT 2.15.0 → 2.15.1 and
  the Cloud SQL connector 1.21.0 → 1.24.4, with google-auth 2.63.7 and
  urllib3 2.8.1, which the connector now asks for. What their extras install
  moves along: cryptography 51.0.1, websockets 17.4, uvloop 0.24.0, httptools
  0.9.0, watchfiles 1.3.0, PyYAML 6.0.5 and greenlet 3.5.6. scipy-stubs 1.18.1.3
  (development only) is in as well: the bot logged its pull request twice, and
  none appeared. SQLAlchemy is capped below 2.1 in `pyproject.toml` and
  `.github/dependabot.yml`, because that series is a move of its own and not a
  routine bump.

### Fixed

- **Dependabot sees every direct Python dependency again.** It takes a
  requirement with extras, such as `uvicorn[standard]`, for a package that
  `uv.lock` does not have, and skips it while its run stays green. uvicorn,
  SQLAlchemy and the Cloud SQL connector had not moved since August that way.
  `pyproject.toml` now lists what those extras install by name, and
  `tests/test_dependencies.py` keeps extras out. `/dependabot` starts from
  `uv tree --frozen --outdated --depth 1`, which reads the lock and not the bot's
  pull requests. The comments that promised an API image without gRPC are
  corrected too: the connector has been bringing it along.
