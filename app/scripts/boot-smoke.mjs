#!/usr/bin/env node
// boot-smoke — does the BUILT site start in a real browser?
//
// Everything else that looks at the build reads it as text: CI builds it, the
// app-image job and the deploy smoke curl it, the daily bot check compares
// titles. All of them stay green on a bundle that throws on its first line,
// because the shell with its empty `<div id="root">` is served either way. A
// Vite, Rolldown or React update can produce exactly that bundle, and Vitest
// cannot see it: it runs the sources, not the build. So this script opens every
// public page in Chrome and asks for what only a running app can show.
//
//   node scripts/boot-smoke.mjs --base http://localhost:8081 --no-api   # CI, the app image
//   node scripts/boot-smoke.mjs --base https://kurrentschrift.ink       # after a deploy
//   npm run build && npm run preview                                    # then, with no --base:
//   node scripts/boot-smoke.mjs --no-api                                # localhost:3000
//
// What a page must show is read from its committed prerender
// (app/prerender/*.html), never written down here: the same locale entries feed
// both, so a copy change moves the two together and a new public page is covered
// the day its prerender lands. The title and the h1 together are the proof.
// Neither is enough alone — the shell already carries the home page's title, and
// the route error page (RouteError.tsx) has a header, a footer and an h1 of its
// own, so "something rendered" would pass on a crashed page.
//
// `--no-api` refuses every API request, the workbench's same-origin `/api/*`
// included. In CI the subject is the bundle, and a slow or broken production API
// must not turn a pull request red. Without the flag the pages talk to the API
// like a visitor's.
//
// Green means the site starts, not that every part of it works. With `--no-api`
// no page gets data, so a component that breaks while it draws loaded data
// (written words, statistics) shows in the live run at the earliest. Nothing
// here clicks.
//
// Analytics never leave this browser, whatever the base: a check that runs after
// every deploy would otherwise be the site's most loyal visitor.
//
// No dependency, as with the two design-system checks: `browser.mjs` drives
// Chrome over the DevTools Protocol. Needs Node 22 (built-in WebSocket) and a
// Chrome; no `npm ci`.

import { readdirSync, readFileSync, realpathSync } from 'node:fs';
import { setTimeout as sleep } from 'node:timers/promises';
import { fileURLToPath, pathToFileURL } from 'node:url';

import { launchChrome, openPage, PageLost, splitFlag } from './browser.mjs';

const PRERENDER_DIR = fileURLToPath(new URL('../prerender/', import.meta.url));
const VIEWPORT = { width: 1280, height: 900 };

/** How long a page may take to show its title and h1. A healthy one needs well
 *  under a second; the rest is for an API that has to wake up first. */
const BOOT_TIMEOUT_MS = 15_000;
/** How long a page that has arrived is still watched for a late exception. */
const SETTLE_MS = 500;
/** After this many broken pages the rest are not opened: a bundle that starts
 *  nowhere without saying why costs the full timeout on every one of them. */
const MAX_BROKEN_PAGES = 3;

// The public pages ask the API host, the workbench its own origin under `/api`
// (global-config.ts). `vite preview` proxies the latter to a local API, which
// would read the shared database.
const API_REQUESTS = ['https://api.kurrentschrift.ink/*', '*://*/api/*'];
const ANALYTICS_REQUESTS = ['*/js/script.js*', '*/pa/event*'];

/** The one page that shows its boot state instead of an h1 while the API is out
 *  of reach (QuizView.tsx). Its title still proves that its chunk ran. */
const H1_NEEDS_API = new Set(['/quiz']);

/** The workbench as far as it goes without data: header, providers and the start
 *  page with its heading. It has no prerender, so its title and h1 stand here
 *  (adminTitle.ts). Only with `--no-api`; on the live site Cloudflare Access
 *  answers first. */
const ADMIN_PAGE = { route: '/admin', title: 'Wörter · Werkbank', h1: 'Wörter' };

// ── what to expect ──────────────────────────────────────────────────────────

/** Undo `escapeHtml` of src/lib/seo/prerender.ts, `&amp;` last. Titles and h1s
 *  hold escaped text there and never markup. */
function unescapeHtml(html) {
  return html
    .replace(/&lt;/g, '<')
    .replace(/&gt;/g, '>')
    .replace(/&quot;/g, '"')
    .replace(/&amp;/g, '&')
    .trim();
}

