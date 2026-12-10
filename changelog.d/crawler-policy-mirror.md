### Changed

- **robots.txt welcomes every crawler, Bytespider included.** The group that
  declined Bytespider on bandwidth grounds is gone from `app/public/robots.txt`,
  as it is in anyplot since 2026-11-09: the owner decided that every crawler is
  welcome, and blocking returns only on evidence from the request logs. The
  Cloudflare edge still answered Bytespider, TikTokSpider and Timpibot with 403
  on 2026-12-10; the owner lifts that block on the day this ships, because a
  permission the edge contradicts is not the one that applies. The deploy smoke
  in `app/cloudbuild.yaml` and the daily `bot-serving-check` now recognise the
  static file by its `Sitemap:` line, which the API's own robots.txt lacks
  while it shares `User-agent: *`, so a misrouted request still fails them.
  `docs/reference/crawler-richtlinie.md` records the decision and moves the
  exception to „Verworfen“ with its return condition.
- **The crawler map is anyplot's again, and a person in Snapchat's in-app
  browser is no crawler.** The `$is_bot` map in `app/nginx.conf` matched the
  word `snapchat`, which Snap's preview fetcher carries and the app's in-app
  browser too, so a person opening a link inside Snapchat would get the
  prerendered page instead of the app. The entry now names the fetcher
  (`snap url preview`); `signal` is gone, because Signal's fetcher signs as
  `WhatsApp/2` and `whatsapp` serves it; and the crawlers of six SEO tools
  (Semrush, Ahrefs, DataForSEO, Majestic, Moz, Haloscan) get the prerendered
  page by their own tokens. The block is byte-identical to anyplot's again,
  comments included. anyplot's second route to the prerendered page, by
  Cloudflare's verified-bot category, is not part of it: it reads a header
  that only a Cloudflare Transform Rule sends, and setting that rule up for
  this zone is a step of the owner's that comes first.
- **The crawler hop gives up after 10 seconds.** `@seo_proxy` connects within
  3 seconds and waits 10 seconds for the API, where nginx's default of 60
  seconds each let a hanging API hold the request slots that people share
  with crawlers; `proxy_next_upstream_timeout 10s` keeps that limit whole
  across the API host's addresses. Same values as anyplot.

### Added

- **The bot site knows twenty more crawler tokens.** `AI_AGENTS` in
  `api/analytics.py` is identical to anyplot's table again, 55 rows: Google's
  Vertex AI bot, Meta's and Amazon's documented crawlers, xAI's search index
  (ordered before the bare `xai`), Exa, Keenable, Parallel's ShapBot and
  Shap-User, Bytespider, Common Crawl, Qwant, Petal and Sogou's spider, and
  the six SEO tools under the new kind `seo`. Amazonbot and
  meta-externalagent were already served the prerendered page, but their
  reads were never counted.
- **`tests/test_app_crawler_path.py` reads the crawler map as nginx does.**
  It evaluates the shipped config against nine in-app browsers the map must
  not match and thirteen preview fetchers it must, holds the `seo` rows of
  `AI_AGENTS` against the map, pins the hop's timeouts, checks that both
  watchers look for a robots.txt line only the site's file has, and that
  every crawler user agent the daily check sends is one the map names. A new
  test in `tests/test_api_analytics.py` refuses a vendor pattern that an
  earlier one would shadow.
