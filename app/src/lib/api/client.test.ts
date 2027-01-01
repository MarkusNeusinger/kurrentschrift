// Unit tests for `apiFetch`: its per-attempt deadline and how that feeds the
// retry, then the retry policy itself — which answers and methods are retried,
// how long each wait is (backoff, jitter, `Retry-After`) and what is never
// retried. The gap the deadline closes: before it, a request that simply never
// answered — stalled TCP, a Cloud Run boot past a minute, an edge holding the
// connection — threw nothing and returned nothing, so neither the 502/503/504
// branch nor the `catch` fired and the spinner spun forever.
//
// Two clocks on purpose. `AbortSignal.timeout` is native and is NOT faked by
// `vi.useFakeTimers()` (verified against this vitest), so the tests that prove
// the signal really aborts a hanging request run on the real clock with a
// millisecond deadline; the retry/backoff tests, which only need the abort's
// SHAPE, hand the client a `TimeoutError` directly and drive `wait()` on the
// fake clock.

import { afterEach, beforeEach, describe, expect, it, vi, type Mock } from 'vitest';

import { ApiError, apiFetch, asJson } from '@/lib/api/client';

/** What `AbortSignal.timeout` throws once the deadline passes. */
const timeoutError = (): Error => {
  const err = new Error('signal timed out');
  err.name = 'TimeoutError';
  return err;
};

/** A fetch that never answers but honours its signal — a real one does too,
 * including a signal that was aborted before the request even started. */
const hangingFetch = (): Mock =>
  vi.fn(
    (_input: string, init: RequestInit) =>
      new Promise<Response>((_resolve, reject) => {
        if (init.signal?.aborted) reject(init.signal.reason);
        init.signal?.addEventListener('abort', () => reject(init.signal?.reason));
      }),
  );

/** An answer whose body nobody reads — the retry decides on status and headers. */
const answer = (status: number, headers: Record<string, string> = {}): Response =>
  new Response(status === 200 ? '[]' : null, { status, headers });

/** Pin the jitter: `Math.random` feeds it and nothing else in the client. */
const pinRandom = (value: number) => vi.spyOn(Math, 'random').mockReturnValue(value);

