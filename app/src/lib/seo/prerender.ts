// Prerendered HTML for clients without JavaScript — search crawlers, AI
// assistants and their user-directed fetchers, link previews. nginx routes a
// mapped crawler user agent (app/nginx.conf `$is_bot`, the list shared verbatim
// with anyplot) to the API's `/seo-proxy/{route}`, which serves the file this
// module rendered at build time; humans get the SPA at the same URL. Doctrine:
// docs/reference/crawler-richtlinie.md §3, docs/reference/frontend-stack.md §6.
//
// The renderer walks the SAME locale catalogue the pages render, in each
// page's DOM order — one rule per view component — so the crawler reads what
// the visitor reads. It is PURE (no fs, no process): `tsc`, ESLint and Vitest
// cover it, while the Node build script (scripts/build-prerender.mjs) imports
// it via type stripping and writes app/prerender/*.html. Those files are
// COMMITTED (the API image ships them, api/Dockerfile) and pinned by the
// drift guard in prerender.test.ts.
//
// Relative imports WITH the .ts extension on purpose (not the house `@/`
// alias): plain Node knows neither the alias nor extensionless resolution;
// `allowImportingTsExtensions` covers this, and Vite/Vitest resolve it too.
// Erasable syntax only (no enums/namespaces/parameter properties) — Node's
// type stripping rejects anything else.
import { common } from '../../locales/de/common.ts';
import { hub } from '../../locales/de/hub.ts';
import { impressum } from '../../locales/de/impressum.ts';
import { landing } from '../../locales/de/landing.ts';
import { quiz } from '../../locales/de/quiz.ts';
import { schriftkunde } from '../../locales/de/schriftkunde.ts';
import { scribe } from '../../locales/de/scribe.ts';
import { seo } from '../../locales/de/seo.ts';
import { statistik } from '../../locales/de/statistik.ts';
import { tafel } from '../../locales/de/tafel.ts';
import { vergleichen } from '../../locales/de/vergleichen.ts';
import { worksheet } from '../../locales/de/worksheet.ts';
import { LOOKALIKES } from '../../lib/lesarten.ts';
import { maxCharsPerLine } from '../../lib/uebungstext.ts';
import { paths } from '../../routes/paths.ts';
import { DIFFICULTIES, MODES, offersChoice, SCRIPTS } from '../../sections/quiz/quizOptions.ts';
import { SCHRIFTKUNDE_SECTIONS, SECTION_IDS } from '../../sections/schriftkunde/sections.ts';
import { TRY_TARGETS } from '../../sections/schriftkunde/tryTargets.ts';

export const ORIGIN = 'https://kurrentschrift.ink';
// The public API host and the source the public pages write from — the same
// values as CONFIG in global-config.ts, restated here because that module
// reads `import.meta.env`, which the Node-run build has no notion of;
// prerender.test.ts holds the two in step.
export const PUBLIC_API = 'https://api.kurrentschrift.ink';
export const PUBLIC_SOURCE_ID = 'suetterlin-1922';
// Every page key of the API's preview image `/og/{key}.png` and the canonical
// route it previews — the TS twin of `OG_PAGES` in api/shared_links.py, which
// counts a share per key (docs/proposals/statistik-seite.md §5);
// tests/test_shared_links.py holds the two equal, and the Python table against
// paths.ts. Literal routes rather than `paths.*` so that test can read this
// object as plain text.
export const OG_PAGES = {
  home: '/',
  schriftkunde: '/schriftkunde',
  lesen: '/lesen',
  vergleichen: '/lesen/vergleichen',
  schreiben: '/schreiben',
  uebungsblatt: '/schreiben/uebungsblatt',
  federprobe: '/federprobe',
  tafel: '/tafel',
  quiz: '/quiz',
  statistik: '/statistik',
} as const;
export type OgPage = keyof typeof OG_PAGES;
// The previous, uncounted card on the apex (nginx's static location). It stays
// served for previews cached before the switch, and it is still the image of
// the pages without a key — the Impressum and the 404, which the share counter
// deliberately leaves out: lending them `home`'s key would count their shares
// as shares of the landing page.
export const LEGACY_OG_IMAGE = `${ORIGIN}/og.png`;
// Absolute and on the API host: on the apex, `/og/*.png` would hit nginx's
// static-file location (a 404), and any detour through nginx would lose the
// edge's verdict the counter records.
export const ogImageUrl = (page: OgPage): string => `${PUBLIC_API}/og/${page}.png`;
/** The preview image of a route: its own key's counted card, else the legacy card. */
export function ogImageFor(route: string | null): string {
  const key = (Object.keys(OG_PAGES) as OgPage[]).find((k) => OG_PAGES[k] === route);
  return key ? ogImageUrl(key) : LEGACY_OG_IMAGE;
}
// The card is written by the engine, not set in the show font (tools/ogcard),
// so the alt text says what it shows AND in which script — the same honesty the
// hero caption keeps (HeroWritten: never claim a live synthesis over a font).
const OG_IMAGE_ALT =
  'Das Wort „Kurrentſchrift“, von der Synthese-Engine in Sütterlin geschrieben, über dem Satz „Alte Briefe wieder lesen — und selbst zur Feder greifen“';
// The icon links of index.html, restated absolute: a crawler never receives
// the SPA shell, so without them its only icon candidate is the /favicon.ico
// fallback — and absolute, because /seo-proxy is also reachable on the API host.
const ICON_LINKS = [
  `<link rel="icon" href="${ORIGIN}/favicon.ico" sizes="48x48">`,
  `<link rel="icon" href="${ORIGIN}/favicon.svg" type="image/svg+xml">`,
  `<link rel="apple-touch-icon" href="${ORIGIN}/apple-touch-icon.png">`,
];
// First line of every prerendered file. The daily bot-serving check
// (.github/workflows/bot-serving-check.yml) looks for exactly this string to
// tell a prerendered page from the SPA shell — keep it stable.
export const PRERENDER_MARKER = '<!-- kurrentschrift.ink prerender -->';

type SourceRef = { readonly label: string; readonly href: string };
type TermItem = { readonly term: string; readonly desc: string };
type LetterItem = TermItem & { readonly specimens?: readonly { readonly key: string; readonly label: string }[] };

// ---------------------------------------------------------------- escaping

export function escapeHtml(s: string): string {
  return s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
}
const e = escapeHtml;
// Text inside <pre><code>: only the three characters that would break the
// document — quotes stay quotes, so an HTML→Markdown converter hands a model
// the JSON verbatim.
const escapeCode = (s: string) => s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
// `</` inside a <script> would end it early; the escape is plain JSON and
// parses back to the identical string.
const jsonLd = (payload: object) =>
  `<script type="application/ld+json">${JSON.stringify(payload).replace(/<\//g, '\\u003c/')}</script>`;

// ---------------------------------------------------------------- stand date

