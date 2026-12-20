### Changed

- **Link previews fetch their image from the API, where a share is counted.**
  Every prerendered page now declares `og:image` and `twitter:image` as
  `https://api.kurrentschrift.ink/og/{key}.png` with its own page key, and
  the SPA shell (`app/index.html`) as `home` — so a messenger or social
  network fetching the preview reaches `api/shared_links.py` with the edge's
  verdict instead of nginx's static file. The key table lives in
  `app/src/lib/seo/prerender.ts` as `OG_PAGES`, the TypeScript twin of the
  API's, and `tests/test_shared_links.py` holds the two equal (keys, routes,
  order) and pins both `index.html` lines. The Impressum and the 404 have no
  key and keep the uncounted `/og.png` on the apex rather than borrow
  `home`'s, which would count their shares as shares of the landing page;
  `/og.png` also stays served for previews cached before the switch. The
  privacy paragraph says what a share leaves behind — a count per day,
  service and page, with Cloudflare's verdict, in the database and without a
  retention limit — and, since every crawler page's head changed, all ten
  sitemap dates moved with it. The daily bot-serving check also probes
  `/og/home.png` on the API's origin, as a HEAD with a browser user agent so
  the probe counts no share, and a test keeps every share platform that
  reads the page inside nginx's `$is_bot` — one outside it would get the SPA
  shell and count every share as `home`.
