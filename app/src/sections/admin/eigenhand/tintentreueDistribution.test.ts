import { describe, expect, it } from 'vitest';

import type { EigenhandPfadBox, EigenhandPfadFassung, EigenhandTintentreue } from '@/lib/api';

import { DISTRIBUTION_STEPS, exactLink, listLinkUrl, tintentreueDistribution } from './tintentreueDistribution';
import { buildStripBoxRows } from './stripBoxRows';

const verdictOf = (over: Partial<EigenhandTintentreue> = {}): EigenhandTintentreue => ({
  stufe: 'nicht beurteilt',
  grund: 'kein Eintrag',
  gemessen: false,
  sensor: null,
  sensoren: [],
  format: 2,
  schwellen_stand: '2026-09-20',
  vorlaeufig: true,
  ...over,
});

const box = (index: number, over: Partial<EigenhandPfadBox> = {}): EigenhandPfadBox => ({
  box_index: index,
  word: `wort${index}`,
  absetzer_soll: 1,
  status: null,
  grund: null,
  detail: null,
  verfahren: null,
  erzeugt_am: null,
  flecken_n: null,
  stale: false,
  offen: true,
  tintentreue: verdictOf(),
  ...over,
});

const measured = (index: number, step: EigenhandTintentreue['stufe'], sensor: string) =>
  box(index, {
    verfahren: 'tintenpfad',
    offen: step !== 'folgt',
    tintentreue: verdictOf({ stufe: step, grund: sensor, gemessen: true, sensor }),
  });

const skipped = (index: number, cause: EigenhandPfadBox['grund'], words: string) =>
  box(index, {
    status: 'skipped',
    grund: cause,
    verfahren: 'tintenpfad',
    tintentreue: verdictOf({ grund: `übersprungen: ${words}` }),
  });

const fassungOf = (strip: string, boxes: EigenhandPfadBox[]): EigenhandPfadFassung => ({
  strip,
  fassung: 'F01',
  sheet: 'B0001',
  row_index: 0,
  format: 2,
  gefolgt: true,
  zaehler: { kaesten: boxes.length, gemessen: 0, folgt: 0, von_hand: 0 },
  kaesten: boxes,
});

const HAND = [
  fassungOf('S0001', [
    measured(0, 'folgt', 'nichts fällt auf'),
    measured(1, 'folgt nicht', 'Absetzer (Bahn)'),
    measured(2, 'folgt teils', 'AIoU'),
    skipped(3, 'unauthored', 'unautoriert'),
  ]),
  fassungOf('S0002', [
    measured(0, 'folgt nicht', 'AIoU'),
    measured(1, 'folgt nicht', 'Absetzer (Bahn)'),
    box(2),
    box(3, { tintentreue: verdictOf({ grund: 'Format 1 — unvollständig gemessen', format: 1 }) }),
    box(4, { tintentreue: verdictOf({ grund: 'Format 1 — unvollständig gemessen', format: 1 }) }),
  ]),
];

const stepRow = (distribution: ReturnType<typeof tintentreueDistribution>, step: string) =>
  distribution.steps.find((entry) => entry.step === step)!;

