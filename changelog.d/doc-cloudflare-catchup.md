### Changed

- **The Cloudflare docs say what the zone runs today.** `infra/cloudflare/README.md`
  gains a section on Bot Fight Mode, JavaScript Detections and the RUM beacon
  (all off since December 2026), with the one API call that turns JavaScript
  Detections off on the Free plan and the rule to repeat it after every Bot
  Fight Mode toggle. The README now records that Free fills
  `cf.verified_bot_category`, so the single Transform Rule stays. It also notes
  that the Plausible Worker is not mirrored in the directory yet.
  `docs/reference/frontend-stack.md` no longer calls Bot Fight Mode active.
  The comment in `app/nginx.conf` says the Transform Rule exists and
  only `$prerender_category` is still unported. The statistics plan marks S1,
  S2, S10, S12 and S13 (a) done.
