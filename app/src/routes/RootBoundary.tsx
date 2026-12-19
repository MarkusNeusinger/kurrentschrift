// The one pathless root route's element: the shared Suspense boundary (bare
// paper ground while a chunk loads — no spinner flash), the scroll reset, the
// success path of the stale-chunk reload guard, and the visit count.
// Split out of routes/index.tsx so that file exports the router and nothing
// else; a module mixing components with a data export takes no Fast-Refresh
// update (react-refresh/only-export-components).
import { Suspense, useLayoutEffect } from 'react';
import { Outlet, useLocation } from 'react-router-dom';

import { PaperBackground } from '@/components/PaperBackground';
import { VisitTracker } from '@/lib/analytics/VisitTracker';
import { ReleaseReloadGuard } from '@/routes/ReleaseReloadGuard';

// React Router keeps the scroll position across navigations, so following a
// link from the bottom of one page (e.g. the footer Impressum link) lands you
// at the bottom of the next. Reset to the top whenever the path changes —
// useLayoutEffect runs before paint so the new route never flashes at the old
// scroll position (client-only SPA, so no SSR concern).
function ScrollToTop() {
  const { pathname } = useLocation();
  useLayoutEffect(() => {
    window.scrollTo(0, 0);
  }, [pathname]);
  return null;
}

// The reload guard's release sits inside the Suspense boundary and inside
// the element the root errorElement replaces — see ReleaseReloadGuard.tsx for
// why, and for the workbench, which releases from its own layer instead.
//
// `VisitTracker` comes last: its pageview runs after the scroll reset and the
// page's own layout effects. Outside the boundary, it also runs on the FIRST
// load while the page's chunk is still coming (the fallback commits). On a
// later navigation React Router renders inside startTransition, so a lazy page
// that suspends holds the whole commit, the tracker included: that pageview
// is sent late, once the chunk is in — never lost.
export function RootBoundary() {
  return (
    <>
      <Suspense fallback={<PaperBackground minHeight="100dvh" />}>
        <ScrollToTop />
        <ReleaseReloadGuard />
        <Outlet />
      </Suspense>
      <VisitTracker />
    </>
  );
}
