/**
 * What the app tells Plausible, and when: the pageview of every page and the visit's ten seconds
 * (`stayed_10s`). Nothing else — the set is closed, and the compiler refuses any other name
 * (`AnalyticsEvent`, the type of `window.plausible`). The script's own outbound-link and
 * file-download goals stay at the site's defaults, as in the sibling repo.
 *
 * Ported from the sibling repo's end state (anyplot `app/src/hooks/useAnalytics.ts`, #13046,
 * #13060, #13100, #13277), narrowed to what this site counts
 * (docs/proposals/statistik-seite.md §6):
 *
 * - The pageview is sent by hand from one place, the root route's `VisitTracker`; the script's own
 *   pageview capture is off (`autoCapturePageviews: false` in index.html). A 404 is a pageview
 *   under the address that was asked for — there is no `page_not_found` event any more.
 * - Nothing is sent on `/admin*` (owner decision E8): the owner's own visits to the PUBLIC pages
 *   count like anyone's, with no switch and no marker in the browser.
 * - Nothing is sent anywhere but on the live host (`inProduction`).
 * - Nothing is stored in the browser: the visit, the last pageview and the stay live in this
 *   module's memory, so the privacy page's „keine Cookies" stays true.
 * - The address sent carries no query but the campaign parameters Plausible reads. Some pages
 *   keep the visitor's typed word in the query (`/federprobe?text=`, `/lesen/vergleichen?text=`);
 *   it never leaves the browser through this module, and the script's own outbound-link and
 *   download events lose their query in `plausibleTransform` (index.html).
 */

import { beginStay, endStay, type StayAction } from './stay';

/** The live host: a preview, a local build and a test send nothing. */
export const SITE_HOST = 'kurrentschrift.ink';

const ORIGIN = `https://${SITE_HOST}`;

/**
 * The event the tracker sends by itself when the page has been in front of the visitor for ten
 * seconds of a visit (`./stay.ts`), with `input` `yes` or `no`. After a `no` it is sent once
 * more, with `yes`, at the visitor's first input later in the visit, so a visit sends one `yes`,
 * one `no`, or a `no` and then a `yes`. A `yes` also carries `actions`, the kinds of input that
 * made it count (`STAY_ACTIONS`, joined with `+` in their order), so a kind that starts to fire
 * by itself can be seen and left out of the count. The stats page counts the visitors with a
 * `yes` („Engagierter Besuch", docs/reference/glossar.md).
 */
export const STAYED_EVENT = 'stayed_10s';

/** The closed set of events this app sends. */
export const ANALYTICS_EVENTS = ['pageview', STAYED_EVENT] as const;

export type AnalyticsEvent = (typeof ANALYTICS_EVENTS)[number];

/**
 * The properties `stayed_10s` may carry: `input` from a closed pair, and `actions` only with a
 * `yes`, built from the closed `STAY_ACTIONS`. No free text, ever.
 */
export type StayedProps = { input: 'no' } | { input: 'yes'; actions: string };

/**
 * Whether `stayed_10s` keeps a visit from counting as bounced. It does not: the stats page
 * reads the event and its `input` itself, so Plausible's bounce rate and visit duration stay
 * what they were. Turning it on would make every visit that stays ten seconds an engaged one
 * for Plausible, with or without input, and give a one-page visit that stays a duration of
 * about ten seconds where it had none.
 */
export const STAYED_INTERACTIVE: boolean = false;

interface PlausibleOptions {
  url?: string;
  props?: StayedProps;
  interactive?: boolean;
}

declare global {
  interface Window {
    // The queueing stub from index.html; the script that drains the queue is loaded on the live
    // host only.
    plausible?: (event: AnalyticsEvent, options?: PlausibleOptions) => void;
    // Stamped by the shell's `plausibleTransform` for every event that goes out (`lastActivity`).
    plausibleSentAt?: number;
  }
}

/** Whether this is the live site. */
export function inProduction(): boolean {
  return typeof window !== 'undefined' && window.location.hostname === SITE_HOST;
}

/**
 * Whether a path is the admin's: `/admin` and everything under it, matched the way React Router
 * matches it — the first segment decoded and case-insensitive, so `/Admin/buchstaben` and
 * `/%61dmin/buchstaben`, which render the workbench, are the admin too. The shell's
 * `plausibleIsAdminPath` (index.html) is the same rule for the script's own events;
 * `plausibleInit.test.ts` holds the two to one table.
 */
export function isAdminPath(pathname: string): boolean {
  let first = pathname.split('/')[1] ?? '';
  try {
    first = decodeURIComponent(first);
  } catch {
    // A malformed escape: the router cannot decode it either, and it matches no admin route.
  }
  return first.toLowerCase() === 'admin';
}

/**
 * Whether nothing may be sent now: the admin is on screen (owner decision E8). Read from the
 * address at the moment of sending, so the ten seconds that end while the admin is open send
 * nothing either.
 */
export function analyticsMuted(): boolean {
  return typeof window !== 'undefined' && isAdminPath(window.location.pathname);
}

