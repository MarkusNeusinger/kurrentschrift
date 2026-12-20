// The decay table of docs/proposals/statistik-seite.md §7, pinned where it is
// decided: in the tolerant readers. Every row of the table that turns on the
// ANSWER (not on the fetch) has a case here; the fetch failures and the page
// without a lock are pinned in StatistikView.test.tsx.

import { describe, expect, it } from 'vitest';

import { machineDayValue, readMachineReaders, readSharedLinks, readVisitors } from './readers';
import { stripLabel, stripMarks } from './strip';
import { machineAnswer, sharedAnswer, visitorsAnswer, windowDates } from './statsFixtures';

describe('readVisitors', () => {
  it('reads an ok answer as the API wrote it', () => {
    const read = readVisitors(visitorsAnswer());
    expect(read?.status).toBe('ok');
    if (read?.status !== 'ok') return;
    expect(read.data.points).toHaveLength(28);
    expect(read.data.timezone).toBe('Europe/Zurich');
    expect(read.data.engagedSince).toBe('2026-12-10');
    expect(read.data.totals).toEqual({ engaged: 33, visitors: 110, counted_days: 11 });
  });

  it('keeps a day before ENGAGED_SINCE as not counted, never 0', () => {
    const read = readVisitors(visitorsAnswer());
    if (read?.status !== 'ok') throw new Error('expected ok');
    expect(read.data.points[0].engaged).toBeNull();
    expect(read.data.points[27].engaged).toBe(3);
  });

  it('passes not_configured and unavailable through without numbers', () => {
    expect(readVisitors({ status: 'not_configured', points: [] })).toEqual({ status: 'not_configured' });
    expect(readVisitors({ status: 'unavailable' })).toEqual({ status: 'unavailable' });
  });

  it('turns a foreign body into null — the tile says „nicht verfügbar"', () => {
    expect(readVisitors('<!doctype html>')).toBeNull();
    expect(readVisitors(null)).toBeNull();
    expect(readVisitors([])).toBeNull();
    expect(readVisitors({ status: 'teapot' })).toBeNull();
    expect(readVisitors({ status: 'ok', points: 'many' })).toBeNull();
  });

  it('reads an older answer without status, totals or engaged: nothing counted, sums from the points', () => {
    const read = readVisitors({ points: [{ date: '2026-12-19', visitors: 4 }, { date: '2026-12-20', visitors: 2 }] });
    if (read?.status !== 'ok') throw new Error('expected ok');
    expect(read.data.points.map((p) => p.engaged)).toEqual([null, null]);
    expect(read.data.totals).toEqual({ engaged: 0, visitors: 0, counted_days: 0 });
    expect(read.data.timezone).toBe('');
    expect(read.data.days).toBe(2);
  });

  it('ignores fields a newer API adds and orders the days', () => {
    const answer = visitorsAnswer();
    const read = readVisitors({ ...answer, extra: 1, points: [...answer.points].reverse() });
    if (read?.status !== 'ok') throw new Error('expected ok');
    expect(read.data.points[0].date < read.data.points[27].date).toBe(true);
  });
});

describe('readMachineReaders', () => {
  it('sums the three audiences into the verified main number', () => {
    const read = readMachineReaders(machineAnswer());
    if (read?.status !== 'ok') throw new Error('expected ok');
    expect(read.data.verified).toBe(28 * 6);
    expect(read.data.neutral).toBe(false);
  });

  it('an empty dataset is ok with floors, not a failure', () => {
    const read = readMachineReaders(machineAnswer({ empty: true }));
    if (read?.status !== 'ok') throw new Error('expected ok');
    expect(read.data.verified).toBe(0);
    expect(read.data.totals.unverified).toBe(0);
    expect(stripMarks(read.data.points.map((p) => machineDayValue(p, false))).every((m) => m.kind === 'floor')).toBe(true);
  });

  it('no verdict wired yet: neutral, and the strip shows the reads that were counted', () => {
    const read = readMachineReaders(machineAnswer({ noVerdict: true }));
    if (read?.status !== 'ok') throw new Error('expected ok');
    expect(read.data.neutral).toBe(true);
    expect(machineDayValue(read.data.points[0], true)).toBe(4);
  });

  it('passes unavailable through', () => {
    expect(readMachineReaders({ status: 'unavailable', points: [] })).toEqual({ status: 'unavailable' });
  });
});

describe('readSharedLinks', () => {
  it('keeps verified and unverified apart, never summed', () => {
    const read = readSharedLinks(sharedAnswer());
    if (read?.status !== 'ok') throw new Error('expected ok');
    expect(read.data.verified).toBe(5);
    expect(read.data.unverified).toBe(7);
    expect(read.data.legacy).toBe(false);
    expect(read.data.platforms[0]).toEqual({ platform: 'telegram', verified: 3, unverified: 0 });
  });

  it('an older answer without the verdict split reads neutrally', () => {
    const read = readSharedLinks({
      status: 'ok',
      days: [{ date: '2026-12-20', count: 2 }],
      platforms: [{ platform: 'mastodon', count: 2 }],
    });
    if (read?.status !== 'ok') throw new Error('expected ok');
    expect(read.data.legacy).toBe(true);
    expect(read.data.verified).toBe(2);
    expect(read.data.unverified).toBe(0);
    expect(read.data.platforms).toEqual([{ platform: 'mastodon', verified: 2, unverified: 0 }]);
  });

  it('nothing shared is ok with zeros', () => {
    const read = readSharedLinks(sharedAnswer({ empty: true }));
    if (read?.status !== 'ok') throw new Error('expected ok');
    expect(read.data.verified + read.data.unverified).toBe(0);
  });
});

describe('the day strip', () => {
  it('draws a bar per counted day, a floor for nothing, a dotted floor for not counted', () => {
    expect(stripMarks([null, 0, 2, 4]).map((m) => m.kind)).toEqual(['not-counted', 'floor', 'bar', 'bar']);
    expect(stripMarks([2, 4])[0]).toEqual({ kind: 'bar', share: 0.5 });
    expect(stripMarks([0, 0]).every((m) => m.kind === 'floor')).toBe(true);
  });

  it('carries ONE name: range from the answer, peak, uncounted days, and where the numbers are', () => {
    const dates = windowDates();
    const values = dates.map((_, i) => (i < 3 ? null : i === 10 ? 9 : 1));
    const label = stripLabel('Besuche', dates, values);
    expect(label).toContain('23. November bis 20. Dezember 2026');
    expect(label).toContain('am 3. Dezember mit 9');
    expect(label).toContain('3 Tage nicht gezählt');
    expect(label).toContain('Tageswerte');
    expect(stripLabel('Besuche', dates, dates.map(() => 0))).toContain('an keinem Tag etwas gezählt');
  });
});
