// The Plausible bootstrap in the SPA shell (index.html) carries options whose loss shows up
// nowhere but in the dashboard. The served script defaults every auto-capture to on and merges
// the init options over its defaults, so dropping an option here silently turns that capture
// back on: `autoCapturePageviews` would double every pageview the app records itself
// (`VisitTracker`), and `formSubmissions` would add a goal outside the closed event set.
// Ported from the sibling repo (anyplot `app/src/analytics/plausibleInit.test.ts`), plus the
// request transform that keeps a typed word and the admin out of the script's own events.

import { describe, expect, it, vi } from 'vitest';

import shell from '../../../index.html?raw';
import { isAdminPath } from './plausible';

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

/** A function of the shell's inline script, by name, as source text. */
function shellFunction(name: string, param: string): string {
  const match = shell.match(new RegExp(`function ${name}\\(${param}\\) \\{[\\s\\S]*?\\n {6}\\}`));
  if (!match) throw new Error(`index.html has no ${name}(${param}) function`);
  return match[0];
}

/** The shell's two functions, compiled from their own source text. */
function compiled(): {
  transform: (payload: Payload) => Payload | null;
  isAdmin: (path: string) => boolean;
} {
  return new Function(
    `${shellFunction('plausibleIsAdminPath', 'path')}\n${shellFunction('plausibleTransform', 'p')}\n` +
      'return { transform: plausibleTransform, isAdmin: plausibleIsAdminPath };',
  )();
}

const transform = () => compiled().transform;

/** The one table both admin rules answer to (React Router: decoded, case-insensitive). */
const ADMIN_CASES: Array<[string, boolean]> = [
  ['/admin', true],
  ['/admin/', true],
  ['/admin/buchstaben', true],
  ['/admin/missing', true],
  ['/Admin/buchstaben', true],
  ['/ADMIN', true],
  ['/%61dmin/buchstaben', true],
  ['/%41DMIN', true],
  ['/', false],
  ['/administration', false],
  ['/impressum', false],
  ['/schreiben/admin', false],
  ['/%E0%A4%A', false],
];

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

  it('tells the app’s visit clock of every event that goes out, and of none it drops', () => {
    const noteSent = vi.fn();
    vi.stubGlobal('window', { plausibleNoteSent: noteSent });
    vi.useFakeTimers();
    vi.setSystemTime(new Date('2026-12-19T12:00:00Z'));
    try {
      transform()({ n: 'Outbound Link: Click', u: 'https://kurrentschrift.ink/federprobe' });
      expect(noteSent).toHaveBeenCalledExactlyOnceWith(Date.parse('2026-12-19T12:00:00Z'));

      // A dropped event (the admin) went nowhere and tells nothing.
      transform()({ n: 'Outbound Link: Click', u: 'https://kurrentschrift.ink/admin/missing' });
      expect(noteSent).toHaveBeenCalledTimes(1);

      // Before the app has booted there is no clock to tell, and the event still goes out.
      vi.stubGlobal('window', {});
      expect(transform()({ n: 'File Download', u: 'https://kurrentschrift.ink/tafel' })).toBeTruthy();
    } finally {
      vi.useRealTimers();
      vi.unstubAllGlobals();
    }
  });

  it('drops nothing on the public pages', () => {
    expect(transform()({ n: 'stayed_10s', u: 'https://kurrentschrift.ink/tafel' })).toBeTruthy();
    expect(transform()({ n: 'Outbound Link: Click', u: 'https://kurrentschrift.ink/administration' })).toBeTruthy();
  });

  it('drops every event sent from the admin, in any spelling the router accepts', () => {
    for (const path of ['/admin/missing', '/Admin/buchstaben', '/%61dmin/buchstaben?x=1']) {
      expect(
        transform()({ n: 'Outbound Link: Click', u: `https://kurrentschrift.ink${path}`, p: { url: 'https://github.com/' } }),
      ).toBeNull();
    }
    expect(transform()({ n: 'File Download', u: 'https://kurrentschrift.ink/ADMIN#x' })).toBeNull();
  });
});

describe('the admin rule', () => {
  it.each(ADMIN_CASES)('%s is the admin: %s — in the app and in the shell alike', (path, admin) => {
    expect(isAdminPath(path)).toBe(admin);
    expect(compiled().isAdmin(path)).toBe(admin);
  });
});
