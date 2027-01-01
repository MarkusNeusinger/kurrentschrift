// Guards for the crawler pages (src/lib/seo/prerender.ts → app/prerender/).
// (a) COVERAGE: every public route in paths.ts has a page, plus the 404.
// (b) COMPLETENESS: the content pages mirror every string leaf of their
//     locale namespace unless a SKIP names it — a new section turns this red
//     until it is rendered or deliberately skipped.
// (c) DRIFT: the committed app/prerender/*.html equal a fresh render byte for
//     byte, and nothing else lies in that directory ("npm run prerender"
//     regenerates). CI runs tests before the build, so this checks the
//     committed files — exactly right, because the API image ships THOSE.
// (d) HEAD + CHROME: title, description, canonical/noindex, the marker the
//     bot-serving check looks for, the site nav on every page, the in-band
//     rights note.
import { existsSync, readdirSync, readFileSync, statSync } from 'node:fs';
import { join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { describe, expect, it } from 'vitest';

import { CONFIG } from '../../global-config.ts';
import { A4, PRESETS } from '../../lib/lineatur.ts';
import { maxCharsPerLine } from '../../lib/uebungstext.ts';
import { quiz } from '../../locales/de/quiz.ts';
import { schriftkunde } from '../../locales/de/schriftkunde.ts';
import { worksheet } from '../../locales/de/worksheet.ts';
import { paths } from '../../routes/paths.ts';
import { DIFFICULTIES, MODES, offersChoice, SCRIPTS } from '../../sections/quiz/quizOptions.ts';
import { SCHRIFTKUNDE_SECTIONS } from '../../sections/schriftkunde/sections.ts';
import {
  A4_WIDTH_MM,
  COMPLETENESS,
  DEFAULT_MARGIN_MM,
  DEFAULT_X_HEIGHT_MM,
  escapeHtml,
  KENNWERTE_LEGEND,
  kennwerte,
  LEGACY_OG_IMAGE,
  OG_PAGES,
  type OgPage,
  ogImageFor,
  ORIGIN,
  PAGES,
  PRERENDER_MARKER,
  PUBLIC_API,
  PUBLIC_SOURCE_ID,
  prerenderPath,
  renderAll,
  staleLastmods,
  standFromSitemap,
  UNIT_PEN_ANGLE,
  UNIT_SLANT,
} from './prerender.ts';

const appDir = fileURLToPath(new URL('../../../', import.meta.url));
const sitemap = readFileSync(join(appDir, 'public/sitemap.xml'), 'utf8');
const rendered = renderAll(sitemap);
const publicRoutes = Object.values(paths).filter((v): v is string => typeof v === 'string');
const noindexRoutes = new Set(PAGES.filter((s) => s.route !== null && s.noindex).map((s) => s.route));
const indexedRoutes = publicRoutes.filter((r) => !noindexRoutes.has(r));

function leaves(node: unknown, path: string, out: Array<{ path: string; value: string }>) {
  if (typeof node === 'string') {
    out.push({ path, value: node });
  } else if (Array.isArray(node)) {
    node.forEach((v, i) => leaves(v, `${path}.${i}`, out));
  } else if (node && typeof node === 'object') {
    for (const [k, v] of Object.entries(node)) leaves(v, path ? `${path}.${k}` : k, out);
  }
}

const walk = (dir: string, prefix = ''): string[] =>
  readdirSync(dir).flatMap((name) => {
    const full = join(dir, name);
    return statSync(full).isDirectory() ? walk(full, `${prefix}${name}/`) : [`${prefix}${name}`];
  });

describe('crawler prerender', () => {
  it('covers every public route plus the 404, with unique files', () => {
    const routes = PAGES.map((s) => s.route).filter((r): r is string => r !== null);
    expect(new Set(routes)).toEqual(new Set(publicRoutes));
    expect(PAGES.some((s) => s.route === null && s.noindex)).toBe(true);
    const files = PAGES.map((s) => s.file);
    expect(new Set(files).size).toBe(files.length);
  });

  for (const { file, catalogue, skip } of COMPLETENESS) {
    it(`${file} mirrors every locale leaf (or names it in SKIP)`, () => {
      const html = rendered.get(file)!;
      const all: Array<{ path: string; value: string }> = [];
      leaves(catalogue, '', all);
      expect(all.length).toBeGreaterThan(5);
      const missing = all.filter(
        ({ path, value }) =>
          !skip.some((re) => re.test(path)) && !html.includes(escapeHtml(value)) && !html.includes(value),
      );
      expect(missing.map((m) => m.path), `Locale-Blätter fehlen in ${file}`).toEqual([]);
    });
  }

  it('matches the committed app/prerender/ byte for byte, with nothing extra', () => {
    const dir = join(appDir, 'prerender');
    const onDisk = walk(dir).filter((f) => f.endsWith('.html')).sort();
    expect(onDisk, 'app/prerender/ enthält andere Dateien als der Renderer erzeugt').toEqual([...rendered.keys()].sort());
    for (const [file, html] of rendered) {
      expect(readFileSync(join(dir, file), 'utf8'), `app/prerender/${file} ist veraltet — \`npm run prerender\` ausführen`).toBe(
        html,
      );
    }
  });

  it('carries head, marker, nav and rights note on every page', () => {
    for (const spec of PAGES) {
      const html = rendered.get(spec.file)!;
      expect(html.startsWith(PRERENDER_MARKER), spec.file).toBe(true);
      expect(html).toContain(`<title>${escapeHtml(spec.title)}</title>`);
      expect(html).toContain(`<meta name="description" content="${escapeHtml(spec.description)}">`);
      if (spec.route === null || spec.noindex) {
        // The 404 and the noindex pages (/statistik) declare no canonical.
        expect(html).toContain('<meta name="robots" content="noindex,follow">');
        expect(html).not.toContain('rel="canonical"');
        expect(html).not.toContain('Kanonische Fassung');
      } else {
        const url = spec.route === '/' ? `${ORIGIN}/` : `${ORIGIN}${spec.route}`;
        expect(html).toContain(`<link rel="canonical" href="${url}">`);
        expect(html).toContain(`<meta property="og:url" content="${url}">`);
        expect(html).not.toContain('noindex');
      }
      // The noindex pages are not part of the crawler nav: /statistik is
      // reached from the Impressum's counting paragraph, as in the SPA, where
      // only the footer and that sentence link it (statistik-seite.md §7).
      for (const route of indexedRoutes.filter((r) => r !== '/')) {
        expect(html, `${spec.file} nav lacks ${route}`).toContain(`href="${ORIGIN}${route}"`);
      }
      expect(html).toContain('ai-train=yes');
      expect(html).toContain('gesondert vorbehalten');
      expect(html).toContain('<html lang="de">');
    }
  });

  it('keeps /statistik low-key: noindex, reached from the Impressum, whose anchors match the SPA', () => {
    // statistik-seite.md §7 + §8.2: no nav entry, no canonical; the Impressum's
    // counting sentence links the page, and the two paragraphs the tiles jump
    // to carry the same ids as ImpressumView.
    const spec = PAGES.find((s) => s.route === paths.statistik)!;
    expect(spec.noindex).toBe(true);
    const imprint = rendered.get('impressum.html')!;
    expect(imprint).toContain(`href="${ORIGIN}${paths.statistik}"`);
    expect(imprint).toContain('<p id="zaehlung">');
    expect(imprint).toContain('<p id="geteilte-links">');
    expect(rendered.get('index.html')).not.toContain(`href="${ORIGIN}${paths.statistik}"`);
  });

  it('previews every keyed page with its own counted card on the API host, the rest with the legacy card', () => {
    // The key table itself is pinned against api/shared_links.py by
    // tests/test_shared_links.py; this checks the head actually uses it.
    const keyed = new Set<string>(Object.values(OG_PAGES));
    for (const spec of PAGES) {
      const html = rendered.get(spec.file)!;
      const key = (Object.keys(OG_PAGES) as OgPage[]).find((k) => OG_PAGES[k] === spec.route);
      const image = key ? `${PUBLIC_API}/og/${key}.png` : `${ORIGIN}/og.png`;
      expect(key !== undefined, `${spec.file}: keyed`).toBe(spec.route !== null && keyed.has(spec.route));
      expect(html, spec.file).toContain(`<meta property="og:image" content="${image}">`);
      expect(html, spec.file).toContain(`<meta name="twitter:image" content="${image}">`);
    }
    // Only the Impressum and the 404 stay on the uncounted apex card — the
    // counter's key list leaves them out on purpose (statistik-seite.md §5).
    expect(PAGES.filter((s) => ogImageFor(s.route) === LEGACY_OG_IMAGE).map((s) => s.file)).toEqual([
      'impressum.html',
      '404.html',
    ]);
  });

  it('restates the API host and public source the SPA uses', () => {
    // prerender.ts cannot import global-config (import.meta.env) under Node.
    expect(PUBLIC_API).toBe(CONFIG.publicApiBase);
    expect(PUBLIC_SOURCE_ID).toBe(CONFIG.sourceId);
  });

  it('restates the page geometry the worksheet opens with, and fills its counts in', () => {
    // Same reason: lineatur.ts resolves neither under plain Node. The help
    // text names a character count that follows the Mittellänge, so the
    // prerendered page must show a number, never a raw placeholder.
    const suetterlin = PRESETS.find((p) => p.id === 'suetterlin')!;
    expect(A4_WIDTH_MM).toBe(A4.widthMm);
    expect(DEFAULT_X_HEIGHT_MM).toBe(suetterlin.xHeightMm);
    expect(DEFAULT_MARGIN_MM).toBe(suetterlin.marginMm);
    const file = PAGES.find((pg) => pg.route === paths.worksheet)!.file;
    const html = rendered.get(file) ?? '';
    expect(html).not.toMatch(/\{\{\w+\}\}/);
    expect(html).toContain(
      `bei ${DEFAULT_X_HEIGHT_MM} mm Mittellänge sind das etwa ${maxCharsPerLine(DEFAULT_X_HEIGHT_MM, DEFAULT_MARGIN_MM, A4_WIDTH_MM - DEFAULT_MARGIN_MM)} Zeichen`,
    );
  });

  it('holds the Kennwerte and the prose facts together, with every angle naming its reference', () => {
    // A model reading one script's card alone must find the convention on
    // the card, and must never take a pen-edge angle for a slant.
    for (const v of schriftkunde.variants) {
      const fact = (k: string) => v.facts.find((f) => f.k === k)?.v ?? '';
      const slant = fact('Schräglage') || fact('Schriftlage');
      expect(slant, v.id).toContain('zur Grundlinie');
      for (const n of v.data.slantDeg) expect(slant, v.id).toContain(String(n));
      if ('slantAround1900Deg' in v.data) for (const n of v.data.slantAround1900Deg) expect(slant).toContain(String(n));
      // Spaced ratio („2 : 1 : 2", Duden's Verhältniszeichen) — ONE notation
      // across the public texts; the worksheet presets and the hubs already
      // wrote it that way (website audit 2026-09-02). The machine-readable
      // Kennwerte keep the numeric array; only the prose is pinned here.
      expect(fact('Lineatur'), v.id).toContain(v.data.lineature.join(' : '));
      if ('lineatureAlt' in v.data) expect(fact('Lineatur')).toContain(v.data.lineatureAlt.join(' : '));
      expect(fact('Feder'), v.id).toContain(v.data.pen);
      if ('penAngleDeg' in v.data) {
        for (const n of v.data.penAngleDeg) expect(fact('Feder')).toContain(String(n));
        expect(fact('Feder')).toContain('Federkante');
      }
      expect(fact('Strich'), v.id).toContain(v.data.stroke);
    }
    expect(kennwerte().map((k) => k.id)).toEqual(schriftkunde.variants.map((v) => v.id));
    // The worksheet presets carry the same two angles and must name the same
    // references — a preset line is read on its own, like a card.
    for (const preset of Object.values(worksheet.presets)) {
      if (/Schräglage \d/.test(preset.note)) expect(preset.note).toContain('zur Grundlinie');
      if (/Federkante|Federwinkel/.test(preset.note)) expect(preset.note).toContain('zur Schreiblinie');
    }
  });

  it('measures every page against the rendered file a crawler is served', () => {
    // scripts/check-sitemap-lastmod.mjs holds every <lastmod> against the git
    // history of exactly this path — a page whose rendered file is missing
    // would silently drop out of that guard.
    for (const spec of PAGES) {
      expect(prerenderPath(spec), spec.file).toBe(`prerender/${spec.file}`);
      expect(existsSync(join(appDir, prerenderPath(spec))), spec.file).toBe(true);
    }
  });

  it('calls a <lastmod> stale only when the rendered page is newer', () => {
    // The pages with a <loc>: neither the 404 nor a noindex page has one.
    const routed = PAGES.filter((p) => p.route !== null && !p.noindex);
    const clean = { sitemapXml: sitemap, dirty: new Set<string>(), today: '2026-09-03' };
    // The committed state: every date sits at or above its file's own history.
    expect(staleLastmods(PAGES, { ...clean, newestCommit: () => '2000-01-01' })).toEqual([]);
    // The date the sitemap already carries is never "newer than" itself —
    // otherwise every bump would have to be re-bumped the next day.
    const own = (file: string) =>
      standFromSitemap(sitemap, routed.find((p) => prerenderPath(p) === file)!.route!);
    expect(staleLastmods(PAGES, { ...clean, newestCommit: own })).toEqual([]);
    // One committed page moved past its date: reported, and named by the file.
    const tafel = routed.find((p) => p.route === paths.tafel)!;
    const oneMoved = staleLastmods(PAGES, {
      ...clean,
      newestCommit: (file) => (file === prerenderPath(tafel) ? '2099-01-01' : own(file)),
    });
    expect(oneMoved).toEqual([
      {
        route: paths.tafel,
        lastmod: standFromSitemap(sitemap, paths.tafel),
        changed: '2099-01-01',
        file: prerenderPath(tafel),
        uncommitted: false,
      },
    ]);
    // An unsaved edit counts as today and outranks the history — that is what
    // makes the check bite in the same `npm run prerender` that produced it.
    const unsaved = staleLastmods(PAGES, {
      sitemapXml: sitemap,
      dirty: new Set([prerenderPath(tafel)]),
      newestCommit: own,
      today: '2099-12-31',
    });
    expect(unsaved.map((s) => [s.route, s.changed, s.uncommitted])).toEqual([[paths.tafel, '2099-12-31', true]]);
    // Without history (a shallow clone, an unpacked tarball) the guard keeps
    // only the working-tree half instead of raising ten false alarms.
    expect(staleLastmods(PAGES, { ...clean, newestCommit: () => null })).toEqual([]);
    // The 404 and /statistik have no <loc>, so they can never be reported.
    expect(staleLastmods(PAGES, { ...clean, newestCommit: () => '2099-01-01' }).map((s) => s.route)).toEqual(
      routed.map((p) => p.route),
    );
  });

  it('offers the crawler no quiz option the setup keeps hidden', () => {
    // The page must not advertise a script or a difficulty level that does not
    // exist — it did, until the website audit 2026-09-02 (Kurrent, Offenbacher
    // and three handwriting levels in the <dl>). The rule is the SPA's:
    // a row appears only where `offersChoice` holds, and only its AVAILABLE
    // options are named. Flipping an option to `available: true` in
    // quizOptions.ts makes this pass again — editing the HTML by hand does not.
    const html = rendered.get('quiz.html')!;
    const body = html.slice(html.indexOf('<main>'), html.indexOf('</main>'));
    const list = body.match(/<dl>([\s\S]*?)<\/dl>/)?.[1] ?? '';
    for (const option of [...SCRIPTS, ...MODES, ...DIFFICULTIES]) {
      if (option.available) continue;
      expect(list, `${option.label} steht im Quiz-Body, ist aber nicht wählbar`).not.toContain(escapeHtml(option.label));
    }
    // …and a row that offers no choice has no <dt> at all.
    const rowShown = (label: string) => list.includes(`<dt>${escapeHtml(label)}</dt>`);
    expect(rowShown(quiz.setup.scriptLabel)).toBe(offersChoice(SCRIPTS));
    expect(rowShown(quiz.setup.taskLabel)).toBe(offersChoice(MODES));
    expect(rowShown(quiz.setup.difficultyLabel)).toBe(offersChoice(DIFFICULTIES));
    // Every option that IS available still has to be named — a filter that
    // silently dropped everything would pass the two checks above.
    const groups: { options: readonly { label: string; available: boolean }[]; label: string }[] = [
      { options: SCRIPTS, label: quiz.setup.scriptLabel },
      { options: MODES, label: quiz.setup.taskLabel },
      { options: DIFFICULTIES, label: quiz.setup.difficultyLabel },
    ];
    for (const group of groups) {
      if (!rowShown(group.label)) continue;
      for (const option of group.options.filter((o) => o.available)) {
        expect(list, option.label).toContain(escapeHtml(option.label));
      }
    }
  });

  it('gives the Schriftkunde page a jump list whose anchors resolve, in page order', () => {
    const html = rendered.get('schriftkunde.html')!;
    const body = html.slice(html.indexOf('<main>'), html.indexOf('</main>'));
    // The <nav> under the header lists every section once …
    const nav = body.match(/<nav aria-label="[^"]+">([\s\S]*?)<\/nav>/)![1];
    const linked = [...nav.matchAll(/<a href="#([^"]+)">/g)].map((m) => m[1]);
    expect(linked).toEqual(SCHRIFTKUNDE_SECTIONS.map((s) => s.id));
    // … and each anchor is an <h2 id> further down, in the same order — a
    // SPA section that moved without its prerender twin shows up here.
    const headings = [...body.matchAll(/<h2 id="([^"]+)">/g)].map((m) => m[1]);
    expect(headings).toEqual(linked);
    // The Kennwerte JSON-LD links #kurrent / #suetterlin / #offenbacher — the
    // script cards carry those ids (on the page as on the card's <h3> here).
    for (const k of kennwerte()) expect(body).toContain(`<h3 id="${k.id}">`);
    // The specimen strips are named by their Antiqua labels, never embedded.
    for (const row of schriftkunde.letters) {
      if (!('specimens' in row)) continue;
      expect(body).toContain(`<em>(Schriftprobe auf der Webseite, live geschrieben: ${row.specimens.map((s) => s.label).join(' · ')})</em>`);
    }
    expect(body).toContain(escapeHtml(schriftkunde.lettersSpecimenNote));
  });

  it('renders the Kennwerte as a visible JSON block and as JSON-LD on the Schriftkunde page', () => {
    const html = rendered.get('schriftkunde.html')!;
    expect(html).toContain('<pre><code class="language-json">');
    expect(html).toContain('&quot;slantDeg&quot;'.replace(/&quot;/g, '"')); // quotes stay quotes in the block
    expect(html).toContain(escapeHtml(KENNWERTE_LEGEND));
    expect(html).toContain('"@type":"ItemList"');
    // Two angle units, never one: the slant to the baseline, the pen angle to
    // the writing line — the JSON-LD must say which is which per property.
    const ld = JSON.parse(html.match(/<script type="application\/ld\+json">(\{"@context":"https:\/\/schema.org","@type":"ItemList"[\s\S]*?)<\/script>/)![1]);
    const units = new Map<string, string>();
    for (const item of ld.itemListElement) {
      for (const prop of item.item.additionalProperty) if (prop.unitText) units.set(prop.name, prop.unitText);
    }
    expect(units.get('slantDeg')).toBe(UNIT_SLANT);
    expect(units.get('slantAround1900Deg')).toBe(UNIT_SLANT);
    expect(units.get('penAngleDeg')).toBe(UNIT_PEN_ANGLE);
    expect(UNIT_PEN_ANGLE).not.toBe(UNIT_SLANT);
    // The block parses back to the locale's data.
    const block = html.match(/<pre><code class="language-json">([\s\S]*?)<\/code><\/pre>/)![1];
    const parsed = JSON.parse(block.replace(/&lt;/g, '<').replace(/&gt;/g, '>').replace(/&amp;/g, '&'));
    expect(parsed.map((k: { id: string }) => k.id)).toEqual(['kurrent', 'suetterlin', 'offenbacher']);
  });

  it('gives machines the letter recipes on the Tafel page and in llms.txt', () => {
    const html = rendered.get('tafel.html')!;
    const src = `${PUBLIC_API}/sources/${PUBLIC_SOURCE_ID}`;
    for (const url of [
      `${PUBLIC_API}/sources`,
      `${src}/templates`,
      `${src}/bboxes/{glyph_key}/crop`,
      `${src}/write/glyphs/{glyph_key}.svg`,
      `${src}/write/glyphs?keys=a,n`,
      `${src}/write/word?text=lesen`,
      `${src}/write/word.svg?text=lesen`,
      // The path form, for clients that drop query strings (2026-09-18) —
      // both shapes as full URLs, because a strict fetch tool accepts only
      // URLs it has already seen.
      `${src}/write/word/lesen`,
      `${src}/write/word/lesen.svg`,
    ]) {
      expect(html, url).toContain(escapeHtml(url));
    }
    const llms = readFileSync(join(appDir, 'public/llms.txt'), 'utf8');
    expect(llms).toContain(`${src}/write/glyphs/{glyph_key}.svg`);
    expect(llms).toContain(`${src}/bboxes/{glyph_key}/crop`);
    // llms.txt is what an agent reads BEFORE touching the API: the path form
    // and the meaning of a 422 on a /write route must stand there in full.
    expect(llms).toContain(`${src}/write/word/lesen`);
    expect(llms).toContain(`${src}/write/word/lesen.svg`);
    expect(llms).toContain('no_query_string');
  });

  it('spells the full word-render URL out on the pages an assistant reads for it', () => {
    // Assistants' fetch tools commonly allow only URLs that already appeared
    // in a fetched page — a placeholder pattern or the llms.txt convention
    // alone does not clear that gate (assistant protocol, 2026-08-28). So the
    // COMPLETE example URL and the note that `text` is free must stand in the
    // prose of Federprobe and Schriftkunde, and llms.txt must be linked by
    // full URL there and from every page's footer.
    const wordSvg = `${PUBLIC_API}/sources/${PUBLIC_SOURCE_ID}/write/word.svg?text=lesen`;
    for (const file of ['federprobe.html', 'schriftkunde.html']) {
      const html = rendered.get(file)!;
      expect(html, file).toContain(escapeHtml(wordSvg));
      expect(html, file).toContain('<code>text</code>');
      expect(html, file).toContain(`${ORIGIN}/llms.txt`);
    }
    for (const spec of PAGES) {
      expect(rendered.get(spec.file)!, `${spec.file} footer lacks llms.txt`).toContain(`href="${ORIGIN}/llms.txt"`);
    }
  });

  it('never renders a link with an undefined or relative target', () => {
    // A hub card without its route once rendered „kurrentschrift.inkundefined"
    // (#453). Every href is absolute to the site/API, a fragment, or a mailto
    // (the Impressum) — never a relative path a crawler would resolve wrong.
    for (const [file, html] of rendered) {
      const body = html.slice(html.indexOf('<main>'), html.indexOf('</main>'));
      for (const m of body.matchAll(/href="([^"]*)"/g)) {
        expect(m[1], `${file}: ${m[1]}`).not.toContain('undefined');
        expect(m[1], `${file}: ${m[1]}`).toMatch(/^(https?:\/\/|#|mailto:)/);
      }
    }
  });

  it('never leaves an unescaped angle bracket from the locale in the body', () => {
    // A locale string with "<" would break the document; escapeHtml is the
    // only path from locale to HTML, so a leak means a helper bypassed it.
    for (const [file, html] of rendered) {
      const body = html.slice(html.indexOf('<main>'), html.indexOf('</main>'));
      expect(body, file).not.toMatch(/<(?![a-z/!])/);
    }
  });
});
