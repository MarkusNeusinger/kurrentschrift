// Tolerant readers of the three /statistik answers (api/routers/stats.py).
//
// Each tile loads and fails on its own (docs/proposals/statistik-seite.md §7,
// „Keine Seiten-Sperre"), so a body the page does not understand must become
// that tile's „nicht verfügbar", never an exception that takes the page down.
// And like anyplot's readers these tolerate the OLDER and the NEWER API shape:
// a missing field reads as nothing counted, an unknown extra field is ignored,
// an answer without `status` (an API older than the status field) is read for
// its numbers. What cannot be read at all — not an object, a status this page
// does not know, `points` that is not a list — returns null: the tile says
// „Diese Zahlen sind gerade nicht verfügbar."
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
const isDay = (v: unknown): v is string => typeof v === 'string' && /^\d{4}-\d{2}-\d{2}$/.test(v);
/** A count as the API writes it; anything else (missing, negative, a string) is nothing counted. */
const count = (v: unknown): number => (typeof v === 'number' && Number.isFinite(v) && v >= 0 ? Math.round(v) : 0);
const firstCount = (o: Obj, keys: readonly string[]): number => {
  for (const k of keys) if (typeof o[k] === 'number') return count(o[k]);
  return 0;
};
const sum = (xs: readonly number[]): number => xs.reduce((a, b) => a + b, 0);

/** The window the API names, else the days it sent. */
const windowDays = (v: unknown, fallback: number): number => (count(v) > 0 ? count(v) : fallback);

export type TileAnswer<T> = { status: 'ok'; data: T } | { status: Exclude<StatsStatus, 'ok'> };

function statusOf(raw: Obj): StatsStatus | null {
  const s = raw.status;
  // An API older than the status field answered with numbers or not at all.
  if (s === undefined) return 'ok';
  if (s === 'ok' || s === 'not_configured' || s === 'unavailable') return s;
  return null;
}

/** The day entries of a list, oldest first; null when the field is not a list. */
function dayEntries(v: unknown): Obj[] | null {
  if (v === undefined) return [];
  if (!Array.isArray(v)) return null;
  return v.filter((d): d is Obj => isObj(d) && isDay(d.date)).sort((a, b) => String(a.date).localeCompare(String(b.date)));
}

// --- Besuche ------------------------------------------------------------------

export type VisitorsView = {
  days: number;
  /** Whose days the points are — the Plausible site's zone; '' when an older API did not say. */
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
    // Missing (an API before the engaged count) or null: not counted — never 0.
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
  /**
   * No read carries Cloudflare's verdict yet, but named vendors did read: the
   * tile shows those reads in ONE neutral line and calls nothing unconfirmed
   * (plan §7 decay table). The vendors themselves stay the owner's (§11 E4),
   * so the line rests on `totals`, not on a vendor list.
   */
  neutral: boolean;
};

const verifiedOf = (p: MachineReaderTotals): number => p.for_person + p.index_training + p.search;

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
  const verified = verifiedOf(totals);
  return {
    status: 'ok',
    data: {
      days: windowDays(raw.days, points.length),
      points,
      totals,
      verified,
      neutral: verified === 0 && totals.unverified > 0,
    },
  };
}

/** A day's bar: the verified reads — or, in the neutral case, every counted read. */
export const machineDayValue = (p: MachineReaderPoint, neutral: boolean): number =>
  neutral ? p.unverified : verifiedOf(p);

// --- Geteilte Links -----------------------------------------------------------

export type SharedLinksView = {
  days: number;
  verified: number;
  unverified: number;
  daily: SharedLinksDay[];
  platforms: SharedLinksPlatform[];
  pages: SharedLinksPage[];
  /**
   * An API without the verdict split (anyplot's older form: one count per
   * day and platform). Then `verified` holds that plain count, nothing is
   * „ohne Bestätigung", and the tile names it neutrally „nach Plattform: …".
   */
  legacy: boolean;
};

// The count fields an older answer used where this one has `verified`.
const LEGACY_COUNT = ['count', 'shares', 'total', 'requests'] as const;

export function readSharedLinks(raw: unknown): TileAnswer<SharedLinksView> | null {
  if (!isObj(raw)) return null;
  const status = statusOf(raw);
  if (status === null) return null;
  if (status !== 'ok') return { status };
  const legacy = typeof raw.verified !== 'number';
  const main = (o: Obj): number => (legacy ? firstCount(o, ['verified', ...LEGACY_COUNT]) : count(o.verified));
  const side = (o: Obj): number => (legacy ? 0 : count(o.unverified));
  const entries = dayEntries(raw.days);
  if (entries === null) return null;
  const daily: SharedLinksDay[] = entries.map((d) => ({ date: String(d.date), verified: main(d), unverified: side(d) }));
  const list = (v: unknown): Obj[] => (Array.isArray(v) ? v.filter(isObj) : []);
  const platforms: SharedLinksPlatform[] = list(raw.platforms)
    .filter((p) => typeof p.platform === 'string')
    .map((p) => ({ platform: String(p.platform), verified: main(p), unverified: side(p) }))
    .filter((p) => p.verified > 0);
  const pages: SharedLinksPage[] = list(raw.pages)
    .filter((p) => typeof p.page === 'string')
    .map((p) => ({
      page: String(p.page),
      route: typeof p.route === 'string' ? p.route : '',
      verified: main(p),
      unverified: side(p),
    }))
    .filter((p) => p.verified > 0);
  const verified = legacy
    ? typeof raw.total === 'number'
      ? count(raw.total)
      : sum(daily.map((d) => d.verified))
    : count(raw.verified);
  return {
    status: 'ok',
    data: {
      days: windowDays(raw.window_days, daily.length),
      verified,
      unverified: legacy ? 0 : count(raw.unverified),
      daily,
      platforms,
      pages,
      legacy,
    },
  };
}
