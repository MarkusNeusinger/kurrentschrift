### Fixed

- **A route that fails now shows a German page inside the site, not a bare
  sheet with an English exception.** `RouteError` rendered a chromeless page —
  no header, no `<main>`, no footer with the Impressum link, an `h5` instead of
  an `h1`, one sentence promising that a reload would fix every error, and the
  raw exception printed under it in production. It now sits in `PublicLayout`
  like the 404, with a `PageHeader` title, a reload button and a way to the
  start page, and two texts: a stale chunk after a deploy (a reload is the fix)
  and an unexpected error (a reload is only worth a try). The exception goes to
  the console only, where React and React Router already log it; the tab
  title and the `noindex` come from a new `seo.routeError` entry; and if the
  chrome itself throws, the same message falls back to bare paper instead of
  emptying the tab. The workbench gets its own surface, `AdminRouteError`, as
  the `errorElement` of a pathless route inside the admin layout: a failing
  view keeps the header, the Scope-Leiste and everything the providers had
  loaded, where the root boundary used to unmount the whole admin.
- **The automatic reload after a stale chunk heals the tab again after the
  next deploy.** The guard stored a "spent" flag in `sessionStorage` that
  nothing removed, so after one deploy-time reload an open tab never healed
  itself again for the rest of its session (reproduced on the live site). The
  flag now names the address it was spent on: a second failure at that address
  is the loop the guard exists for and gets the manual page, a failure anywhere
  else gets a reload of its own, and a route that renders at another address
  ends the episode (`routes/staleChunk.ts`, released by
  `routes/ReleaseReloadGuard.tsx` from `RootBoundary` and, because the
  workbench catches below the root, from the workbench's own route layer, so a
  view that fails never counts as rendered). The
  success path never releases the address it reloaded for, because the admin
  layout commits its boot screen before it asks for a view's chunk — releasing
  there would re-arm the loop in every reloaded document. The fail-closed branch
  stays and widens: without `sessionStorage`, or when the record does not
  stick, no automatic reload happens at all.
