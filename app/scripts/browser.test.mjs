// What the DevTools client does when nobody answers any more. A wait that never
// settles is the dangerous case: with nothing else to wait for, Node ends the
// script with exit code 0, and a check that died half-way reads as a green one.

import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';

import { Cdp, launchChrome, PageLost } from './browser.mjs';

const chrome = vi.hoisted(() => ({ exitCode: null, signalCode: null, kill: () => {} }));
vi.mock('node:child_process', () => ({ spawn: () => chrome }));
vi.mock('node:fs', () => ({ existsSync: () => true }));
// `sleep` from here is no timer that vi.useFakeTimers knows; the global one is.
vi.mock('node:timers/promises', () => ({
  setTimeout: (ms) => new Promise((resolve) => globalThis.setTimeout(resolve, ms)),
}));

class FakeSocket extends EventTarget {
  readyState = WebSocket.OPEN;
  sent = [];

  send(text) {
    this.sent.push(JSON.parse(text));
  }

  receive(message) {
    this.dispatchEvent(new MessageEvent('message', { data: JSON.stringify(message) }));
  }

  close() {
    this.readyState = WebSocket.CLOSED;
    this.dispatchEvent(new Event('close'));
  }
}

describe('Cdp', () => {
  let socket;
  let cdp;

  beforeEach(() => {
    vi.useFakeTimers();
    socket = new FakeSocket();
    cdp = new Cdp(socket);
  });

  afterEach(() => {
    vi.useRealTimers();
  });

  it('answers a call with its own reply and leaves no timer behind', async () => {
    const reply = cdp.send('Page.enable');
    socket.receive({ id: socket.sent[0].id, result: { ok: true } });
    await expect(reply).resolves.toEqual({ ok: true });
    expect(vi.getTimerCount()).toBe(0);
  });

  it('keeps going after an error reply: the page is still there', async () => {
    const refused = cdp.send('Runtime.evaluate');
    socket.receive({ id: socket.sent[0].id, error: { message: 'Inspected target navigated or closed' } });
    await expect(refused).rejects.not.toBeInstanceOf(PageLost);

    const next = cdp.send('Runtime.evaluate');
    socket.receive({ id: socket.sent[1].id, result: {} });
    await expect(next).resolves.toEqual({});
  });

  it.each([
    ['the browser goes away', () => socket.close()],
    ['the page crashes', () => socket.receive({ method: 'Inspector.targetCrashed', params: {} })],
  ])('fails every wait when %s, also one that starts afterwards', async (_name, lose) => {
    const call = cdp.send('Runtime.evaluate');
    const event = cdp.once('Page.loadEventFired');
    lose();
    await expect(call).rejects.toBeInstanceOf(PageLost);
    await expect(event).rejects.toBeInstanceOf(PageLost);
    await expect(cdp.send('Runtime.evaluate')).rejects.toBeInstanceOf(PageLost);
  });

  it('gives up on a page that is stuck', async () => {
    const call = cdp.send('Runtime.evaluate');
    const outcome = expect(call).rejects.toThrow(/stopped answering \(Runtime\.evaluate/);
    await vi.advanceTimersByTimeAsync(30_000);
    await outcome;
  });
});

describe('launchChrome', () => {
  const size = { width: 1280, height: 900 };
  /** The debugging port answers from this moment on. */
  let upAfterMs;

  beforeEach(() => {
    vi.useFakeTimers();
    const started = Date.now();
    vi.stubGlobal('fetch', async () => {
      if (Date.now() - started < upAfterMs) throw new TypeError('fetch failed');
      return { ok: true };
    });
  });

  afterEach(() => {
    chrome.exitCode = null;
    vi.unstubAllGlobals();
    vi.useRealTimers();
  });

  it('waits for a slow start: a CI runner has taken a quarter of a minute', async () => {
    upAfterMs = 30_000;
    const launched = launchChrome(9922, size);
    await vi.advanceTimersByTimeAsync(30_000);
    await expect(launched).resolves.toBe(chrome);
  });

  it('gives up on one that never answers', async () => {
    upAfterMs = Infinity;
    const outcome = expect(launchChrome(9922, size)).rejects.toThrow('within 60 s');
    await vi.advanceTimersByTimeAsync(60_000);
    await outcome;
  });

  it('does not wait for one that has already ended', async () => {
    upAfterMs = Infinity;
    chrome.exitCode = 127;
    await expect(launchChrome(9922, size)).rejects.toThrow('exit code 127');
  });
});
