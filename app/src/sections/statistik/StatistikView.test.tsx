// @vitest-environment jsdom
//
// /statistik has no page lock (docs/proposals/statistik-seite.md §7): the
// header stands at once, and every tile loads and fails ON ITS OWN. The plan
// asks for exactly this test — per tile a page in which only ITS fetch fails —
// so a shared loading gate or a thrown parse error, either of which would take
// the neighbours down too, fails here. Beside it: the decay sentences, the one
// accessible name per strip, and the Tageswerte table with „heute" taken from
// the answer rather than the clock.

import { act } from 'react';
import { createRoot } from 'react-dom/client';
import type { Root } from 'react-dom/client';
import { MemoryRouter } from 'react-router-dom';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';

import type { StatsTile } from '@/lib/api/endpoints';
import { statistik } from '@/locales/de/statistik';

import { StatistikView } from './StatistikView';
import { machineAnswer, sharedAnswer, visitorsAnswer } from './statsFixtures';

const getStatsTile = vi.fn();

vi.mock('@/lib/api/endpoints', () => ({
  getStatsTile: (...args: unknown[]) => getStatsTile(...args),
}));

const OK: Record<StatsTile, () => unknown> = {
  visitors: visitorsAnswer,
  'machine-readers': () => machineAnswer(),
  'shared-links': () => sharedAnswer(),
};
const TILE_ID: Record<StatsTile, string> = { visitors: 'besuche', 'machine-readers': 'maschinenleser', 'shared-links': 'geteilt' };

let container: HTMLDivElement;
let root: Root;

beforeEach(() => {
  (globalThis as { IS_REACT_ACT_ENVIRONMENT?: boolean }).IS_REACT_ACT_ENVIRONMENT = true;
  container = document.createElement('div');
  document.body.appendChild(container);
  root = createRoot(container);
  getStatsTile.mockReset();
});

afterEach(() => {
  act(() => root.unmount());
  container.remove();
});

/** Answer every tile from `answers` (a function per tile; one that throws rejects). */
function serve(answers: Partial<Record<StatsTile, () => unknown>>) {
  getStatsTile.mockImplementation(async (tile: StatsTile) => {
    const answer = answers[tile] ?? OK[tile];
    return answer();
  });
}

async function renderPage() {
  await act(async () => {
    root.render(
      <MemoryRouter initialEntries={['/statistik']}>
        <StatistikView />
      </MemoryRouter>,
    );
  });
  // Let the three reads settle.
  await act(async () => {
    await Promise.resolve();
  });
}

const tile = (t: StatsTile): HTMLElement => container.querySelector<HTMLElement>(`#${TILE_ID[t]}`)!;
const failed = (t: StatsTile): boolean => tile(t).textContent!.includes(statistik.unavailable);
const strip = (t: StatsTile): HTMLElement | null => tile(t).querySelector('[data-strip]');

