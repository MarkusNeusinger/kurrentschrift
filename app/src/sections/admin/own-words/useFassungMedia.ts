// The React side of `fassungMedia.ts`: who creates the store, who reads it.

import { createContext, useContext, useEffect, useState, useSyncExternalStore } from 'react';

import { createFassungMedia, type FassungMedia, type FassungMediaStore } from './fassungMedia';

export const FassungMediaCtx = createContext<FassungMediaStore | null>(null);

/** One store per mounted page. The hand is fixed for its lifetime — the page
 * is keyed by it — so two hands' pictures can never share one. */
export function useFassungMediaStore(hand: string): FassungMediaStore {
  const [store] = useState(() => createFassungMedia(hand));
  useEffect(() => () => store.dispose(), [store]);
  return store;
}

/** A Fassung's picture and paths, asked for as soon as `near` is true. `retry`
 * asks again for whichever of the two failed. */
export function useFassungMedia(
  strip: string,
  fassung: string,
  near: boolean,
): FassungMedia & { retry: () => void } {
  const store = useContext(FassungMediaCtx);
  if (!store) throw new Error('useFassungMedia must be used inside the own-words page');
  useEffect(() => {
    if (near) store.want(strip, fassung);
  }, [store, strip, fassung, near]);
  const media = useSyncExternalStore(store.subscribe, () => store.get(strip, fassung));
  return { ...media, retry: () => store.want(strip, fassung) };
}
