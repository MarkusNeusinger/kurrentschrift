// @vitest-environment jsdom
//
// The release half of the reload guard, one rule per test: which render ends
// a reload episode, and which of two stacked guards may end it.
// RouteError.test.tsx drives the same guard through a tab's whole life, where
// two long tests hold most of these rules between them; here a failure names
// the rule that broke.
//
// "The record is still there" is only worth something once the guard's effect
// has run — read too early, it also passes for a guard that releases
// everything. So every render and navigation goes through `act`, which flushes
// the effects, and every such test ends with the render that does release.
//
// `createRoot` + `act` directly, no @testing-library (the repo has none) — the
// pattern of `hooks/useRovingList.test.tsx`.

import { act, lazy, type ComponentType } from 'react';
import { createRoot } from 'react-dom/client';
import type { Root } from 'react-dom/client';
import { createMemoryRouter, Outlet, RouterProvider, type RouteObject } from 'react-router-dom';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';

import { ReleaseReloadGuard } from './ReleaseReloadGuard';
import { RootBoundary } from './RootBoundary';
import { RELEASE_OWNER_HANDLE, RELOAD_KEY } from './staleChunk';

let host: HTMLDivElement;
let root: Root;
let router: ReturnType<typeof createMemoryRouter>;

beforeEach(() => {
  (globalThis as { IS_REACT_ACT_ENVIRONMENT?: boolean }).IS_REACT_ACT_ENVIRONMENT = true;
  sessionStorage.clear();
  // React and React Router log every error a route boundary catches.
  vi.spyOn(console, 'error').mockImplementation(() => {});
  // RootBoundary's scroll reset, which jsdom reports as unimplemented.
  vi.spyOn(window, 'scrollTo').mockImplementation(() => {});
  host = document.createElement('div');
  document.body.appendChild(host);
  root = createRoot(host);
});

afterEach(() => {
  act(() => root.unmount());
  host.remove();
  vi.restoreAllMocks();
});

function Page({ name }: { name: string }) {
  return <p>{name}</p>;
}

function Broken(): never {
  throw new Error('the page broke');
}

/** The root route's shape: the guard inside the element that the error surface
 *  replaces. */
const guardedRoot = (children: RouteObject[]): RouteObject => ({
  element: (
    <>
      <ReleaseReloadGuard />
      <Outlet />
    </>
  ),
  errorElement: <p>error surface</p>,
  children,
});

async function open(route: RouteObject, path: string) {
  router = createMemoryRouter([route], { initialEntries: [path] });
  await act(async () => {
    root.render(<RouterProvider router={router} />);
  });
}

async function go(path: string) {
  await act(async () => {
    await router.navigate(path);
  });
}

const text = () => host.textContent;
const spentOn = () => sessionStorage.getItem(RELOAD_KEY);

/** Waits for the release instead of reading storage once: the effect runs
 *  after the commit, and a green test should not hang on who flushed it. */
const expectReleased = () => vi.waitFor(() => expect(spentOn()).toBeNull());

describe('a rendered page ends the reload episode', () => {
  it('releases a reload that was spent on another address', async () => {
    sessionStorage.setItem(RELOAD_KEY, '/tafel');
    await open(guardedRoot([{ path: '/quiz', element: <Page name="Quiz" /> }]), '/quiz');
    expect(text()).toBe('Quiz');
    await expectReleased();
  });

  it('never releases the address the reload was spent on, until another one renders', async () => {
    sessionStorage.setItem(RELOAD_KEY, '/tafel');
    await open(
      guardedRoot([
        { path: '/tafel', element: <Page name="Tafel" /> },
        { path: '/quiz', element: <Page name="Quiz" /> },
      ]),
      '/tafel',
    );
    expect(text()).toBe('Tafel');
    expect(spentOn()).toBe('/tafel');

    await go('/quiz');
    await expectReleased();
  });

  it('releases nothing when the page fails and the error surface replaces the guard', async () => {
    sessionStorage.setItem(RELOAD_KEY, '/tafel');
    await open(
      guardedRoot([
        { path: '/lesen', element: <Broken /> },
        { path: '/quiz', element: <Page name="Quiz" /> },
      ]),
      '/lesen',
    );
    expect(text()).toBe('error surface');
    expect(spentOn()).toBe('/tafel');

    await go('/quiz');
    await expectReleased();
  });

  it('releases nothing while the chunk of the page is still loading', async () => {
    // The real RootBoundary: what holds the effect back is the guard's place
    // inside the Suspense boundary, and that place is chosen there.
    let arrive!: (chunk: { default: ComponentType }) => void;
    const Loading = lazy(() => new Promise<{ default: ComponentType }>((resolve) => (arrive = resolve)));
    sessionStorage.setItem(RELOAD_KEY, '/tafel');
    await open({ element: <RootBoundary />, children: [{ path: '/quiz', element: <Loading /> }] }, '/quiz');
    expect(text()).toBe('');
    expect(spentOn()).toBe('/tafel');

    await act(async () => arrive({ default: () => <Page name="Quiz" /> }));
    expect(text()).toBe('Quiz');
    await expectReleased();
  });
});

describe('below a layer that releases by itself', () => {
  /** The workbench's shape: a pathless layer between a layout and its views
   *  that marks itself as the owner of the release. */
  const withLayer = (layerElement: RouteObject['element']): RouteObject =>
    guardedRoot([
      { path: '/quiz', element: <Page name="Quiz" /> },
      {
        path: '/admin',
        element: <Outlet />,
        children: [
          {
            handle: RELEASE_OWNER_HANDLE,
            element: layerElement,
            children: [{ path: 'woerter', element: <Page name="Wörter" /> }],
          },
        ],
      },
    ]);

  it('the guard above the layer stands down, and only there', async () => {
    // The layer has no guard of its own here, so a release could only come
    // from the root's.
    sessionStorage.setItem(RELOAD_KEY, '/admin/buchstaben');
    await open(withLayer(<Outlet />), '/admin/woerter');
    expect(text()).toBe('Wörter');
    expect(spentOn()).toBe('/admin/buchstaben');

    await go('/quiz');
    await expectReleased();
  });

  it('the `owner` guard of the layer releases in its place', async () => {
    sessionStorage.setItem(RELOAD_KEY, '/admin/buchstaben');
    await open(
      withLayer(
        <>
          <ReleaseReloadGuard owner />
          <Outlet />
        </>,
      ),
      '/admin/woerter',
    );
    expect(text()).toBe('Wörter');
    await expectReleased();
  });
});
