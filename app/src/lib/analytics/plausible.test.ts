// @vitest-environment jsdom
//
// What reaches Plausible, against a stubbed `window.plausible`. The `stayed_10s` and pageview
// cases are ported from the sibling repo (anyplot `app/src/hooks/useAnalytics.test.ts`, the
// `stayed_10s`, `trackPageview` and `muted` blocks); its other events do not exist here, and
// its mute switch is this site's `/admin*` rule (owner decision E8).

import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';

import {
  ANALYTICS_EVENTS,
  analyticsMuted,
  forgetVisit,
  inProduction,
  isAdminPath,
  pageviewUrl,
  STAYED_EVENT,
  STAYED_INTERACTIVE,
  trackPageview,
} from './plausible';
import { noteStayInput, setStayActive, STAY_ACTIONS, STAY_MS } from './stay';
import shell from '../../../index.html?raw';

const originalLocation = window.location;

/** The shell's own `plausibleTransform` (index.html), compiled from its text. */
const shellTransform: (payload: { n: string; u?: string }) => unknown = new Function(
  ['plausibleIsAdminPath', 'plausibleTransform']
    .map((name) => {
      const match = shell.match(new RegExp(`function ${name}\\(\\w+\\) \\{[\\s\\S]*?\\n {6}\\}`));
      if (!match) throw new Error(`index.html has no ${name}`);
      return match[0];
    })
    .join('\n') + '\nreturn plausibleTransform;',
)();

/** The script sends one of its own goals now, through the shell's transform. */
function scriptGoal() {
  shellTransform({ n: 'Outbound Link: Click', u: `https://kurrentschrift.ink${window.location.pathname}` });
}

/** The browser at `pathname` + `search` on a host: production unless told otherwise. */
function at(pathname: string, search = '', hostname = 'kurrentschrift.ink') {
  Object.defineProperty(window, 'location', {
    value: { ...originalLocation, hostname, pathname, search },
    writable: true,
    configurable: true,
  });
}

function calls() {
  return vi.mocked(window.plausible!).mock.calls;
}

function pageviews() {
  return calls()
    .filter(([event]) => event === 'pageview')
    .map(([, options]) => options?.url);
}

function stayed() {
  return calls().filter(([event]) => event === STAYED_EVENT);
}

/** Puts the page in front of the visitor, or takes it away. */
function page(active: boolean) {
  vi.spyOn(document, 'visibilityState', 'get').mockReturnValue(active ? 'visible' : 'hidden');
  vi.spyOn(document, 'hasFocus').mockReturnValue(active);
}

const no = (path = '/schriftkunde') => [
  STAYED_EVENT,
  { url: `https://kurrentschrift.ink${path}`, props: { input: 'no' }, interactive: false },
];
const yes = (actions: string, path = '/schriftkunde') => [
  STAYED_EVENT,
  { url: `https://kurrentschrift.ink${path}`, props: { input: 'yes', actions }, interactive: false },
];

beforeEach(() => {
  window.plausible = vi.fn();
  forgetVisit();
  vi.useFakeTimers();
  vi.setSystemTime(new Date('2026-12-19T08:00:00Z'));
  page(true);
});

afterEach(() => {
  forgetVisit();
  vi.useRealTimers();
  vi.restoreAllMocks();
  delete window.plausible;
  Object.defineProperty(window, 'location', {
    value: originalLocation,
    writable: true,
    configurable: true,
  });
});

describe('the closed set', () => {
  it('holds the pageview and the ten seconds, nothing else', () => {
    expect(ANALYTICS_EVENTS).toEqual(['pageview', 'stayed_10s']);
  });

  it('counts on the live host only', () => {
    at('/', '', 'kurrentschrift.ink');
    expect(inProduction()).toBe(true);
    for (const host of ['localhost', 'www.kurrentschrift.ink', 'kurrentschrift-app-xyz.a.run.app']) {
      at('/', '', host);
      expect(inProduction()).toBe(false);
    }
  });

  it('is silent on the admin and nowhere else', () => {
    for (const path of [
      '/admin',
      '/admin/',
      '/admin/buchstaben',
      '/admin/eigenhand',
      // React Router matches case-insensitively and decodes segments: these render the workbench.
      '/Admin/buchstaben',
      '/%61dmin/buchstaben',
    ]) {
      expect(isAdminPath(path)).toBe(true);
    }
    for (const path of ['/', '/administration', '/impressum', '/schreiben/uebungsblatt']) {
      expect(isAdminPath(path)).toBe(false);
    }
    at('/admin/woerter');
    expect(analyticsMuted()).toBe(true);
    at('/lesen');
    expect(analyticsMuted()).toBe(false);
  });
});