// The Stand date is read from sitemap.xml's <lastmod> for the route —
// deterministic (no new Date(); the files must not change on every build)
// and coupled to the already-maintained rule "bump <lastmod> when a page's
// content changes". Exported so the build script and the drift test parse it
// identically.
export function standFromSitemap(sitemapXml: string, route: string): string {
  const loc = route === '/' ? `${ORIGIN}/` : `${ORIGIN}${route}`;
  const re = new RegExp(`<loc>${loc.replace(/[.*+?^${}()|[\]\\/]/g, '\\$&')}</loc>\\s*<lastmod>([0-9-]+)</lastmod>`);
  const m = sitemapXml.match(re);
  if (!m) throw new Error(`sitemap.xml carries no <lastmod> for ${route} — the prerender needs it as its Stand date`);
  return m[1];
}

export function latestStand(sitemapXml: string): string {
  const dates = [...sitemapXml.matchAll(/<lastmod>([0-9-]+)<\/lastmod>/g)].map((m) => m[1]).sort();
  if (dates.length === 0) throw new Error('sitemap.xml carries no <lastmod> at all');
  return dates[dates.length - 1];
}

export interface StaleRoute {
  readonly route: string;
  readonly lastmod: string;
  /** The date the rendered page last changed, YYYY-MM-DD. */
  readonly changed: string;
  /** The rendered file that carries that date, app-relative. */
  readonly file: string;
  /** True when the date comes from the working tree, not from a commit. */
  readonly uncommitted: boolean;
}

export interface LastmodEvidence {
  readonly sitemapXml: string;
  /** App-relative paths that differ from HEAD right now. */
  readonly dirty: ReadonlySet<string>;
  /** Newest commit date of an app-relative path, or null when history is unusable. */
  readonly newestCommit: (file: string) => string | null;
  /** YYYY-MM-DD, passed in so the check is a pure function of its inputs. */
  readonly today: string;
}

/**
 * Every route whose <lastmod> is older than the page a crawler is served.
 *
 * The evidence is the RENDERED file, `app/prerender/<page>.html` — which is
 * the literal answer to "when did this page change", and the only one that
 * cannot drift: the guard used to hold each route against a hand-kept list of
 * locale and data modules, which failed in both directions. A shared file
 * (seo.ts, landing.ts) marked pages stale whose text had not moved, while a
 * body reaching for a module nobody had listed changed the page with the
 * guard none the wiser.
 *
 * The build writes the files immediately before this runs, so an edit that
 * reaches the crawler page shows up as a dirty file and counts as today —
 * that is what makes the check bite while the change is still in the working
 * tree. `<lastmod>` itself is printed into the page as its Stand line, so
 * bumping the date rewrites the file again and lands on changed == lastmod.
 */
export function staleLastmods(pages: readonly PageSpec[], evidence: LastmodEvidence): StaleRoute[] {
  const stale: StaleRoute[] = [];
  for (const page of pages) {
    // The 404 and the noindex pages have no <loc> of their own; they carry
    // the file's newest date (renderAll).
    if (page.route === null || page.noindex) continue;
    const file = prerenderPath(page);
    const uncommitted = evidence.dirty.has(file);
    const changed = uncommitted ? evidence.today : evidence.newestCommit(file);
    const lastmod = standFromSitemap(evidence.sitemapXml, page.route);
    if (changed && changed > lastmod) stale.push({ route: page.route, lastmod, changed, file, uncommitted });
  }
  return stale;
}

// ---------------------------------------------------------------- fragments

const abs = (route: string) => `${ORIGIN}${route}`;
const a = (href: string, label: string) => `<a href="${e(href)}">${e(label)}</a>`;
const p = (text: string) => `<p>${e(text)}</p>`;
// An already escaped paragraph body that is a fragment target (the
// Impressum's counting paragraphs carry the ids the SPA gives them).
const pWithId = (id: string, html: string) => `<p id="${e(id)}">${html}</p>`;
// `id` makes a heading a fragment target — the Schriftkunde sections carry the
// same ids as the SPA's <section>s (sections/schriftkunde/sections.ts), so a
// /schriftkunde#… URL resolves for a person and a bot alike.
const h2 = (text: string, id?: string) => `<h2${id ? ` id="${e(id)}"` : ''}>${e(text)}</h2>`;
const h3 = (text: string, id?: string) => `<h3${id ? ` id="${e(id)}"` : ''}>${e(text)}</h3>`;
const em = (text: string) => `<p><em>${e(text)}</em></p>`;
const rows = (items: readonly TermItem[]) =>
  `<ul>${items.map((it) => `<li><strong>${e(it.term)}</strong> — ${e(it.desc)}</li>`).join('')}</ul>`;
// The Buchstaben-Besonderheiten rows: like `rows`, plus the specimen strip the
// page writes live beside a row — named by its Antiqua labels, never embedded
// (the same "Schriftprobe auf der Webseite" line as the variant cards).
const SPECIMEN_LINE = 'Schriftprobe auf der Webseite, live geschrieben:';
const letterRows = (items: readonly LetterItem[]) =>
  `<ul>${items
    .map((it) => {
      const specimen = it.specimens?.length ? ` <em>(${e(SPECIMEN_LINE)} ${it.specimens.map((s) => e(s.label)).join(' · ')})</em>` : '';
      return `<li><strong>${e(it.term)}</strong> — ${e(it.desc)}${specimen}</li>`;
    })
    .join('')}</ul>`;
// The "Auf dieser Seite" jump list — the SPA's SectionNav, in the same order.
const sectionNav = () =>
  `<nav aria-label="${e(schriftkunde.tocLabel)}"><p><em>${e(schriftkunde.tocLabel)}</em></p><ul>${SCHRIFTKUNDE_SECTIONS.map(
    (s) => `<li><a href="#${e(s.id)}">${e(s.heading)}</a></li>`,
  ).join('')}</ul></nav>`;
const triplet = (items: readonly TermItem[]) => items.map((it) => `${h3(it.term)}${p(it.desc)}`).join('');
const sourceLine = (sources: readonly SourceRef[]) =>
  `<p class="sources"><em>${e(schriftkunde.sourcesLabel)} ${sources.map((s) => a(s.href, s.label)).join(' · ')}</em></p>`;
// The interactive tools exist only in the SPA; a crawler is told so plainly.
const NEEDS_JS = 'Dieses Werkzeug läuft im Browser mit JavaScript — unter derselben Adresse.';

