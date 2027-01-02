import { describe, expect, it } from 'vitest';

import {
  handCandidates,
  handStyle,
  handsOfStyle,
  resolveHand,
  resolveOwnHand,
  styleOfHand,
  vorlageOfStyle,
} from './handScope';

// The style list as `GET /eigenhand/hands` ships it (core/eigenhand/ids.py
// STYLE_IDS) — read from the server on purpose, so this module never becomes a
// second place where the three scripts are written down.
const STYLES = ['kurrent', 'suetterlin', 'offenbacher'];

describe('style of a hand', () => {
  it('reads the script out of the id suffix', () => {
    expect(styleOfHand('mn-suetterlin', STYLES)).toBe('suetterlin');
    expect(styleOfHand('zweithand-kurrent', STYLES)).toBe('kurrent');
    expect(styleOfHand('mn-zweite-suetterlin', STYLES)).toBe('suetterlin');
  });

  it('names no script for an id that spells none', () => {
    expect(styleOfHand('mn', STYLES)).toBeNull();
    expect(styleOfHand('mn-fraktur', STYLES)).toBeNull();
    // „suetterlin" without the separator is a different hand, not this script.
    expect(styleOfHand('mnsuetterlin', STYLES)).toBeNull();
    // And the PLATE hands are none of this: `suetterlin-1922-norm` is a row of
    // the writer registry, whose ids put the script in FRONT. They reach the
    // admin through the per-panel statistics, never through this field — which
    // is exactly the distinction P1-Q3 a draws.
    expect(styleOfHand('suetterlin-1922-norm', STYLES)).toBeNull();
  });
});

describe('the candidate hands', () => {
  it('unions the two reads, and lets a setup state the script', () => {
    // /eigenhand/hands is built from sheets ∪ Fassungen, so `neu-suetterlin`
    // — a hand whose setup was typed before its first sheet — appears only in
    // the setups. A candidate set from one read alone would hide it.
    const candidates = handCandidates(
      ['mn-suetterlin'],
      [
        { hand: 'neu-suetterlin', style: 'suetterlin' },
        // The setup wins over the suffix: it STATES the script, the suffix
        // only guesses it — and here the suffix would guess nothing at all.
        { hand: 'gastschreiber', style: 'kurrent' },
      ],
      STYLES,
    );
    // Only the first read says that a hand has written something.
    expect(candidates).toEqual([
      { id: 'gastschreiber', style: 'kurrent', written: false },
      { id: 'mn-suetterlin', style: 'suetterlin', written: true },
      { id: 'neu-suetterlin', style: 'suetterlin', written: false },
    ]);
  });

  it('keeps one entry per hand when both reads know it', () => {
    const candidates = handCandidates(['mn-suetterlin'], [{ hand: 'mn-suetterlin', style: 'suetterlin' }], STYLES);
    expect(candidates).toEqual([{ id: 'mn-suetterlin', style: 'suetterlin', written: true }]);
  });

  it('never offers a hand of another script', () => {
    const candidates = handCandidates(['mn-suetterlin', 'zweithand-kurrent', 'namenlos'], [], STYLES);
    expect(handsOfStyle(candidates, 'suetterlin')).toEqual(['mn-suetterlin']);
    expect(handsOfStyle(candidates, 'kurrent')).toEqual(['zweithand-kurrent']);
    // A hand whose id names no script belongs to none — it is never a pick.
    expect(handsOfStyle(candidates, 'offenbacher')).toEqual([]);
    expect(handsOfStyle(candidates, null)).toEqual([]);
    expect(handStyle(candidates, 'namenlos')).toBeNull();
    expect(handStyle(candidates, 'gibtsnicht')).toBeNull();
  });
});

describe('the active hand (V19)', () => {
  const candidates = handCandidates(
    ['mn-suetterlin', 'zweit-suetterlin', 'mn-kurrent'],
    [],
    STYLES,
  );

  it('keeps the chosen hand while it belongs to the Vorlage', () => {
    expect(resolveHand('zweit-suetterlin', 'suetterlin', candidates, {})).toBe('zweit-suetterlin');
  });

  it('drops a foreign-script hand on a style change and takes the last one of that script', () => {
    expect(resolveHand('mn-kurrent', 'suetterlin', candidates, { suetterlin: 'zweit-suetterlin' })).toBe(
      'zweit-suetterlin',
    );
  });

  it('takes the script\'s ONLY hand where nothing was chosen (§15.5 Nr. 13)', () => {
    // The fresh browser: no pick this session, nothing remembered — and a
    // script with exactly one hand. There is nothing to choose, so the field
    // does not wait for a choice.
    expect(resolveHand(null, 'kurrent', candidates, {})).toBe('mn-kurrent');
    // A remembered hand that no read knows any more falls through to it too.
    expect(resolveHand(null, 'kurrent', candidates, { kurrent: 'geloescht-kurrent' })).toBe('mn-kurrent');
    // And so does a hand of another script, the Vorlage switch's case.
    expect(resolveHand('zweit-suetterlin', 'kurrent', candidates, {})).toBe('mn-kurrent');
  });

  it('lets the default go the moment a second hand of the script appears', () => {
    // On purpose, and the reason the provider never STORES the default as a
    // pick: with a second hand there is a real choice, and a remembered
    // default would make it for the author.
    const one = handCandidates(['mn-suetterlin'], [], STYLES);
    expect(resolveHand(null, 'suetterlin', one, {})).toBe('mn-suetterlin');
    const two = handCandidates(['mn-suetterlin'], [{ hand: 'neu-suetterlin', style: 'suetterlin' }], STYLES);
    expect(resolveHand(null, 'suetterlin', two, {})).toBeNull();
    // A hand actually CHOSEN survives the arrival, as before.
    expect(resolveHand(null, 'suetterlin', two, { suetterlin: 'mn-suetterlin' })).toBe('mn-suetterlin');
  });

  it('takes nothing where one of several would have to be chosen — „the only one", not „the first one"', () => {
    // With two hands of one script the first by code point would put a scope
    // nobody picked under the heading and into every Korb link, which is the
    // label error the Scope-Leiste exists to end.
    expect(resolveHand(null, 'suetterlin', candidates, {})).toBeNull();
    expect(resolveHand(null, 'suetterlin', candidates, { suetterlin: 'geloescht-suetterlin' })).toBeNull();
    // A script with no written hand keeps the field empty rather than
    // borrowing another script's or inventing one.
    expect(resolveHand('mn-suetterlin', 'offenbacher', candidates, { offenbacher: 'mn-suetterlin' })).toBeNull();
    expect(resolveHand('mn-suetterlin', null, candidates, {})).toBeNull();
    expect(resolveHand(null, 'suetterlin', [], {})).toBeNull();
  });
});

