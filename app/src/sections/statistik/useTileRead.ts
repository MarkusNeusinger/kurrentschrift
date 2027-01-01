// One tile's read: fetch its route, read the body tolerantly, keep the
// result. Each tile runs its own — there is no page lock (plan §7): the header
// and the intro stand at once, and a tile that fails takes nobody with it.

import { useEffect, useState } from 'react';

import { getStatsTile, type StatsTile } from '@/lib/api/endpoints';

import type { TileAnswer } from './readers';

export type TileRead<T> = { phase: 'loading' } | { phase: 'failed' } | { phase: 'done'; answer: TileAnswer<T> };

// One retry rides out a dropped connection or a 502 while an instance starts;
// the API itself answers a slow service with `unavailable` after a few
// seconds (api/stats_cache.py WAIT_S), so a longer budget buys nothing.
const RETRY = { retries: 1 } as const;

export function useTileRead<T>(tile: StatsTile, read: (raw: unknown) => TileAnswer<T> | null): TileRead<T> {
  const [state, setState] = useState<TileRead<T>>({ phase: 'loading' });
  useEffect(() => {
    const controller = new AbortController();
    getStatsTile(tile, controller.signal, RETRY)
      .then((raw) => {
        const answer = read(raw);
        setState(answer === null ? { phase: 'failed' } : { phase: 'done', answer });
      })
      .catch(() => {
        // A tile that went away is not a failure worth a state change.
        if (!controller.signal.aborted) setState({ phase: 'failed' });
      });
    return () => controller.abort();
  }, [tile, read]);
  return state;
}