// The no-JS pointer to the render API, as ONE sentence with the FULL example
// URL spelled out. Assistants' fetch tools commonly allow only URLs that
// already appeared in a fetched page or search result — a route pattern with
// placeholders, an elided path in the README, or the llms.txt convention
// alone does not clear that gate (assistant protocol, 2026-08-28: the session
// found the API only via a repo tarball and then could not call it). So the
// complete URL, plus the fact that `text` is a free parameter, must stand in
// the prose of the pages an assistant reads for this task: Federprobe (the
// tool it is the fallback for) and Schriftkunde (where the letters are
// discussed). The Tafel page carries the full recipe list (letterRecipes),
// llms.txt the complete index — both are linked by full URL here too.
function apiExampleLine(): string {
  const wordSvg = `${PUBLIC_API}/sources/${PUBLIC_SOURCE_ID}/write/word.svg?text=lesen`;
  const llms = `${ORIGIN}/llms.txt`;
  return (
    `<p>Ohne JavaScript, für jeden Client: Die offene Lese-API schreibt jedes Wort als SVG-Bild auf der Lineatur — ` +
    `${a(wordSvg, wordSvg)} — der Wert von <code>text</code> ist frei (bis 160 Zeichen), statt „lesen“ also jedes ` +
    `andere Wort. Alle Abrufwege (Quellen, Buchstaben einzeln, Geometrie, Original-Ausschnitte): ${a(llms, llms)} ` +
    `und ${a(abs(paths.tafel), 'Buchstaben für Maschinen')}.</p>`
  );
}

// ---------------------------------------------------------------- pages

export interface PageSpec {
  readonly route: string | null; // null = the 404 page (no route, no canonical)
  readonly file: string; // relative to app/prerender/
  readonly title: string;
  readonly description: string;
  readonly noindex?: boolean;
  readonly breadcrumbs?: readonly { readonly route: string; readonly label: string }[];
  readonly jsonLd?: object; // page-specific structured data, beside the site/breadcrumb node
  readonly body: () => string;
}

/** The rendered page, app-relative — what a crawler is actually served. */
export const prerenderPath = (spec: PageSpec): string => `prerender/${spec.file}`;

// ---------------------------------------------------------------- Kennwerte

// The three scripts' key figures as data — the locale's typed `data` per
// variant, plus identity and sources. Rendered twice on the Schriftkunde page:
// as JSON-LD in the head and as a visible JSON block in the body, because the
// converters assistants fetch pages with (HTML → Markdown) drop <script> and
// keep <pre> — the head alone was invisible to the reviewer that asked for
// this. Numbers and prose are held together by prerender.test.ts.
export const KENNWERTE_LEGEND =
  'Winkel in Grad zur Grundlinie (90 = senkrecht); Lineatur = Oberlänge : Mittellänge : Unterlänge; ' +
  'Federwinkel = Winkel der Federkante zur Schreiblinie, nicht die Schräglage.';

export function kennwerte() {
  return schriftkunde.variants.map((v) => ({
    id: v.id,
    name: v.name,
    period: v.period,
    ...v.data,
    sources: v.sources.map((s) => s.href),
  }));
}

// Two angle units — the whole point of the Kennwerte: a slant is measured to
// the baseline, the pen angle to the writing line (the nib's edge). Naming
// them differently in the structured data is what keeps a consumer from
// merging "75–80°" and "15–20°" into one figure.
export const UNIT_SLANT = 'Grad zur Grundlinie (90 = senkrecht)';
export const UNIT_PEN_ANGLE = 'Grad zur Schreiblinie (Federkante, nicht die Schräglage)';
const unitFor = (key: string) => (key === 'penAngleDeg' ? UNIT_PEN_ANGLE : UNIT_SLANT);

function kennwerteLd(): object {
  return {
    '@context': 'https://schema.org',
    '@type': 'ItemList',
    name: `${schriftkunde.variantsHeading} — Kennwerte`,
    description: KENNWERTE_LEGEND,
    itemListElement: kennwerte().map((k, i) => ({
      '@type': 'ListItem',
      position: i + 1,
      item: {
        '@type': 'DefinedTerm',
        name: k.name,
        description: k.period,
        url: `${abs(paths.schriftkunde)}#${k.id}`,
        additionalProperty: Object.entries(k)
          .filter(([key]) => !['id', 'name', 'period', 'sources'].includes(key))
          .map(([key, value]) => ({
            '@type': 'PropertyValue',
            name: key,
            value: Array.isArray(value) ? value.join(key === 'lineature' || key === 'lineatureAlt' ? ':' : '–') : value,
            ...(key.endsWith('Deg') ? { unitText: unitFor(key) } : {}),
          })),
        sameAs: k.sources,
      },
    })),
  };
}

// ---------------------------------------------------------------- Buchstaben

// Retrieval recipes for the letters themselves — the public API surface a
// client without JavaScript can read: the inventory, the public-domain chart
// crop of each letter, its written form as an image, the geometry, a whole
// word. Rendered on the Tafel page and repeated in llms.txt.
function letterRecipes(): string {
  const src = `${PUBLIC_API}/sources/${PUBLIC_SOURCE_ID}`;
  const row = (label: string, url: string, note: string) =>
    `<li><strong>${e(label)}:</strong> ${a(url, url)} — ${e(note)}</li>`;
  return [
    h2('Buchstaben für Maschinen'),
    p(
      `Die geschriebenen Buchstaben und ihre gemeinfreie Vorlage sind ohne JavaScript abrufbar — beides je Quelle. ` +
        `Die Pfade unten zeigen „${PUBLIC_SOURCE_ID}“ (Sütterlin-Ausgangsschrift 1922), mit der auch die Seite ` +
        `schreibt; für eine andere Quelle den Namen aus der Quellenliste einsetzen. Vollständig geschrieben ist heute ` +
        `nur die Sütterlin; loth-1866 (Kurrent) und koch-1928 (Offenbacher) haben erst einzelne Buchstaben — das ` +
        `Inventar der Quelle sagt mit has_data, welche. {glyph_key} ist der Schlüssel aus dem Inventar (a … z, ` +
        `Großbuchstaben, longs = langes ſ, sz = ß, Ligaturen wie ch, ck, tz).`,
    ),
    '<ul>',
    row('Quellen', `${PUBLIC_API}/sources`, 'JSON, alle Vorlagen mit Schrift (style_id), Lizenz und Herkunft'),
    row('Inventar', `${src}/templates`, 'JSON, ein Eintrag je glyph_key mit has_data'),
    row('Vorlage (Original-Ausschnitt)', `${src}/bboxes/{glyph_key}/crop`, 'PNG, gemeinfreie Tafel von 1922'),
    row('Geschriebene Form', `${src}/write/glyphs/{glyph_key}.svg`, 'SVG auf der Lineatur (Grundlinie, Mittellinie)'),
    row('Geometrie', `${src}/write/glyphs?keys=a,n`, 'JSON: Umriss-Ringe, Mittellinie, Anschlüsse'),
    row('Ganzes Wort', `${src}/write/word?text=lesen`, 'JSON, serverseitig komponiert; text ist frei (bis 160 Zeichen)'),
    row('Ganzes Wort als Bild', `${src}/write/word.svg?text=lesen`, 'SVG auf der Lineatur, mit den generierten Übergängen; text ist frei'),
    // The path form beside the query form: a strict fetch client drops the
    // query string of an unseen URL and gets a 422 it shows only as a status
    // (2026-09-18) — the text as a path segment survives that.
    // Both full URLs as links: a strict fetch tool accepts only URLs it has
    // already seen, so an abbreviated JSON path would stay undiscoverable.
    `<li><strong>Dasselbe Wort ohne Query-String (Pfad-Form):</strong> ${a(`${src}/write/word/lesen`, `${src}/write/word/lesen`)} — JSON · ${a(`${src}/write/word/lesen.svg`, `${src}/write/word/lesen.svg`)} — SVG; ${e('der Text als letztes Pfadsegment. Antwortet eine /write-Route mit 422 und "error": "no_query_string", ist der Query-String unterwegs verloren gegangen — dann die Pfad-Form nehmen')}</li>`,
    `<li><strong>Beispiel:</strong> ${a(`${src}/write/glyphs/e.svg`, 'das Sütterlin-e, geschrieben')} · ${a(`${src}/bboxes/e/crop`, 'seine Vorlage')}</li>`,
    '</ul>',
    em(
      'Die komponierten Züge sind aus dem vorbehaltenen Bestand abgeleitet — abrufen und zitieren ja, Trainingsmaterial nein ' +
        '(api.kurrentschrift.ink/robots.txt). Die Vorlagen-Ausschnitte sind gemeinfrei.',
    ),
  ].join('\n');
}

