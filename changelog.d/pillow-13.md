### Changed

- **Pillow 13.** `uv.lock` moves Pillow from 12.3.0 to 13.0.0, the major
  Dependabot proposed in #678; that PR's checks were stale from the retired
  Stand-block date check and could not be rerun. The full backend suite
  passes unchanged on 13.0.0, and the `pyproject.toml` floor stays at 12.3.0.