describe('trackPageview', () => {
  it('does not call plausible in non-production', () => {
    at('/schriftkunde', '', 'localhost');
    trackPageview();
    expect(window.plausible).not.toHaveBeenCalled();
  });

  it('sends the pageview at once, with the address and nothing else', () => {
    at('/impressum');
    trackPageview();
    expect(calls()).toEqual([['pageview', { url: 'https://kurrentschrift.ink/impressum' }]]);
  });

  it('records a 404 under the address that was asked for', () => {
    at('/gibt-es-nicht');
    trackPageview();
    expect(pageviews()).toEqual(['https://kurrentschrift.ink/gibt-es-nicht']);
  });

  it('sends each page once: a re-render or a query change on the same page is no new pageview', () => {
    at('/tafel');
    trackPageview();
    trackPageview();
    at('/tafel', '?g=a');
    trackPageview();
    expect(pageviews()).toHaveLength(1);

    // A page visited again after another one is a new pageview.
    at('/quiz');
    trackPageview();
    at('/tafel');
    trackPageview();
    expect(pageviews()).toEqual([
      'https://kurrentschrift.ink/tafel',
      'https://kurrentschrift.ink/quiz',
      'https://kurrentschrift.ink/tafel',
    ]);
  });

  it('keeps a typed word home: only the campaign parameters of the query are sent', () => {
    at('/federprobe', '?text=Liebe+Grete&size=gross&utm_source=newsletter&ref=forum&utm_campaign=x');
    expect(pageviewUrl()).toBe(
      'https://kurrentschrift.ink/federprobe?ref=forum&utm_source=newsletter&utm_campaign=x',
    );
    at('/lesen/vergleichen', '?text=Haus');
    expect(pageviewUrl()).toBe('https://kurrentschrift.ink/lesen/vergleichen');
  });
});

describe('the admin', () => {
  it('sends no pageview on the admin, and the next public page counts', () => {
    at('/admin/buchstaben');
    trackPageview();
    expect(window.plausible).not.toHaveBeenCalled();

    at('/schriftkunde');
    trackPageview();
    expect(pageviews()).toEqual(['https://kurrentschrift.ink/schriftkunde']);
  });

  it('records the page before the admin again when the owner comes back to it', () => {
    // The admin is a page all the same: the way back is a new pageview, not a repeat.
    at('/impressum');
    trackPageview();
    at('/admin');
    trackPageview();
    at('/impressum');
    trackPageview();
    expect(pageviews()).toEqual([
      'https://kurrentschrift.ink/impressum',
      'https://kurrentschrift.ink/impressum',
    ]);
  });
});

