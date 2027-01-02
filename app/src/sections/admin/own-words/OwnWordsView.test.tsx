// @vitest-environment jsdom
//
// The start page as the author uses it: the words with their signs, the filter,
// the two arrangements, one word opened, walked through and closed again, and
// the editor opened on the right word. Plus the page's answers while it has no
// words to show, because an empty page would read as „you have written nothing".

import { act } from 'react';
import { createRoot } from 'react-dom/client';
import type { Root } from 'react-dom/client';
import { createMemoryRouter, RouterProvider } from 'react-router-dom';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';

import { AdminCtx, type AdminState } from '@/context/adminState';
import type { EigenhandPfadBox, EigenhandPfadFassung, EigenhandStrip, SourceOut } from '@/lib/api/types';
import { KorbCtx, type KorbState } from '@/sections/admin/shell/korbState';
import { SubjectNavProvider } from '@/sections/admin/shell/SubjectNavContext';

import { OwnWordsView } from './OwnWordsView';

const listStrips = vi.fn();
const readBoxes = vi.fn();
const editor = vi.fn();

vi.mock('@/lib/api', async (importOriginal) => ({
  ...(await importOriginal<typeof import('@/lib/api')>()),
  getEigenhandStrips: (...args: unknown[]) => listStrips(...args),
  getEigenhandPfadBoxes: (...args: unknown[]) => readBoxes(...args),
  fetchEigenhandStrip: async () => new Blob(['png']),
  getEigenhandPfade: async () => ({ hand: '', strip: '', fassung: '', format: 2, pfade: [], boxes: [] }),
}));

// The editor has its own suite; here it only matters what it is opened with.
vi.mock('@/sections/admin/eigenhand/StripTraceEditor', () => ({
  StripTraceEditor: (props: { startKey: string; targets: { key: string }[]; onSaved: (key: string) => void }) => {
    editor(props);
    return (
      <button type="button" onClick={() => props.onSaved(props.startKey)}>
        im Editor speichern
      </button>
    );
  },
}));

const HAND = 'wegwerf-suetterlin';

const box = (index: number, word: string, over: Partial<EigenhandPfadBox> = {}): EigenhandPfadBox => ({
  box_index: index,
  word,
  absetzer_soll: 1,
  status: 'ok',
  grund: null,
  detail: null,
  verfahren: 'tintenpfad',
  erzeugt_am: '2026-09-19',
  flecken_n: 0,
  letter_spans_n: 3,
  letter_spans_authored_n: 0,
  stale: false,
  offen: false,
  tintentreue: {
    stufe: 'folgt',
    grund: 'Deckung',
    gemessen: true,
    sensor: null,
    sensoren: [],
    format: 2,
    schwellen_stand: '2026-09-20',
    vorlaeufig: true,
  },
  ...over,
});

const fassung = (strip: string, kaesten: EigenhandPfadBox[]): EigenhandPfadFassung => ({
  strip,
  fassung: 'F01',
  sheet: 'B0001',
  row_index: 0,
  format: 2,
  gefolgt: true,
  zaehler: { kaesten: kaesten.length, gemessen: 0, folgt: 0, von_hand: 0 },
  kaesten,
});

const strip = (id: string, row: number, words: string[], sheet = 'B0001'): EigenhandStrip => ({
  strip: id,
  fassung: 'F01',
  sheet,
  row_index: row,
  width_px: 1000,
  height_px: 300,
  dpi: 300,
  crop_origin_mm: [0, 0],
  sha256: '',
  bytes: 1,
  words,
  boxes: words.map((word, index) => ({ index, word, items: [], rect_px: [index * 400, 0, index * 400 + 380, 300] })),
});

const STRIPS = [strip('S0001', 0, ['Garten', 'alt']), strip('S0002', 0, ['Garten'], 'B0002')];
const BOXES = [fassung('S0001', [box(0, 'Garten'), box(1, 'alt', { verfahren: 'authored' })])];

const fileMark = vi.fn();
const korb = { openCount: 0, items: [], fileMark, openKorb: () => {} } satisfies KorbState;

const OWN_VORLAGE = { id: 'suetterlin-1922', style_id: 'suetterlin' } as SourceOut;