/** The query parameters Plausible reads a visit's source from; every other one stays home. */
const CAMPAIGN_PARAMS = [
  'ref',
  'source',
  'utm_source',
  'utm_medium',
  'utm_campaign',
  'utm_content',
  'utm_term',
] as const;

/**
 * The address a pageview is recorded under: the path as asked for, without the hash, and with
 * only the campaign parameters of the query (`CAMPAIGN_PARAMS`), in their fixed order.
 */
export function pageviewUrl(): string {
  const { pathname, search } = window.location;
  const params = new URLSearchParams(search);
  const kept = new URLSearchParams();
  for (const key of CAMPAIGN_PARAMS) {
    for (const value of params.getAll(key)) kept.append(key, value);
  }
  const query = kept.toString();
  return `${ORIGIN}${pathname}${query ? `?${query}` : ''}`;
}

// The path of the last pageview sent, for the whole app: a re-render or a query change on the
// same page (the Tafel's `?g=`, the Federprobe's `?text=`) is no new pageview.
let lastPageviewPath = '';

// A visit as Plausible counts it: it ends after 30 minutes without a pageview or an event.
// The same gap starts a new visit here, so "once per visit" means the same on both sides.
const VISIT_GAP_MS = 30 * 60 * 1000;
let lastSentAt = 0;

/**
 * When the last event went out, whoever sent it. The script's own outbound-link and download
 * goals keep Plausible's visit alive too; the shell's `plausibleTransform` (index.html) stamps
 * `window.plausibleSentAt` for every event it lets through, so a click at minute 20 keeps this
 * visit going as well.
 */
function lastActivity(): number {
  const stamp = typeof window !== 'undefined' ? window.plausibleSentAt : undefined;
  return Math.max(lastSentAt, typeof stamp === 'number' ? stamp : 0);
}

/** Forgets the last pageview, the visit and its stay. For tests: the state is the module's. */
export function forgetVisit(): void {
  lastPageviewPath = '';
  lastSentAt = 0;
  if (typeof window !== 'undefined') delete window.plausibleSentAt;
  endStay();
}

/**
 * Notes that something is being sent now. A long silence before it began a new visit, whose
 * ten seconds start to count.
 */
function noteSent(now: number): void {
  if (now - lastActivity() > VISIT_GAP_MS) beginStay(now, sendStayed);
  lastSentAt = now;
}

/**
 * Sends `stayed_10s`: the page has been in front of the visitor for ten seconds of this visit.
 * `actions` are the kinds of input used in that time, in their fixed order: none sends `input`
 * `no`; any sends `input` `yes` and `actions` with the kinds joined by `+`. A second call, with
 * the one kind of that input, comes at the first input after a moment that came without one.
 *
 * Nothing is sent once the visit is over for Plausible, which is 30 minutes after the last
 * thing sent: ten seconds collected across a long pause, or an input after it, would open a
 * visit of their own there, one without a page. Nor on the admin, nor anywhere but on the live
 * site: the moment comes from a timer, long after the pageview that was checked. Each call is
 * checked when it comes: after a `no` kept back on the admin, an input back on a public page
 * still sends its `yes`. An input on the admin is used up and sends nothing.
 */
function sendStayed(actions: readonly StayAction[]): void {
  const now = Date.now();
  if (!inProduction() || analyticsMuted() || now - lastActivity() > VISIT_GAP_MS) return;
  lastSentAt = now;
  const props: StayedProps =
    actions.length > 0 ? { input: 'yes', actions: actions.join('+') } : { input: 'no' };
  try {
    window.plausible?.(STAYED_EVENT, {
      // The page the moment came on, without its query: the event belongs to the visit, not
      // to a campaign, and a typed word in the query stays home.
      url: `${ORIGIN}${window.location.pathname}`,
      props,
      ...(STAYED_INTERACTIVE ? {} : { interactive: false }),
    });
  } catch {
    // An analytics call is never the reason a page fails.
  }
}

/**
 * Records the page again after the browser brought it back from its back-forward cache: the
 * visitor came back to it, which is a pageview, though the address is the last one sent. The
 * script's own `pageshow` pageview belongs to the auto-capture this app turns off.
 */
export function trackRestoredPageview(): void {
  lastPageviewPath = '';
  trackPageview();
}

/**
 * Records the page the address names now, at once. Called from one place only: the root route's
 * `VisitTracker`, on every navigation. On the admin it sends nothing and forgets the last
 * pageview, so the way back from the admin to the page before it is a new pageview.
 */
export function trackPageview(): void {
  if (!inProduction()) return;
  if (analyticsMuted()) {
    lastPageviewPath = '';
    return;
  }
  const { pathname } = window.location;
  if (pathname === lastPageviewPath) return;
  lastPageviewPath = pathname;

  noteSent(Date.now());
  try {
    window.plausible?.('pageview', { url: pageviewUrl() });
  } catch {
    // An analytics call is never the reason a page fails — least of all the 404's, which is
    // also the fallback of the router's error boundary.
  }
}