describe('the hand-wide Tintentreue distribution', () => {
  it('counts every box once, in the four states and their fixed order', () => {
    const distribution = tintentreueDistribution(HAND);
    expect(distribution.boxes).toBe(9);
    expect(distribution.fassungen).toBe(2);
    expect(distribution.steps.map((entry) => entry.step)).toEqual(DISTRIBUTION_STEPS);
    expect(distribution.steps.map((entry) => entry.count)).toEqual([1, 1, 3, 4]);
    // „beurteilt" is the three measured steps and never the grey state.
    expect(distribution.judged).toBe(5);
    // The counts add up to the box total: nothing is dropped or counted twice.
    expect(distribution.steps.reduce((sum, entry) => sum + entry.count, 0)).toBe(distribution.boxes);
  });

  it('groups the grey state by its reason, most frequent first, ties in the order met', () => {
    const grey = stepRow(tintentreueDistribution(HAND), 'nicht beurteilt');
    expect(grey.reasons.map((reason) => [reason.name, reason.count])).toEqual([
      ['Format 1 — unvollständig gemessen', 2],
      ['übersprungen: unautoriert', 1],
      ['kein Eintrag', 1],
    ]);
  });

  it('groups a measured step by the sensor that named it', () => {
    const red = stepRow(tintentreueDistribution(HAND), 'folgt nicht');
    expect(red.reasons.map((reason) => [reason.name, reason.count])).toEqual([
      ['Absetzer (Bahn)', 2],
      ['AIoU', 1],
    ]);
    expect(red.keys).toEqual(['S0001/F01#1', 'S0002/F01#0', 'S0002/F01#1']);
  });

  it('counts per Fassung without giving a Fassung a verdict of its own', () => {
    expect(tintentreueDistribution(HAND).perFassung).toEqual([
      {
        strip: 'S0001',
        fassung: 'F01',
        boxes: 4,
        steps: { folgt: 1, 'folgt teils': 1, 'folgt nicht': 1, 'nicht beurteilt': 1 },
      },
      {
        strip: 'S0002',
        fassung: 'F01',
        boxes: 5,
        steps: { folgt: 0, 'folgt teils': 0, 'folgt nicht': 2, 'nicht beurteilt': 3 },
      },
    ]);
  });

  it('says „vorläufig" while any box was graded under borrowed bounds, and keeps every date', () => {
    expect(tintentreueDistribution(HAND).provisional).toBe(true);
    expect(tintentreueDistribution(HAND).thresholdDates).toEqual(['2026-09-20']);
    const calibrated = [
      fassungOf('S0001', [
        box(0, { tintentreue: verdictOf({ vorlaeufig: false, schwellen_stand: '2026-10-01' }) }),
        box(1, { tintentreue: verdictOf({ vorlaeufig: false, schwellen_stand: '2026-10-02' }) }),
      ]),
    ];
    expect(tintentreueDistribution(calibrated).provisional).toBe(false);
    expect(tintentreueDistribution(calibrated).thresholdDates).toEqual(['2026-10-01', '2026-10-02']);
  });

  it('keeps a measured drawing apart inside its step, and an unmeasured one under grey', () => {
    const drawn = (index: number, over: Partial<EigenhandPfadBox>) => box(index, { verfahren: 'authored', ...over });
    const distribution = tintentreueDistribution([
      fassungOf('S0001', [
        measured(0, 'folgt', 'nichts fällt auf'),
        // What `pfad --messen` leaves behind: the origin stays `authored`, the
        // verdict is a verdict like any other.
        drawn(1, {
          offen: false,
          tintentreue: verdictOf({ stufe: 'folgt', grund: 'nichts fällt auf', gemessen: true }),
        }),
        drawn(2, {
          tintentreue: verdictOf({ stufe: 'folgt nicht', grund: 'AIoU', gemessen: true, sensor: 'AIoU' }),
        }),
        measured(3, 'folgt nicht', 'AIoU'),
        drawn(4, { offen: false, tintentreue: verdictOf({ grund: 'von Hand gezeichnet' }) }),
        // Measured once, and the Fleckenmaske changed since: grey and open.
        drawn(5, { stale: true, tintentreue: verdictOf({ grund: 'Maske geändert' }) }),
      ]),
    ]);
    expect(distribution.steps.map((entry) => [entry.step, entry.count, entry.drawn])).toEqual([
      ['folgt', 2, 1],
      ['folgt teils', 0, 0],
      ['folgt nicht', 2, 1],
      ['nicht beurteilt', 2, 2],
    ]);
    // Only the boxes with a verdict count as judged, drawn or followed.
    expect(distribution.judged).toBe(4);
    const grey = stepRow(distribution, 'nicht beurteilt');
    expect(
      grey.reasons.map((reason) => [reason.name, reason.count, reason.drawn, reason.unmeasuredDrawings]),
    ).toEqual([
      ['von Hand gezeichnet', 1, 1, true],
      ['Maske geändert', 1, 1, false],
    ]);
    // One sensor line holds the follower's box and the author's: it says which.
    expect(stepRow(distribution, 'folgt nicht').reasons).toMatchObject([
      { name: 'AIoU', count: 2, drawn: 1, unmeasuredDrawings: false },
    ]);
    // The „von Hand" chip also selects the measured drawings, so it no longer
    // shows exactly the unmeasured one.
    expect(grey.reasons[0].link).toBeNull();
  });

  it('has nothing to say about thresholds for a hand without boxes', () => {
    const empty = tintentreueDistribution([]);
    expect(empty.boxes).toBe(0);
    expect(empty.provisional).toBeNull();
    expect(empty.steps.every((entry) => entry.count === 0 && entry.link === null)).toBe(true);
  });
});

describe('links into the Nachfahr-Liste', () => {
  it('links a count only where a list axis selects exactly its boxes', () => {
    const distribution = tintentreueDistribution(HAND);
    const grey = stepRow(distribution, 'nicht beurteilt');
    // `unauthored` is exactly the „Tafel fehlt" chip — and here also exactly
    // „übersprungen"; the chip, as the more specific axis, wins.
    expect(grey.reasons.find((reason) => reason.name === 'übersprungen: unautoriert')?.link).toEqual({
      filter: 'tafel-fehlt',
    });
    // The list has no axis per step, so a red count gets no link rather than
    // a superset behind its number.
    expect(stepRow(distribution, 'folgt nicht').link).toBeNull();
    expect(stepRow(distribution, 'folgt teils').link).toBeNull();
    // „folgt" is exactly „Erledigt" while no hand-drawn Bahn waits unmeasured.
    expect(stepRow(distribution, 'folgt').link).toEqual({ status: 'erledigt' });
  });

  it('drops the link the moment the axis selects one box more', () => {
    const withHandDrawn = [
      ...HAND,
      fassungOf('S0003', [
        box(0, { verfahren: 'authored', offen: false, tintentreue: verdictOf({ grund: 'von Hand gezeichnet' }) }),
      ]),
    ];
    const distribution = tintentreueDistribution(withHandDrawn);
    expect(stepRow(distribution, 'folgt').link).toBeNull();
    // The unmeasured hand-drawn box is itself exactly the „von Hand" chip.
    expect(
      stepRow(distribution, 'nicht beurteilt').reasons.find((reason) => reason.name === 'von Hand gezeichnet')?.link,
    ).toEqual({ filter: 'von-hand' });
  });

  it('never links an empty count, although an empty axis selects the same empty set', () => {
    const rows = buildStripBoxRows({ fassungen: HAND, korbByBox: null });
    expect(exactLink(rows, [])).toBeNull();
  });

  it('builds the address the list reads back, in its default list mode', () => {
    expect(listLinkUrl({ filter: 'tafel-fehlt' })).toBe('/admin/eigenhand?reiter=streifen&filter=tafel-fehlt');
    expect(listLinkUrl({ status: 'erledigt' })).toBe('/admin/eigenhand?reiter=streifen&status=erledigt');
  });
});