const admin = (over: Partial<AdminState> = {}): AdminState =>
  ({
    sourceId: OWN_VORLAGE.id,
    ownVorlage: OWN_VORLAGE,
    switchSource: () => {},
    source: null,
    loadError: null,
    waking: false,
    handChoices: [],
    ownHandId: HAND,
    ownHandChoices: [HAND],
    setHand: () => {},
    handsLoaded: true,
    handsError: null,
    ...over,
  }) as unknown as AdminState;

let container: HTMLDivElement;
let root: Root;
let router: ReturnType<typeof createMemoryRouter>;

beforeEach(() => {
  (globalThis as { IS_REACT_ACT_ENVIRONMENT?: boolean }).IS_REACT_ACT_ENVIRONMENT = true;
  listStrips.mockResolvedValue({ hand: HAND, strips: STRIPS });
  readBoxes.mockResolvedValue({ hand: HAND, fassungen: BOXES });
  globalThis.URL.createObjectURL = vi.fn(() => 'blob:strip');
  globalThis.URL.revokeObjectURL = vi.fn();
  container = document.createElement('div');
  document.body.appendChild(container);
  root = createRoot(container);
});

afterEach(() => {
  act(() => root.unmount());
  container.remove();
  vi.clearAllMocks();
});

async function render(path = '/admin', state: Partial<AdminState> = {}): Promise<void> {
  router = createMemoryRouter(
    [
      {
        path: '/admin',
        element: (
          <SubjectNavProvider>
            <AdminCtx.Provider value={admin(state)}>
              <KorbCtx.Provider value={korb}>
                <OwnWordsView />
              </KorbCtx.Provider>
            </AdminCtx.Provider>
          </SubjectNavProvider>
        ),
      },
    ],
    { initialEntries: [path] },
  );
  await act(async () => {
    root.render(<RouterProvider router={router} />);
  });
}

const text = (): string => document.body.textContent ?? '';
const dialog = (): HTMLElement | null => document.body.querySelector('[role="dialog"]');
const tiles = (): string[] =>
  [...container.querySelectorAll('[data-roving-row] button')].map((tile) => tile.getAttribute('aria-label') ?? '');
const headings = (): string[] => [...container.querySelectorAll('h2')].map((h) => h.textContent ?? '');
const search = (): string => router.state.location.search;

// A filter chip is MUI's `<div role="button">`, everything else a real button.
const buttons = (): HTMLButtonElement[] => [
  ...document.body.querySelectorAll<HTMLButtonElement>('button, [role="button"]'),
];
const button = (name: string): HTMLButtonElement => {
  const found = buttons().find((b) => (b.getAttribute('aria-label') ?? b.textContent ?? '').trim().startsWith(name));
  if (!found) throw new Error(`no button „${name}"`);
  return found;
};
const click = (name: string): Promise<void> => act(async () => button(name).click());

describe('the written words on the start page', () => {
  it('shows every word with its state, in the order it was written', async () => {
    await render();
    expect(container.querySelector('h1')?.textContent).toBe('Wörter');
    expect(headings()).toEqual(['Bogen 1', 'Bogen 2']);
    expect(tiles()).toEqual([
      'Garten, Bogen 1. Weg: Vorschlag der Maschine. Buchstaben: Vorschlag der Maschine.',
      'alt, Bogen 1. Weg: von Hand. Buchstaben: Vorschlag der Maschine.',
      'Garten, Bogen 2. Weg: fehlt noch. Buchstaben: fehlt noch.',
    ]);
  });

  it('needs no Vorlage', async () => {
    await render('/admin', { source: null, loadError: '503' });
    expect(tiles()).toHaveLength(3);
  });

  it('puts the copies of one word together, and back', async () => {
    await render();
    await click('Nach Wort');
    expect(headings()).toEqual(['Garten', 'Einmal geschrieben']);
    expect(tiles().slice(0, 2).every((label) => label.startsWith('Garten'))).toBe(true);
    expect(text()).toContain('2-mal geschrieben');
    expect(search()).toBe('?gruppe=wort');
    await click('Nach Bogen');
    expect(headings()).toEqual(['Bogen 1', 'Bogen 2']);
    expect(search()).toBe('');
  });

  it('narrows to what is missing', async () => {
    await render();
    await click('Ohne Weg');
    expect(tiles()).toHaveLength(1);
    expect(search()).toBe('?filter=ohne-weg');
    // No word waits for a test here, so the chip for it stays away.
    expect(buttons().some((b) => b.textContent?.includes('Test'))).toBe(false);
  });

  it('leads out of a filter that fits no word', async () => {
    await render('/admin?filter=test');
    expect(text()).toContain('Kein Wort passt');
    await click('Alle zeigen');
    expect(tiles()).toHaveLength(3);
  });
});

