// @vitest-environment jsdom
//
// The one place pageviews are sent, driven through the real root route (`RootBoundary`) and a
// real browser history on the production host, with `window.plausible` stubbed: one pageview per
// navigation, a 404 under its own address, nothing on the admin, and the page's own layout
// effects before the pageview (the sibling repo's `RootLayout.pageview.test.tsx`, narrowed).
// `createRoot` + `act` directly, no @testing-library (the repo has none).

import { act, useLayoutEffect } from 'react';
import { createRoot, type Root } from 'react-dom/client';
import { createBrowserRouter, RouterProvider } from 'react-router-dom';
import { afterEach, beforeAll, beforeEach, describe, expect, it, vi } from 'vitest';

import { RootBoundary } from '@/routes/RootBoundary';
import { forgetVisit } from './plausible';

// Vitest's jsdom environment exposes its instance, which is the one way to move the document
// to another origin: the tracker counts on `kurrentschrift.ink` only.
declare const jsdom: { reconfigure: (options: { url: string }) => void };

const pageLaidOut = vi.fn();

/** A page that says when its own layout effect ran. */
function Page({ name }: { name: string }) {
  useLayoutEffect(() => {
    pageLaidOut(name);
  }, [name]);
  return <div>{name}-page</div>;
}

let root: Root;

function renderApp(url: string) {
  window.history.replaceState({}, '', url);
  const router = createBrowserRouter([
    {
      element: <RootBoundary />,
      children: [
        { index: true, element: <Page name="home" /> },
        { path: 'impressum', element: <Page name="impressum" /> },
        { path: 'tafel', element: <Page name="tafel" /> },
        { path: 'admin/buchstaben', element: <Page name="admin" /> },
        { path: '*', element: <Page name="not-found" /> },
      ],
    },
  ]);
  root = createRoot(document.createElement('div'));
  act(() => root.render(<RouterProvider router={router} />));
  return router;
}

/** The pageviews sent so far, as the paths Plausible records. */
function pageviews(): string[] {
  return vi
    .mocked(window.plausible!)
    .mock.calls.filter(([event]) => event === 'pageview')
    .map(([, options]) => (options?.url ?? '').replace('https://kurrentschrift.ink', ''));
}

beforeAll(() => {
  (globalThis as { IS_REACT_ACT_ENVIRONMENT?: boolean }).IS_REACT_ACT_ENVIRONMENT = true;
});

describe('VisitTracker', () => {
  beforeEach(() => {
    jsdom.reconfigure({ url: 'https://kurrentschrift.ink/' });
    window.plausible = vi.fn();
    forgetVisit();
    pageLaidOut.mockClear();
    vi.spyOn(window, 'scrollTo').mockImplementation(() => {});
  });

  afterEach(() => {
    act(() => root.unmount());
    forgetVisit();
    vi.restoreAllMocks();
    delete window.plausible;
    jsdom.reconfigure({ url: 'http://localhost:3000/' });
  });

  it('records the page the app loads on, once', () => {
    renderApp('/impressum');
    expect(pageviews()).toEqual(['/impressum']);
    expect(window.plausible).toHaveBeenCalledTimes(1);
  });

  it('records every client-side navigation once, after the page’s own layout', async () => {
    const router = renderApp('/');
    pageLaidOut.mockClear();

    await act(() => router.navigate('/impressum'));

    expect(pageviews()).toEqual(['/', '/impressum']);
    const sent = vi.mocked(window.plausible!).mock.invocationCallOrder.at(-1)!;
    expect(pageLaidOut.mock.invocationCallOrder[0]).toBeLessThan(sent);

    // A query change on the same page is no new pageview.
    await act(() => router.navigate('/impressum?x=1'));
    expect(pageviews()).toEqual(['/', '/impressum']);
  });

  it('records a 404 under the address that was asked for', async () => {
    const router = renderApp('/');
    await act(() => router.navigate('/gibt-es-nicht'));
    expect(pageviews()).toEqual(['/', '/gibt-es-nicht']);
  });

  it('sends nothing on the admin, and counts the public page after it again', async () => {
    const router = renderApp('/tafel');
    await act(() => router.navigate('/admin/buchstaben'));
    expect(pageviews()).toEqual(['/tafel']);

    await act(() => router.navigate('/tafel'));
    expect(pageviews()).toEqual(['/tafel', '/tafel']);
  });

  it('sends nothing at all when the app loads on the admin', () => {
    renderApp('/admin/buchstaben');
    expect(window.plausible).not.toHaveBeenCalled();
  });

  it.each(['/Admin/buchstaben', '/%61dmin/buchstaben'])(
    'sends nothing on %s, which the router matches to the admin',
    (path) => {
      renderApp(path);
      expect(pageLaidOut).toHaveBeenCalledWith('admin');
      expect(window.plausible).not.toHaveBeenCalled();
    },
  );

  it('records a page the browser restores from its back-forward cache, and nothing else', () => {
    renderApp('/impressum');
    const pageshow = (persisted: boolean) =>
      act(() => {
        const event = new Event('pageshow');
        Object.defineProperty(event, 'persisted', { value: persisted });
        window.dispatchEvent(event);
      });

    pageshow(false); // a fresh load: already counted
    expect(pageviews()).toEqual(['/impressum']);
    pageshow(true);
    expect(pageviews()).toEqual(['/impressum', '/impressum']);
  });

  it('sends nothing off the live host', () => {
    jsdom.reconfigure({ url: 'http://localhost:3000/' });
    renderApp('/impressum');
    expect(window.plausible).not.toHaveBeenCalled();
  });
});
