// A very small Chrome DevTools Protocol client, shared by the browser checks
// under `app/scripts/`: the two of the design system (`type-floor.mjs` for §9
// type sizes, `touch-targets.mjs` for §9.3 hit areas) and `boot-smoke.mjs`,
// which CI runs against the built image.
//
// Deliberately no dependency: the checks drive a real browser, and Node 22's
// built-in WebSocket plus the `/json` HTTP endpoints are enough for navigate +
// evaluate. Adding puppeteer/playwright for this would put a browser download
// into every `npm ci`, for a Chrome the CI runner already has.
//
// Point CHROME_PATH at a binary if the search below misses.

import { spawn } from 'node:child_process';
import { existsSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { setTimeout as sleep } from 'node:timers/promises';

const CHROME_CANDIDATES = [
  process.env.CHROME_PATH,
  '/usr/bin/google-chrome',
  '/usr/bin/google-chrome-stable',
  '/usr/bin/chromium',
  '/usr/bin/chromium-browser',
  '/snap/bin/chromium',
];

/** How long one call may stay unanswered. Far beyond any healthy page: a
 *  renderer stuck in a loop would otherwise keep the script waiting forever. */
const ANSWER_TIMEOUT_MS = 30_000;

/** How long Chrome may take to open its debugging port. Measured on ten CI runs:
 *  nine between 0.7 and 14.7 s, and one cut off by the former limit of 15 s. */
const START_TIMEOUT_MS = 60_000;

/** The page is beyond answering: crashed, stuck, or its browser is gone. */
export class PageLost extends Error {}

export class Cdp {
  constructor(socket) {
    this.socket = socket;
    this.seq = 0;
    this.pending = new Map();
    /** method → set of listeners, for the protocol's fire-and-forget events. */
    this.listeners = new Map();

    // Rejects once, for good, when the page is lost. Every wait races against
    // it. Left pending instead, a wait hangs, or, with nothing else to wait
    // for, lets Node leave the script half-way with exit code 0.
    const { promise, reject } = Promise.withResolvers();
    this.lost = promise;
    this.lose = (reason) => reject(new PageLost(reason));
    // Nobody may be waiting at that moment; the next call will ask.
    promise.catch(() => {});
    socket.addEventListener('close', () => this.lose('the browser closed the connection'));
    this.on('Inspector.targetCrashed', () => this.lose('the page crashed'));

    socket.addEventListener('message', (event) => {
      const msg = JSON.parse(event.data);
      // A message without an id is an event, not a reply to one of our calls.
      if (msg.id === undefined) {
        for (const fn of [...(this.listeners.get(msg.method) ?? [])]) fn(msg.params ?? {});
        return;
      }
      const waiter = this.pending.get(msg.id);
      if (!waiter) return;
      this.pending.delete(msg.id);
      if (msg.error) waiter.reject(new Error(msg.error.message));
      else waiter.resolve(msg.result);
    });
  }

  on(method, fn) {
    if (!this.listeners.has(method)) this.listeners.set(method, new Set());
    this.listeners.get(method).add(fn);
  }

  off(method, fn) {
    this.listeners.get(method)?.delete(fn);
  }

  /**
   * Resolve on the next occurrence of `method`. Arm this BEFORE the call that
   * triggers it — an event that fires while we are still awaiting the call's
   * reply would otherwise be missed.
   */
  once(method) {
    const next = new Promise((resolve) => {
      const fn = (params) => {
        this.off(method, fn);
        resolve(params);
      };
      this.on(method, fn);
    });
    const wait = Promise.race([next, this.lost]);
    // Armed first and awaited later: a page lost in between must fail the call
    // that is being awaited, not end the script as an unhandled rejection.
    wait.catch(() => {});
    return wait;
  }

  static async connect(url) {
    const socket = new WebSocket(url);
    await new Promise((resolve, reject) => {
      socket.addEventListener('open', resolve, { once: true });
      socket.addEventListener('error', () => reject(new Error(`cannot open ${url}`)), { once: true });
    });
    return new Cdp(socket);
  }

  send(method, params = {}) {
    const id = ++this.seq;
    const reply = new Promise((resolve, reject) => this.pending.set(id, { resolve, reject }));
    this.socket.send(JSON.stringify({ id, method, params }));
    const timer = setTimeout(
      () => this.lose(`the page stopped answering (${method}, ${ANSWER_TIMEOUT_MS / 1000} s)`),
      ANSWER_TIMEOUT_MS,
    );
    return Promise.race([reply, this.lost]).finally(() => clearTimeout(timer));
  }

  /** Close the tab, also one that is lost: a renderer left spinning can take the
   *  next tab down with it. That one gets a second, not the full wait. */
  async close() {
    if (this.socket.readyState !== WebSocket.OPEN) return;
    const closed = new Promise((resolve) => this.socket.addEventListener('close', resolve, { once: true }));
    this.socket.send(JSON.stringify({ id: ++this.seq, method: 'Page.close' }));
    await Promise.race([closed, sleep(1000, undefined, { ref: false })]);
  }

  async evaluate(expression) {
    const { result, exceptionDetails } = await this.send('Runtime.evaluate', {
      expression,
      returnByValue: true,
      awaitPromise: true,
    });
    if (exceptionDetails) {
      // `text` alone is the useless "Uncaught"; the description carries the
      // actual message and stack from inside the page.
      const detail = exceptionDetails.exception?.description ?? exceptionDetails.text ?? 'evaluation failed';
      throw new Error(detail);
    }
    return result.value;
  }

  /**
   * Navigate and wait until the SPA has actually mounted — the load event fires
   * long before React puts anything in #root — then let webfonts settle, since
   * a fallback face reports different metrics than the real one.
   */
  async goto(url) {
    // `Page.navigate` resolves as soon as the navigation is COMMITTED, not when
    // the new document exists — so the readiness poll below could otherwise be
    // answered by the PREVIOUS route, whose <main> is still in the DOM and
    // whose readyState is long since 'complete'. Two guards against that:
    // wait for the load event of the new document (armed before navigating, or
    // it can fire while we await the navigate reply), and then require the
    // document to actually BE the route we asked for.
    const loaded = this.once('Page.loadEventFired');
    const { errorText } = await this.send('Page.navigate', { url });
    if (errorText) throw new Error(`navigation to ${url} failed: ${errorText}`);
    // `ref: false`: once the page has loaded, the losing timer must not keep the
    // finished script alive for the rest of its 15 s.
    await Promise.race([loaded, sleep(15000, undefined, { ref: false })]);

    const wanted = new URL(url).pathname;
    for (let attempt = 0; attempt < 40; attempt += 1) {
      const ready = await this.evaluate(
        `location.pathname === ${JSON.stringify(wanted)} &&` +
          " document.readyState === 'complete' &&" +
          " !!document.querySelector('main, [role=main], h1')",
      );
      if (ready) break;
      await sleep(250);
    }
    await this.evaluate('document.fonts ? document.fonts.ready.then(() => true) : true');
    await sleep(300);
  }
}

export function findChrome() {
  const found = CHROME_CANDIDATES.find((p) => p && existsSync(p));
  if (!found) {
    throw new Error(
      'no Chrome found — install one or set CHROME_PATH (candidates: ' +
        CHROME_CANDIDATES.filter(Boolean).join(', ') +
        ')',
    );
  }
  return found;
}

/** Launch headless Chrome and wait for its debugging port to answer. */
export async function launchChrome(port, { width, height, label = 'ds-check' }) {
  const child = spawn(
    findChrome(),
    [
      '--headless=new',
      `--remote-debugging-port=${port}`,
      `--window-size=${width},${height}`,
      '--no-sandbox',
      '--disable-gpu',
      `--user-data-dir=${join(tmpdir(), `${label}-${port}`)}`,
      'about:blank',
    ],
    { stdio: 'ignore' },
  );
  // The port is not listening the moment spawn returns; poll the HTTP endpoint.
  for (let waited = 0; waited < START_TIMEOUT_MS; waited += 250) {
    try {
      const res = await fetch(`http://127.0.0.1:${port}/json/version`);
      if (res.ok) return child;
    } catch {
      // not up yet
    }
    // One that is gone will not answer later either.
    if (child.exitCode !== null || child.signalCode !== null) {
      throw new Error(`Chrome ended before it opened its debugging port (${child.signalCode ?? `exit code ${child.exitCode}`})`);
    }
    await sleep(250);
  }
  child.kill();
  throw new Error(`Chrome did not open its debugging port within ${START_TIMEOUT_MS / 1000} s`);
}

/** Open a fresh tab on a launched browser and return a connected client. */
export async function openPage(port, { width, height }) {
  const target = await (await fetch(`http://127.0.0.1:${port}/json/new?about:blank`, { method: 'PUT' })).json();
  const cdp = await Cdp.connect(target.webSocketDebuggerUrl);
  await cdp.send('Page.enable');
  await cdp.send('Runtime.enable');
  await cdp.send('Emulation.setDeviceMetricsOverride', {
    width,
    height,
    deviceScaleFactor: 1,
    mobile: width < 700,
  });
  return cdp;
}

/** Split `--flag=value` on the FIRST `=` only — a value may contain more. */
export function splitFlag(arg) {
  const eq = arg.indexOf('=');
  return eq === -1 ? [arg, undefined] : [arg.slice(0, eq), arg.slice(eq + 1)];
}
