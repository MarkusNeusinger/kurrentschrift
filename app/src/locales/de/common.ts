// German UI strings shared across surfaces (pre-i18n message catalog).
//
// Key tree mirrors a future i18next `common` namespace so the later migration
// is mechanical (de.common.boot.retry → t('boot.retry')). Plain objects only —
// no i18next, no provider (docs/reference/frontend-stack.md plans that
// post-MVP with /de + /en URL prefixes).

// --- label maps (absorbed from lib/labels.ts + domain/glyphs.ts) -----------
// German UI terminology for the admin (DIN 16552-1 / Süß-Lehrbuch lineature).
// Code identifiers stay English (project language rule); these map the English
// keys used in data/code to the German labels shown to the user.
//
// The four guide lines, top to bottom: Oberlinie · Mittellinie · Grundlinie ·
// Unterlinie. The three zones between them: Oberlänge (Ober↔Mittel),
// Mittellänge (Mittel↔Grund, the x-height body), Unterlänge (Grund↔Unter).
// In our data, `baseline` = Grundlinie (where x-height letters sit) and
// `midband`/`waist` = Mittellinie (top of the x-height body).

export const LINEATUR_LABELS = {
  baseline: 'Grundlinie',
  midband: 'Mittellinie',
  ascender: 'Oberlinie',
  descender: 'Unterlinie',
} as const;

export const ZONE_LABELS = {
  ascender: 'Oberlänge',
  xheight: 'Mittellänge',
  descender: 'Unterlänge',
} as const;

// Which kind of specimen plate an occurrence was measured on (`kind` on every
// word/pair occurrence row): a connected-writing word plate vs. a letter-pair
// drill row.
export const SPECIMEN_KIND_LABELS: Record<string, string> = {
  word: 'Wort',
  pair: 'Drill',
};

// Short script names keyed by style_id — the admin's source switcher shows
// these instead of the long source titles.
export const STYLE_LABELS: Record<string, string> = {
  kurrent: 'Kurrent',
  suetterlin: 'Sütterlin',
  offenbacher: 'Offenbacher',
};

export const styleLabel = (key: string): string => STYLE_LABELS[key] ?? key;
export const specimenKindLabel = (key: string): string => SPECIMEN_KIND_LABELS[key] ?? key;

// --- shared strings ---------------------------------------------------------

