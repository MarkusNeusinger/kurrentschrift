// Tolerant readers of the three /statistik answers (api/routers/stats.py).
//
// Each tile loads and fails on its own (docs/proposals/statistik-seite.md §7,
// „Keine Seiten-Sperre"), so a body the page does not understand must become
// that tile's „nicht verfügbar", never an exception that takes the page down.
// Tolerant means: a missing count reads as nothing counted, an unknown extra
// field (a newer API) is ignored. What is not an answer of THIS API — not an
// object, no `status` or one this page does not know (an error body, a proxy's
// page), `points` that is not a list — returns null: the tile says „Diese
// Zahlen sind gerade nicht verfügbar." This API never shipped without
// `status`, so there is no status-less legacy form to read (unlike anyplot's).
//
// Pure functions, no React: the decay table of the plan is pinned on these.

import type {
  MachineReaderPoint,
  MachineReaderTotals,
  SharedLinksDay,
  SharedLinksPage,
  SharedLinksPlatform,
  StatsStatus,
  VisitorPoint,
  VisitorTotals,
} from '@/lib/api/types';

type Obj = Record<string, unknown>;

const isObj = (v: unknown): v is Obj => typeof v === 'object' && v !== null && !Array.isArray(v);
// A real calendar day, not just its shape: `2026-13-20` would make the date formatters throw while rendering,
// and that takes the page down instead of one tile (Copilot review, PR #721).
const isDay = (v: unknown): v is string => {
  if (typeof v !== 'string' || !/^\d{4}-\d{2}-\d{2}$/.test(v)) return false;
  const d = new Date(`${v}T00:00:00Z`);
  return !Number.isNaN(d.getTime()) && d.toISOString().slice(0, 10) === v;
};
/** A count as the API writes it; anything else (missing, negative, a string) is nothing counted. */
const count = (v: unknown): number => (typeof v === 'number' && Number.isFinite(v) && v >= 0 ? Math.round(v) : 0);
const sum = (xs: readonly number[]): number => xs.reduce((a, b) => a + b, 0);

/** The window the API names, else the days it sent. */
const windowDays = (v: unknown, fallback: number): number => (count(v) > 0 ? count(v) : fallback);

export type TileAnswer<T> = { status: 'ok'; data: T } | { status: Exclude<StatsStatus, 'ok'> };

function statusOf(raw: Obj): StatsStatus | null {
  const s = raw.status;
  if (s === 'ok' || s === 'not_configured' || s === 'unavailable') return s;
  // No status (`{}`, `{"error": …}`, `{"detail": …}`) or an unknown one: not ours.
  return null;
}

/** The day entries of a list, oldest first; null when the field is missing or not a list — every `ok` answer of
 * this API carries its day list, so an `ok` without one is foreign, not empty (Copilot review, PR #721). */
function dayEntries(v: unknown): Obj[] | null {
  if (!Array.isArray(v)) return null;
  return v.filter((d): d is Obj => isObj(d) && isDay(d.date)).sort((a, b) => String(a.date).localeCompare(String(b.date)));
}

// --- Besuche ------------------------------------------------------------------

export type VisitorsView = {
  days: number;
  /** Whose days the points are — the Plausible site's zone; '' when the answer did not say. */
  timezone: string;
  engagedSince: string | null;
  points: VisitorPoint[];
  totals: VisitorTotals;
};

export function readVisitors(raw: unknown): TileAnswer<VisitorsView> | null {
  if (!isObj(raw)) return null;
  const status = statusOf(raw);
  if (status === null) return null;
  if (status !== 'ok') return { status };
  const entries = dayEntries(raw.points);
  if (entries === null) return null;
  const points: VisitorPoint[] = entries.map((p) => ({
    date: String(p.date),
    visitors: count(p.visitors),
    visits: count(p.visits),
    // Missing or null: not counted — never 0.
    engaged: typeof p.engaged === 'number' ? Math.min(count(p.engaged), count(p.visitors)) : null,
  }));
  const counted = points.filter((p) => p.engaged !== null);
  const t = isObj(raw.totals) ? raw.totals : null;
  const totals: VisitorTotals = t
    ? { engaged: count(t.engaged), visitors: count(t.visitors), counted_days: count(t.counted_days) }
    : {
        engaged: sum(counted.map((p) => p.engaged ?? 0)),
        visitors: sum(counted.map((p) => p.visitors)),
        counted_days: counted.length,
      };
  return {
    status: 'ok',
    data: {
      days: windowDays(raw.days, points.length),
      timezone: typeof raw.timezone === 'string' ? raw.timezone : '',
      engagedSince: isDay(raw.engaged_since) ? raw.engaged_since : null,
      points,
      totals,
    },
  };
}

