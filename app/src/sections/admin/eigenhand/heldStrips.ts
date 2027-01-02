// The words whose path the author must not see yet.
//
// Sheet B0005 is the confirmation test of an open measurement (messjournal.md
// §14, `sep24b` stage b): its seven words are judged by eye, blind, so nobody
// may have looked at what the follower drew on them before. The start page lays
// that path over every picture, and the list and the gallery say how good it
// is — three places that would each have to remember the rule. So it is applied
// once, where the two reads come in: `useEigenhandPfadBoxes` for the state,
// `useStripPfade` and `fassungMedia` for the line.
//
// ALL seven alike. Only some of them count in the end, and which ones must not
// be readable off this page, so the code treats them as one block and no
// comment here says more.
//
// The ink itself is free to look at: the author wrote it. Once the test has its
// entry in the journal this file goes, and with it every use of it.

import type { EigenhandPfadBox, EigenhandPfadFassung } from '@/lib/api';
import { de } from '@/locales/admin';

const HAND = 'mn-suetterlin';
const STRIPS: ReadonlySet<string> = new Set(['S0182', 'S0183', 'S0184', 'S0185', 'S0186', 'S0187', 'S0188']);

/** Whether this strip's words still wait for their test. */
export const isHeldStrip = (hand: string, strip: string): boolean => hand === HAND && STRIPS.has(strip);

/** A box that says nothing but that it waits — the same words for each, so the
 * list cannot sort, count or colour one of them by what was measured. */
const masked = (box: EigenhandPfadBox): EigenhandPfadBox => ({
  ...box,
  status: null,
  grund: null,
  detail: null,
  verfahren: null,
  erzeugt_am: null,
  flecken_n: null,
  letter_spans_n: 0,
  letter_spans_authored_n: 0,
  stale: false,
  offen: true,
  tintentreue: {
    ...box.tintentreue,
    stufe: 'nicht beurteilt',
    grund: de.admin.eigenhand.testPending,
    gemessen: false,
    sensor: null,
    sensoren: [],
  },
});

/** The hand-wide read with the held words' state taken out. */
export const withoutHeldState = (hand: string, fassungen: readonly EigenhandPfadFassung[]): EigenhandPfadFassung[] =>
  fassungen.map((fassung) =>
    isHeldStrip(hand, fassung.strip)
      ? {
          ...fassung,
          gefolgt: false,
          zaehler: { ...fassung.zaehler, gemessen: 0, folgt: 0, von_hand: 0 },
          kaesten: fassung.kaesten.map(masked),
        }
      : fassung,
  );
