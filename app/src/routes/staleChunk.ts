// Recovery from a stale chunk, shared by the two route error surfaces (the
// public RouteError and the workbench's AdminRouteError) and by the success
// path in RootBoundary.
//
// A lazy route chunk that no longer exists is the one route error a reload
// fixes: an open tab still runs the bundle of the deploy before, and its chunk
// names point at files the new deploy replaced. So the error surface reloads
// once by itself — asking a visitor to press a button for a failure they did
// not cause and cannot understand is a worse page than one that heals itself
// (the sibling repo's pattern, carried over 2026-09-02).
//
// "Once" means once per ADDRESS. The guard remembers in sessionStorage — which
// survives the reload it guards — the pathname it reloaded for:
//   * a second failure at that same address is the loop the guard exists for:
//     an index.html that keeps naming dead chunks (a stale cache, a missing
//     file, a blocker) would fail, reload and fail again forever. It gets the
//     manual page;
//   * a failure at any OTHER address is a later deploy met on a later
//     navigation, and gets a reload of its own;
//   * a route that renders at another address ends the episode
//     (`releaseAutoReload`, from RootBoundary), so even the same address can
//     heal again after the next deploy.
// Until 2026-12-10 the flag was a bare "spent" marker that nothing removed:
// after one deploy-time reload the tab never healed itself again for the rest
// of its session.
//
// Why the success path never releases the address it reloaded for: a route can
// commit something at that address BEFORE the failing chunk — the admin layout
// shows its boot screen while the source loads and only then asks for the
// view's chunk. Releasing on that commit would re-arm the reload in every
// document of the loop. Releasing only for other addresses cannot, because a
// loop never leaves its address.
//
// Fail closed: where sessionStorage throws, or a write does not stick, there is
// no memory and therefore no automatic reload — an unguarded reload is the one
// case that can spin a tab forever. (The sibling repo's guard fails open there.)
import { useEffect, useState } from 'react';
import { useLocation } from 'react-router-dom';

/** The sessionStorage key; its value is the pathname of the last automatic
 *  reload. Before 2026-12-10 it held a timestamp — such a leftover names no
 *  address, so it neither blocks a reload nor survives the next render. */
export const RELOAD_KEY = 'kurrentschrift:chunk-reload-attempt';

function messageOf(error: unknown): string {
  if (error instanceof Error) return error.message;
  if (typeof error === 'string') return error;
  if (error && typeof error === 'object') {
    const maybe = (error as { message?: unknown }).message;
    if (typeof maybe === 'string') return maybe;
  }
  return '';
}

/** The four wordings browsers use for "the module you asked for isn't there":
 *  Chrome/Edge, Safari, Firefox, and webpack-era bundles that still surface a
 *  named ChunkLoadError. */
export function isChunkLoadError(error: unknown): boolean {
  const message = messageOf(error);
  if (!message) return false;
  return (
    /Failed to fetch dynamically imported module/i.test(message) ||
    /Importing a module script failed/i.test(message) ||
    /error loading dynamically imported module/i.test(message) ||
    /ChunkLoadError/i.test(message)
  );
}

/** Whether an automatic reload is still allowed for `pathname`: false once one
 *  was spent on this very address, and false whenever storage cannot answer. */
export function canAutoReload(pathname: string): boolean {
  try {
    return sessionStorage.getItem(RELOAD_KEY) !== pathname;
  } catch {
    return false;
  }
}

/** Records the reload for `pathname`; true only if the record stuck. A storage
 *  that reads but refuses writes (a full quota) would otherwise let every
 *  document of a loop reload again. */
export function noteAutoReload(pathname: string): boolean {
  try {
    sessionStorage.setItem(RELOAD_KEY, pathname);
    return sessionStorage.getItem(RELOAD_KEY) === pathname;
  } catch {
    return false;
  }
}

/** The success path: a route has rendered at `pathname`, so a reload spent on
 *  any other address is over. The address itself is never released here (see
 *  the head of this file). */
export function releaseAutoReload(pathname: string): void {
  try {
    const spentOn = sessionStorage.getItem(RELOAD_KEY);
    if (spentOn !== null && spentOn !== pathname) sessionStorage.removeItem(RELOAD_KEY);
  } catch {
    // No storage, no record — nothing was ever spent that could be released.
  }
}

/** The route `handle` of a layer that carries its own error boundary AND its
 *  own release (`<ReleaseReloadGuard owner />` in its element). The root's
 *  release stands down below such a layer: the root stays mounted when the
 *  layer's boundary catches, so it cannot tell a failed view from a rendered
 *  one there. */
export const RELEASE_OWNER_HANDLE = { releasesStaleChunkReload: true } as const;

export function ownsRelease(handle: unknown): boolean {
  return (
    typeof handle === 'object' &&
    handle !== null &&
    (handle as { releasesStaleChunkReload?: unknown }).releasesStaleChunkReload === true
  );
}

/**
 * The error surfaces' half of the guard. `stale` says which copy to show;
 * `reloading` is true while the automatic reload is under way.
 *
 * The decision comes from pure reads, once at mount, so the render stays
 * side-effect free; the write and the reload happen in the effect, and the
 * reload only follows a write that stuck. Frozen at mount because the write
 * itself flips `canAutoReload` — a live read would swap the notice for the
 * manual page in the very render before the reload. "Once at mount" is once
 * per failing navigation: React Router's boundary resets on a location change
 * and remounts the error element, even from one failing view straight into
 * another (pinned in RouteError.test.tsx, "decides afresh …").
 */
export function useStaleChunkReload(error: unknown): { stale: boolean; reloading: boolean } {
  const { pathname } = useLocation();
  const stale = isChunkLoadError(error);
  const [reloading, setReloading] = useState(() => stale && canAutoReload(pathname));

  useEffect(() => {
    if (!reloading) return;
    if (noteAutoReload(pathname)) {
      window.location.reload();
      return;
    }
    // The record did not stick, so no reload follows: show the manual page
    // instead of a notice promising one. From a microtask, not the effect
    // body: react-hooks/set-state-in-effect bans the synchronous call, which
    // targets state derived from props — this is a one-off fallback after a
    // side effect failed, which only the effect can learn.
    queueMicrotask(() => setReloading(false));
  }, [reloading, pathname]);

  return { stale, reloading };
}
