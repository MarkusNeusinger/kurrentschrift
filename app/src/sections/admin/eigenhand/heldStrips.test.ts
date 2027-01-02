import { describe, expect, it } from 'vitest';

import type { EigenhandPfadBox, EigenhandPfadFassung } from '@/lib/api';

import { isHeldStrip, withoutHeldState } from './heldStrips';

const box = (over: Partial<EigenhandPfadBox> = {}): EigenhandPfadBox => ({
  box_index: 0,
  word: 'Probe',
  absetzer_soll: 1,
  status: 'ok',
  grund: null,
  detail: null,
  verfahren: 'tintenpfad',
  erzeugt_am: '2027-01-02',
  flecken_n: 0,
  letter_spans_n: 5,
  letter_spans_authored_n: 0,
  stale: true,
  offen: false,
  tintentreue: {
    stufe: 'folgt',
    grund: 'Deckung',
    gemessen: true,
    sensor: 'Deckung',
    sensoren: [{ name: 'Deckung', wert: 0.99, soll: null, gruen: 0.9, gelb: 0.8, stufe: 0 }],
    format: 2,
    schwellen_stand: '2026-09-20',
    vorlaeufig: true,
  },
  ...over,
});

const fassung = (strip: string, kaesten: EigenhandPfadBox[]): EigenhandPfadFassung => ({
  strip,
  fassung: 'F01',
  sheet: 'B0005',
  row_index: 0,
  format: 2,
  gefolgt: true,
  zaehler: { kaesten: kaesten.length, gemessen: 1, folgt: 1, von_hand: 0 },
  kaesten,
});

describe('the words whose test is still open', () => {
  it('holds the seven test strips of this hand and no other', () => {
    for (const strip of ['S0182', 'S0183', 'S0184', 'S0185', 'S0186', 'S0187', 'S0188']) {
      expect(isHeldStrip('mn-suetterlin', strip), strip).toBe(true);
    }
    expect(isHeldStrip('mn-suetterlin', 'S0181')).toBe(false);
    expect(isHeldStrip('mn-suetterlin', 'S0189')).toBe(false);
    // The plan is shared by every hand; the test belongs to one.
    expect(isHeldStrip('wegwerf-suetterlin', 'S0182')).toBe(false);
  });

  it('makes a followed, a hand-drawn and a skipped word look exactly alike', () => {
    // The whole point: nothing on screen may tell them apart.
    const [followed, drawn, skipped] = [
      box(),
      box({ verfahren: 'authored', letter_spans_authored_n: 3 }),
      box({ status: 'skipped', grund: 'gave_up', detail: 'x', letter_spans_n: 0, offen: true }),
    ].map((one) => withoutHeldState('mn-suetterlin', [fassung('S0182', [one])])[0].kaesten[0]);
    expect(drawn).toEqual(followed);
    expect(skipped).toEqual(followed);
    expect(followed.verfahren).toBeNull();
    expect(followed.tintentreue.gemessen).toBe(false);
    expect(followed.tintentreue.sensoren).toEqual([]);
  });

  it('takes the counter of the Fassung along', () => {
    const [held] = withoutHeldState('mn-suetterlin', [fassung('S0185', [box()])]);
    expect(held.gefolgt).toBe(false);
    expect(held.zaehler).toEqual({ kaesten: 1, gemessen: 0, folgt: 0, von_hand: 0 });
  });

  it('leaves every other word as it was read', () => {
    const open = fassung('S0001', [box()]);
    expect(withoutHeldState('mn-suetterlin', [open])[0]).toBe(open);
  });
});
