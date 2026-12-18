// The success path of the stale-chunk reload guard (staleChunk.ts): a route
// has rendered here, so an automatic reload spent on another address is over
// and that address may heal itself again after the next deploy.
//
// It must sit INSIDE the element that an error boundary replaces, so that a
// view which fails never runs it. For the public site that is RootBoundary —
// the root errorElement replaces all of it. The workbench catches lower, in a
// pathless layer between the admin layout and its views, which leaves
// RootBoundary mounted through a failed view; there the layer renders its own
// guard (`owner`) and marks itself with RELEASE_OWNER_HANDLE, and the root's
// guard stands down for every address below it. Until 2026-12-18 the root
// released for admin addresses too, so a view failing in between re-armed the
// reload for another view whose chunk was already known dead.
//
// Inside a Suspense boundary on purpose: the effect runs only once the page
// has committed — never while a chunk is still loading.
import { useEffect } from 'react';
import { useLocation, useMatches } from 'react-router-dom';

import { ownsRelease, releaseAutoReload } from '@/routes/staleChunk';

export function ReleaseReloadGuard({ owner = false }: { owner?: boolean }) {
  const { pathname } = useLocation();
  const matches = useMatches();
  const delegated = !owner && matches.some((m) => ownsRelease(m.handle));
  useEffect(() => {
    if (!delegated) releaseAutoReload(pathname);
  }, [pathname, delegated]);
  return null;
}
