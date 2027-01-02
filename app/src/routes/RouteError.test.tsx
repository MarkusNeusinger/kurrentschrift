// @vitest-environment jsdom
//
// The router's error surfaces, driven through a real data router: what a
// visitor reads (two texts, an h1, a way home, never the raw exception), that
// the page keeps the site's chrome, and the reload guard across what a tab
// lives through — a stale chunk, the reload, the next deploy. That last part is
// the reason for this file: no route reaches its own error boundary, so no
// route sweep ever measured any of it (the audit of 2026-12-10 reproduced the
// guard spending itself for the whole tab session on the live site).
//
// `createRoot` + `act` directly, no @testing-library (the repo has none) — the
// pattern of `hooks/useRovingList.test.tsx`.

import { ThemeProvider } from '@mui/material';
import { act, lazy, useEffect, useState, type ComponentType } from 'react';
import { createRoot } from 'react-dom/client';
import type { Root } from 'react-dom/client';
import { createMemoryRouter, Outlet, RouterProvider, type RouteObject } from 'react-router-dom';
import { afterEach, beforeEach, describe, expect, it, vi, type MockInstance } from 'vitest';

import { de } from '@/locales';
import { theme } from '@/theme';
import { RootBoundary } from './RootBoundary';
import { RouteError } from './RouteError';
import { adminRoutes } from './sections/admin';
import { RELEASE_OWNER_HANDLE, RELOAD_KEY } from './staleChunk';

// The chrome-failure case needs a footer that throws on demand; every other
// test gets the real one.
const chrome = vi.hoisted(() => ({ broken: false }));
vi.mock('@/components/PublicFooter', async (importOriginal) => {
  const actual = await importOriginal<typeof import('@/components/PublicFooter')>();
  return {
    ...actual,
    PublicFooter: () => {
      if (chrome.broken) throw new Error('footer broke');
      return <actual.PublicFooter />;
    },
  };
});

const t = de.common.routeError;
const originalLocation = window.location;

let host: HTMLDivElement;
let root: Root;
let reload: ReturnType<typeof vi.fn>;
let consoleError: MockInstance<typeof console.error>;

beforeEach(() => {
  (globalThis as { IS_REACT_ACT_ENVIRONMENT?: boolean }).IS_REACT_ACT_ENVIRONMENT = true;
  sessionStorage.clear();
  chrome.broken = false;
  // jsdom cannot navigate, and its own `location.reload` is non-configurable;
  // the test environment's global `location` is not, so the whole object is
  // stood in for (the sibling repo's RouteErrorBoundary.test.tsx does the same).
  reload = vi.fn();
  Object.defineProperty(window, 'location', { configurable: true, value: { ...originalLocation, reload } });
  // React and React Router both log every error a route boundary catches —
  // that IS the console half of the contract, so the spy records it for the
  // assertions instead of merely silencing it.
  consoleError = vi.spyOn(console, 'error').mockImplementation(() => {});
  // RootBoundary's scroll reset, which jsdom reports as unimplemented.
  vi.spyOn(window, 'scrollTo').mockImplementation(() => {});
  host = document.createElement('div');
  document.body.appendChild(host);
  root = createRoot(host);
});

afterEach(() => {
  act(() => root.unmount());
  host.remove();
  Object.defineProperty(window, 'location', { configurable: true, value: originalLocation });
  vi.restoreAllMocks();
});

// --- harness ----------------------------------------------------------------

const staleError = (file: string) =>
  new TypeError(`Failed to fetch dynamically imported module: https://kurrentschrift.ink/assets/${file}`);

/** A page whose chunk a deploy has removed: a lazy component whose import
 *  rejects, the way React.lazy meets a 404'd chunk. A fresh one per call —
 *  lazy caches its outcome. */
const lazyGone = (file: string) => lazy<ComponentType>(() => Promise.reject(staleError(file)));

/** A dead chunk whose rejection React.lazy has already cached (an earlier
 *  attempt in this document): it throws during render instead of suspending —
 *  the hardest case for a remount, since a suspending view unmounts the error
 *  element for the fallback anyway. */
function cachedGone(file: string) {
  function Gone(): never {
    throw staleError(file);
  }
  return <Gone />;
}

/** The same, as a route element. */
function goneChunk(file: string) {
  const Gone = lazyGone(file);
  return <Gone />;
}

function Page({ name }: { name: string }) {
  return <p>{name}</p>;
}

