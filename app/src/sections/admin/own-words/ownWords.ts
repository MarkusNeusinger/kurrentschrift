// What the start page knows about one written word, and how the words are
// ordered, grouped and narrowed.
//
// Two reads make one list: the strip listing says where a word's picture is,
// the hand-wide path read says what has been done to it. Pure, so the one claim
// the page makes — what is missing, what the machine proposed, what the author
// drew — is a table in a test and not a look at a screen.

import type { EigenhandPfadBox, EigenhandPfadFassung, EigenhandPfadGrund, EigenhandStrip } from '@/lib/api';
import { isHeldStrip } from '@/sections/admin/eigenhand/heldStrips';
import { EIGENHAND_PARAMS, readStripBoxSpecimen, stripBoxSpecimen } from '@/sections/admin/shell/focus';

/** How far one step of a word is: nobody did it, the machine proposed
 * something, or the author did it himself. */
export type StepState = 'missing' | 'machine' | 'hand';

export type WordRect = readonly [number, number, number, number];

export type OwnWord = {
  /** `S0041/F02#2` — also the word's address in a link and in the Korb. */
  key: string;
  strip: string;
  fassung: string;
  sheet: string;
  rowIndex: number;
  boxIndex: number;
  word: string;
  /** Where the word sits in its strip's picture, or null for a sheet printed
   * before the boxes had a stored place. The whole strip is shown then. */
  rect: WordRect | null;
  stripWidth: number;
  stripHeight: number;
  /** The word's test is still open: its picture shows, its state does not. */
  held: boolean;
  path: StepState;
  letters: StepState;
  /** The day the stored path was made, `2027-01-02`. */
  pathDate: string | null;
  /** Why the machine left no path, where it said so. */
  skipped: EigenhandPfadGrund | null;
  /** The letters the Tafel lacks, for a word skipped because of them. */
  missingLetters: string[];
  /** Joined runs the script writes this word in — the editor's target. */
  absetzerSoll: number;
};

const wordRect = (rect: number[] | null | undefined): WordRect | null =>
  rect && rect.length === 4 && rect[2] > rect[0] && rect[3] > rect[1]
    ? [rect[0], rect[1], rect[2], rect[3]]
    : null;

/** A skip is an entry too, and it says there is no path. */
const hasPath = (box: EigenhandPfadBox): boolean => box.verfahren !== null && box.status !== 'skipped';

export function pathState(box: EigenhandPfadBox | undefined): StepState {
  if (!box || !hasPath(box)) return 'missing';
  return box.verfahren === 'authored' ? 'hand' : 'machine';
}

/** The letter boundaries are stored ON the path, so without one there are none.
 * A single corrected boundary counts as „von Hand": the server keeps those
 * through every later run and re-derives only the rest. */
export function lettersState(box: EigenhandPfadBox | undefined): StepState {
  if (!box || !hasPath(box)) return 'missing';
  if ((box.letter_spans_authored_n ?? 0) > 0) return 'hand';
  return (box.letter_spans_n ?? 0) > 0 ? 'machine' : 'missing';
}

/** Every stored word of a hand, in the order it was written: sheet, row, box —
 * and a row written again after the one it repeats. */
