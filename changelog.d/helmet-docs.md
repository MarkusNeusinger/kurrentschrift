### Fixed

- **The docs no longer plan `react-helmet-async`.** The package was never
  installed: since June the hook `usePageMeta` sets the meta tags per route, and
  since August crawlers and link previews get prerendered pages. `architektur.md`
  §16 and `naming-und-setup.md` §3 still listed it as planned, and
  `frontend-stack.md` §4 called it mandatory for Bing and DuckDuckGo. All three
  now describe what is built and name the package only as the replaced idea.
  The same section of `frontend-stack.md` also promised a sitemap generated at
  build time; it now says that the file is kept by hand and what tests it.