/** One entry per committed prerendered page: its route, title and h1. */
export function expectedPages(dir = PRERENDER_DIR) {
  const files = readdirSync(dir, { recursive: true, encoding: 'utf8' })
    .map((file) => file.replaceAll('\\', '/'))
    .filter((file) => file.endsWith('.html'))
    .sort();
  // A sweep over nothing would pass.
  if (files.length === 0) throw new Error(`no prerendered pages under ${dir}`);

  return files.map((file) => {
    const html = readFileSync(`${dir}/${file}`, 'utf8');
    const title = html.match(/<title>(.*?)<\/title>/s)?.[1];
    const h1 = html.match(/<h1[^>]*>(.*?)<\/h1>/s)?.[1];
    if (!title || !h1) throw new Error(`${file} has no <title> or no <h1> to compare with`);
    // The 404 page belongs to no route: any address that is no page shows it.
    const route = file === '404.html' ? '/gibt-es-nicht' : `/${file.replace(/(^|\/)index\.html$|\.html$/, '')}`;
    return { route, title: unescapeHtml(title), h1: unescapeHtml(h1) };
  });
}

/**
 * Everything wrong with one page, as sentences; empty means it booted.
 * `seen` is what `visit` collected: the HTTP status, the title, the h1 (null
 * when there is none), the page's own text, uncaught exceptions, own files that
 * did not load, what the CSP blocked, and why the page was lost, if it was.
 */
export function judge(expected, seen, { api = true } = {}) {
  const problems = [
    ...(seen.lost ? [seen.lost] : []),
    ...seen.exceptions.map((text) => `uncaught exception: ${text}`),
    ...seen.failedFiles.map((text) => `did not load: ${text}`),
    ...seen.blocked.map((text) => `blocked by the browser: ${text}`),
  ];
  if (seen.status !== 200) problems.push(seen.status === null ? 'no answer' : `answered HTTP ${seen.status}`);
  if (!seen.text) problems.push('rendered nothing: #root holds no text');
  if (seen.title !== expected.title) problems.push(`title is „${seen.title}“, expected „${expected.title}“`);

  const mayLackH1 = expected.h1 === null || (!api && H1_NEEDS_API.has(expected.route));
  if (seen.h1 !== expected.h1 && !(mayLackH1 && seen.h1 === null)) {
    problems.push(`h1 is ${seen.h1 === null ? 'missing' : `„${seen.h1}“`}, expected „${expected.h1}“`);
  }
  return problems;
}

// ── one page ────────────────────────────────────────────────────────────────

// <main> rather than #root where there is one: the public header and footer
// alone would otherwise count as a rendered page.
const SNAPSHOT = `(() => {
  const root = document.getElementById('root');
  return {
    title: document.title,
    h1: root?.querySelector('h1')?.textContent.trim() ?? null,
    text: (root?.querySelector('main') ?? root)?.innerText.trim().slice(0, 200) ?? '',
  };
})()`;

/** Refuse matching requests before they leave the browser. */
async function refuse(cdp, patterns) {
  cdp.on('Fetch.requestPaused', ({ requestId }) => {
    // The page may be gone by the time the answer arrives; nothing to refuse then.
    cdp.send('Fetch.failRequest', { requestId, errorReason: 'BlockedByClient' }).catch(() => {});
  });
  await cdp.send('Fetch.enable', { patterns: patterns.map((urlPattern) => ({ urlPattern })) });
}

/** Add every uncaught exception of the tab to `into`, as one line. */
function collectExceptions(cdp, into) {
  cdp.on('Runtime.exceptionThrown', ({ exceptionDetails: d }) => {
    // Two lines: the message, and the first frame, which names the chunk.
    into.push((d.exception?.description ?? d.text).split('\n').slice(0, 2).join(' '));
  });
}

/** Open `expected.route` in a tab of its own and wait until it has booted, has
 *  failed for certain, or has run out of time. */