describe('the Vorlage a hand\'s work belongs to', () => {
  const kurrentA = { id: 'kurrent-a', style_id: 'kurrent' };
  const kurrentB = { id: 'kurrent-b', style_id: 'kurrent' };
  const suet = { id: 'suet-1922', style_id: 'suetterlin' };
  const offered = [kurrentA, kurrentB, suet];

  it('is the open one where it has the hand\'s script', () => {
    expect(vorlageOfStyle('kurrent', kurrentB, offered)).toBe(kurrentB);
  });

  it('is the script\'s first one where another script is open', () => {
    expect(vorlageOfStyle('suetterlin', kurrentB, offered)).toBe(suet);
    expect(vorlageOfStyle('kurrent', suet, offered)).toBe(kurrentA);
    expect(vorlageOfStyle('suetterlin', null, offered)).toBe(suet);
  });

  it('is none for a script without one, and while nothing is known', () => {
    expect(vorlageOfStyle('offenbacher', suet, offered)).toBeNull();
    expect(vorlageOfStyle('suetterlin', null, [])).toBeNull();
    expect(vorlageOfStyle(null, suet, offered)).toBeNull();
  });
});

describe('the hand of the pages about a hand', () => {
  const one = handCandidates(['mn-suetterlin'], [], STYLES);
  const two = handCandidates(['mn-suetterlin', 'mn-kurrent'], [], STYLES);

  it('opens the only hand there is without waiting for a Vorlage', () => {
    expect(resolveOwnHand(null, null, false, one, {})).toBe('mn-suetterlin');
    // A Kurrent Vorlage left open must not empty the Sütterlin words.
    expect(resolveOwnHand(null, null, true, one, {})).toBe('mn-suetterlin');
  });

  it('keeps a pick of any script, whatever Vorlage is open', () => {
    expect(resolveOwnHand('mn-suetterlin', 'mn-kurrent', true, two, {})).toBe('mn-suetterlin');
    // A hand the server no longer knows is no pick.
    expect(resolveOwnHand('geloescht-suetterlin', 'mn-kurrent', true, two, {})).toBe('mn-kurrent');
  });

  it('takes the one hand that has written, whatever Vorlage is open', () => {
    // The hands as they stand today: one with sheets, two that are setups only.
    const setups = [
      { hand: 'mn-kurrent', style: 'kurrent' },
      { hand: 'mn-offenbacher', style: 'offenbacher' },
      { hand: 'mn-suetterlin', style: 'suetterlin' },
    ];
    const today = handCandidates(['mn-suetterlin'], setups, STYLES);
    expect(resolveOwnHand(null, null, false, today, {})).toBe('mn-suetterlin');
    expect(resolveOwnHand(null, 'mn-kurrent', true, today, {})).toBe('mn-suetterlin');
    // A pick still wins: a hand without words can be looked at on purpose.
    expect(resolveOwnHand('mn-kurrent', null, false, today, {})).toBe('mn-kurrent');
  });

  it('names nobody while the answer still hangs on the Vorlage', () => {
    expect(resolveOwnHand(null, null, false, two, {})).toBeNull();
    expect(resolveOwnHand(null, 'mn-kurrent', true, two, {})).toBe('mn-kurrent');
    // What was last chosen answers without it.
    expect(resolveOwnHand(null, null, false, two, { suetterlin: 'mn-suetterlin' })).toBe('mn-suetterlin');
  });

  it('falls back to what was last chosen, unless that is two different hands', () => {
    expect(resolveOwnHand(null, null, true, two, { suetterlin: 'mn-suetterlin' })).toBe('mn-suetterlin');
    expect(resolveOwnHand(null, null, true, two, { suetterlin: 'mn-suetterlin', kurrent: 'mn-kurrent' })).toBeNull();
    expect(resolveOwnHand(null, null, true, [], { suetterlin: 'mn-suetterlin' })).toBeNull();
  });
});