describe('apiFetch', () => {
  let fetchMock: Mock;

  beforeEach(() => {
    fetchMock = vi.fn();
    vi.stubGlobal('fetch', fetchMock);
  });

  afterEach(() => {
    vi.unstubAllGlobals();
    vi.useRealTimers();
    vi.restoreAllMocks();
  });

  it('gives up on a request that never answers', async () => {
    fetchMock.mockImplementation(hangingFetch());

    await expect(apiFetch('/api/styles', {}, { retries: 0, timeoutMs: 20 })).rejects.toThrow(ApiError);
    // 408 rather than the raw `TimeoutError: signal timed out`: the error
    // surfaces render `String(err)`, and a caller can branch on `.status`.
    await expect(apiFetch('/api/styles', {}, { retries: 0, timeoutMs: 20 })).rejects.toMatchObject({ status: 408 });
  });

  it('passes a fresh signal on every attempt', async () => {
    // A retry that inherited the first attempt's signal would be aborted
    // before it ever started.
    fetchMock.mockImplementation(hangingFetch());

    await expect(apiFetch('/api/styles', {}, { retries: 1, timeoutMs: 5 })).rejects.toMatchObject({ status: 408 });
    expect(fetchMock).toHaveBeenCalledTimes(2);
    const [first, second] = fetchMock.mock.calls.map((call) => call[1].signal as AbortSignal);
    expect(first).toBeInstanceOf(AbortSignal);
    expect(second).not.toBe(first);
  }, 20_000);

  it('uses 20 s by default and 30 s for the composed word', async () => {
    const spy = vi.spyOn(AbortSignal, 'timeout');
    fetchMock.mockResolvedValue(new Response('{}', { status: 200 }));

    await apiFetch('/api/styles');
    await apiFetch('/api/sources/suetterlin-1922/write/glyphs?keys=n');
    await apiFetch('/api/sources/suetterlin-1922/write/word?text=lesen');
    await apiFetch('/api/styles', {}, { retries: 0, timeoutMs: 1234 });

    expect(spy.mock.calls.map(([ms]) => ms)).toEqual([20_000, 20_000, 30_000, 1234]);
  });

  it('treats a timeout like a network error for the retry logic', async () => {
    vi.useFakeTimers();
    pinRandom(0); // no jitter: the waits below are the bare backoff
    const onRetry = vi.fn();
    fetchMock
      .mockRejectedValueOnce(timeoutError())
      .mockRejectedValueOnce(new TypeError('Failed to fetch'))
      .mockResolvedValueOnce(new Response('[]', { status: 200 }));

    const pending = apiFetch('/api/styles', {}, { retries: 2, onRetry });
    await vi.advanceTimersByTimeAsync(5_000); // covers the 1 s + 2 s backoff

    await expect(pending).resolves.toMatchObject({ status: 200 });
    expect(fetchMock).toHaveBeenCalledTimes(3);
    // Same backoff for both, and the caller hears about both — that is what
    // drives the "API startet…" line.
    expect(onRetry.mock.calls).toEqual([
      [1, 1000],
      [2, 2000],
    ]);
  });

  it('still retries a cold-start status and keeps the last response', async () => {
    vi.useFakeTimers();
    fetchMock
      .mockResolvedValueOnce(new Response(null, { status: 503 }))
      .mockResolvedValueOnce(new Response('[]', { status: 200 }));

    const pending = apiFetch('/api/styles', {}, { retries: 1 });
    await vi.advanceTimersByTimeAsync(2_000);

    await expect(pending).resolves.toMatchObject({ status: 200 });
  });

  it('keeps a caller-supplied signal alongside the deadline', async () => {
    fetchMock.mockImplementation(hangingFetch());
    const controller = new AbortController();

    const pending = apiFetch('/api/styles', { signal: controller.signal }, { retries: 0, timeoutMs: 10_000 });
    controller.abort(new Error('the view unmounted'));

    // The caller's reason, not a 408: the deadline did not fire.
    await expect(pending).rejects.toThrow('the view unmounted');
  });
});