async function visit(port, base, expected, { api }) {
  const cdp = await openPage(port, VIEWPORT);
  const seen = { status: null, title: '', h1: null, text: '', exceptions: [], failedFiles: [], blocked: [], lost: null };
  const consoleErrors = [];
  const own = new Map();

  collectExceptions(cdp, seen.exceptions);
  // Context for a red run, not a verdict: React reports what an error boundary
  // caught here, and that is the message behind a route error page.
  cdp.on('Runtime.consoleAPICalled', ({ type, args }) => {
    if (type !== 'error') return;
    consoleErrors.push(args.map((a) => String(a.value ?? a.description ?? '').split('\n')[0]).join(' ').slice(0, 300));
  });
  cdp.on('Network.requestWillBeSent', ({ requestId, request }) => {
    if (new URL(request.url).origin === new URL(base).origin) own.set(requestId, new URL(request.url).pathname);
  });
  cdp.on('Network.responseReceived', ({ requestId, type, response }) => {
    if (!own.has(requestId)) return;
    if (type === 'Document') seen.status = response.status;
    else if (response.status >= 400) seen.failedFiles.push(`HTTP ${response.status} ${own.get(requestId)}`);
  });
  cdp.on('Network.loadingFailed', ({ requestId, errorText, canceled }) => {
    // Our own refusals (analytics on the live site) are not the page's fault.
    if (!own.has(requestId) || canceled || errorText.includes('ERR_BLOCKED_BY_CLIENT')) return;
    seen.failedFiles.push(`${errorText} ${own.get(requestId)}`);
  });
  // The page renders all the same when the CSP blocks its styles: Emotion injects
  // every rule at runtime, and a site without any still has its title and h1.
  cdp.on('Log.entryAdded', ({ entry }) => {
    // The rest of the text advises on hashes, a different one for every style.
    if (entry.source === 'security' && entry.level === 'error') seen.blocked.push(entry.text.split(' Either ')[0]);
  });

  await cdp.send('Log.enable');
  await cdp.send('Network.enable');
  await refuse(cdp, api ? ANALYTICS_REQUESTS : [...ANALYTICS_REQUESTS, ...API_REQUESTS]);

  const look = async () => {
    try {
      Object.assign(seen, await cdp.evaluate(SNAPSHOT));
    } catch (error) {
      if (error instanceof PageLost) seen.lost = error.message;
      // Anything else is a document that is being replaced (the route error page
      // reloads once by itself, staleChunk.ts). Keep the last answer, ask again.
    }
  };

  const started = Date.now();
  // A server that takes the connection and never answers ends this call, not the
  // run: `look` reports the lost page like any other.
  await cdp.send('Page.navigate', { url: base + expected.route }).catch(() => {});
  do {
    await sleep(100);
    await look();
    // These are final; waiting on would only make a broken build slow to report.
    if (seen.lost || seen.exceptions.length > 0 || seen.failedFiles.length > 0 || seen.blocked.length > 0) break;
  } while (judge(expected, seen, { api }).length > 0 && Date.now() - started < BOOT_TIMEOUT_MS);
  const ms = Date.now() - started;

  await sleep(SETTLE_MS);
  await look();
  await cdp.close();
  // A chunk is asked for twice when the route error page reloads: say it once.
  return { problems: [...new Set(judge(expected, seen, { api }))], consoleErrors: [...new Set(consoleErrors)], ms };
}

// ── every chunk ─────────────────────────────────────────────────────────────

// The pages above run the chunks they need, which leaves out the workbench's
// views: they load only once the admin has data. A chunk that breaks while it is
// evaluated (a circular import the bundler ordered wrongly, for one) needs no
// data to show it, so every chunk is imported once. The names come from the
// chunks themselves: static and dynamic imports and Vite's preload lists. All of
// them run in one document, so a view that breaks only when it is the first one
// opened stays unseen.
const IMPORT_EVERY_CHUNK = `(async () => {
  const queue = [...document.querySelectorAll('script[type=module][src]')].map((s) => s.src);
  const found = new Set(queue);
  const broken = [];
  while (queue.length > 0) {
    const url = queue.shift();
    try {
      const response = await fetch(url);
      if (!response.ok) throw new Error('HTTP ' + response.status);
      const source = await response.text();
      for (const [, name] of source.matchAll(/["'\`](?:\\.|\\/?assets)\\/([\\w-]+\\.js)["'\`]/g)) {
        const next = new URL(name, url).href;
        if (!found.has(next)) { found.add(next); queue.push(next); }
      }
      await import(url);
    } catch (error) {
      broken.push(new URL(url).pathname + ': ' + String(error));
    }
  }
  return { count: found.size, broken };
})()`;