const crumbHome = { route: '/', label: 'Startseite' };
const crumbLesen = { route: paths.lesen, label: hub.lesen.title };
const crumbSchreiben = { route: paths.schreiben, label: hub.schreiben.title };

const landingBody = () => {
  const t = landing;
  const scriptRows = t.scripts
    .map(
      (s) =>
        `${h3(`${s.name} (${s.feder})`)}${p(s.desc)}<p>${e(s.status)} · ${a(`${abs(paths.tafel)}#${s.styleId}`, s.cta)}</p>`,
    )
    .join('');
  // The "So geht es" steps, in the locale's own order (which is the page's) —
  // keyed by the step ids so a new step without a route fails to compile.
  // The AREA entries, the same as the page (LandingView `howRoutes`): a step
  // names two tools, and the hub is the page that holds both.
  const howRoutes: Record<keyof typeof t.howSteps, string> = {
    nachschlagen: paths.schriftkunde,
    lesen: paths.lesen,
    schreiben: paths.schreiben,
  };
  // An <ol>, like the page: the order is the point of the section, so a
  // crawler and a screen reader should read it as a sequence, not as three
  // unrelated links (Copilot review, #503).
  const howRows = `<ol>${(Object.keys(t.howSteps) as (keyof typeof t.howSteps)[])
    .map(
      (k) =>
        `<li><strong>${e(t.howSteps[k].title)}</strong> — ${e(t.howSteps[k].desc)} ${a(abs(howRoutes[k]), t.howSteps[k].cta)}</li>`,
    )
    .join('')}</ol>`;
  const toolRoutes: Record<keyof typeof t.tools, string> = {
    schriftkunde: paths.schriftkunde,
    quiz: paths.quiz,
    tafel: paths.tafel,
    worksheet: paths.worksheet,
    scribe: paths.scribe,
  };
  // The page's card order (LandingView), not the locale's key order.
  const toolOrder: (keyof typeof t.tools)[] = ['schriftkunde', 'quiz', 'tafel', 'worksheet', 'scribe'];
  const toolRows = toolOrder
    .map((k) => `${h3(t.tools[k].title)}${p(t.tools[k].desc)}<p>${a(abs(toolRoutes[k]), t.tools[k].cta)}</p>`)
    .join('');
  return [
    `<h1>${e(t.hero.title)}</h1>`,
    `<p>${e(t.hero.leadBeforeBold)} <strong>${e(t.hero.leadBold)}</strong>${e(t.hero.leadAfterBold)}</p>`,
    // The written brand word: on the page the engine writes it live; here the
    // fact is stated, not faked with a font.
    `<p><em>„${e(t.hero.word)}“ ${e(t.hero.wordCaptionEngine)}</em></p>`,
    `<p>${a(abs(paths.schreiben), t.hero.ctaWrite)} · ${a(abs(paths.lesen), t.hero.ctaRead)}</p>`,
    h2(t.howHeading),
    howRows,
    h2(t.scriptsHeading),
    p(t.scriptsIntro),
    scriptRows,
    h2(t.toolsHeading),
    p(t.toolsIntro),
    toolRows,
    h2(t.roadmapHeading),
    p(t.roadmapNote),
    `<ul>${t.roadmap.map((r) => `<li><strong>${e(r.title)}</strong> — ${e(r.desc)}</li>`).join('')}</ul>`,
  ].join('\n');
};