/** The admin layout's shape where it matters: it commits a boot screen at the
 *  address first and asks for the view's chunk only once its data is in. */
function BootThenView({ View }: { View: ComponentType }) {
  const [ready, setReady] = useState(false);
  useEffect(() => {
    const id = setTimeout(() => setReady(true), 0);
    return () => clearTimeout(id);
  }, []);
  return ready ? <View /> : <p>lade Quelle …</p>;
}

/** The app's root route (routes/index.tsx) around the given children. */
const rootRoute = (children: RouteObject[]): RouteObject[] => [
  { element: <RootBoundary />, errorElement: <RouteError />, children },
];

let router: ReturnType<typeof createMemoryRouter>;

/** Opens a "document": a fresh router at `path`, as after a page load. */
async function open(children: RouteObject[], path: string) {
  router = createMemoryRouter(rootRoute(children), { initialEntries: [path] });
  await act(async () => {
    root.render(
      <ThemeProvider theme={theme}>
        <RouterProvider router={router} />
      </ThemeProvider>,
    );
  });
  await settle();
}

/** A new document in the same tab — what `location.reload()` would bring. */
async function reopen(children: RouteObject[], path: string) {
  act(() => root.unmount());
  root = createRoot(host);
  await open(children, path);
}

async function go(path: string) {
  await act(async () => {
    await router.navigate(path);
  });
  await settle();
}

/** Lets rejected chunks, retries and timers play out. */
async function settle() {
  for (let i = 0; i < 4; i += 1) {
    await act(async () => {
      await new Promise((resolve) => setTimeout(resolve, 0));
    });
  }
}

const h1s = () => [...host.querySelectorAll('h1')].map((h) => h.textContent);
const text = () => host.textContent ?? '';
const status = () => host.querySelector('[role="status"]')?.textContent ?? null;
const button = (label: string) => [...host.querySelectorAll('button')].find((b) => b.textContent === label);
const link = (label: string) => [...host.querySelectorAll('a')].find((a) => a.textContent === label);
const spentOn = () => sessionStorage.getItem(RELOAD_KEY);

// --- the page ---------------------------------------------------------------

describe('the public route error page', () => {
  function Broken(): never {
    throw new TypeError("Cannot read properties of undefined (reading 'glyphs')");
  }

  it('says something broke, inside the site chrome, and keeps the exception off the page', async () => {
    await open([{ path: '/tafel', element: <Broken /> }], '/tafel');

    expect(h1s()).toEqual([t.unexpected.title]);
    expect(text()).toContain(t.unexpected.body);
    expect(text()).not.toContain('Cannot read properties');
    // Announced, since a client-side failure replaces the page under the
    // keyboard without moving focus.
    const alert = host.querySelector('[role="alert"]');
    expect(alert?.querySelector('h1')?.textContent).toBe(t.unexpected.title);
    expect(alert?.textContent).toContain(t.unexpected.body);
    // Header with the three areas, one <main>, and the footer with the
    // Impressum — the chrome the 404 keeps too.
    expect(host.querySelectorAll('main')).toHaveLength(1);
    expect(host.querySelector('nav')).not.toBeNull();
    expect(host.querySelector('footer')?.textContent).toContain(de.impressum.footerLink);
    expect(button(t.reload)).toBeDefined();
    expect(link(t.toHome)?.getAttribute('href')).toBe('/');
    // Not a stale chunk: no automatic reload.
    expect(reload).not.toHaveBeenCalled();
    // The raw message reaches the console — that is where it belongs.
    expect(consoleError.mock.calls.some((args) => String(args).includes('Cannot read properties'))).toBe(true);
  });

  it('names its own title and stays out of the index', async () => {
    await open([{ path: '/tafel', element: <Broken /> }], '/tafel');
    expect(document.title).toBe(de.seo.routeError.title);
    expect(document.head.querySelector('meta[name="robots"]')?.getAttribute('content')).toBe('noindex,follow');
  });

  it('reloads on request', async () => {
    await open([{ path: '/tafel', element: <Broken /> }], '/tafel');
    act(() => button(t.reload)?.click());
    expect(reload).toHaveBeenCalledTimes(1);
  });

  it('renders the real 404 page for an address no route knows', async () => {
    await open([{ path: '/', element: <Page name="Start" /> }], '/nirgends');
    expect(h1s()).toEqual([de.common.notFound.title]);
  });

  it('falls back to bare paper when the chrome itself breaks, instead of emptying the tab', async () => {
    chrome.broken = true;
    await open([{ path: '/tafel', element: <Broken /> }], '/tafel');
    expect(h1s()).toEqual([t.unexpected.title]);
    expect(host.querySelector('footer')).toBeNull();
    expect(link(t.toHome)?.getAttribute('href')).toBe('/');
  });
});