export const common = {
  brand: {
    name: 'kurrentschrift',
    tld: '.ink',
  },
  nav: {
    schriftkunde: 'Schriftkunde',
    write: 'Schreiben',
    scribe: 'Federprobe',
    read: 'Lesen',
  },
  // Marker for staged/disabled features ("coming soon").
  soon: 'bald',
  // Accessible name of the small spinner while a written glyph/word is being
  // composed (WrittenGlyph/WrittenWord) — a progressbar needs a name (WCAG).
  writing: 'wird geschrieben …',
  // Shared footer (PublicFooter) — one warm sign-off on every public page,
  // echoing the impressum's "private Liebhaberei" voice; the Impressum link
  // itself uses de.impressum.footerLink.
  // Split in two so the footer stays compact on mobile: `tagline` always shows,
  // `taglineRest` only on sm+ (PublicFooter hides it at xs).
  footer: {
    tagline: 'Eine private Liebhaberei',
    taglineRest: ' — quelloffen.',
    // Right-hand link row: the public repository, rendered before the
    // Impressum link (de.impressum.footerLink). The machine guide llms.txt
    // is NOT linked here — agents get it via the prerender footer and
    // robots.txt (crawler-richtlinie.md §3).
    github: 'GitHub',
    githubUrl: 'https://github.com/MarkusNeusinger/kurrentschrift',
    // „Die Seite in Zahlen" (/statistik): linked here and from the Impressum
    // only, never from the header or a hub (statistik-seite.md §7).
    statistik: 'Statistik',
  },
  // The one recognizable (i) affordance (InfoHint) used across public + admin:
  // surfaces stay minimal, the detail sits a tap away.
  info: {
    open: 'Mehr dazu',
  },
  // Full-page boot states (BootStatus call sites in AdminLayout and QuizView).
  boot: {
    apiUnreachable: 'API nicht erreichbar',
    apiColdStart: 'API startet (Cold Start), einen Moment …',
    loadingSource: 'lade Quelle …',
    // Quiz variant talks about the Vorlage (the source chart), not the API.
    sourceUnreachable: 'Vorlage nicht erreichbar',
    sourceColdStart: 'Der Server wacht gerade auf — das kann beim ersten Besuch bis zu einer Minute dauern.',
    // Public-facing error detail: a fixed German sentence instead of the raw
    // (English) exception text; the technical error goes to the console.
    sourceUnreachableDetail:
      'Die Vorlage konnte auch nach mehreren Versuchen nicht geladen werden — der Server ist gerade nicht erreichbar.',
    loadingTemplate: 'lade Vorlage …',
    retry: 'Erneut versuchen',
    apiUnreachableDetail: 'Die API (Cloud Run) konnte auch nach mehreren Versuchen nicht erreicht werden.',
    // Followed in JSX by the <code>uv run uvicorn …</code> dev-server hint.
    apiUnreachableDevHint: 'Im lokalen Dev läuft sie über',
  },
  // The router's error surfaces (routes/RouteError + routes/AdminRouteError).
  // Two cases, two texts: a STALE chunk (a deploy replaced the files an open
  // tab still asks for — a reload is the fix) and an UNEXPECTED error (a bug,
  // which a reload rarely cures). Until 2026-12-10 one sentence promised a
  // reload would help with both. The raw exception never appears on the page:
  // it is English, it means nothing to a visitor, and the console already
  // carries it.
  routeError: {
    reload: 'Seite neu laden',
    toHome: 'Zur Startseite',
    // Shown for the blink between recognising a stale chunk and the automatic
    // reload — the visitor should see a reason, not an empty page.
    reloading: 'Die Seite war veraltet — die neue Fassung wird geladen …',
    stale: {
      title: 'Diese Seite ließ sich nicht laden',
      body: 'Meist heißt das nur, dass eben eine neue Fassung der Seite erschienen ist und dein Browser noch nach Teilen der alten sucht. Lade die Seite neu, dann holt er sich die neuen.',
    },
    unexpected: {
      title: 'Da ist etwas schiefgegangen',
      body: 'Beim Aufbau dieser Seite ist ein Fehler passiert. Lade sie neu oder fang auf der Startseite wieder an — kommt er wieder, liegt er bei mir und nicht bei dir.',
    },
    // The workbench's copy, here rather than in the admin catalog: its error
    // surface sits in the route table, which ships in the entry chunk, and the
    // admin catalog must stay out of that (locales/index.ts).
    admin: {
      stale: {
        title: 'Diese Ansicht ließ sich nicht laden',
        body: 'Vermutlich ist gerade eine neue Fassung ausgeliefert worden, und der Browser sucht noch Teile der alten. Neu laden holt die neue.',
      },
      unexpected: {
        title: 'Diese Ansicht ist beim Aufbau gescheitert',
        body: 'Die technische Meldung steht in der Browser-Konsole. Kopfleiste und geladene Daten bleiben stehen — die anderen Ansichten lassen sich weiter öffnen.',
      },
      toStart: 'Zur Vorlagen-Auswahl',
    },
  },
  // 404 surface (NotFoundPage).
  notFound: {
    title: 'Seite nicht gefunden',
    body: 'Unter dieser Adresse liegt nichts — der Link ist veraltet oder vertippt.',
    toHome: 'Zur Startseite',
  },
  // WrittenGlyph — the "as written" ductus playback (quiz prompt today).
  writtenGlyph: {
    ariaLabel: 'Buchstabe in alter Schreibschrift, wie geschrieben',
    replay: 'noch einmal schreiben',
  },
  // WrittenWord — neutral label for a written word whose text must NOT leak
  // into the DOM (the quiz prompt before the answer).
  writtenWord: {
    ariaLabelNeutral: 'Geschriebenes Wort',
  },
  // BackToTop — the floating return on the long content pages (/schriftkunde
  // runs ~20 screens on a phone).
  backToTop: {
    label: 'Zurück zum Seitenanfang',
  },
} as const;