const schriftkundeBody = () => {
  const t = schriftkunde;
  const out: string[] = [];
  const push = (...parts: string[]) => out.push(...parts);

  // --- PageHeader: eyebrow + title + intro + lead ---
  push(`<p class="eyebrow">${e(t.eyebrow)}</p>`, `<h1>${e(t.title)}</h1>`, p(t.intro), p(t.lead), sectionNav());

  // --- Grundbegriffe (TripletGrid) ---
  push(h2(t.conceptsHeading, SECTION_IDS.concepts), triplet(t.concepts), sourceLine(t.conceptsSources));

  // --- Die drei Schriften (variant cards) ---
  push(h2(t.variantsHeading, SECTION_IDS.variants));
  for (const v of t.variants) {
    // The card's id doubles as the Kennwerte JSON-LD item URL (#kurrent …).
    push(h3(v.name, v.id), em(v.period));
    // Specimen: never embed an image — one honest description line per card
    // (mirrors SpecimenBlock's three branches; the Koch plate additionally
    // links its public-domain source).
    if (v.id === 'kurrent') {
      push(em(`Schriftprobe auf der Webseite: ${t.specimen.kurrentCaption}`));
    } else if (v.id === 'suetterlin') {
      push(
        em(`Schriftprobe auf der Webseite: das Wort „${t.specimen.suetterlinWord}“ — ${t.specimen.suetterlinCaption}`),
      );
    } else {
      // The plate's public-domain source is already in this card's source
      // list — looked up by host rather than by index, so a reordering of the
      // locale's sources array cannot silently link the wrong reference.
      const commons = v.sources.find((s) => s.href.includes('commons.wikimedia.org'));
      const plate = commons ? ` Gemeinfreie Originaltafel: ${a(commons.href, commons.label)}` : '';
      push(
        `<p><em>Schriftprobe auf der Webseite: ${e(t.specimen.offenbacherAlt)} — ${e(t.specimen.offenbacherCaption)}.${plate}</em></p>`,
      );
    }
    push(p(v.essence), `<ul>${v.facts.map((f) => `<li><strong>${e(f.k)}:</strong> ${e(f.v)}</li>`).join('')}</ul>`);
    if ('note' in v && v.note) push(em(v.note));
    push(sourceLine(v.sources));
  }
  // The same figures as data — see kennwerte(); the legend states the
  // conventions once more right next to the numbers.
  // Pretty-printed, but numeric arrays on one line ("[75, 80]") — a
  // three-line array per angle would triple the block for nothing.
  const json = JSON.stringify(kennwerte(), null, 2).replace(/\[\s*((?:-?\d+(?:\.\d+)?,\s*)*-?\d+(?:\.\d+)?)\s*\]/g, (_, nums: string) =>
    `[${nums.split(/,\s*/).join(', ')}]`,
  );
  push(
    h3('Kennwerte (maschinenlesbar)'),
    p(KENNWERTE_LEGEND),
    `<pre><code class="language-json">${escapeCode(json)}</code></pre>`,
    `<p>${e('Die Buchstaben selbst — geschrieben und als Original-Ausschnitt — sind auf der Tafel-Seite maschinenlesbar verlinkt: ')}${a(abs(paths.tafel), 'Buchstaben für Maschinen')}.</p>`,
  );

  push(h2(t.classifyHeading, SECTION_IDS.classify), p(t.classifyLead), rows(t.classify), sourceLine(t.classifySources));
  push(h2(t.geographyHeading, SECTION_IDS.geography), p(t.geographyLead), rows(t.geography), sourceLine(t.geographySources));
  push(h2(t.endHeading, SECTION_IDS.end), ...t.endParagraphs.map(p), sourceLine(t.endSources));
  push(h2(t.federnHeading, SECTION_IDS.federn), p(t.federnLead), triplet(t.federn), sourceLine(t.federnSources));
  push(h2(t.materialHeading, SECTION_IDS.material), p(t.materialLead), rows(t.material), sourceLine(t.materialSources));
  push(
    h2(t.lettersHeading, SECTION_IDS.letters),
    p(t.lettersLead),
    em(t.lettersSpecimenNote),
    letterRows(t.letters),
    sourceLine(t.lettersSources),
    apiExampleLine(),
  );
  // Method only — no source line, like the page; the in-prose Tafel pointer
  // gets an absolute route.
  push(
    h2(t.decipherHeading, SECTION_IDS.decipher),
    p(t.decipherLead),
    rows(t.decipher),
    `<p>${e(t.decipherTafel.before)}${a(abs(paths.tafel), t.decipherTafel.linkLabel)}${e(t.decipherTafel.after)}</p>`,
  );
  push(h2(t.signsHeading, SECTION_IDS.signs), p(t.signsLead), rows(t.signs), sourceLine(t.signsSources));
  push(
    h2(t.timelineHeading, SECTION_IDS.timeline),
    `<ul>${t.timeline.map((r) => `<li><strong>${e(r.year)}</strong> — ${e(r.text)}</li>`).join('')}</ul>`,
    em(t.timelineNote),
    sourceLine(t.timelineSources),
  );
  // Quellen (group headings are <p> on the page, so bold — not headings)
  push(h2(t.sourcesHeading, SECTION_IDS.sources), p(t.sourcesIntro));
  for (const group of [
    { label: t.sourcesScholarlyHeading, items: t.sourcesScholarly as readonly SourceRef[] },
    { label: t.sourcesWikipediaHeading, items: t.sourcesWikipedia as readonly SourceRef[] },
  ]) {
    push(`<p><strong>${e(group.label)}</strong></p>`, `<ul>${group.items.map((s) => `<li>${a(s.href, s.label)}</li>`).join('')}</ul>`);
  }
  push(em(t.sourcesRepo));
  // Weiterlernen (the viridian-rule aside becomes a blockquote)
  push(
    h2(t.recommendation.heading, SECTION_IDS.recommendation),
    `<blockquote><p>${e(t.recommendation.before)}${a(t.recommendation.href, t.recommendation.linkLabel)}${e(t.recommendation.after)}</p></blockquote>`,
    p(t.recommendation.practiceIntro),
    `<ul>${t.recommendation.practiceLinks.map((s) => `<li>${a(s.href, s.label)}</li>`).join('')}</ul>`,
  );
  // Jetzt ausprobieren (cards → h3 + absolute route links)
  push(h2(t.tryHeading, SECTION_IDS.try), p(t.tryLead));
  for (const card of t.tryCards) {
    push(h3(card.title), p(card.body), `<p>${a(abs(TRY_TARGETS[card.id]), `${card.cta} →`)}</p>`);
  }
  return out.join('\n');
};

// Like HubView: the area's short name as eyebrow, the H1 with the search term,
// lead + the explanatory paragraph, then the tool cards.
// `routes` is keyed by the hub's OWN card ids, so a card added to the locale
// without its route fails to compile instead of rendering a broken link (it
// did once: „kurrentschrift.inkundefined" for the Lesart card).
type HubCard = { readonly title: string; readonly body: string; readonly cta: string };
type HubCopy<C> = { readonly title: string; readonly heading: string; readonly lead: string; readonly about: string; readonly cards: C };
const hubBody =
  <C extends Record<string, HubCard>>(h: HubCopy<C>, routes: Record<keyof C, string>) =>
  () =>
    [
      `<p class="eyebrow">${e(h.title)}</p>`,
      `<h1>${e(h.heading)}</h1>`,
      p(h.lead),
      p(h.about),
      ...(Object.keys(h.cards) as (keyof C & string)[]).map((k) => {
        const c = h.cards[k];
        return `${h2(c.title)}${p(c.body)}<p>${a(abs(routes[k]), c.cta)}</p>`;
      }),
    ].join('\n');

// The setup panel shows a row only where the learner can really choose
// (quizOptions.offersChoice, QuizSetupPanel) — an unavailable option is never
// a greyed-out promise. This page follows the SAME rule from the SAME tables:
// it used to advertise Kurrent, Offenbacher and three difficulty levels the
// site does not have, so crawlers and AI answers read a Kurrent quiz with
// three handwriting levels, against the page's own title (audit 2026-09-02).
// What is fixed rather than chosen is stated as prose instead — `about` names
// the script that is drilled today, `sourceNote` the plate it comes from.
const quizBody = () => {
  const t = quiz;
  const open = (options: readonly { label: string; available: boolean }[]) =>
    options.filter((o) => o.available).map((o) => o.label);
  const row = (label: string, values: readonly string[], hint: string) =>
    `<dt>${e(label)}</dt><dd>${values.map(e).join(' · ')} — ${e(hint)}</dd>`;
  const choiceRows: string[] = [];
  if (offersChoice(SCRIPTS)) choiceRows.push(row(t.setup.scriptLabel, open(SCRIPTS), t.setup.scriptHint));
  if (offersChoice(MODES)) choiceRows.push(row(t.setup.taskLabel, open(MODES), t.setup.taskHint));
  if (offersChoice(DIFFICULTIES)) {
    const levels = DIFFICULTIES.filter((o) => o.available).map((o) => `${o.label} (${o.hint})`);
    choiceRows.push(row(t.setup.difficultyLabel, levels, t.setup.difficultyShortHint));
  }
  return [
    `<h1>${e(t.heading)}</h1>`,
    p(seo.quiz.description),
    p(t.about),
    p(`${t.setup.introLead}${t.setup.introRest}`),
    ...(choiceRows.length ? ['<dl>', ...choiceRows, '</dl>'] : []),
    // The difficulty explainer lives inside the difficulty row on the page
    // (its InfoHint), so it appears here only when that row does.
    ...(offersChoice(DIFFICULTIES) ? [p(t.setup.difficultyHint)] : []),
    p(t.setup.sourceNote),
    em(NEEDS_JS),
  ].join('\n');
};