// --- the reload guard over a tab's life -------------------------------------

describe('the reload guard', () => {
  it('reloads once by itself on a stale chunk, and remembers the address', async () => {
    await open([{ path: '/tafel', element: goneChunk('TafelPage-a.js') }], '/tafel');

    expect(reload).toHaveBeenCalledTimes(1);
    expect(spentOn()).toBe('/tafel');
    expect(status()).toBe(t.reloading);
  });

  it('does not reload again when the reloaded document fails at the same address — the loop case', async () => {
    const routes = () => [{ path: '/tafel', element: goneChunk('TafelPage-a.js') }];
    await open(routes(), '/tafel');
    expect(reload).toHaveBeenCalledTimes(1);

    // The reload brought the same dead chunk name back (a stale cache, a
    // missing file, a blocker).
    await reopen(routes(), '/tafel');
    expect(reload).toHaveBeenCalledTimes(1);
    expect(h1s()).toEqual([t.stale.title]);
    expect(text()).toContain(t.stale.body);
    expect(text()).not.toContain('Failed to fetch');
    expect(button(t.reload)).toBeDefined();
    expect(link(t.toHome)?.getAttribute('href')).toBe('/');
  });

  it('cannot be re-armed by a page that commits at the address before its chunk fails', async () => {
    // The admin layout's boot screen: a successful render at the very address
    // whose chunk then fails. Releasing on it would reload forever.
    const routes = () => [
      { path: '/admin/buchstaben', element: <BootThenView View={lazyGone('LettersPage-a.js')} /> },
    ];
    await open(routes(), '/admin/buchstaben');
    expect(reload).toHaveBeenCalledTimes(1);

    await reopen(routes(), '/admin/buchstaben');
    expect(reload).toHaveBeenCalledTimes(1);
    expect(h1s()).toEqual([t.stale.title]);
  });

  it('heals again after the next deploy, once a page has rendered elsewhere', async () => {
    // Deploy 1, met on a navigation: one reload, remembered for /tafel.
    await open(
      [
        { path: '/', element: <Page name="Start" /> },
        { path: '/tafel', element: goneChunk('TafelPage-a.js') },
      ],
      '/',
    );
    await go('/tafel');
    expect(reload).toHaveBeenCalledTimes(1);
    expect(spentOn()).toBe('/tafel');

    // The reloaded document has the new bundle: /tafel renders. That is its
    // own address, so the record stays …
    const deployed = [
      { path: '/tafel', element: <Page name="Tafel" /> },
      { path: '/quiz', element: <Page name="Quiz" /> },
      { path: '/lesen', element: goneChunk('LesenPage-b.js') },
    ];
    await reopen(deployed, '/tafel');
    expect(spentOn()).toBe('/tafel');

    // … until a page renders at another address: the episode is over.
    await go('/quiz');
    expect(spentOn()).toBeNull();

    // Deploy 2, later in the same tab: a reload of its own. Until 2026-12-10
    // this was the manual page — the guard was spent for the whole session.
    await go('/lesen');
    expect(reload).toHaveBeenCalledTimes(2);
    expect(spentOn()).toBe('/lesen');
  });

  it('heals even when the next deploy is met straight from the page the reload landed on', async () => {
    sessionStorage.setItem(RELOAD_KEY, '/tafel');
    await open(
      [
        { path: '/tafel', element: <Page name="Tafel" /> },
        { path: '/lesen', element: goneChunk('LesenPage-b.js') },
      ],
      '/tafel',
    );
    await go('/lesen');
    expect(reload).toHaveBeenCalledTimes(1);
    expect(spentOn()).toBe('/lesen');
  });

  it('allows no automatic reload without sessionStorage — fail closed', async () => {
    vi.spyOn(Storage.prototype, 'getItem').mockImplementation(() => {
      throw new DOMException('The operation is insecure.', 'SecurityError');
    });
    await open([{ path: '/tafel', element: goneChunk('TafelPage-a.js') }], '/tafel');
    expect(reload).not.toHaveBeenCalled();
    expect(h1s()).toEqual([t.stale.title]);
  });

  it('skips the reload when its record does not stick, and shows the manual page', async () => {
    // Readable but full: without the read-back, every document of a loop
    // would find no record and reload again.
    vi.spyOn(Storage.prototype, 'setItem').mockImplementation(() => {
      throw new DOMException('The quota has been exceeded.', 'QuotaExceededError');
    });
    await open([{ path: '/tafel', element: goneChunk('TafelPage-a.js') }], '/tafel');
    expect(reload).not.toHaveBeenCalled();
    // Not the notice: it would promise a reload that is not coming.
    expect(status()).toBeNull();
    expect(h1s()).toEqual([t.stale.title]);
    expect(button(t.reload)).toBeDefined();
    expect(link(t.toHome)?.getAttribute('href')).toBe('/');
  });

  it('decides afresh when one failing view leads to another under the same boundary', async () => {
    // The reload decision is frozen at mount; it holds per address only
    // because the router's boundary remounts the error element on a location
    // change, even when the next view throws during render without suspending.
    // A decision frozen for /tafel (unexpected, no reload) must not carry over
    // to a stale chunk at /lesen.
    function Broken(): never {
      throw new TypeError("Cannot read properties of undefined (reading 'glyphs')");
    }
    await open(
      [
        { path: '/tafel', element: <Broken /> },
        { path: '/lesen', element: cachedGone('LesenPage-b.js') },
      ],
      '/tafel',
    );
    expect(h1s()).toEqual([t.unexpected.title]);
    expect(reload).not.toHaveBeenCalled();

    await go('/lesen');
    expect(reload).toHaveBeenCalledTimes(1);
    expect(spentOn()).toBe('/lesen');
    expect(status()).toBe(t.reloading);
  });

  it('gives a second stale address its own reload after the first one was spent', async () => {
    sessionStorage.setItem(RELOAD_KEY, '/tafel');
    await open(
      [
        { path: '/tafel', element: goneChunk('TafelPage-a.js') },
        { path: '/lesen', element: cachedGone('LesenPage-b.js') },
      ],
      '/tafel',
    );
    expect(h1s()).toEqual([t.stale.title]);
    expect(reload).not.toHaveBeenCalled();

    await go('/lesen');
    expect(reload).toHaveBeenCalledTimes(1);
    expect(spentOn()).toBe('/lesen');
  });
});

