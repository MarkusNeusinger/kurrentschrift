// What a join does to the two LETTERS, as text (issue #274): the coupling
// heights off the ink, where the two fitted letters' own strokes end and begin,
// and how much of either letter the pen re-shapes. One function because two
// surfaces print the same aggregate — the Werkbank's pair lens and the compare
// tab's „Gemessen" sheet — and a second phrasing would drift.
//
// Same honesty rules as the lines around it: an absent measurement prints
// nothing at all, a single value gets no ± (`hasSpread`), and a number that
// fewer occurrences carry than the row counts says so.

import type { CouplingStat, PairAggregateMeanStats } from '@/lib/api';
import { de, fmt } from '@/locales/admin';

import { hasSpread } from './sketchGeometry';

// The rows come from JSONB, so a half-written stat must not reach `toFixed`.
const isStat = (stat: CouplingStat | undefined): stat is CouplingStat =>
  stat !== undefined && Number.isFinite(stat.median) && Number.isFinite(stat.mad) && Number.isFinite(stat.n);

function valueOf(stat: CouplingStat, nInstances: number): string {
  const parts = [stat.median.toFixed(2)];
  if (hasSpread(stat.n)) parts.push(`± ${stat.mad.toFixed(2)}`);
  if (stat.n < nInstances) parts.push(fmt(de.admin.werkbank.statsCoverage, { count: stat.n, total: nInstances }));
  return parts.join(' ');
}

// The lines are long enough to wrap in both places, and „(2 von / 3)" broken
// across the edge is unreadable: each side stays in one piece.
const unbroken = (text: string): string => text.replace(/ /g, '\u00a0');

export function couplingLines(meanStats: PairAggregateMeanStats, nInstances: number): string[] {
  const t = de.admin.werkbank;
  const line = (template: string, sides: [string, CouplingStat | undefined][]): string[] => {
    const shown = sides.flatMap(([side, stat]) =>
      isStat(stat) ? [unbroken(fmt(side, { value: valueOf(stat, nInstances) }))] : [],
    );
    return shown.length > 0 ? [fmt(template, { sides: shown.join(' · ') })] : [];
  };
  return [
    ...line(t.statsCouplingInk, [
      [t.statsCouplingDepart, meanStats.real_depart_y],
      [t.statsCouplingArrive, meanStats.real_arrive_y],
    ]),
    ...line(t.statsStrokeEnds, [
      [t.statsStrokeEndsLeft, meanStats.target_exit_y],
      [t.statsStrokeEndsRight, meanStats.target_entry_y],
    ]),
    ...line(t.statsAdapt, [
      [t.statsAdaptLeft, meanStats.tail_adapt],
      [t.statsAdaptRight, meanStats.head_adapt],
    ]),
  ];
}