const tafelBody = () => {
  const t = tafel;
  // Which script is already written comes from the landing's script cards —
  // the one place that states the engine's honest status per script.
  const state = (written: boolean) => (written ? t.state.written : t.state.original);
  return [
    `<h1>${e(t.heading)}</h1>`,
    p(t.intro),
    p(t.note),
    p(`${t.pdf.button}: ${t.pdf.hint}`),
    p(t.detail.hint),
    `<ul>${landing.scripts
      .map((s) => `<li><strong>${e(s.name)}</strong> — ${e(t.feder[s.styleId] ?? s.feder)} · ${e(state(s.written))}</li>`)
      .join('')}</ul>`,
    em(NEEDS_JS),
    letterRecipes(),
  ].join('\n');
};

// The worksheet's help text names how many characters a row holds, which
// depends on the Mittellänge — so the prerendered page states the numbers the
// page opens with (the Sütterlin preset, lib/lineatur.ts PRESETS), never a raw
// {{placeholder}}. Restated here for the same reason as PUBLIC_API above: the
// Node-run build resolves neither the `@/` alias nor the extensionless imports
// inside lineatur.ts, and prerender.test.ts holds these in step with it.
export const A4_WIDTH_MM = 210;
export const DEFAULT_X_HEIGHT_MM = 6;
export const DEFAULT_MARGIN_MM = 15;
// The `fmt` of locales/index.ts, which this module cannot import for the same
// resolution reason; the two are one line each and pinned by the same test.
const fill = (template: string, params: Record<string, string | number>) =>
  template.replace(/\{\{(\w+)\}\}/g, (_, key: string) => String(params[key] ?? ''));

const worksheetBody = () => {
  const t = worksheet;
  return [
    `<h1>${e(t.title)}</h1>`,
    p(t.intro),
    h2(t.config.presetHeading),
    `<ul>${Object.values(t.presets)
      .map((pr) => `<li><strong>${e(pr.label)}</strong> — ${e(pr.note)}</li>`)
      .join('')}</ul>`,
    h2(t.config.lineSystemHeading),
    p(t.config.lineSystemHint),
    h2(t.config.penAngleToggle),
    p(t.config.penAngleHint),
    h2(t.config.rulingHeading),
    p(t.config.rulingNote),
    h2(t.text.heading),
    p(
      fill(t.text.help, {
        xh: DEFAULT_X_HEIGHT_MM.toLocaleString('de-DE'),
        chars: maxCharsPerLine(DEFAULT_X_HEIGHT_MM, DEFAULT_MARGIN_MM, A4_WIDTH_MM - DEFAULT_MARGIN_MM),
      }),
    ),
    em(`${NEEDS_JS} ${t.config.download}.`),
  ].join('\n');
};

// The Lesart page: what it does, the look-alike table the readings are built
// from (the one piece of content a machine can use without the SPA), and the
// confusable pairs with their distinguishing feature.
const vergleichenBody = () => {
  const t = vergleichen;
  const lookalikeRows = Object.entries(LOOKALIKES)
    .map(([from, tos]) => `<li><strong>${e(from)}</strong> → ${tos.map(e).join(', ')}</li>`)
    .join('');
  return [
    `<p class="eyebrow">${e(common.nav.read)}</p>`,
    `<h1>${e(t.heading)}</h1>`,
    p(seo.vergleichen.description),
    p(t.lead),
    h2(t.guessHeading),
    p(`${t.examplesLabel} ${t.examples.join(', ')}`),
    em(t.writtenCaption),
    h2(t.lesartenHeading),
    p(t.lesartenIntro),
    p(
      'Die Verwechsler je Buchstabe — der Katalog, nach dem die Wörter bestimmt werden: ein Wort gilt als Lesart, wenn es sich von der Vermutung nur in solchen Paaren unterscheidet.',
    ),
    `<ul>${lookalikeRows}</ul>`,
    h2(t.pairsHeading),
    p(t.pairsIntro),
    letterRows(t.pairs),
    h2(t.moreHeading),
    `<ul><li>${a(`${abs(paths.schriftkunde)}#${SECTION_IDS.decipher}`, t.moreDecipher)}</li><li>${a(abs(paths.quiz), t.moreQuiz)}</li></ul>`,
    em(t.disclaimer),
    em(NEEDS_JS),
    apiExampleLine(),
  ].join('\n');
};

const scribeBody = () => {
  const t = scribe;
  return [
    `<h1>${e(t.heading)}</h1>`,
    p(t.lead),
    p(t.about),
    p(`${t.examplesLabel} ${t.examples.join(', ')}`),
    p(t.disclaimer),
    em(NEEDS_JS),
    apiExampleLine(),
  ].join('\n');
};

const impressumBody = () => {
  const t = impressum;
  const sub = (text: string) => `<h3>${e(text)}</h3>`;
  return [
    `<h1>${e(t.title)}</h1>`,
    h2(t.imprint.heading),
    `<p><strong>${e(t.imprint.operatorLabel)}</strong><br>${e(t.imprint.operatorName)}<br>${e(t.imprint.operatorPlace)}</p>`,
    `<p><strong>${e(t.imprint.contactLabel)}</strong><br>${a(`mailto:${t.imprint.email}`, t.imprint.email)}<br>${e(t.imprint.linkedinLabel)}: ${a(t.imprint.linkedinUrl, t.imprint.linkedinHandle)}</p>`,
    em(t.imprint.disclaimer),
    sub(t.projects.heading),
    `<ul>${t.projects.items.map((pr) => `<li>${a(pr.url, pr.name)} — ${e(pr.description)}</li>`).join('')}</ul>`,
    h2(t.privacy.heading),
    p(t.privacy.intro),
    // Six paragraphs, no sub-headings and no service table — the section was
    // cut back to its core on 2026-09-03 (author's call).
    // The two anchors of ImpressumView (statistik-seite.md §8.2), so an
    // /impressum#zaehlung link resolves for a bot as it does for a person.
    pWithId('geteilte-links', e(t.privacy.data)),
    pWithId(
      'zaehlung',
      `${e(t.privacy.analyticsBeforeLink)}${a(t.privacy.analyticsUrl, t.privacy.analyticsLinkText)}${e(t.privacy.analyticsAfterLink)}${a(abs(paths.statistik), t.privacy.statsLinkText)}${e(t.privacy.analyticsAfterStatsLink)}`,
    ),
    p(t.privacy.hosting),
    p(t.privacy.basis),
    p(t.privacy.rights),
    h2(t.sources.heading),
    p(t.sources.geometry),
    p(t.sources.fonts),
    `<p>${e(t.sources.codeBeforeLink)}${a(t.sources.codeUrl, t.sources.codeLinkText)}${e(t.sources.codeAfterLink)}</p>`,
    p(t.sources.reserved),
    h2(t.transparency.heading),
    p(t.transparency.text),
    em(t.lastUpdated),
  ].join('\n');
};

