// The one place the app counts: the pageview of every page, sent at the navigation itself, and
// the listeners of the visit's ten-second clock. Rendered by the root route's two surfaces —
// `RootBoundary` (every public and admin page) and `RouteError` (which replaces it when a page
// fails) — so exactly one is mounted at a time.
//
// A layout effect, rendered as the LAST child of its surface: React runs children's layout
// effects in order and before their parent's, so the scroll reset (`ScrollToTop`) and the page's
// own layout effects have run when the pageview goes out, and Plausible's script, which closes
// the page being left with this call, still measures that page's scroll depth against its own
// height (anyplot #13046). The pathname alone keys it: a query change on the same page is not a
// new pageview (`trackPageview`). A page the browser restores from its back-forward cache runs
// no effect again, so `pageshow` with `persisted` records it (`trackRestoredPageview`).
import { useEffect, useLayoutEffect } from 'react';
import { useLocation } from 'react-router-dom';

import { trackPageview, trackRestoredPageview } from './plausible';
import { useStay } from './useStay';

export function VisitTracker() {
  const { pathname } = useLocation();
  useLayoutEffect(() => {
    trackPageview();
  }, [pathname]);
  useEffect(() => {
    const restored = (event: PageTransitionEvent) => {
      if (event.persisted) trackRestoredPageview();
    };
    window.addEventListener('pageshow', restored);
    return () => window.removeEventListener('pageshow', restored);
  }, []);
  useStay();
  return null;
}
