// The store behind the pictures. What it promises and no screen would show when
// it breaks: one request per Fassung however many words ask, never more than a
// handful at once, no path of a word whose test is open, and not one object URL
// of the reserved pixels left behind.

import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';

import type { EigenhandPfad } from '@/lib/api/types';

import { createFassungMedia } from './fassungMedia';

const fetchStrip = vi.fn();
const readPfade = vi.fn();

vi.mock('@/lib/api', () => ({
  fetchEigenhandStrip: (...args: unknown[]) => fetchStrip(...args),
  getEigenhandPfade: (...args: unknown[]) => readPfade(...args),
}));

const HAND = 'wegwerf-suetterlin';

const pfad = (word: string): EigenhandPfad => ({
  box_index: 0,
  word,
  status: 'ok',
  grund: null,
  detail: null,
  strokes: [
    [
      [0, 0],
      [1, 1],
    ],
  ],
  letter_spans: null,
  registration_px: { tx: 0, ty: 0, baseline_row: 100 },
  xh_px: 40,
  verfahren: 'tintenpfad',
  konfiguration: {},
  meta: {},
  erzeugt_am: '2026-09-19',
  flecken_n: 0,
});

const answer = (word: string) => ({ hand: HAND, strip: 'S0001', fassung: 'F01', format: 2, pfade: [pfad(word)], boxes: [] });

/** Lets every answered promise run its course. */
const settle = async (): Promise<void> => {
  for (let i = 0; i < 10; i += 1) await Promise.resolve();
};

/** A promise answered by hand, for the order of two answers. */
function deferred<T>() {
  let resolve!: (value: T) => void;
  const promise = new Promise<T>((done) => {
    resolve = done;
  });
  return { promise, resolve };
}

let urls: number;

beforeEach(() => {
  urls = 0;
  fetchStrip.mockResolvedValue(new Blob(['png']));
  readPfade.mockResolvedValue(answer('eins'));
  globalThis.URL.createObjectURL = vi.fn(() => `blob:${(urls += 1)}`);
  globalThis.URL.revokeObjectURL = vi.fn();
});

afterEach(() => {
  // Reset, not clear: an answer queued for one test and never asked for would
  // be handed to the next.
  vi.resetAllMocks();
});

describe('the pictures and paths of a page', () => {
  it('asks the server once per Fassung, for every word on it', async () => {
    const store = createFassungMedia(HAND);
    for (let word = 0; word < 5; word += 1) store.want('S0001', 'F01');
    await settle();
    store.want('S0001', 'F01');
    await settle();
    expect(fetchStrip).toHaveBeenCalledTimes(1);
    expect(readPfade).toHaveBeenCalledTimes(1);
    expect(store.get('S0001', 'F01')).toMatchObject({ url: 'blob:1', imageError: null, pathError: null });
    expect(store.get('S0001', 'F01').paths).toHaveLength(1);
    // Another Fassung of the same strip is another picture.
    expect(store.get('S0001', 'F02').url).toBeNull();
  });

  it('keeps to six requests at a time', async () => {
    const open = Array.from({ length: 10 }, () => deferred<Blob>());
    open.forEach(({ promise }) => fetchStrip.mockReturnValueOnce(promise));
    readPfade.mockReturnValue(new Promise(() => {}));
    const store = createFassungMedia(HAND);
    // Held strips of the real hand ask for no path, so every request here is a
    // picture and the count is the queue's alone.
    for (let i = 0; i < 10; i += 1) store.want(`S01${i}`, 'F01');
    await settle();
    expect(fetchStrip.mock.calls.length + readPfade.mock.calls.length).toBe(6);
  });

  it('never asks for the path of a word whose test is open', async () => {
    const store = createFassungMedia('mn-suetterlin');
    store.want('S0182', 'F01');
    store.refreshPaths('S0182', 'F01');
    await settle();
    expect(fetchStrip).toHaveBeenCalledTimes(1);
    expect(readPfade).not.toHaveBeenCalled();
    expect(store.get('S0182', 'F01').paths).toBeNull();
  });

  it('keeps the old path on screen until the new one is here', async () => {
    const store = createFassungMedia(HAND);
    store.want('S0001', 'F01');
    await settle();
    const fresh = deferred<ReturnType<typeof answer>>();
    readPfade.mockReturnValueOnce(fresh.promise);
    store.refreshPaths('S0001', 'F01');
    await settle();
    expect(store.get('S0001', 'F01').paths?.[0].word).toBe('eins');
    fresh.resolve(answer('zwei'));
    await settle();
    expect(store.get('S0001', 'F01').paths?.[0].word).toBe('zwei');
  });

  it('drops an answer that a newer read has overtaken', async () => {
    const slow = deferred<ReturnType<typeof answer>>();
    readPfade.mockReturnValueOnce(slow.promise).mockResolvedValueOnce(answer('neu'));
    const store = createFassungMedia(HAND);
    store.want('S0001', 'F01');
    await settle();
    // Saved while the first read was still out.
    store.refreshPaths('S0001', 'F01');
    await settle();
    slow.resolve(answer('alt'));
    await settle();
    expect(store.get('S0001', 'F01').paths?.[0].word).toBe('neu');
  });

  it('says what failed and leaves the other half standing', async () => {
    readPfade.mockRejectedValue(new Error('503'));
    const store = createFassungMedia(HAND);
    store.want('S0001', 'F01');
    await settle();
    const media = store.get('S0001', 'F01');
    expect(media.url).toBe('blob:1');
    expect(media.pathError).not.toBeNull();
    expect(media.imageError).toBeNull();
  });

  it('asks again for what failed, and only for that', async () => {
    fetchStrip.mockRejectedValueOnce(new Error('503'));
    readPfade.mockRejectedValueOnce(new Error('503'));
    const store = createFassungMedia(HAND);
    store.want('S0001', 'F01');
    await settle();
    expect(store.get('S0001', 'F01')).toMatchObject({ url: null, paths: null });

    store.want('S0001', 'F01');
    await settle();
    expect(store.get('S0001', 'F01')).toMatchObject({ url: 'blob:1', imageError: null, pathError: null });
    expect(store.get('S0001', 'F01').paths).not.toBeNull();

    store.want('S0001', 'F01');
    await settle();
    expect(fetchStrip).toHaveBeenCalledTimes(2);
    expect(readPfade).toHaveBeenCalledTimes(2);
  });

  it('tells its readers, and stops once they leave', async () => {
    const store = createFassungMedia(HAND);
    const listener = vi.fn();
    const leave = store.subscribe(listener);
    store.want('S0001', 'F01');
    await settle();
    expect(listener).toHaveBeenCalledTimes(2);
    leave();
    store.refreshPaths('S0001', 'F01');
    await settle();
    expect(listener).toHaveBeenCalledTimes(2);
  });

  it('gives every picture back when the page closes, also one still on its way', async () => {
    const late = deferred<Blob>();
    fetchStrip.mockResolvedValueOnce(new Blob(['png'])).mockReturnValueOnce(late.promise);
    const store = createFassungMedia(HAND);
    store.want('S0001', 'F01');
    store.want('S0002', 'F01');
    await settle();
    store.dispose();
    expect(URL.revokeObjectURL).toHaveBeenCalledWith('blob:1');
    late.resolve(new Blob(['png']));
    await settle();
    // No URL is made for an answer nobody waits for, so none can leak.
    expect(URL.createObjectURL).toHaveBeenCalledTimes(1);
    expect(store.get('S0002', 'F01').url).toBeNull();
  });
});