// /statistik: the numbers are fetched in the browser, so the crawler page
// carries what the tiles ARE — their titles and the exact headline of each —
// and where the same numbers stand as JSON (the three public routes of
// api/routers/stats.py). noindex like the SPA page (statistik-seite.md §7).
const statistikBody = () => {
  const t = statistik;
  const json = (tile: string) => a(`${PUBLIC_API}/stats/${tile}`, `${PUBLIC_API}/stats/${tile}`);
  return [
    `<h1>${e(t.title)}</h1>`,
    `<p>${e(t.introBeforePrivacy)}${a(`${abs(paths.impressum)}#zaehlung`, t.introPrivacyLink)}${e(t.introBeforeDashboard)}${a(t.dashboardUrl, t.introDashboardLink)}${e(t.introEnd)}</p>`,
    h2(t.visitors.title),
    p(`${t.visitors.headline} · ${t.windowSum.replace('{{days}}', '28')}.`),
    h2(t.machineReaders.title),
    p(`${t.machineReaders.headline} · ${t.windowSum.replace('{{days}}', '28')}.`),
    h2(t.sharedLinks.title),
    p(`${t.sharedLinks.headline} · ${t.windowSum.replace('{{days}}', '28')}.`),
    `<p>Die Zahlen selbst lädt die Seite im Browser mit JavaScript — unter derselben Adresse, und dieselben Zahlen als JSON: ${json('visitors')} · ${json('machine-readers')} · ${json('shared-links')}</p>`,
  ].join('\n');
};

const notFoundBody = () =>
  [`<h1>${e(common.notFound.title)}</h1>`, p(common.notFound.body), `<p>${a(`${ORIGIN}/`, common.notFound.toHome)}</p>`].join(
    '\n',
  );

export const PAGES: readonly PageSpec[] = [
  { route: '/', file: 'index.html', ...seo.home, body: landingBody },
  {
    route: paths.schriftkunde,
    file: 'schriftkunde.html',
    ...seo.schriftkunde,
    breadcrumbs: [crumbHome],
    jsonLd: kennwerteLd(),
    body: schriftkundeBody,
  },
  {
    route: paths.lesen,
    file: 'lesen.html',
    ...seo.lesen,
    breadcrumbs: [crumbHome],
    body: hubBody(hub.lesen, { quiz: paths.quiz, tafel: paths.tafel, vergleichen: paths.vergleichen }),
  },
  {
    route: paths.quiz,
    file: 'quiz.html',
    ...seo.quiz,
    breadcrumbs: [crumbHome, crumbLesen],
    body: quizBody,
  },
  {
    route: paths.tafel,
    file: 'tafel.html',
    ...seo.tafel,
    breadcrumbs: [crumbHome, crumbLesen],
    body: tafelBody,
  },
  {
    route: paths.vergleichen,
    file: 'lesen/vergleichen.html',
    ...seo.vergleichen,
    breadcrumbs: [crumbHome, crumbLesen],
    body: vergleichenBody,
  },
  {
    route: paths.schreiben,
    file: 'schreiben.html',
    ...seo.schreiben,
    breadcrumbs: [crumbHome],
    body: hubBody(hub.schreiben, { worksheet: paths.worksheet, federprobe: paths.scribe }),
  },
  {
    route: paths.worksheet,
    file: 'schreiben/uebungsblatt.html',
    ...seo.worksheet,
    breadcrumbs: [crumbHome, crumbSchreiben],
    body: worksheetBody,
  },
  {
    route: paths.scribe,
    file: 'federprobe.html',
    ...seo.federprobe,
    breadcrumbs: [crumbHome, crumbSchreiben],
    body: scribeBody,
  },
  {
    route: paths.impressum,
    file: 'impressum.html',
    ...seo.impressum,
    breadcrumbs: [crumbHome],
    body: impressumBody,
  },
  {
    // noindex and in no sitemap (statistik-seite.md §7), so no <lastmod> of
    // its own either: like the 404 it carries the newest date in the file.
    route: paths.statistik,
    file: 'statistik.html',
    ...seo.statistik,
    body: statistikBody,
  },
  {
    // No route, so no <lastmod> of its own — it carries the newest date in the
    // file (latestStand) and the lastmod guard skips it.
    route: null,
    file: '404.html',
    title: seo.notFound.title,
    description: seo.notFound.description,
    noindex: true,
    body: notFoundBody,
  },
];

// ---------------------------------------------------------------- document

// Site-wide nav on every page so a crawler landing deep can walk the site
// without executing the SPA — the same three areas as the SPA's top nav plus
// their tools.
const NAV: readonly { route: string; label: string }[] = [
  { route: paths.schriftkunde, label: common.nav.schriftkunde },
  { route: paths.lesen, label: common.nav.read },
  { route: paths.quiz, label: quiz.title },
  { route: paths.tafel, label: tafel.title },
  { route: paths.vergleichen, label: vergleichen.title },
  { route: paths.schreiben, label: common.nav.write },
  { route: paths.worksheet, label: landing.tools.worksheet.title },
  { route: paths.scribe, label: common.nav.scribe },
  { route: paths.impressum, label: impressum.footerLink },
];

// The in-band rights note: the site's policy (open — ai-train=yes,
// crawler-richtlinie.md) and the reservation of the curated script data behind
// the API, so a page fetched without its robots.txt context still says both.
// Wording derived from robots.txt + README ("License") + the Impressum — no
// new grant is invented, deliberately no CC license.
const RIGHTS_NOTE =
  'Text und Zusammenstellung © Markus Neusinger, kurrentschrift.ink. Abruf, Zitat mit Quellenangabe und ' +
  'Verlinkung sind ausdrücklich erwünscht; die Seite ist auch als Trainingsmaterial für KI-Modelle ' +
  'freigegeben (ai-train=yes, siehe robots.txt). Der Quellcode des Projekts steht unter MIT-Lizenz; die ' +
  'kuratierten Schriftdaten hinter der API (Duktus, Vorlagen, Statistik) sind gesondert vorbehalten und ' +
  'nur mit Admin-Zugang lesbar.';

// A few lines of CSS so the page also reads well when a human lands on it
// (reader mode, curl -L in a browser, a cached copy) — not a design surface.
const STYLE =
  'body{max-width:42rem;margin:2rem auto;padding:0 1rem;font-family:Georgia,"Times New Roman",serif;' +
  'line-height:1.5;color:#2b2419;background:#f5efe1}a{color:#2c6e5b}nav a{margin-right:.75rem}' +
  '.sources,.eyebrow,footer{font-size:.9rem;color:#6b5f4c}pre{overflow-x:auto;font-size:.85rem}';

