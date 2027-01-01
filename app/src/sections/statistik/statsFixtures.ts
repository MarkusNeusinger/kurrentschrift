// Answers of the three /statistik routes for the tests (readers.test.ts,
// StatistikView.test.tsx) — shaped like api/routers/stats.py writes them.
// Test data only: nothing in the app imports this module.

/** The 28 days of a window ending on 2026-12-20, oldest first. */
export function windowDates(last = '2026-12-20', days = 28): string[] {
  const end = new Date(`${last}T00:00:00Z`).getTime();
  return Array.from({ length: days }, (_, i) => new Date(end - (days - 1 - i) * 86_400_000).toISOString().slice(0, 10));
}

/** Visitors: engaged counted from 2026-12-10 (the last 11 days), 3 engaged and 10 visitors a day. */
export function visitorsAnswer() {
  const points = windowDates().map((date) => ({
    date,
    visitors: 10,
    visits: 12,
    engaged: date >= '2026-12-10' ? 3 : null,
  }));
  return {
    status: 'ok',
    days: 28,
    timezone: 'Europe/Zurich',
    engaged_since: '2026-12-10',
    points,
    totals: { engaged: 33, visitors: 110, counted_days: 11 },
    generated_at: '2026-12-20T12:00:00Z',
  };
}

/** Machine readers: 1 · 2 · 3 verified a day and 4 unverified; or nothing; or only the unverified. */
export function machineAnswer({ empty = false, noVerdict = false } = {}) {
  const [person, index, search] = empty || noVerdict ? [0, 0, 0] : [1, 2, 3];
  const unverified = empty ? 0 : 4;
  const points = windowDates().map((date) => ({
    date,
    for_person: person,
    index_training: index,
    search,
    unverified,
  }));
  return {
    status: 'ok',
    days: 28,
    points,
    totals: { for_person: 28 * person, index_training: 28 * index, search: 28 * search, unverified: 28 * unverified },
    generated_at: '2026-12-20T12:00:00Z',
  };
}

/** Shared links: 5 verified (Telegram 3, Mastodon 2), 7 unverified; or nothing. */
export function sharedAnswer({ empty = false } = {}) {
  const dates = windowDates();
  return {
    status: 'ok',
    window_days: 28,
    verified: empty ? 0 : 5,
    unverified: empty ? 0 : 7,
    days: dates.map((date, i) => ({
      date,
      verified: !empty && i >= 23 ? 1 : 0,
      unverified: !empty && i === 27 ? 7 : 0,
    })),
    platforms: empty
      ? []
      : [
          { platform: 'telegram', verified: 3, unverified: 0 },
          { platform: 'mastodon', verified: 2, unverified: 0 },
        ],
    pages: empty ? [] : [{ page: 'federprobe', route: '/federprobe', verified: 5, unverified: 7 }],
    generated_at: '2026-12-20T12:00:00Z',
  };
}
