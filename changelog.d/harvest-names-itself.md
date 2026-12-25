### Fixed

- **The two harvest tools get past the edge of the deployed API.**
  `tools.pairlab.harvest` and `tools.laufform.harvest` sent their `--apply`
  requests under urllib's default agent, which Cloudflare refuses in front of
  the API with a 403 (error 1010), so nothing was stored. Every write now
  carries a `User-Agent` of its own, as `tools.eigenhand` and
  `tools.wordbench.fetch_fixtures` already did.
