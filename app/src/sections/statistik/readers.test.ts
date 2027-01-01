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

  it('reads a body without status as foreign — this API never answered without one', () => {
    for (const read of [readVisitors, readMachineReaders, readSharedLinks]) {
      expect(read({})).toBeNull();
      expect(read({ error: 'boom' })).toBeNull();
      expect(read({ detail: 'Not Found' })).toBeNull();
      expect(read({ points: [{ date: '2026-12-20', visitors: 4 }] })).toBeNull();
      // An ok answer without its day list is foreign too, not an empty window.
      expect(read({ status: 'ok' })).toBeNull();
    }
  });

  it('reads an ok answer with a missing field as nothing counted, sums from the points', () => {
    const read = readVisitors({ status: 'ok', points: [{ date: '2026-12-19', visitors: 4, engaged: 1 }, { date: '2026-12-20', visitors: 2 }] });
    if (read?.status !== 'ok') throw new Error('expected ok');
    expect(read.data.points.map((p) => p.engaged)).toEqual([1, null]);
    expect(read.data.totals).toEqual({ engaged: 1, visitors: 4, counted_days: 1 });
    expect(read.data.timezone).toBe('');
    expect(read.data.days).toBe(2);
  });

  it('drops a day that has the shape of a date but is no calendar day', () => {
    const read = readVisitors({
      status: 'ok',
      points: [
        { date: '2026-13-20', visitors: 9 },
        { date: '2026-02-30', visitors: 9 },
        { date: '2026-12-20', visitors: 2 },
      ],
    });
    if (read?.status !== 'ok') throw new Error('expected ok');
    expect(read.data.points.map((p) => p.date)).toEqual(['2026-12-20']);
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
    expect(machineDayValue(read.data.points[0])).toBe(6);
  });

  it('an empty dataset is ok with floors, not a failure', () => {
    const read = readMachineReaders(machineAnswer({ empty: true }));
    if (read?.status !== 'ok') throw new Error('expected ok');
    expect(read.data.verified).toBe(0);
    expect(read.data.totals.unverified).toBe(0);
    expect(stripMarks(read.data.points.map(machineDayValue)).every((m) => m.kind === 'floor')).toBe(true);
  });

  it('never adds the unverified reads into the main number or the strip', () => {
    const read = readMachineReaders(machineAnswer({ noVerdict: true }));
    if (read?.status !== 'ok') throw new Error('expected ok');
    expect(read.data.verified).toBe(0);
    expect(read.data.totals.unverified).toBe(28 * 4);
    expect(machineDayValue(read.data.points[0])).toBe(0);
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
    expect(read.data.platforms[0]).toEqual({ platform: 'telegram', verified: 3, unverified: 0 });
  });

  it('lists no platform with unverified fetches only', () => {
    const read = readSharedLinks({ ...sharedAnswer(), platforms: [{ platform: 'whatsapp', verified: 0, unverified: 4 }] });
    if (read?.status !== 'ok') throw new Error('expected ok');
    expect(read.data.platforms).toEqual([]);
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
