// The day strip's marks and its one accessible name — pure, so both are
// pinned without a DOM (paper.test.ts holds the colours against the paper).
//
// One hue only: a tile draws ONE series (its main number), so no reader has
// to tell two colours apart, and the breakdowns stand as words and in the
// Tageswerte table (design-system §2 Strichart-Regel: colour is never the only
// channel). The bar is the accent as a FILL, which §2 allows; viridian clears
// the 3:1 of WCAG 1.4.11 on the tile's `paper.hi` and on the page's `paper.bg`.
// A day with nothing is a FLOOR so the strip never has a hole; a day that was
// not counted is the same floor DOTTED — the Strichart tells the two apart,
// and the table says it in words („nicht gezählt").

import { fmt } from '@/locales';
import { statistik } from '@/locales/de/statistik';
import { paper } from '@/styles/paper';

import { formatCount, formatDayLong, formatDayMonth } from './format';

export const STRIP = {
  bar: paper.viridian,
  floor: paper.sepia,
} as const;

/** The strip's drawn height in CSS px — also what a loading tile reserves. */
export const STRIP_HEIGHT = 72;
/** The floor of a day with nothing (solid) or not counted (dotted). */
export const STRIP_FLOOR_PX = 2;
/** The least a day with a count is drawn, so a 1 among hundreds is still a bar, not a floor. */
export const STRIP_MIN_BAR_PX = 5;

export type StripMark = { kind: 'bar'; share: number } | { kind: 'floor' } | { kind: 'not-counted' };

/** Each day's mark: its share of the window's highest day, or a floor. */
export function stripMarks(values: readonly (number | null)[]): StripMark[] {
  const max = Math.max(0, ...values.map((v) => v ?? 0));
  return values.map((v) => {
    if (v === null) return { kind: 'not-counted' };
    if (v === 0 || max === 0) return { kind: 'floor' };
    return { kind: 'bar', share: v / max };
  });
}

/**
 * The strip's ONE name (plan §7: an image with one name, not 28 tab stops):
 * range, peak, how many days went uncounted, and where the numbers are.
 */
export function stripLabel(title: string, dates: readonly string[], values: readonly (number | null)[]): string {
  const s = statistik.strip;
  if (dates.length === 0) return title;
  const from = formatDayMonth(dates[0]);
  const to = formatDayLong(dates[dates.length - 1]);
  let peak = 0;
  let peakAt = -1;
  values.forEach((v, i) => {
    if (v !== null && v > peak) {
      peak = v;
      peakAt = i;
    }
  });
  const uncounted = values.filter((v) => v === null).length;
  const head =
    peakAt < 0
      ? fmt(s.flat, { title, from, to })
      : fmt(s.peak, { title, from, to, peakDay: formatDayMonth(dates[peakAt]), peak: formatCount(peak) });
  return `${head}${uncounted > 0 ? fmt(s.notCounted, { n: uncounted }) : ''}${s.pointer}`;
}