async function importEveryChunk(port, base) {
  const cdp = await openPage(port, VIEWPORT);
  // `import()` resolves all the same when a chunk leaves a promise or a timer
  // behind that throws a moment later. Only the tab itself reports those.
  const exceptions = [];
  collectExceptions(cdp, exceptions);
  await refuse(cdp, [...ANALYTICS_REQUESTS, ...API_REQUESTS]);
  // The 404 page: it is part of the entry chunk and asks the API for nothing.
  await cdp.goto(`${base}/gibt-es-nicht`);
  const { count, broken } = await cdp.evaluate(IMPORT_EVERY_CHUNK);
  await sleep(SETTLE_MS);
  // One more answer: it fails if the page crashed or got stuck while settling.
  await cdp.evaluate('true');
  await cdp.close();
  return { count, broken: [...broken, ...exceptions.map((text) => `uncaught exception: ${text}`)] };
}

// ── run ─────────────────────────────────────────────────────────────────────

function parseArgs(argv) {
  const opts = { base: 'http://localhost:3000', api: true };
  for (let i = 0; i < argv.length; i += 1) {
    const [flag, inline] = splitFlag(argv[i]);
    switch (flag) {
      case '--base':
        opts.base = (inline ?? argv[++i]).replace(/\/+$/, '');
        break;
      case '--no-api':
        opts.api = false;
        break;
      default:
        throw new Error(`unknown argument: ${flag}`);
    }
  }
  return opts;
}

/** Say where the run stood when it ended early. */
const during = (what) => (error) => {
  throw new Error(`${what}: ${error?.message ?? error}`);
};

async function main() {
  // Red until the last line says otherwise: a run that ends early for a reason
  // nobody thought of must not read as a site that starts.
  process.exitCode = 2;
  const opts = parseArgs(process.argv.slice(2));
  const publicPages = expectedPages();
  const pages = opts.api ? publicPages : [...publicPages, ADMIN_PAGE];

  const port = 9922 + Math.floor(Math.random() * 200);
  const chrome = await launchChrome(port, { ...VIEWPORT, label: 'boot-smoke' });
  let failed = 0;

  try {
    console.log(`boot smoke · ${opts.base} · ${opts.api ? 'with the API' : 'API refused'}\n`);

    for (const page of pages) {
      const { problems, consoleErrors, ms } = await visit(port, opts.base, page, opts).catch(during(page.route));
      if (problems.length === 0) {
        console.log(`  ok    ${page.route}  (${ms} ms)`);
        continue;
      }
      failed += 1;
      console.log(`  FAIL  ${page.route}`);
      for (const problem of problems) console.log(`          ${problem}`);
      for (const line of consoleErrors) console.log(`          console: ${line}`);
      if (failed === MAX_BROKEN_PAGES) {
        console.log(`  …     ${failed} broken pages, the rest are not opened`);
        break;
      }
    }

    const { count, broken } = await importEveryChunk(port, opts.base).catch(during('importing every chunk'));
    // Each public page is a chunk of its own, the 404 aside. Finding fewer means
    // the bundler writes its imports in a form this no longer reads.
    if (count < publicPages.length) broken.push(`only ${count} chunk(s) found — does IMPORT_EVERY_CHUNK still read this build?`);
    if (broken.length === 0) {
      console.log(`  ok    all ${count} chunks evaluate`);
    } else {
      failed += 1;
      console.log(`  FAIL  chunks (${count} found)`);
      // One broken chunk takes down every chunk that imports it.
      for (const problem of broken.slice(0, 5)) console.log(`          ${problem}`);
      if (broken.length > 5) console.log(`          … and ${broken.length - 5} more`);
    }
  } finally {
    chrome.kill();
  }

  console.log(failed === 0 ? '\nThe built site starts.' : `\n${failed} check(s) failed: the built site does not start as it should.`);
  process.exitCode = failed === 0 ? 0 : 1;
}

// Only when run, not when the test imports `expectedPages` and `judge`. The real
// path, because `import.meta.url` is one: through a symlink the two would differ
// and the script would do nothing, successfully.
if (process.argv[1] && import.meta.url === pathToFileURL(realpathSync(process.argv[1])).href) {
  main().catch((error) => {
    console.error(String(error?.message ?? error));
    process.exitCode = 2;
  });
}