export function buildOwnWords(
  hand: string,
  strips: readonly EigenhandStrip[],
  fassungen: readonly EigenhandPfadFassung[],
): OwnWord[] {
  const boxes = new Map<string, EigenhandPfadBox>();
  for (const fassung of fassungen) {
    for (const box of fassung.kaesten) {
      boxes.set(stripBoxSpecimen(fassung.strip, fassung.fassung, box.box_index), box);
    }
  }
  return strips
    .flatMap((strip) =>
      strip.boxes.map((place): OwnWord => {
        const key = stripBoxSpecimen(strip.strip, strip.fassung, place.index);
        const box = boxes.get(key);
        const skipped = box?.status === 'skipped' ? box.grund : null;
        return {
          key,
          strip: strip.strip,
          fassung: strip.fassung,
          sheet: strip.sheet,
          rowIndex: strip.row_index,
          boxIndex: place.index,
          word: place.word,
          rect: wordRect(place.rect_px),
          stripWidth: strip.width_px,
          stripHeight: strip.height_px,
          held: isHeldStrip(hand, strip.strip),
          path: pathState(box),
          letters: lettersState(box),
          pathDate: box && hasPath(box) ? box.erzeugt_am : null,
          skipped,
          missingLetters: skipped === 'unauthored' ? (box?.detail ?? '').split(/\s+/).filter(Boolean) : [],
          absetzerSoll: box?.absetzer_soll ?? 0,
        };
      }),
    )
    .sort(
      (a, b) =>
        a.sheet.localeCompare(b.sheet) ||
        a.rowIndex - b.rowIndex ||
        a.fassung.localeCompare(b.fassung) ||
        a.boxIndex - b.boxIndex,
    );
}

/** Whether the author can draw this word's path: not while its test is open,
 * and not where there is no place to draw it in or no letter to draw it by. */
export const canTrace = (word: OwnWord): boolean =>
  !word.held && word.rect !== null && word.skipped !== 'no_geometry' && word.skipped !== 'unauthored';

/** The part of the strip's picture that shows this word, as `x y width height`
 * — the whole strip where the word has no stored place. */
export function windowOf(word: OwnWord): [number, number, number, number] {
  const [x0, y0, x1, y1] = word.rect ?? [0, 0, word.stripWidth, word.stripHeight];
  return [x0, y0, x1 - x0, y1 - y0];
}

// From this width to height on a word takes two columns of the page: in one it
// would be scaled down to a line a few pixels tall.
const WIDE_ASPECT = 3.6;

/** How many columns the word's tile is wide. */
export function tileColumns(word: OwnWord): 1 | 2 {
  const [, , width, height] = windowOf(word);
  return width / height > WIDE_ASPECT ? 2 : 1;
}

// --- narrowing -------------------------------------------------------------

/** One at a time, in URL words; the first is the default and stays out of the
 * link. They split the words, so their numbers add up to the first. */
export const WORD_FILTERS = ['alle', 'ohne-weg', 'vorschlag', 'von-hand', 'test'] as const;
export type WordFilter = (typeof WORD_FILTERS)[number];

const PATH_OF_FILTER: Partial<Record<WordFilter, StepState>> = {
  'ohne-weg': 'missing',
  vorschlag: 'machine',
  'von-hand': 'hand',
};

export function matchesFilter(word: OwnWord, filter: WordFilter): boolean {
  if (filter === 'alle') return true;
  if (filter === 'test') return word.held;
  return !word.held && word.path === PATH_OF_FILTER[filter];
}

export const filterCounts = (words: readonly OwnWord[]): Record<WordFilter, number> =>
  Object.fromEntries(
    WORD_FILTERS.map((filter) => [filter, words.filter((word) => matchesFilter(word, filter)).length]),
  ) as Record<WordFilter, number>;

// --- grouping --------------------------------------------------------------

/** `bogen`: as written. `wort`: every copy of one word beside the others. */
export const GROUPINGS = ['bogen', 'wort'] as const;
export type Grouping = (typeof GROUPINGS)[number];

export type WordGroup = {
  key: string;
  /** The sheet or the word this group is about; null for the words written
   * only once, which share one group at the end. */
  subject: string | null;
  /** What the filter left of it … */
  words: OwnWord[];
  /** … out of how many. */
  total: number;
};

const grouped = (words: readonly OwnWord[], keyOf: (word: OwnWord) => string): Map<string, OwnWord[]> => {
  const groups = new Map<string, OwnWord[]>();
  for (const word of words) {
    const key = keyOf(word);
    const group = groups.get(key);
    if (group) group.push(word);
    else groups.set(key, [word]);
  }
  return groups;
};

const byWord = (a: string, b: string): number => a.localeCompare(b, 'de');

