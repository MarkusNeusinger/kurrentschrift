### Added

- **The crawler hop carries the statistics headers.** `@seo_proxy` in
  `app/nginx.conf` now sets three headers on its hop to
  `https://api.kurrentschrift.ink/seo-proxy/…`, each replacing whatever copy
  the client sent: `X-Prerender-Bot-Category` (Cloudflare's verified-bot
  verdict, which the edge drops on that hop — copied only for a `live` read,
  because off the edge the caller writes it), `X-Prerender-Source` (`live`
  only when the request carried the edge's origin secret and did not arrive
  on a `*.run.app` address, otherwise `synthetic`, so the deploy smoke and
  the daily bot check never count as readers) and `X-Prerender-Proof`, the
  hop proof from the new secret `SEO_HOP_SECRET`. The proof is rendered from
  its own `app/seo-hop.conf.template`; `app/Dockerfile` defaults it to empty
  and adds exactly that name to the envsubst filter, so the image still
  boots without it, and `app/cloudbuild.yaml` attaches it with
  `--update-secrets`. Nothing reads the headers yet — that is the third of
  the seven statistics PRs (`docs/proposals/statistik-seite.md` §10).

### Changed

- **The apex Worker deletes the verdict and hop headers.**
  `infra/cloudflare/kurrentschrift-api-proxy.js` drops
  `X-Verified-Bot-Category` and the three `X-Prerender-*` headers before it
  forwards, because its subrequest skips the zone's Transform Rules and would
  otherwise pass a client-written verdict on. Takes effect with the next
  Worker deploy. `infra/cloudflare/README.md` documents the Transform Rule
  that sets the verdict (with its Free-plan fallback pair), the deletes, and
  in the rollback block that a crawler read counts `live` only while the app
  service holds the origin secret.