// --- the workbench ----------------------------------------------------------

describe('the workbench route error', () => {
  function StubLayout() {
    return (
      <>
        <header>Werkbank-Kopfleiste</header>
        <main>
          <Outlet />
        </main>
      </>
    );
  }

  /** The stub layout over the REAL pathless layer of the route table (its
   *  error element and whatever else production gives it), with test views. */
  const adminViews = (children: RouteObject[]): RouteObject[] => {
    const layer = adminRoutes[0].children?.[0];
    return [
      {
        path: '/admin',
        element: <StubLayout />,
        children: [{ ...layer, children } as RouteObject],
      },
    ];
  };

  const adminTree = (view: RouteObject['element']): RouteObject[] =>
    adminViews([
      { index: true, element: <Page name="Vorlagen-Auswahl" /> },
      { path: 'buchstaben', element: view },
    ]);

  function Broken(): never {
    throw new TypeError("Cannot read properties of undefined (reading 'bbox')");
  }

  it('keeps the layout standing and says what broke, without the exception', async () => {
    await open(adminTree(<Broken />), '/admin/buchstaben');

    expect(text()).toContain('Werkbank-Kopfleiste');
    expect(h1s()).toEqual([t.admin.unexpected.title]);
    expect(text()).toContain(t.admin.unexpected.body);
    expect(text()).not.toContain('Cannot read properties');
    // The workbench's surface, not the public page: no site footer.
    expect(host.querySelector('footer')).toBeNull();
    expect(button(t.reload)).toBeDefined();

    // The way back is client-side, so the layout — and what it had loaded —
    // stays mounted.
    const layout = host.querySelector('header');
    expect(link(t.admin.toStart)?.getAttribute('href')).toBe('/admin');
    await go('/admin');
    expect(text()).toContain('Vorlagen-Auswahl');
    expect(host.querySelector('header')).toBe(layout);
  });

  it('reloads once by itself on a stale view chunk', async () => {
    await open(adminTree(goneChunk('LettersPage-a.js')), '/admin/buchstaben');
    expect(reload).toHaveBeenCalledTimes(1);
    expect(spentOn()).toBe('/admin/buchstaben');
    expect(text()).toContain('Werkbank-Kopfleiste');
  });

  it('decides afresh when one failing view leads to another', async () => {
    const tree = adminViews([
      { path: 'buchstaben', element: <Broken /> },
      { path: 'woerter', element: cachedGone('WordsPage-b.js') },
    ]);
    await open(tree, '/admin/buchstaben');
    expect(h1s()).toEqual([t.admin.unexpected.title]);
    expect(reload).not.toHaveBeenCalled();

    await go('/admin/woerter');
    expect(reload).toHaveBeenCalledTimes(1);
    expect(spentOn()).toBe('/admin/woerter');
    expect(text()).toContain('Werkbank-Kopfleiste');
  });

  it('announces the failure while focus stays in the header', async () => {
    await open(adminTree(<Broken />), '/admin/buchstaben');
    const alert = host.querySelector('[role="alert"]');
    expect(alert?.querySelector('h1')?.textContent).toBe(t.admin.unexpected.title);
    expect(alert?.textContent).toContain(t.admin.unexpected.body);
  });

  it('offers no way to the picker when the picker itself failed', async () => {
    await open(
      adminViews([
        { index: true, element: <Broken /> },
        { path: 'buchstaben', element: <Page name="Buchstaben" /> },
      ]),
      '/admin',
    );
    expect(h1s()).toEqual([t.admin.unexpected.title]);
    expect(link(t.admin.toStart)).toBeUndefined();
    expect(button(t.reload)).toBeDefined();
  });

  it('keeps a spent reload spent when another view fails in between', async () => {
    // The admin surface catches below RootBoundary, so the root stays mounted
    // through a failed view: a release there would count the failure at
    // /admin/woerter as a success and reload /admin/buchstaben's cached dead
    // chunk again on the way back, dropping the loaded state for nothing.
    sessionStorage.setItem(RELOAD_KEY, '/admin/buchstaben');
    const tree = adminViews([
      { path: 'buchstaben', element: goneChunk('LettersPage-a.js') },
      { path: 'woerter', element: <Broken /> },
      { path: 'eigenhand', element: <Page name="Eigenhand" /> },
    ]);
    await open(tree, '/admin/buchstaben');
    expect(h1s()).toEqual([t.admin.stale.title]);

    await go('/admin/woerter');
    expect(h1s()).toEqual([t.admin.unexpected.title]);
    expect(spentOn()).toBe('/admin/buchstaben');

    await go('/admin/buchstaben');
    expect(reload).not.toHaveBeenCalled();
    expect(h1s()).toEqual([t.admin.stale.title]);

    // A view that does render ends the episode, as on the public side.
    await go('/admin/eigenhand');
    expect(text()).toContain('Eigenhand');
    expect(spentOn()).toBeNull();
  });

  it('shows the stale copy once the reload for the view is spent', async () => {
    sessionStorage.setItem(RELOAD_KEY, '/admin/buchstaben');
    await open(adminTree(goneChunk('LettersPage-a.js')), '/admin/buchstaben');
    expect(reload).not.toHaveBeenCalled();
    expect(h1s()).toEqual([t.admin.stale.title]);
  });

  it('is wired into the real route table above every view', () => {
    // The boundary only helps where it sits: a flattened table would send a
    // failing view to the root boundary, which unmounts the whole admin.
    const [admin] = adminRoutes;
    expect(admin.path).toBe('/admin');
    expect(admin.children).toHaveLength(1);
    const [layer] = admin.children ?? [];
    expect(layer.path).toBeUndefined();
    expect(layer.errorElement).toBeTruthy();
    // … and it owns the release, so the root's guard stands down below it.
    expect(layer.handle).toBe(RELEASE_OWNER_HANDLE);
    expect(layer.element).toBeTruthy();
    const names = (routes: RouteObject[] | undefined) => (routes ?? []).map((r) => (r.index ? '(start)' : r.path));
    expect(names(layer.children)).toEqual(expect.arrayContaining(['(start)', 'eigenhand']));
    // The plate views share one more pathless frame. The two hand pages stay
    // outside it: they must open without a Vorlage, and that frame waits for one.
    const vorlage = (layer.children ?? []).find((r) => !r.index && r.path === undefined);
    expect(names(vorlage?.children)).toEqual(['vorlage', 'buchstaben', 'uebergaenge', 'woerter']);
  });
});
