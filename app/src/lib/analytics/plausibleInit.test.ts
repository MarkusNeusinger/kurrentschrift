// The Plausible bootstrap in the SPA shell (index.html) carries options whose loss shows up
// nowhere but in the dashboard. The served script defaults every auto-capture to on and merges
// the init options over its defaults, so dropping an option here silently turns that capture
// back on: `autoCapturePageviews` would double every pageview the app records itself
// (`VisitTracker`), and `formSubmissions` would add a goal outside the closed event set.
// Ported from the sibling repo (anyplot `app/src/analytics/plausibleInit.test.ts`), plus the
// request transform that keeps a typed word out of the script's own events.

import { describe, expect, it } from 'vitest';

import shell from '../../../index.html?raw';

function initOptions(): string {
  const match = shell.match(/plausible\.init\(\{([^}]*)\}\)/);
  if (!match) throw new Error('index.html has no plausible.init({ … }) call');
  return match[1];
}

interface Payload {
  n: string;
  u?: string;
  r?: string | null;
  p?: Record<string, string>;
}

/** The shell's `plausibleTransform`, compiled from its own source text. */
function transform(): (payload: Payload) => Payload {
  const match = shell.match(/function plausibleTransform\(p\) \{[\s\S]*?\n {6}\}/);
  if (!match) throw new Error('index.html has no plausibleTransform(p) function');
  return new Function(`${match[0]}\nreturn plausibleTransform;`)();
}

describe('Plausible init in index.html', () => {
  it('keeps the form-submission auto-goal off', () => {
    expect(initOptions()).toMatch(/\bformSubmissions:\s*false\b/);
  });

  it('keeps pageviews manual', () => {
    expect(initOptions()).toMatch(/\bautoCapturePageviews:\s*false\b/);
  });

  it('posts events through the same-origin /pa/event proxy', () => {
    expect(initOptions()).toMatch(/\bendpoint:\s*'\/pa\/event'/);
  });

  it('hands every payload to the transform', () => {
    expect(initOptions()).toMatch(/\btransformRequest:\s*plausibleTransform\b/);
  });

  it('loads the script on the live host only', () => {
    expect(shell).toMatch(/if \(location\.hostname === 'kurrentschrift\.ink'\)/);
  });
});

describe('plausibleTransform', () => {
  it('strips query and hash from the script’s own events', () => {
    const out = transform()({
      n: 'Outbound Link: Click',
      u: 'https://kurrentschrift.ink/federprobe?text=Liebe+Grete#x',
      r: null,
      p: { url: 'https://example.org/' },
    });
    expect(out.u).toBe('https://kurrentschrift.ink/federprobe');
    expect(out.p).toEqual({ url: 'https://example.org/' });

    const download = transform()({
      n: 'File Download',
      u: 'https://kurrentschrift.ink/lesen/vergleichen?text=Haus',
    });
    expect(download.u).toBe('https://kurrentschrift.ink/lesen/vergleichen');
  });

  it('leaves the pageview’s address as the app built it', () => {
    const u = 'https://kurrentschrift.ink/schriftkunde?utm_source=newsletter';
    expect(transform()({ n: 'pageview', u, r: null }).u).toBe(u);
  });

  it('drops a referrer from the site itself, and keeps any other', () => {
    for (const r of [
      'https://kurrentschrift.ink/federprobe?text=Grete',
      'https://kurrentschrift.ink/',
      'https://kurrentschrift.ink',
      'https://www.kurrentschrift.ink/lesen',
    ]) {
      expect(transform()({ n: 'pageview', u: 'https://kurrentschrift.ink/', r }).r).toBeNull();
    }
    for (const r of [
      'https://www.google.com/',
      'https://kurrentschrift.ink.example.org/',
      'https://api.kurrentschrift.ink/x',
    ]) {
      expect(transform()({ n: 'pageview', u: 'https://kurrentschrift.ink/', r }).r).toBe(r);
    }
  });

  it('never drops a payload', () => {
    expect(transform()({ n: 'stayed_10s', u: 'https://kurrentschrift.ink/tafel' })).toBeTruthy();
  });
});
