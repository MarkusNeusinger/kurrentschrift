// Drift guard for the SEO/LLM surface: the public route set in paths.ts, the
// per-route copy in locales/de/seo.ts, and the static files public/sitemap.xml,
// public/llms.txt and public/robots.txt must describe the SAME site. Every one
// of these has drifted silently before (stale lastmod, routes missing from
// llms.txt) because nothing coupled them — this test is that coupling. On a new
// public route: add the seo entry, the sitemap <url> and (for content pages)
// the llms.txt link, and this test goes green again.

import { readFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { describe, expect, it } from 'vitest';

import { seo } from '@/locales/de/seo';
import { paths } from './paths';

const ORIGIN = 'https://kurrentschrift.ink';
const pub = (rel: string) => readFileSync(fileURLToPath(new URL(`../../public/${rel}`, import.meta.url)), 'utf8');

// The public routes are the top-level string values of paths (the admin lives
// in nested objects and is deliberately absent from every SEO surface).
const publicPaths = Object.values(paths).filter((v): v is string => typeof v === 'string');
// The public routes that stay OUT of the index, and so out of the sitemap and
// llms.txt: /statistik is about the website, not about the script
// (docs/proposals/statistik-seite.md §7). A new one is added here AND gets
// `noindex: true` in its seo entry — the test below holds the two together.
const NOINDEX_PATHS: ReadonlySet<string> = new Set([paths.statistik]);
const indexedPaths = publicPaths.filter((p) => !NOINDEX_PATHS.has(p));

describe('seo coverage', () => {
  it('has one seo entry per public route plus the two surfaces without a route', () => {
    // Not name-matched (path keys and seo keys legitimately differ: scribe →
    // federprobe); the count plus the uniqueness checks below pin the set.
    // The two extras render at an address that belongs to something else — the
    // 404 and the route error page — and both stay out of the index.
    expect(Object.keys(seo)).toHaveLength(publicPaths.length + 2);
    expect(seo.notFound.noindex && seo.routeError.noindex).toBe(true);
  });

  it('marks the noindex routes noindex in their seo entry', () => {
    expect(seo.statistik.noindex).toBe(true);
    // Every noindex entry besides the two route-less surfaces is a NOINDEX_PATHS route.
    const flagged = Object.entries(seo).filter(([, e]) => 'noindex' in e && e.noindex);
    expect(flagged).toHaveLength(NOINDEX_PATHS.size + 2);
  });

  it('puts a search term into every indexable title, the brand last', () => {
    // The title rule of seo.ts (SEO audit 2026-08-29): what a person types —
    // Sütterlin, Kurrent, alte deutsche Schrift, Schreibschrift — stands in
    // the title, the brand closes it after the „ · " delimiter; „Lese-Quiz ·
    // kurrentschrift.ink" is findable by nobody. Two deliberate exceptions:
    // the home page IS the brand and leads with it (the term follows); the
    // Impressum and the noindex 404 are exempt (nobody searches for them).
    const BRAND = 'kurrentschrift.ink';
    for (const [key, entry] of Object.entries(seo)) {
      if (key === 'impressum' || ('noindex' in entry && entry.noindex)) continue;
      expect(entry.title, key).toMatch(/Sütterlin|Kurrent|deutsche Schrift|Schreibschrift/);
      // Plain string checks — the brand's dot would be a wildcard in a RegExp.
      if (key === 'home') expect(entry.title.startsWith(`${BRAND} — `), key).toBe(true);
      else expect(entry.title.endsWith(` · ${BRAND}`), key).toBe(true);
    }
  });

  it('has unique, plausibly sized titles and descriptions', () => {
    const entries = Object.values(seo);
    const titles = entries.map((e) => e.title);
    const descriptions = entries.map((e) => e.description);
    expect(new Set(titles).size).toBe(titles.length);
    expect(new Set(descriptions).size).toBe(descriptions.length);
    for (const t of titles) expect(t.length, t).toBeGreaterThanOrEqual(10);
    for (const t of titles) expect(t.length, t).toBeLessThanOrEqual(80);
    for (const d of descriptions) expect(d.length, d).toBeGreaterThanOrEqual(40);
    // 155, not 200: Google truncates a longer description mid-sentence, and
    // the clause that is lost is usually the one carrying the promise — five
    // descriptions had drifted to 190 under the old gate (audit 2026-09-02).
    for (const d of descriptions) expect(d.length, d).toBeLessThanOrEqual(155);
  });

  it('sitemap lists exactly the indexed public routes', () => {
    const xml = pub('sitemap.xml');
    const locs = [...xml.matchAll(/<loc>([^<]+)<\/loc>/g)].map((m) => m[1]);
    const expected = indexedPaths.map((p) => (p === '/' ? `${ORIGIN}/` : `${ORIGIN}${p}`));
    expect(new Set(locs)).toEqual(new Set(expected));
    // every entry carries a real ISO date — an empty/malformed lastmod is how
    // the whole file gets ignored by crawlers
    const lastmods = [...xml.matchAll(/<lastmod>([^<]+)<\/lastmod>/g)].map((m) => m[1]);
    expect(lastmods).toHaveLength(locs.length);
    for (const d of lastmods) expect(d).toMatch(/^\d{4}-\d{2}-\d{2}$/);
  });

  it('llms.txt links every public content route', () => {
    const txt = pub('llms.txt');
    // '/' is the document's own subject (header line), not a list entry.
    // Word-boundary match, not substring: a line linking a sibling file such
    // as /schriftkunde.md must not count as the link to the /schriftkunde
    // page. The literal parts are regex-escaped — the dots in the origin
    // would otherwise match any character and quietly weaken the guard.
    const escapeRe = (s: string) => s.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
    for (const p of indexedPaths.filter((v) => v !== '/')) {
      expect(txt, `llms.txt fehlt ${p}`).toMatch(new RegExp(`${escapeRe(ORIGIN + p)}(?![\\w.-])`));
    }
    for (const p of NOINDEX_PATHS) expect(txt, `llms.txt nennt ${p}`).not.toContain(ORIGIN + p);
  });

  it('llms.txt announces the prerendered pages for clients without JavaScript', () => {
    // The crawler pages (app/prerender/, served by the API behind the nginx
    // bot map) must not ship unannounced — llms.txt is where the no-JS
    // agents they exist for look first, and it tells the unmapped ones where
    // the text lives instead.
    const txt = pub('llms.txt');
    expect(txt).toContain('vorgerenderte HTML-Fassung');
    expect(txt).toContain('app/src/locales/de/');
  });

  it('robots.txt announces the sitemap and the machine guide', () => {
    expect(pub('robots.txt')).toContain(`Sitemap: ${ORIGIN}/sitemap.xml`);
    // llms.txt is only findable by guessing the convention unless the files a
    // client actually fetches point to it (crawler-richtlinie.md §3).
    expect(pub('robots.txt')).toContain(`${ORIGIN}/llms.txt`);
  });

  it('the SPA shell itself carries the machine fallback', () => {
    // Agents NOT in the nginx $is_bot map get the shell on every route, and
    // most read raw HTML without executing JS. The shell must therefore name
    // the machine guide and one complete, callable example URL — in the head
    // link and the <noscript> block (crawler-richtlinie.md §3).
    const shell = readFileSync(fileURLToPath(new URL('../../index.html', import.meta.url)), 'utf8');
    expect(shell).toContain('rel="alternate" type="text/plain" href="/llms.txt"');
    expect(shell).toContain('<noscript>');
    expect(shell).toContain(`${ORIGIN}/llms.txt`);
    expect(shell).toContain('https://api.kurrentschrift.ink/sources/suetterlin-1922/write/word.svg?text=lesen');
    expect(shell).toContain('text-Parameter ist frei');
  });
});
