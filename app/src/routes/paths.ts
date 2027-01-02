// Centralized route constants — the single place URLs live, so links, redirects
// and the route map never drift apart. Grows with the public pages planned in
// docs/reference/frontend-stack.md §2 (/lernen, /animation, /lese-hilfe, …);
// the /de/ and /en/ i18n prefixes (post-MVP) will wrap these in one place too.
export const paths = {
  home: '/',
  schriftkunde: '/schriftkunde',
  // Two area hubs group the four tools so the top nav stays at three entries
  // (Schriftkunde · Lesen · Schreiben). Lesen = Quiz + Tafel, Schreiben =
  // Übungsblatt + Federprobe; each hub is a small overview page, not a dropdown.
  lesen: '/lesen',
  schreiben: '/schreiben',
  // The worksheet generator moved under the Schreiben hub (it used to own
  // /schreiben). /federprobe, /tafel, /quiz keep their stable standalone URLs.
  worksheet: '/schreiben/uebungsblatt',
  scribe: '/federprobe',
  tafel: '/tafel',
  quiz: '/quiz',
  // The reading aid under the Lesen hub: a guessed word written, beside the
  // readings that would look the same (website audit 2026-08-29, 4/8).
  vergleichen: '/lesen/vergleichen',
  impressum: '/impressum',
  // „Die Seite in Zahlen": visits, machine readers, shared links
  // (docs/proposals/statistik-seite.md §7). Low-key — linked from the footer
  // and the Impressum only, `noindex`, in no sitemap; nginx sends the English
  // `/stats` here with a 301.
  statistik: '/statistik',
  // The admin has three areas (sections/admin/shell/adminArea.ts). `/admin` is
  // the first and the start page: the author's own written words as pictures.
  // `/admin/eigenhand` is the Bögen — what the own hand holds and the printer.
  // Everything below `vorlage` belongs to one teaching chart: the picker and
  // its three views Buchstaben · Übergänge · Tafelwörter. Each view carries its
  // subject in the query string (sections/admin/shell/focus.ts), so every link
  // between them is a plain URL.
  // The Bögen are ONE route with four Unteransichten in the query,
  // `?reiter=bestand|streifen|statistik|drucken` (plus the strips filter
  // `item`/`wort`), built by `eigenhandUrl` beside the other three builders;
  // an unknown value lands on `bestand`. Sub-routes wait until the
  // Nachfahr-Liste becomes a surface of its own (admin-redesign.md V2).
  admin: {
    root: '/admin',
    vorlage: '/admin/vorlage',
    letters: '/admin/buchstaben',
    joins: '/admin/uebergaenge',
    words: '/admin/woerter',
    eigenhand: '/admin/eigenhand',
  },
  // Retired admin URLs, kept only as redirect sources so older bookmarks,
  // notes and work-item links still land on the view that absorbed them.
  adminLegacy: {
    chart: '/admin/chart',
    compare: '/admin/vergleich',
    pairs: '/admin/paare',
    belege: '/admin/belege',
    werkbank: '/admin/werkbank',
  },
} as const;