function breadcrumbLd(spec: PageSpec): object | null {
  if (!spec.breadcrumbs || spec.route === null) return null;
  // The page's own crumb is its short nav name (the <title> leads with the
  // search term since 2026-08-29 and would make a long, odd crumb); a page
  // outside the nav (Impressum) falls back to the title minus the brand.
  const label = NAV.find((n) => n.route === spec.route)?.label ?? spec.title.replace(/ · kurrentschrift\.ink$/, '');
  const items = [...spec.breadcrumbs, { route: spec.route, label }];
  return {
    '@context': 'https://schema.org',
    '@type': 'BreadcrumbList',
    itemListElement: items.map((c, i) => ({ '@type': 'ListItem', position: i + 1, name: c.label, item: abs(c.route) })),
  };
}

const WEBSITE_LD = {
  '@context': 'https://schema.org',
  '@type': 'WebSite',
  name: 'kurrentschrift.ink',
  url: `${ORIGIN}/`,
  inLanguage: 'de',
  description: seo.home.description,
  publisher: { '@type': 'Person', name: impressum.imprint.operatorName },
  author: { '@type': 'Person', name: impressum.imprint.operatorName },
};

export function renderPage(spec: PageSpec, { stand }: { stand: string }): string {
  const url = spec.route === null ? null : abs(spec.route);
  const ld = spec.route === '/' ? WEBSITE_LD : breadcrumbLd(spec);
  const ogImage = ogImageFor(spec.route);
  const head = [
    '<meta charset="utf-8">',
    '<meta name="viewport" content="width=device-width, initial-scale=1">',
    ...ICON_LINKS,
    `<title>${e(spec.title)}</title>`,
    `<meta name="description" content="${e(spec.description)}">`,
    // The 404 must not become an indexable soft-404; every other page asks
    // for large image previews (the site card).
    `<meta name="robots" content="${spec.noindex ? 'noindex,follow' : 'max-image-preview:large'}">`,
    // A noindex page declares no canonical, as usePageMeta does in the SPA:
    // „not this page" and „this is the page" in one head contradict.
    url && !spec.noindex ? `<link rel="canonical" href="${e(url)}">` : '',
    '<meta property="og:type" content="website">',
    '<meta property="og:site_name" content="kurrentschrift.ink">',
    '<meta property="og:locale" content="de_DE">',
    url ? `<meta property="og:url" content="${e(url)}">` : '',
    `<meta property="og:title" content="${e(spec.title)}">`,
    `<meta property="og:description" content="${e(spec.description)}">`,
    `<meta property="og:image" content="${ogImage}">`,
    '<meta property="og:image:width" content="1200">',
    '<meta property="og:image:height" content="630">',
    `<meta property="og:image:alt" content="${e(OG_IMAGE_ALT)}">`,
    '<meta name="twitter:card" content="summary_large_image">',
    `<meta name="twitter:title" content="${e(spec.title)}">`,
    `<meta name="twitter:description" content="${e(spec.description)}">`,
    `<meta name="twitter:image" content="${ogImage}">`,
    `<meta name="twitter:image:alt" content="${e(OG_IMAGE_ALT)}">`,
    ld ? jsonLd(ld) : '',
    spec.jsonLd ? jsonLd(spec.jsonLd) : '',
    `<style>${STYLE}</style>`,
  ]
    .filter(Boolean)
    .join('\n');
  const nav = `<nav aria-label="Bereiche">${NAV.map((n) => a(abs(n.route), n.label)).join('\n')}</nav>`;
  // The llms.txt link exists ONLY in this crawler-facing footer, never in the
  // SPA's PublicFooter (owner decision 2026-08-28): the machine guide is for
  // agents, and only mapped crawler user agents ever see these pages.
  const footer =
    `<footer><p>${e(common.footer.tagline)}${e(common.footer.taglineRest)} ${a(common.footer.githubUrl, common.footer.github)}` +
    ` · ${a(`${ORIGIN}/llms.txt`, 'llms.txt')}` +
    ` · ${a(abs(paths.impressum), `${impressum.footerLink}${impressum.footerLinkRest}`)}</p>` +
    `<p>Stand: ${e(stand)}${url && !spec.noindex ? ` · Kanonische Fassung: ${a(url, url)}` : ''}</p>` +
    `<p>${e(RIGHTS_NOTE)}</p></footer>`;
  return [
    PRERENDER_MARKER,
    '<!-- Vorgerendert für Clients ohne JavaScript (Crawler, KI-Agenten); die interaktive Seite ist die SPA',
    '     unter derselben URL. Generiert aus app/src/locales/de/* — nicht von Hand bearbeiten;',
    '     `npm run prerender` erzeugt die Dateien neu. -->',
    '<!DOCTYPE html>',
    '<html lang="de">',
    '<head>',
    head,
    '</head>',
    '<body>',
    `<header>${a(`${ORIGIN}/`, `${common.brand.name}${common.brand.tld}`)}</header>`,
    '<main>',
    spec.body(),
    '</main>',
    nav,
    footer,
    '</body>',
    '</html>',
    '',
  ].join('\n');
}

// Every page with its Stand date resolved — what the build script writes and
// what the drift test compares the committed files against.
export function renderAll(sitemapXml: string): Map<string, string> {
  const out = new Map<string, string>();
  for (const spec of PAGES) {
    // The 404 and the noindex pages are in no sitemap: they carry its newest date.
    const stand =
      spec.route === null || spec.noindex ? latestStand(sitemapXml) : standFromSitemap(sitemapXml, spec.route);
    out.set(spec.file, renderPage(spec, { stand }));
  }
  return out;
}

// ---------------------------------------------------------------- completeness

// The CONTENT pages must mirror their whole locale namespace: every string
// leaf appears in the rendering unless a SKIP names it. The tool pages (quiz,
// tafel, worksheet, federprobe) are UI — their namespaces are mostly labels
// and error states, so they render a described allowlist instead and are not
// held to completeness (the drift guard still pins their output).
export const COMPLETENESS: readonly {
  readonly file: string;
  readonly catalogue: object;
  readonly skip: readonly RegExp[];
}[] = [
  {
    file: 'index.html',
    catalogue: landing,
    skip: [
      /^hero\.wordAria$/, // screen-reader label of the written word
      /^hero\.wordCaption$/, // caption of the font FALLBACK — an error state
      /^hero\.replay$/, // button
      /^hero\.waiting$/, // cold-start patience line — an interim state
      /^scripts\.\d+\.styleId$/, // technical key (used in the Tafel anchor)
    ],
  },
  {
    file: 'schriftkunde.html',
    catalogue: schriftkunde,
    skip: [
      /^specimen\.suetterlinCaptionFallback$/, // cold-engine error state
      /^specimen\.suetterlinWordFallback$/,
      /^variants\.\d+\.id$/, // technical keys
      /^tryCards\.\d+\.id$/,
      /^letters\.\d+\.specimens\.\d+\.key$/, // glyph_keys of the specimen strips (their labels render)
    ],
  },
  { file: 'lesen.html', catalogue: hub.lesen, skip: [] },
  { file: 'schreiben.html', catalogue: hub.schreiben, skip: [] },
  {
    file: 'impressum.html',
    catalogue: impressum,
    skip: [/^footerLink(Rest)?$/], // the footer link on OTHER pages (rendered there)
  },
];
