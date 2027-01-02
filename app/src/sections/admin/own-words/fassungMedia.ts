// The pictures and paths behind the start page — fetched once per FASSUNG and
// shared by every word on it.
//
// A strip carries up to five words, and they need not stand together: sorted by
// word, the copies of one word come from as many strips, and the words of one
// strip are spread over the page. A request per tile would fetch the same path
// list five times and have the server cut the same picture five times; the
// dialog would ask once more. So the tiles ask this store, and it asks the
// server once.
//
// These pixels are the reserved own-hand dataset (`useStripImage.ts` says how
// they travel), so the store lives exactly as long as the page: `dispose`
// revokes every object URL and forgets everything.
//
// A plain object rather than state in a component, because the tiles that need
// the same Fassung have no parent of their own in common but the whole page,
// and every loaded picture would re-render all of them.

import { fetchEigenhandStrip, getEigenhandPfade } from '@/lib/api';
import { isHeldStrip } from '@/sections/admin/eigenhand/heldStrips';
import { bahnenOf, type EigenhandBahn } from '@/sections/admin/eigenhand/pfadBahnen';
import { apiErrorText, type ApiErrorText } from '@/sections/admin/shell/apiErrorText';

export type FassungMedia = {
  /** The whole strip, without its printed ruling; null until it is here. */
  url: string | null;
  imageError: ApiErrorText | null;
  /** The stored paths; null while unknown, an empty list where there are none. */
  paths: EigenhandBahn[] | null;
  pathError: ApiErrorText | null;
};

const NOTHING: FassungMedia = { url: null, imageError: null, paths: null, pathError: null };

// A fast scroll through a few hundred words would otherwise put a few hundred
// requests on the wire at once, past the API's burst allowance.
const PARALLEL = 6;
const RETRY = { retries: 3 };

export type FassungMediaStore = ReturnType<typeof createFassungMedia>;

export function createFassungMedia(hand: string) {
  const media = new Map<string, FassungMedia>();
  const asked = new Set<string>();
  const turns = new Map<string, number>();
  const listeners = new Set<() => void>();
  const waiting: Array<() => Promise<void>> = [];
  let running = 0;
  // Every answer checks the life it was asked in: one that arrives after the
  // page is gone must neither store anything nor create an object URL.
  let life = {};

  const keyOf = (strip: string, fassung: string): string => `${strip}/${fassung}`;

  const put = (key: string, part: Partial<FassungMedia>): void => {
    media.set(key, { ...(media.get(key) ?? NOTHING), ...part });
    for (const listener of listeners) listener();
  };

  const next = (): void => {
    while (running < PARALLEL) {
      const job = waiting.shift();
      if (!job) return;
      running += 1;
      void job().finally(() => {
        running -= 1;
        next();
      });
    }
  };

  const ask = (token: string, job: (alive: () => boolean) => Promise<void>): void => {
    if (asked.has(token)) return;
    asked.add(token);
    const born = life;
    const alive = (): boolean => born === life;
    waiting.push(async () => {
      if (alive()) await job(alive);
    });
    next();
  };

  const loadPaths = (strip: string, fassung: string): void => {
    const key = keyOf(strip, fassung);
    // Not even asked for: what nobody may see yet must not reach the browser.
    if (isHeldStrip(hand, strip)) return;
    ask(`paths ${key}`, (alive) => {
      // A read that started before a save may answer after the one that started
      // behind it, and would then put the old path back on screen.
      const turn = (turns.get(key) ?? 0) + 1;
      turns.set(key, turn);
      const newest = (): boolean => alive() && turns.get(key) === turn;
      return getEigenhandPfade(hand, strip, fassung, RETRY)
        .then((list) => {
          if (newest()) put(key, { paths: bahnenOf(list.pfade), pathError: null });
        })
        .catch((err: unknown) => {
          if (!newest()) return;
          asked.delete(`paths ${key}`);
          put(key, { pathError: apiErrorText(err) });
        });
    });
  };

  return {
    subscribe(listener: () => void): () => void {
      listeners.add(listener);
      return () => void listeners.delete(listener);
    },

    get: (strip: string, fassung: string): FassungMedia => media.get(keyOf(strip, fassung)) ?? NOTHING,

    /** Ask for a Fassung's picture and paths — once, however often it is called.
     * What failed counts as not asked, so the next call is the second try: a
     * word opened large asks again, and so does its retry button. */
    want(strip: string, fassung: string): void {
      const key = keyOf(strip, fassung);
      ask(`image ${key}`, (alive) =>
        fetchEigenhandStrip(hand, strip, fassung, undefined, true, false, RETRY)
          .then((blob) => {
            if (alive()) put(key, { url: URL.createObjectURL(blob), imageError: null });
          })
          .catch((err: unknown) => {
            if (!alive()) return;
            asked.delete(`image ${key}`);
            put(key, { imageError: apiErrorText(err) });
          }),
      );
      loadPaths(strip, fassung);
    },

    /** Read a Fassung's paths again after one of them was drawn. The old ones
     * stay on screen until the new ones are here. */
    refreshPaths(strip: string, fassung: string): void {
      asked.delete(`paths ${keyOf(strip, fassung)}`);
      loadPaths(strip, fassung);
    },

    dispose(): void {
      life = {};
      for (const { url } of media.values()) if (url) URL.revokeObjectURL(url);
      media.clear();
      asked.clear();
      waiting.length = 0;
    },
  };
}