/**
 * The groups on screen, without the ones the filter emptied.
 *
 * Which group a word is in comes from ALL words, never from the filtered ones:
 * a word written three times stays „dreimal geschrieben" while the filter shows
 * one copy of it.
 *
 * By word, only repeated ones get a group of their own. A heading over every
 * single tile would bury the few the arrangement is for.
 */
export function groupWords(words: readonly OwnWord[], grouping: Grouping, filter: WordFilter): WordGroup[] {
  const shown = (members: OwnWord[]): OwnWord[] => members.filter((word) => matchesFilter(word, filter));
  const group = (key: string, subject: string | null, members: OwnWord[]): WordGroup => ({
    key,
    subject,
    words: shown(members),
    total: members.length,
  });

  let groups: WordGroup[];
  if (grouping === 'bogen') {
    groups = [...grouped(words, (word) => word.sheet)].map(([sheet, members]) => group(sheet, sheet, members));
  } else {
    const copies = [...grouped(words, (word) => word.word)].sort(([a], [b]) => byWord(a, b));
    const repeated = copies.filter(([, members]) => members.length > 1);
    const single = copies.filter(([, members]) => members.length === 1).flatMap(([, members]) => members);
    groups = [
      ...repeated.map(([word, members]) => group(`wort:${word}`, word, members)),
      ...(single.length > 0 ? [group('einmal', null, single)] : []),
    ];
  }
  return groups.filter((one) => one.words.length > 0);
}

/** `B0001` → 1; null for an id of another shape, which is then shown as it is. */
export function sheetNumber(sheet: string): number | null {
  const match = /^B0*(\d+)$/.exec(sheet);
  return match ? Number(match[1]) : null;
}

/** `2027-01-02` → `2.1.2027`; anything else stays as it came. */
export function germanDate(iso: string): string {
  const match = /^(\d{4})-(\d{2})-(\d{2})/.exec(iso);
  return match ? `${Number(match[3])}.${Number(match[2])}.${match[1]}` : iso;
}

// --- the page's own state in the URL ---------------------------------------

export const OWN_WORDS_PARAMS = { filter: 'filter', grouping: 'gruppe' } as const;

const oneOf = <T extends string>(value: string | null, options: readonly T[]): T =>
  options.find((option) => option === value) ?? options[0];

export const readFilter = (params: URLSearchParams): WordFilter =>
  oneOf(params.get(OWN_WORDS_PARAMS.filter), WORD_FILTERS);

export const readGrouping = (params: URLSearchParams): Grouping =>
  oneOf(params.get(OWN_WORDS_PARAMS.grouping), GROUPINGS);

/** `params` with one of the two changed; a default leaves the address. */
export function withOwnWordsParam(
  params: URLSearchParams,
  key: keyof typeof OWN_WORDS_PARAMS,
  value: WordFilter | Grouping,
): URLSearchParams {
  const next = new URLSearchParams(params);
  const isDefault = value === WORD_FILTERS[0] || value === GROUPINGS[0];
  if (isDefault) next.delete(OWN_WORDS_PARAMS[key]);
  else next.set(OWN_WORDS_PARAMS[key], value);
  return next;
}

/** The page's own address: `params` without the word that is open on it. */
export function withoutWord(params: URLSearchParams): URLSearchParams {
  const next = new URLSearchParams(params);
  for (const key of [EIGENHAND_PARAMS.strip, EIGENHAND_PARAMS.fassung, EIGENHAND_PARAMS.box]) next.delete(key);
  return next;
}

/** `params` with this word open. A key that is no address opens none. */
export function withWord(params: URLSearchParams, key: string): URLSearchParams {
  const next = withoutWord(params);
  const address = readStripBoxSpecimen(key);
  if (!address) return next;
  next.set(EIGENHAND_PARAMS.strip, address.strip);
  next.set(EIGENHAND_PARAMS.fassung, address.fassung);
  next.set(EIGENHAND_PARAMS.box, String(address.box));
  return next;
}
