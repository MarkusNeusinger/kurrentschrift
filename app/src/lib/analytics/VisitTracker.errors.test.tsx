// @vitest-environment jsdom
//
// The visit count on the root route's error surface (`RouteError`, which replaces
// `RootBoundary`): a 404 the router throws counts once under its address, a page that fails
// after the root surface counted it is not counted twice, and a stale chunk whose automatic
// reload is under way counts nothing (the reloaded document counts it). Driven through a real
// memory router with the app's root route; `window.location` is a stand-in whose path follows
// the router, on the production host, with `reload` stubbed (jsdom cannot navigate) — the
// harness of `routes/RouteError.test.tsx`.

import { ThemeProvider } from '@mui/material';
import { act, lazy, type ComponentType } from 'react';
import { createRoot, type Root } from 'react-dom/client';
import { createMemoryRouter, RouterProvider, type RouteObject } from 'react-router-dom';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';

import { RootBoundary } from '@/routes/RootBoundary';
import { RouteError } from '@/routes/RouteError';
import { theme } from '@/theme';
import { forgetVisit } from './plausible';

const originalLocation = window.location;

let root: Root;
let router: ReturnType<typeof createMemoryRouter> | undefined;
let reload: ReturnType<typeof vi.fn>;

function Page({ name }: { name: string }) {
  return <p>{name}</p>;
}

/** A page whose chunk import rejects with `error` (a fresh lazy per call — lazy caches). */
function failingChunk(error: Error) {
  const Gone = lazy<ComponentType>(() => Promise.reject(error));
  return <Gone />;
}

const staleError = () =>
  new TypeError('Failed to fetch dynamically imported module: https://kurrentschrift.ink/assets/b.js');

async function settle() {
  for (let i = 0; i < 5; i++) {
    await act(async () => {
      await new Promise((resolve) => setTimeout(resolve, 0));
    });
  }
}

async function open(children: RouteObject[], path: string) {
  router = createMemoryRouter([{ element: <RootBoundary />, errorElement: <RouteError />, children }], {
    initialEntries: [path],
  });
  await act(async () => {
    root.render(
      <ThemeProvider theme={theme}>
        <RouterProvider router={router!} />
      </ThemeProvider>,
    );
  });
  await settle();
}

function pageviews(): string[] {
  return vi
    .mocked(window.plausible!)
    .mock.calls.filter(([event]) => event === 'pageview')
    .map(([, options]) => (options?.url ?? '').replace('https://kurrentschrift.ink', ''));
}

describe('VisitTracker on the error surface', () => {
  beforeEach(() => {
    (globalThis as { IS_REACT_ACT_ENVIRONMENT?: boolean }).IS_REACT_ACT_ENVIRONMENT = true;
    sessionStorage.clear();
    forgetVisit();
    window.plausible = vi.fn();
    reload = vi.fn();
    router = undefined;
    Object.defineProperty(window, 'location', {
      configurable: true,
      value: {
        hostname: 'kurrentschrift.ink',
        search: '',
        get pathname() {
          return router?.state.location.pathname ?? '/';
        },
        reload,
      },
    });
    vi.spyOn(console, 'error').mockImplementation(() => {});
    vi.spyOn(window, 'scrollTo').mockImplementation(() => {});
    root = createRoot(document.createElement('div'));
  });

  afterEach(() => {
    act(() => root.unmount());
    forgetVisit();
    delete window.plausible;
    Object.defineProperty(window, 'location', { configurable: true, value: originalLocation });
    vi.restoreAllMocks();
  });

  it('counts a 404 the router throws once, under the address asked for', async () => {
    await open([{ index: true, element: <Page name="home" /> }], '/');
    await act(() => router!.navigate('/nirgends'));
    await settle();

    expect(pageviews()).toEqual(['/', '/nirgends']);
  });

  it('counts a page once when the error surface replaces the root surface at its address', async () => {
    // The first load commits the root surface's fallback (counted); the chunk then fails and
    // the error surface mounts its own tracker at the same address.
    await open([{ path: 'kaputt', element: failingChunk(new Error('boom')) }], '/kaputt');

    expect(pageviews()).toEqual(['/kaputt']);
  });

  it('counts nothing on the error surface while the stale-chunk reload is under way', async () => {
    await open(
      [
        { index: true, element: <Page name="home" /> },
        { path: 'b', element: failingChunk(staleError()) },
      ],
      '/',
    );
    await act(() => router!.navigate('/b'));
    await settle();

    expect(reload).toHaveBeenCalledTimes(1);
    // The reloaded document counts /b itself.
    expect(pageviews()).toEqual(['/']);
  });

  it('counts nothing on a first load whose chunk is stale: the reloaded document counts it once', async () => {
    // The root surface's fallback commits first; the tracker sits inside the boundary, so it
    // sends nothing until the page itself commits — which a stale chunk never does.
    await open([{ path: 'b', element: failingChunk(staleError()) }], '/b');

    expect(reload).toHaveBeenCalledTimes(1);
    expect(pageviews()).toEqual([]);
  });

  it('counts the error page of a failing navigation once when no reload follows', async () => {
    await open(
      [
        { index: true, element: <Page name="home" /> },
        { path: 'b', element: failingChunk(new Error('boom')) },
      ],
      '/',
    );
    await act(() => router!.navigate('/b'));
    await settle();

    expect(reload).not.toHaveBeenCalled();
    expect(pageviews()).toEqual(['/', '/b']);
  });
});