describe('stayed_10s', () => {
  it('is sent ten seconds after the pageview that began the visit, and not again for its next page', () => {
    at('/schriftkunde');
    trackPageview();

    vi.advanceTimersByTime(STAY_MS - 1);
    expect(stayed()).toEqual([]);
    vi.advanceTimersByTime(1);
    // While it is measured, it keeps no visit from counting as bounced.
    expect(STAYED_INTERACTIVE).toBe(false);
    expect(stayed()).toEqual([no()]);

    // A second page of the same visit does not start the clock again.
    at('/lesen');
    trackPageview();
    vi.advanceTimersByTime(5 * 60_000);
    expect(stayed()).toHaveLength(1);
  });

  it('keeps counting through the visit: a second page after five seconds changes nothing', () => {
    at('/schriftkunde');
    trackPageview();
    vi.advanceTimersByTime(5_000);
    at('/lesen');
    trackPageview();
    vi.advanceTimersByTime(4_999);
    expect(stayed()).toEqual([]);

    // Ten seconds after the visit began, on the page the moment came on.
    vi.advanceTimersByTime(1);
    expect(stayed()).toEqual([no('/lesen')]);
  });

  it('says when the visitor used a pointer, a finger or a key in those seconds, and which', () => {
    at('/schriftkunde');
    trackPageview();
    vi.advanceTimersByTime(2_000);
    noteStayInput('key');
    vi.advanceTimersByTime(8_000);

    expect(stayed()).toEqual([yes('key')]);

    // That is the visit's one event: more input sends nothing more.
    noteStayInput('key');
    vi.advanceTimersByTime(60_000);
    expect(stayed()).toHaveLength(1);
  });

  it('names every kind of input in those seconds once, in the fixed order, joined with +', () => {
    at('/schriftkunde');
    trackPageview();
    noteStayInput('wheel');
    noteStayInput('press');
    noteStayInput('move');
    noteStayInput('wheel');
    noteStayInput('press');
    vi.advanceTimersByTime(STAY_MS);

    expect(stayed()).toEqual([yes('move+press+wheel')]);
  });

  it('carries props from the closed sets only', () => {
    at('/schriftkunde');
    trackPageview();
    for (const action of STAY_ACTIONS) noteStayInput(action);
    vi.advanceTimersByTime(STAY_MS);

    const [[, options]] = stayed();
    expect(Object.keys(options?.props ?? {}).sort()).toEqual(['actions', 'input']);
    expect(options?.props).toEqual({ input: 'yes', actions: STAY_ACTIONS.join('+') });
  });

  it('is sent once more, with yes, at the first input after ten seconds without one', () => {
    // Someone opens a page, fetches a coffee, then clicks around: they count all the same.
    at('/schriftkunde');
    trackPageview();
    vi.advanceTimersByTime(STAY_MS);
    vi.advanceTimersByTime(3 * 60_000);
    // On a second page of the same visit.
    at('/tafel');
    trackPageview();
    noteStayInput('press');

    // The `no` names no kind; the late `yes` names the one kind of the input that sent it.
    expect(stayed()).toEqual([no(), yes('press', '/tafel')]);

    noteStayInput('click');
    vi.advanceTimersByTime(60_000);
    noteStayInput('key');
    expect(stayed()).toHaveLength(2);
  });

  it('counts the script’s own events as keeping the visit alive', () => {
    // An outbound click at minute 20 (through the shell's transform) keeps Plausible's visit
    // going, so a page at minute 31 is the same visit: its waiting `yes` goes out at once.
    at('/schriftkunde');
    trackPageview();
    vi.advanceTimersByTime(STAY_MS);
    vi.advanceTimersByTime(20 * 60_000);
    scriptGoal();
    vi.advanceTimersByTime(11 * 60_000);
    at('/tafel');
    trackPageview();
    noteStayInput('key');

    expect(stayed()).toEqual([no(), yes('key', '/tafel')]);
  });

  it('lets a script goal after a lapsed visit begin the new one, with its own ten seconds', () => {
    // The first visit stays and acts; then 31 minutes of silence; an outbound click opens a new
    // visit for Plausible, and it must open one here too, or the next page's ten seconds and
    // input would never be told.
    at('/schriftkunde');
    trackPageview();
    noteStayInput('click');
    vi.advanceTimersByTime(STAY_MS);
    expect(stayed()).toEqual([yes('click')]);

    vi.advanceTimersByTime(31 * 60_000);
    scriptGoal();
    at('/tafel');
    trackPageview();
    noteStayInput('key');
    vi.advanceTimersByTime(STAY_MS);

    expect(stayed()).toEqual([yes('click'), yes('key', '/tafel')]);
  });

  it('registers its one lapse rule for the shell, which tolerates its absence before boot', () => {
    const hook = window.plausibleNoteSent;
    expect(typeof hook).toBe('function');
    try {
      delete window.plausibleNoteSent;
      expect(() => scriptGoal()).not.toThrow();
    } finally {
      window.plausibleNoteSent = hook;
    }
  });

  it('sends no yes for an input after the visit is over for Plausible', () => {
    at('/schriftkunde');
    trackPageview();
    vi.advanceTimersByTime(STAY_MS);
    // More than 30 minutes after the `no`, the last thing sent.
    vi.advanceTimersByTime(31 * 60_000);
    noteStayInput('key');

    expect(stayed()).toEqual([no()]);
  });

  it('waits for the new visit’s own ten seconds, not for the input the visit before lacked', () => {
    at('/schriftkunde');
    trackPageview();
    vi.advanceTimersByTime(STAY_MS);
    vi.advanceTimersByTime(45 * 60_000);

    at('/quiz');
    trackPageview();
    vi.advanceTimersByTime(2_000);
    noteStayInput('touch');
    // Two seconds into the new visit: no late `yes` for the one before.
    expect(stayed()).toHaveLength(1);

    vi.advanceTimersByTime(8_000);
    expect(stayed()).toEqual([no(), yes('touch', '/quiz')]);
  });

  it('sends the yes of an input back on a public page after a no the admin kept back', () => {
    at('/schriftkunde');
    trackPageview();
    at('/admin');
    trackPageview();
    vi.advanceTimersByTime(STAY_MS);
    expect(stayed()).toEqual([]);

    at('/schriftkunde');
    trackPageview();
    noteStayInput('click');
    expect(stayed()).toEqual([yes('click')]);
  });

  it('uses up an input on the admin, and sends nothing for it', () => {
    at('/schriftkunde');
    trackPageview();
    vi.advanceTimersByTime(STAY_MS);
    at('/admin/woerter');
    noteStayInput('key');
    at('/schriftkunde');
    noteStayInput('key');

    expect(stayed()).toEqual([no()]);
  });

  it('is not sent for a page that is never in front of the visitor', () => {
    page(false);
    at('/schriftkunde');
    trackPageview();
    vi.advanceTimersByTime(10 * 60_000);

    expect(stayed()).toEqual([]);
  });

  it('is not sent once the visit is over for Plausible', () => {
    // Four seconds, an hour in another tab, six more: together ten, but 30 minutes after
    // the pageview the visit ended, and the event would open one of its own, without a page.
    at('/schriftkunde');
    trackPageview();
    vi.advanceTimersByTime(4_000);
    setStayActive(false, Date.now());
    vi.advanceTimersByTime(60 * 60_000);
    setStayActive(true, Date.now());
    vi.advanceTimersByTime(60_000);

    expect(stayed()).toEqual([]);
  });

  it('starts again with the next visit', () => {
    at('/schriftkunde');
    trackPageview();
    vi.advanceTimersByTime(STAY_MS);
    expect(stayed()).toHaveLength(1);

    // More than 30 minutes without anything sent, then a page: a new visit.
    vi.advanceTimersByTime(45 * 60_000);
    at('/quiz');
    trackPageview();
    vi.advanceTimersByTime(STAY_MS);

    expect(stayed()).toHaveLength(2);
  });

  it('is not sent while the admin is on screen', () => {
    at('/schriftkunde');
    trackPageview();
    at('/admin/eigenhand');
    vi.advanceTimersByTime(STAY_MS);
    vi.advanceTimersByTime(60_000);

    expect(stayed()).toEqual([]);
  });

  it('is not sent anywhere but on the live site, whatever the page was ten seconds before', () => {
    // The moment comes from a timer, so the pageview's own check is long past by then.
    at('/schriftkunde');
    trackPageview();
    at('/schriftkunde', '', 'localhost');
    vi.advanceTimersByTime(60_000);

    expect(stayed()).toEqual([]);
  });

  it('never sends the query: the event belongs to the page, not to what was typed', () => {
    at('/federprobe', '?text=Grete');
    trackPageview();
    vi.advanceTimersByTime(STAY_MS);
    expect(stayed()).toEqual([no('/federprobe')]);
  });
});