// The rate limiter's half of this contract is in api/rate_limit.py: a 429 with
// an honest `Retry-After`, readable cross-origin because api/main.py exposes it.
describe('apiFetch retry policy', () => {
  let fetchMock: Mock;

  beforeEach(() => {
    vi.useFakeTimers();
    fetchMock = vi.fn();
    vi.stubGlobal('fetch', fetchMock);
  });

  afterEach(() => {
    vi.unstubAllGlobals();
    vi.useRealTimers();
    vi.restoreAllMocks();
  });

  it('waits out a 429 for as long as its Retry-After asks', async () => {
    pinRandom(0);
    const onRetry = vi.fn();
    fetchMock.mockResolvedValueOnce(answer(429, { 'Retry-After': '3' })).mockResolvedValueOnce(answer(200));

    const pending = apiFetch('/api/sources/suetterlin-1922/write/word?text=lesen', {}, { retries: 1, onRetry });
    await vi.advanceTimersByTimeAsync(2_999);
    expect(fetchMock).toHaveBeenCalledTimes(1);
    await vi.advanceTimersByTimeAsync(1);

    await expect(pending).resolves.toMatchObject({ status: 200 });
    expect(fetchMock).toHaveBeenCalledTimes(2);
    expect(onRetry.mock.calls).toEqual([[1, 3_000]]);
  });

  it('reads Retry-After as an HTTP-date too', async () => {
    pinRandom(0);
    vi.setSystemTime(new Date('2026-12-10T12:00:00Z'));
    fetchMock
      .mockResolvedValueOnce(answer(503, { 'Retry-After': 'Thu, 10 Dec 2026 12:00:05 GMT' }))
      .mockResolvedValueOnce(answer(200));

    const pending = apiFetch('/api/styles', {}, { retries: 1 });
    await vi.advanceTimersByTimeAsync(4_999);
    expect(fetchMock).toHaveBeenCalledTimes(1);
    await vi.advanceTimersByTimeAsync(1);

    await expect(pending).resolves.toMatchObject({ status: 200 });
    expect(fetchMock).toHaveBeenCalledTimes(2);
  });

  it('caps a Retry-After that asks for too long', async () => {
    // An hour from anything in front of the API must not hold the page for an
    // hour: the wait stops at the backoff's own ceiling of 8 s (the jitter on
    // top is pinned to nothing here).
    pinRandom(0);
    fetchMock.mockResolvedValueOnce(answer(429, { 'Retry-After': '3600' })).mockResolvedValueOnce(answer(200));

    const pending = apiFetch('/api/styles', {}, { retries: 1 });
    await vi.advanceTimersByTimeAsync(7_999);
    expect(fetchMock).toHaveBeenCalledTimes(1);
    await vi.advanceTimersByTimeAsync(1);

    await expect(pending).resolves.toMatchObject({ status: 200 });
    expect(fetchMock).toHaveBeenCalledTimes(2);
  });

  it('never waits less than its own backoff, whatever Retry-After says', async () => {
    // The limiter promises its next token to ONE request; the Federprobe's
    // lines share that refill with each other, so the waits keep growing —
    // and a 503 that asks for nothing cannot cut a cold start short.
    pinRandom(0);
    const onRetry = vi.fn();
    fetchMock
      .mockResolvedValueOnce(answer(429, { 'Retry-After': '1' }))
      .mockResolvedValueOnce(answer(429, { 'Retry-After': '1' }))
      .mockResolvedValueOnce(answer(503, { 'Retry-After': '0' }))
      .mockResolvedValueOnce(answer(200));

    const pending = apiFetch('/api/styles', {}, { retries: 3, onRetry });
    await vi.advanceTimersByTimeAsync(1_000 + 2_000 + 4_000);

    await expect(pending).resolves.toMatchObject({ status: 200 });
    expect(onRetry.mock.calls).toEqual([
      [1, 1_000],
      [2, 2_000],
      [3, 4_000],
    ]);
  });

  it('adds up to a fifth on top of every wait, server-sent or not', async () => {
    // Calls that failed together — the boot reads, the Federprobe's lines —
    // must not all come back in the same instant and collide again.
    pinRandom(0.5);
    const onRetry = vi.fn();
    fetchMock
      .mockResolvedValueOnce(answer(503))
      .mockResolvedValueOnce(answer(429, { 'Retry-After': '3' }))
      .mockResolvedValueOnce(answer(200));

    const pending = apiFetch('/api/styles', {}, { retries: 2, onRetry });
    await vi.advanceTimersByTimeAsync(1_099);
    expect(fetchMock).toHaveBeenCalledTimes(1);
    await vi.advanceTimersByTimeAsync(1);
    expect(fetchMock).toHaveBeenCalledTimes(2);
    await vi.advanceTimersByTimeAsync(3_300);

    await expect(pending).resolves.toMatchObject({ status: 200 });
    expect(onRetry.mock.calls).toEqual([
      [1, 1_100],
      [2, 3_300],
    ]);
  });

  it('jitters a capped wait too, so the longest waits do not line up again', async () => {
    // The cap applies BEFORE the jitter: capped after it, every long wait
    // would be exactly 8 s and the calls would collide at the ceiling.
    pinRandom(0.5);
    const onRetry = vi.fn();
    fetchMock.mockResolvedValueOnce(answer(429, { 'Retry-After': '3600' })).mockResolvedValueOnce(answer(200));

    const pending = apiFetch('/api/styles', {}, { retries: 1, onRetry });
    await vi.advanceTimersByTimeAsync(8_800);

    await expect(pending).resolves.toMatchObject({ status: 200 });
    expect(onRetry.mock.calls).toEqual([[1, 8_800]]);
  });

  it('hands back the last 429 once the retries are spent', async () => {
    fetchMock.mockImplementation(() =>
      Promise.resolve(
        new Response(JSON.stringify({ detail: 'too many word compositions' }), {
          status: 429,
          statusText: 'Too Many Requests',
          headers: { 'Retry-After': '1' },
        }),
      ),
    );

    const pending = apiFetch('/api/styles', {}, { retries: 2 });
    await vi.advanceTimersByTimeAsync(1_200 + 2_400);

    // The response, not a throw: `asJson` turns it into the same typed error
    // every other refusal already is, with the limiter's own words.
    const res = await pending;
    expect(fetchMock).toHaveBeenCalledTimes(3);
    await expect(asJson(res)).rejects.toMatchObject({
      status: 429,
      message: '429 Too Many Requests: too many word compositions',
    });
  });

  it('does not retry an answer: a 404 or a 500 comes back at once', async () => {
    fetchMock.mockResolvedValueOnce(answer(404)).mockResolvedValueOnce(answer(500));

    await expect(apiFetch('/api/styles', {}, { retries: 3 })).resolves.toMatchObject({ status: 404 });
    await expect(apiFetch('/api/styles', {}, { retries: 3 })).resolves.toMatchObject({ status: 500 });
    expect(fetchMock).toHaveBeenCalledTimes(2);
  });

  it.each(['POST', 'PUT', 'PATCH', 'DELETE'])('never retries a %s, whatever budget it is handed', async (method) => {
    fetchMock
      .mockResolvedValueOnce(answer(503))
      .mockResolvedValueOnce(answer(429, { 'Retry-After': '1' }))
      // …nor after a dropped connection: the write may have landed anyway.
      .mockRejectedValueOnce(new TypeError('Failed to fetch'));
    const onRetry = vi.fn();

    await expect(apiFetch('/api/x', { method }, { retries: 3, onRetry })).resolves.toMatchObject({ status: 503 });
    await expect(apiFetch('/api/x', { method }, { retries: 3, onRetry })).resolves.toMatchObject({ status: 429 });
    await expect(apiFetch('/api/x', { method }, { retries: 3, onRetry })).rejects.toThrow('Failed to fetch');
    expect(fetchMock).toHaveBeenCalledTimes(3);
    expect(onRetry).not.toHaveBeenCalled();
  });

  it('retries HEAD like the GET it stands for', async () => {
    fetchMock.mockResolvedValueOnce(answer(503)).mockResolvedValueOnce(answer(200));

    const pending = apiFetch('/api/styles', { method: 'head' }, { retries: 1 });
    await vi.advanceTimersByTimeAsync(1_200);

    await expect(pending).resolves.toMatchObject({ status: 200 });
    expect(fetchMock).toHaveBeenCalledTimes(2);
  });

  it('never retries a call its caller has aborted', async () => {
    fetchMock.mockImplementation(hangingFetch());
    const controller = new AbortController();
    controller.abort(new Error('the view unmounted'));
    const onRetry = vi.fn();

    await expect(apiFetch('/api/styles', { signal: controller.signal }, { retries: 3, onRetry })).rejects.toThrow(
      'the view unmounted',
    );
    expect(fetchMock).toHaveBeenCalledTimes(1);
    expect(onRetry).not.toHaveBeenCalled();
  });

  it('stops at once when the caller aborts during the wait', async () => {
    fetchMock.mockImplementation(() => Promise.resolve(answer(429, { 'Retry-After': '5' })));
    const controller = new AbortController();

    const pending = apiFetch('/api/styles', { signal: controller.signal }, { retries: 3 });
    const outcome = expect(pending).rejects.toThrow('the view unmounted');
    await vi.advanceTimersByTimeAsync(2_000);
    controller.abort(new Error('the view unmounted'));

    await outcome;
    // Nothing is left scheduled that could still fire a request.
    await vi.advanceTimersByTimeAsync(60_000);
    expect(fetchMock).toHaveBeenCalledTimes(1);
  });
});
