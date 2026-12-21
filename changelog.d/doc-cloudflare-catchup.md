### Changed

- **The Cloudflare docs say what the zone runs today.** `infra/cloudflare/README.md`
  gains a section on Bot Fight Mode, JavaScript Detections, the RUM beacon and
  Precursor (all off), with the one API call that turns JavaScript Detections
  off on the Free plan and the rule to repeat it after every Bot Fight Mode
  toggle. A second new section records the zone's other rules, which so far
  stood only in the dashboard: the rate limiting rule with its expression, the
  cache rule, the redirect, and that no custom rule is in use. The README also
  records that the Free plan fills `cf.verified_bot_category` with Cloudflare's
  own strings, Google's search crawler included, so the single Transform Rule
  stays, and that the Plausible Worker is not mirrored in the directory yet.
  It and both agent guides now say that the site's own origin gate is armed in
  production, not only that the image ships it switched off.
  `docs/reference/frontend-stack.md` no longer calls Bot Fight Mode active.
  The comment in `app/nginx.conf` says the Transform Rule exists and
  only `$prerender_category` is still unported. The statistics plan marks S1,
  S2, S10, S12 and S13 (a) done.