// --- Maschinenleser -----------------------------------------------------------

export type MachineReadersView = {
  days: number;
  points: MachineReaderPoint[];
  totals: MachineReaderTotals;
  /** The verified reads of the three audiences together — the tile's main number. */
  verified: number;
};

/** A day's verified reads: the bar of the strip. `unverified` is never added in. */
export const machineDayValue = (p: MachineReaderPoint | MachineReaderTotals): number =>
  p.for_person + p.index_training + p.search;

export function readMachineReaders(raw: unknown): TileAnswer<MachineReadersView> | null {
  if (!isObj(raw)) return null;
  const status = statusOf(raw);
  if (status === null) return null;
  if (status !== 'ok') return { status };
  const entries = dayEntries(raw.points);
  if (entries === null) return null;
  const points: MachineReaderPoint[] = entries.map((p) => ({
    date: String(p.date),
    for_person: count(p.for_person),
    index_training: count(p.index_training),
    search: count(p.search),
    unverified: count(p.unverified),
  }));
  const t = isObj(raw.totals) ? raw.totals : null;
  const totals: MachineReaderTotals = t
    ? {
        for_person: count(t.for_person),
        index_training: count(t.index_training),
        search: count(t.search),
        unverified: count(t.unverified),
      }
    : {
        for_person: sum(points.map((p) => p.for_person)),
        index_training: sum(points.map((p) => p.index_training)),
        search: sum(points.map((p) => p.search)),
        unverified: sum(points.map((p) => p.unverified)),
      };
  return {
    status: 'ok',
    data: { days: windowDays(raw.days, points.length), points, totals, verified: machineDayValue(totals) },
  };
}

// --- Geteilte Links -----------------------------------------------------------

export type SharedLinksView = {
  days: number;
  verified: number;
  unverified: number;
  daily: SharedLinksDay[];
  platforms: SharedLinksPlatform[];
  pages: SharedLinksPage[];
};

export function readSharedLinks(raw: unknown): TileAnswer<SharedLinksView> | null {
  if (!isObj(raw)) return null;
  const status = statusOf(raw);
  if (status === null) return null;
  if (status !== 'ok') return { status };
  const entries = dayEntries(raw.days);
  if (entries === null) return null;
  const daily: SharedLinksDay[] = entries.map((d) => ({
    date: String(d.date),
    verified: count(d.verified),
    unverified: count(d.unverified),
  }));
  const list = (v: unknown): Obj[] => (Array.isArray(v) ? v.filter(isObj) : []);
  const platforms: SharedLinksPlatform[] = list(raw.platforms)
    .filter((p) => typeof p.platform === 'string')
    .map((p) => ({ platform: String(p.platform), verified: count(p.verified), unverified: count(p.unverified) }))
    .filter((p) => p.verified > 0);
  const pages: SharedLinksPage[] = list(raw.pages)
    .filter((p) => typeof p.page === 'string')
    .map((p) => ({
      page: String(p.page),
      route: typeof p.route === 'string' ? p.route : '',
      verified: count(p.verified),
      unverified: count(p.unverified),
    }))
    .filter((p) => p.verified > 0);
  return {
    status: 'ok',
    data: {
      days: windowDays(raw.window_days, daily.length),
      verified: count(raw.verified),
      unverified: count(raw.unverified),
      daily,
      platforms,
      pages,
    },
  };
}
