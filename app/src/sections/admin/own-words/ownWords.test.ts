import { describe, expect, it } from 'vitest';

import type { EigenhandPfadBox, EigenhandPfadFassung, EigenhandStrip } from '@/lib/api';
import { withoutHeldState } from '@/sections/admin/eigenhand/heldStrips';

import {
  WORD_FILTERS,
  buildOwnWords,
  canTrace,
  filterCounts,
  germanDate,
  groupWords,
  lettersState,
  pathState,
  readFilter,
  readGrouping,
  sheetNumber,
  windowOf,
  withOwnWordsParam,
  withWord,
  withoutWord,
  type OwnWord,
} from './ownWords';
import { pathSentence, sheetName, tileLabel } from './wordTexts';

const HAND = 'wegwerf-suetterlin';

const box = (index: number, over: Partial<EigenhandPfadBox> = {}): EigenhandPfadBox => ({
  box_index: index,
  word: 'Wort',
  absetzer_soll: 2,
  status: 'ok',
  grund: null,
  detail: null,
  verfahren: 'tintenpfad',
  erzeugt_am: '2026-09-19',
  flecken_n: 0,
  letter_spans_n: 4,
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

const NOTHING: Partial<EigenhandPfadBox> = {
  status: null,
  verfahren: null,
  erzeugt_am: null,
  letter_spans_n: 0,
  offen: true,
};

const fassung = (strip: string, name: string, kaesten: EigenhandPfadBox[]): EigenhandPfadFassung => ({
  strip,
  fassung: name,
  sheet: 'B0001',
  row_index: 0,
  format: 2,
  gefolgt: true,
  zaehler: { kaesten: kaesten.length, gemessen: 0, folgt: 0, von_hand: 0 },
  kaesten,
});

const strip = (
  id: string,
  words: string[],
  over: Partial<EigenhandStrip> = {},
): EigenhandStrip => ({
  strip: id,
  fassung: 'F01',
  sheet: 'B0001',
  row_index: 0,
  width_px: 1000,
  height_px: 300,
  dpi: 300,
  crop_origin_mm: [0, 0],
  sha256: '',
  bytes: 1,
  words,
  boxes: words.map((word, index) => ({ index, word, items: [], rect_px: [index * 200, 0, index * 200 + 180, 300] })),
  ...over,
});

const keys = (words: readonly OwnWord[]): string[] => words.map((word) => word.key);

describe('what has been done to a word', () => {
  it('reads the path: nobody, the machine, the author', () => {
    expect(pathState(undefined)).toBe('missing');
    expect(pathState(box(0, NOTHING))).toBe('missing');
    expect(pathState(box(0))).toBe('machine');
    expect(pathState(box(0, { verfahren: 'authored' }))).toBe('hand');
  });

  it('counts a skip as missing: it is an entry, and it says there is no path', () => {
    expect(pathState(box(0, { status: 'skipped', grund: 'gave_up' }))).toBe('missing');
    expect(lettersState(box(0, { status: 'skipped', grund: 'gave_up' }))).toBe('missing');
  });

  it('reads the letters off the boundaries the path carries', () => {
    expect(lettersState(undefined)).toBe('missing');
    expect(lettersState(box(0, { letter_spans_n: 0 }))).toBe('missing');
    expect(lettersState(box(0))).toBe('machine');
    // One corrected boundary is the author's work, and no run takes it back.
    expect(lettersState(box(0, { letter_spans_authored_n: 1 }))).toBe('hand');
  });

  it('claims no letters where the server does not say', () => {
    const old = box(0);
    delete old.letter_spans_n;
    delete old.letter_spans_authored_n;
    expect(lettersState(old)).toBe('missing');
  });
});

describe('the list of written words', () => {
  it('stands in the order it was written: sheet, row, box, and a repeat behind its first', () => {
    const words = buildOwnWords(
      HAND,
      [
        strip('S0004', ['vier'], { sheet: 'B0002' }),
        strip('S0002', ['zwei'], { row_index: 1 }),
        strip('S0001', ['eins', 'auch eins'], { fassung: 'F02' }),
        strip('S0001', ['eins', 'auch eins']),
      ],
      [],
    );
    expect(keys(words)).toEqual(['S0001/F01#0', 'S0001/F01#1', 'S0001/F02#0', 'S0001/F02#1', 'S0002/F01#0', 'S0004/F01#0']);
  });

  it('takes the state from the same box of the same Fassung, never from its neighbour', () => {
    const words = buildOwnWords(
      HAND,
      [strip('S0001', ['eins', 'zwei']), strip('S0001', ['eins', 'zwei'], { fassung: 'F02' })],
      [fassung('S0001', 'F02', [box(1, { verfahren: 'authored' })])],
    );
    expect(words.map((word) => word.path)).toEqual(['missing', 'missing', 'missing', 'hand']);
  });

  it('shows the whole strip where a word has no stored place, and lets nobody draw there', () => {
    const [word] = buildOwnWords(
      HAND,
      [strip('S0001', ['eins'], { boxes: [{ index: 0, word: 'eins', items: [], rect_px: null }] })],
      [],
    );
    expect(windowOf(word)).toEqual([0, 0, 1000, 300]);
    expect(canTrace(word)).toBe(false);
  });

  it('names the letters the Vorlage lacks', () => {
    const [word] = buildOwnWords(
      HAND,
      [strip('S0001', ['Xylophon'])],
      [fassung('S0001', 'F01', [box(0, { status: 'skipped', grund: 'unauthored', detail: 'X  y' })])],
    );
    expect(word.missingLetters).toEqual(['X', 'y']);
    expect(canTrace(word)).toBe(false);
    expect(pathSentence(word)).toContain('Vorlage');
  });
});

describe('a word whose test is still open', () => {
  // The hand and a strip of the running test (`heldStrips.ts`).
  const hand = 'mn-suetterlin';
  const words = buildOwnWords(
    hand,
    [strip('S0182', ['Probe']), strip('S0001', ['frei'])],
    withoutHeldState(hand, [fassung('S0182', 'F01', [box(0)]), fassung('S0001', 'F01', [box(0)])]),
  );
  const held = words.find((word) => word.strip === 'S0182')!;

  it('shows no state, offers no drawing and says so', () => {
    expect(held).toMatchObject({ held: true, path: 'missing', letters: 'missing', pathDate: null });
    expect(canTrace(held)).toBe(false);
    expect(tileLabel(held)).toContain('Test steht noch aus');
    expect(tileLabel(held)).not.toContain('fehlt');
  });

  it('is counted as waiting for its test, not as missing a path', () => {
    expect(filterCounts(words)).toEqual({ alle: 2, 'ohne-weg': 0, vorschlag: 1, 'von-hand': 0, test: 1 });
  });
});

describe('narrowing and arranging', () => {
  const words = buildOwnWords(
    HAND,
    [
      strip('S0001', ['Garten', 'über']),
      strip('S0002', ['Garten', 'alt'], { row_index: 1 }),
      strip('S0003', ['Garten'], { sheet: 'B0002' }),
      strip('S0004', ['alt'], { sheet: 'B0002', row_index: 1 }),
    ],
    [
      fassung('S0001', 'F01', [box(0), box(1, { verfahren: 'authored' })]),
      fassung('S0002', 'F01', [box(0, { verfahren: 'authored' })]),
    ],
  );

  it('splits the words, so the filters add up to all of them', () => {
    const counts = filterCounts(words);
    expect(counts).toEqual({ alle: 6, 'ohne-weg': 3, vorschlag: 1, 'von-hand': 2, test: 0 });
    const parts = WORD_FILTERS.slice(1).reduce((sum, filter) => sum + counts[filter], 0);
    expect(parts).toBe(counts.alle);
  });

  it('by sheet keeps the written order and says how many the filter left', () => {
    const groups = groupWords(words, 'bogen', 'von-hand');
    expect(groups.map((group) => [group.subject, keys(group.words), group.total])).toEqual([
      ['B0001', ['S0001/F01#1', 'S0002/F01#0'], 4],
    ]);
  });

  it('by word puts every copy side by side, across strips and sheets', () => {
    const groups = groupWords(words, 'wort', 'alle');
    expect(groups.map((group) => [group.subject, keys(group.words)])).toEqual([
      ['alt', ['S0002/F01#1', 'S0004/F01#0']],
      ['Garten', ['S0001/F01#0', 'S0002/F01#0', 'S0003/F01#0']],
      // „über" was written once. One shared group at the end, not a heading
      // over a single tile.
      [null, ['S0001/F01#1']],
    ]);
  });

  it('keeps a repeated word repeated while the filter shows one copy of it', () => {
    const groups = groupWords(words, 'wort', 'vorschlag');
    expect(groups).toHaveLength(1);
    expect(groups[0]).toMatchObject({ subject: 'Garten', total: 3 });
    expect(groups[0].words).toHaveLength(1);
  });
});

describe('the page in its address', () => {
  it('reads what it wrote, and keeps a default out of the link', () => {
    const narrowed = withOwnWordsParam(new URLSearchParams('strip=S0001'), 'filter', 'ohne-weg');
    const arranged = withOwnWordsParam(narrowed, 'grouping', 'wort');
    expect(arranged.toString()).toBe('strip=S0001&filter=ohne-weg&gruppe=wort');
    expect(readFilter(arranged)).toBe('ohne-weg');
    expect(readGrouping(arranged)).toBe('wort');
    const reset = withOwnWordsParam(withOwnWordsParam(arranged, 'filter', 'alle'), 'grouping', 'bogen');
    expect(reset.toString()).toBe('strip=S0001');
  });

  it('opens and closes a word without touching the rest', () => {
    const open = withWord(new URLSearchParams('filter=ohne-weg'), 'S0001/F02#3');
    expect(open.toString()).toBe('filter=ohne-weg&strip=S0001&fassung=F02&box=3');
    expect(withWord(open, 'S0002/F01#0').toString()).toBe('filter=ohne-weg&strip=S0002&fassung=F01&box=0');
    expect(withoutWord(open).toString()).toBe('filter=ohne-weg');
    expect(withWord(open, 'quatsch').toString()).toBe('filter=ohne-weg');
  });

  it('falls back to everything on a word it does not know', () => {
    expect(readFilter(new URLSearchParams('filter=quatsch'))).toBe('alle');
    expect(readGrouping(new URLSearchParams('gruppe=quatsch'))).toBe('bogen');
  });
});

describe('the names on the page', () => {
  it('spells a sheet and a day the way they are said', () => {
    expect(sheetNumber('B0012')).toBe(12);
    expect(sheetNumber('probe')).toBeNull();
    expect(sheetName('B0012')).toBe('Bogen 12');
    expect(sheetName('probe')).toBe('probe');
    expect(germanDate('2027-01-02')).toBe('2.1.2027');
    expect(germanDate('2027-01-02T08:00:00Z')).toBe('2.1.2027');
    expect(germanDate('gestern')).toBe('gestern');
  });

  it('says both signs in words for a reader who sees neither', () => {
    const [word] = buildOwnWords(HAND, [strip('S0001', ['Garten'])], [fassung('S0001', 'F01', [box(0)])]);
    expect(tileLabel(word)).toBe(
      'Garten, Bogen 1. Weg: Vorschlag der Maschine. Buchstaben: Vorschlag der Maschine.',
    );
    expect(pathSentence(word)).toBe('Vorschlag der Maschine vom 19.9.2026');
  });
});