describe('StatistikView', () => {
  it('shows the header at once and the three tiles in the planned order', async () => {
    getStatsTile.mockImplementation(() => new Promise(() => {}));
    await renderPage();
    expect(container.querySelector('h1')?.textContent).toBe(statistik.title);
    const titles = [...container.querySelectorAll('section h2')].map((h) => h.textContent);
    expect(titles).toEqual([statistik.visitors.title, statistik.machineReaders.title, statistik.sharedLinks.title]);
    // Loading: the sentence and a reserved strip height, nothing else.
    for (const t of Object.keys(OK) as StatsTile[]) {
      expect(tile(t).textContent).toContain(statistik.loading);
      expect(tile(t).getAttribute('aria-busy')).toBe('true');
    }
  });

  for (const broken of Object.keys(OK) as StatsTile[]) {
    it(`a failing ${broken} read takes only its own tile down`, async () => {
      serve({
        [broken]: () => {
          throw new TypeError('Failed to fetch');
        },
      });
      await renderPage();
      for (const t of Object.keys(OK) as StatsTile[]) {
        expect(failed(t), t).toBe(t === broken);
        expect(strip(t) === null, t).toBe(t === broken);
      }
    });
  }

  it('a foreign body (an HTML error page read as text) is „nicht verfügbar", not a crash', async () => {
    serve({ 'machine-readers': () => '<!doctype html><title>502</title>' });
    await renderPage();
    expect(failed('machine-readers')).toBe(true);
    expect(failed('visitors')).toBe(false);
  });

  it('every tile not configured: three sentences, the visitors with the public dashboard', async () => {
    serve({
      visitors: () => ({ status: 'not_configured', points: [] }),
      'machine-readers': () => ({ status: 'not_configured', points: [] }),
      'shared-links': () => ({ status: 'not_configured', days: [] }),
    });
    await renderPage();
    for (const t of Object.keys(OK) as StatsTile[]) expect(failed(t), t).toBe(true);
    const link = tile('visitors').querySelector<HTMLAnchorElement>(`a[href="${statistik.dashboardUrl}"]`);
    expect(link?.textContent).toBe(statistik.visitors.unavailableLink);
  });

  it('gives each strip ONE accessible name and no focusable bar', async () => {
    serve({});
    await renderPage();
    for (const t of Object.keys(OK) as StatsTile[]) {
      const s = strip(t)!;
      expect(s.getAttribute('role')).toBe('img');
      expect(s.getAttribute('aria-label')).toMatch(/Tagesstreifen .* bis 20\. Dezember 2026/);
      expect(s.querySelectorAll('[tabindex], button, a')).toHaveLength(0);
      expect(s.querySelectorAll('[data-mark]')).toHaveLength(28);
    }
    // The visitors' days before ENGAGED_SINCE are dotted floors, said in the name.
    expect(strip('visitors')!.querySelectorAll('[data-mark="not-counted"]')).toHaveLength(17);
    expect(strip('visitors')!.getAttribute('aria-label')).toContain('17 Tage nicht gezählt');
  });

  it('puts every day into the Tageswerte table, the last day the answer\'s, none called „heute"', async () => {
    serve({});
    await renderPage();
    const details = tile('visitors').querySelector('details')!;
    expect(details.querySelector('summary')?.textContent).toBe(statistik.daily.summary);
    const rows = details.querySelectorAll('tbody tr');
    expect(rows).toHaveLength(28);
    expect(rows[0].textContent).toContain(statistik.daily.notCounted);
    expect(rows[27].textContent).toContain('20.12.');
    // A kept answer can be yesterday's window after midnight — no row claims today.
    expect(details.textContent).not.toContain('heute');
    expect(details.querySelector('caption')?.textContent).toContain('Europe/Zurich');
    expect(tile('shared-links').querySelector('caption')?.textContent).toBe(statistik.daily.daysUtc);
  });

  it('names the numbers as the plan words them, in German notation', async () => {
    serve({ 'machine-readers': () => ({ ...machineAnswer(), totals: { for_person: 1200, index_training: 0, search: 0, unverified: 0 } }) });
    await renderPage();
    expect(tile('visitors').textContent).toContain(
      `${statistik.visitors.headline} · Summe der letzten 28 Tage, an 11 von 28 Tagen gezählt · 33`,
    );
    expect(tile('visitors').textContent).toContain(`${statistik.visitors.allLine}110`);
    expect(tile('machine-readers').textContent).toContain('· 1.200');
    expect(tile('shared-links').textContent).toContain(`${statistik.sharedLinks.headline} · Summe der letzten 28 Tage · 5`);
    expect(tile('shared-links').textContent).toContain('Telegram 3 · Mastodon 2');
    expect(tile('shared-links').textContent).toContain('Federprobe 5 (7 ohne Bestätigung)');
    expect(tile('shared-links').textContent).toContain(`${statistik.sharedLinks.unverifiedLine}7`);
  });

  it('says „noch nichts" with floors when the windows are empty', async () => {
    serve({ 'machine-readers': () => machineAnswer({ empty: true }), 'shared-links': () => sharedAnswer({ empty: true }) });
    await renderPage();
    expect(tile('machine-readers').textContent).toContain(statistik.machineReaders.empty);
    expect(tile('shared-links').textContent).toContain(statistik.sharedLinks.empty);
    expect(strip('shared-links')!.querySelectorAll('[data-mark="floor"]')).toHaveLength(28);
  });

  it('keeps the verified sum as the machine headline and the unverified as a claim beside it', async () => {
    serve({ 'machine-readers': () => machineAnswer({ noVerdict: true }) });
    await renderPage();
    const text = tile('machine-readers').textContent!;
    expect(text).toContain(`${statistik.machineReaders.headline} · Summe der letzten 28 Tage · 0`);
    expect(text).toContain(`${statistik.machineReaders.unverifiedLine}112`);
    expect(strip('machine-readers')!.querySelectorAll('[data-mark="floor"]')).toHaveLength(28);
  });

  it('a window without one counted day says „nicht gezählt" instead of both sums', async () => {
    serve({
      visitors: () => ({
        ...visitorsAnswer(),
        points: visitorsAnswer().points.map((p) => ({ ...p, engaged: null })),
        totals: { engaged: 0, visitors: 0, counted_days: 0 },
      }),
    });
    await renderPage();
    const text = tile('visitors').textContent!;
    expect(text).toContain(`${statistik.visitors.headline} · Summe der letzten 28 Tage · ${statistik.visitors.notCounted}`);
    expect(text).not.toContain(statistik.visitors.allLine);
  });

  it('a fully counted window carries no „an N von 28 Tagen"', async () => {
    serve({
      visitors: () => ({
        ...visitorsAnswer(),
        points: visitorsAnswer().points.map((p) => ({ ...p, engaged: 3 })),
        totals: { engaged: 84, visitors: 280, counted_days: 28 },
      }),
    });
    await renderPage();
    expect(tile('visitors').textContent).toContain(`${statistik.visitors.headline} · Summe der letzten 28 Tage · 84`);
  });
  it('links the tiles to the Impressum paragraphs that say how they count', async () => {
    serve({});
    await renderPage();
    expect(tile('visitors').querySelector('a[href="/impressum#zaehlung"]')).not.toBeNull();
    expect(tile('shared-links').querySelector('a[href="/impressum#geteilte-links"]')).not.toBeNull();
    expect(tile('machine-readers').querySelector('a[href="/impressum#geteilte-links"]')).not.toBeNull();
  });
});