describe('one word', () => {
  it('opens, walks in the order on screen and closes', async () => {
    await render();
    await click('Garten, Bogen 1');
    expect(search()).toBe('?strip=S0001&fassung=F01&box=0');
    expect(dialog()?.textContent).toContain('1 von 3');
    expect(dialog()?.textContent).toContain('Vorschlag der Maschine vom 19.9.2026');
    expect(button('Voriges Wort').disabled).toBe(true);
    await click('Nächstes Wort');
    expect(dialog()?.textContent).toContain('von dir gespeichert am 19.9.2026');
    // Walking is no step of its own: one close leads back to the page.
    await click('Schließen');
    expect(search()).toBe('');
    expect(router.state.historyAction).toBe('POP');
  });

  it('steps with the shortcut of the admin, and only with that one', async () => {
    await render('/admin?strip=S0001&fassung=F01&box=0');
    const press = (init: KeyboardEventInit): Promise<void> =>
      act(async () => {
        dialog()?.dispatchEvent(new KeyboardEvent('keydown', { bubbles: true, cancelable: true, ...init }));
      });
    await press({ key: 'ArrowRight', altKey: true, shiftKey: true });
    expect(search()).toBe('?strip=S0001&fassung=F01&box=1');
    // Alt+← alone is the browser's way back.
    await press({ key: 'ArrowLeft', altKey: true });
    expect(search()).toBe('?strip=S0001&fassung=F01&box=1');
    await press({ key: 'ArrowLeft', altKey: true, shiftKey: true });
    expect(search()).toBe('?strip=S0001&fassung=F01&box=0');
  });

  it('opens from a link and leaves the page standing when closed', async () => {
    await render('/admin?strip=S0002&fassung=F01&box=0&h=wegwerf-suetterlin');
    expect(dialog()?.textContent).toContain('Garten');
    expect(dialog()?.textContent).toContain('fehlt noch');
    await click('Schließen');
    expect(search()).toBe('');
    expect(tiles()).toHaveLength(3);
  });

  it('takes the hand of its word from the link, and shows nothing of another one', async () => {
    const setHand = vi.fn();
    await render('/admin?strip=S0002&fassung=F01&box=0&h=zweit-suetterlin', {
      setHand,
      ownHandChoices: [HAND, 'zweit-suetterlin'],
    });
    expect(setHand).toHaveBeenCalledExactlyOnceWith('zweit-suetterlin');
    // Out of the address once taken, or the picker could never leave it again.
    expect(search()).toBe('?strip=S0002&fassung=F01&box=0');
  });

  it('keeps walking in the order it was opened in while the filter loses its words', async () => {
    const proposals = (first: Partial<EigenhandPfadBox> = {}): EigenhandPfadFassung[] => [
      fassung('S0001', [box(0, 'Garten', first), box(1, 'alt')]),
      fassung('S0002', [box(0, 'Garten')]),
    ];
    readBoxes.mockResolvedValue({ hand: HAND, fassungen: proposals() });
    await render('/admin?filter=vorschlag');
    await click('Garten, Bogen 1');
    await click('Von Hand nachfahren');
    // Saving makes it „von Hand", so the live list has two words left.
    readBoxes.mockResolvedValue({ hand: HAND, fassungen: proposals({ verfahren: 'authored' }) });
    await click('im Editor speichern');
    expect(tiles()).toHaveLength(2);
    expect(dialog()?.textContent).toContain('1 von 3');
    await click('Nächstes Wort');
    expect(search()).toBe('?filter=vorschlag&strip=S0001&fassung=F01&box=1');
  });

  it('says so when the linked word is gone', async () => {
    await render('/admin?strip=S0099&fassung=F01&box=0');
    expect(dialog()).toBeNull();
    expect(text()).toContain('Das verlinkte Wort liegt bei dieser Hand nicht mehr.');
    await click('Schließen');
    expect(search()).toBe('');
    expect(text()).not.toContain('Das verlinkte Wort');
  });

  it('leads to the other copies of the same word', async () => {
    await render('/admin?strip=S0001&fassung=F01&box=0');
    await click('Garten auf Bogen 2 öffnen');
    expect(search()).toBe('?strip=S0002&fassung=F01&box=0');
  });

  it('opens the editor on this word alone', async () => {
    await render('/admin?strip=S0001&fassung=F01&box=1');
    await click('Weg ändern');
    const props = editor.mock.lastCall?.[0];
    expect(props.startKey).toBe('S0001/F01#1');
    // No queue: „weiter" would walk past the sentence each word's dialog says
    // about what a saved path replaces.
    expect(props.targets.map((target: { key: string }) => target.key)).toEqual(['S0001/F01#1']);
    // A save changes what the signs say, so they are read again.
    expect(readBoxes).toHaveBeenCalledTimes(1);
    await click('im Editor speichern');
    expect(readBoxes).toHaveBeenCalledTimes(2);
  });

  it('files a task on exactly this copy, in the basket of its own script', async () => {
    await render('/admin?strip=S0002&fassung=F01&box=0', { sourceId: 'loth-1866' });
    await click('Auftrag notieren');
    expect(fileMark).toHaveBeenCalledWith(
      {
        target: { kind: 'word', word: 'Garten' },
        specimen: { kind: 'strip', id: 'S0002/F01#0', word: 'Garten' },
      },
      OWN_VORLAGE,
    );
  });

  it('files nothing while it is unknown where the task belongs', async () => {
    await render('/admin?strip=S0002&fassung=F01&box=0', { ownVorlage: null });
    expect(button('Auftrag notieren').disabled).toBe(true);
  });

  it('leads to a missing letter in the Vorlage of its own script', async () => {
    const skipped = { status: 'skipped', grund: 'unauthored', detail: 'y longs' } as const;
    readBoxes.mockResolvedValue({ hand: HAND, fassungen: [fassung('S0001', [box(0, 'Garten', skipped)])] });
    const switchSource = vi.fn();
    await render('/admin?strip=S0001&fassung=F01&box=0', { sourceId: 'loth-1866', switchSource });
    const link = [...document.body.querySelectorAll('a')].find((a) => a.textContent === 'y einrichten');
    expect(link?.getAttribute('href')).toBe(`/admin/buchstaben?g=y&h=${HAND}`);
    expect(text()).toContain('ſ einrichten');
    await act(async () => link?.click());
    // The Kurrent plate was open; the letter is missing in the Sütterlin one.
    expect(switchSource).toHaveBeenCalledWith(OWN_VORLAGE.id);
  });

  it('leaves the open Vorlage alone where it is the right one', async () => {
    const skipped = { status: 'skipped', grund: 'unauthored', detail: 'y' } as const;
    readBoxes.mockResolvedValue({ hand: HAND, fassungen: [fassung('S0001', [box(0, 'Garten', skipped)])] });
    const switchSource = vi.fn();
    await render('/admin?strip=S0001&fassung=F01&box=0', { switchSource });
    await act(async () =>
      [...document.body.querySelectorAll('a')].find((a) => a.textContent === 'y einrichten')?.click(),
    );
    expect(switchSource).not.toHaveBeenCalled();
  });
});

describe('a page without words', () => {
  it('points at the Bögen where there are no pictures, and claims nothing about scans', async () => {
    listStrips.mockResolvedValue({ hand: HAND, strips: [] });
    readBoxes.mockResolvedValue({ hand: HAND, fassungen: [] });
    await render();
    expect(text()).toContain('Hier liegen noch keine Bilder deiner Wörter.');
    expect(container.querySelector('a[href="/admin/eigenhand"]')).not.toBeNull();
  });

  it('says that the read failed instead of showing nothing', async () => {
    listStrips.mockRejectedValue(new Error('503'));
    await render();
    expect(text()).toContain('Die Wörter konnten nicht geladen werden.');
    expect(container.querySelector('h1')?.textContent).toBe('Wörter');
  });

  it('waits for a pick where there are several hands', async () => {
    await render('/admin', { ownHandId: null, ownHandChoices: ['a-kurrent', HAND], loadError: '503' });
    expect(listStrips).not.toHaveBeenCalled();
    expect(container.querySelector('[role="combobox"]')).not.toBeNull();
  });
});
