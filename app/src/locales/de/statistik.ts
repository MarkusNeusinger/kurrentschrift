// /statistik — „Die Seite in Zahlen" (docs/proposals/statistik-seite.md §7).
// German page copy as data; the page and its three tiles keep only layout.
// Like `schriftkunde`, this namespace is NOT in the `de` barrel: its only
// consumers are the lazy /statistik chunk and the crawler prerender, so it
// would ship with every public route for nothing.
//
// The tile wordings say exactly what a number is (plan §7 „Was die Zahlen
// genau sind, so benannt"): the visitors are DAILY unique visitors summed —
// one person on two days counts twice —, a share is a preview FETCH, not a
// share, and every tile names whose days it counts (UTC, or the Plausible
// site's time zone). The vendors behind the machine reads stay the owner's
// (§11 E4), so nothing here names one. The verdict was wired with the first
// machine-read line (PR 3), so there is no period without it and no neutral
// line: the main number is always the verified reads, and the unverified ones
// are named for what they are — a claim nobody confirmed.

export const statistik = {
  title: 'Die Seite in Zahlen',
  introBeforePrivacy:
    'Wie diese Seite gelesen wird: von Menschen, von Programmen und über Links, die jemand weitergegeben hat. Gezählt wird nur, was sich ohne Namen zählen lässt — keine Person, keine Adresse, kein eingegebenes Wort. Was genau dahintersteht, sagt der ',
  introPrivacyLink: 'Datenschutz-Absatz',
  introBeforeDashboard: '; die Besuche liegen außerdem ',
  introDashboardLink: 'offen bei Plausible',
  introEnd: '.',
  dashboardUrl: 'https://plausible.io/kurrentschrift.ink',

  // Shared by the three tiles.
  loading: 'Zahlen werden geladen …',
  unavailable: 'Diese Zahlen sind gerade nicht verfügbar.',
  windowSum: 'Summe der letzten {{days}} Tage',
  howCounted: 'Wie gezählt wird',
  daily: {
    summary: 'Tageswerte',
    day: 'Tag',
    notCounted: 'nicht gezählt',
    daysUtc: 'Tage nach Weltzeit (UTC).',
    daysZone: 'Tage nach der Zeit der Zählung ({{zone}}).',
  },
  // The ONE accessible name of a day strip: the strip is a picture of the
  // table below it, so the name says its range and its peak and points there.
  strip: {
    peak: 'Tagesstreifen {{title}}, {{from}} bis {{to}}: am meisten am {{peakDay}} mit {{peak}}.',
    flat: 'Tagesstreifen {{title}}, {{from}} bis {{to}}: an keinem Tag etwas gezählt.',
    notCounted: ' {{n}} Tage nicht gezählt.',
    pointer: ' Die Zahlen je Tag stehen unter „Tageswerte“.',
  },

  visitors: {
    title: 'Besuche',
    headline:
      'Besucher je Tag, die zehn Sekunden blieben und dabei Maus, Finger oder Tastatur benutzten',
    // Where the window is only partly counted (the first weeks after
    // ENGAGED_SINCE), the sums say over how many days they run; with no
    // counted day there is no sum at all, only this.
    countedDays: 'an {{counted}} von {{days}} Tagen gezählt',
    notCounted: 'nicht gezählt',
    allLine: 'alle Besucher je Tag, summiert: ',
    allHintLabel: 'Was „Besucher je Tag“ heißt',
    allHint:
      'Gezählt wird je Tag, wer da war; wer an zwei Tagen kommt, zählt zweimal. Beide Summen nehmen nur die Tage, an denen auch die zehn Sekunden gezählt wurden — gezählt wird das seit dem {{since}}.',
    unavailableLink: 'Die Besuche stehen auch offen bei Plausible.',
    engaged: 'zehn Sekunden und aktiv',
    all: 'alle Besucher',
  },

  machineReaders: {
    title: 'Maschinenleser',
    headline: 'Abrufe durch Suchmaschinen und KI-Assistenten, die Cloudflare als solche bestätigt hat',
    audiencesLead: 'davon ',
    audiencesHintLabel: 'Was die drei Gruppen heißen',
    audiencesHint:
      'Im Auftrag einer Person: ein KI-Assistent liest eine Seite, weil ihn jemand gerade danach gefragt hat. Für Index und Training: ein Programm sammelt Seiten für ein Sprachmodell oder einen Suchindex. Für die Suche: eine Suchmaschine liest die Seite für ihre Treffer. Gezählt werden gelesene Seiten und abgerufene Buchstaben, nie die Vorschaubilder geteilter Links.',
    forPerson: 'im Auftrag einer Person',
    indexTraining: 'für Index und Training',
    search: 'für die Suche',
    // The Tageswerte column heads: five columns have to fit a phone.
    columns: { forPerson: 'für eine Person', indexTraining: 'Index, Training', search: 'Suche' },
    unverifiedLine:
      'daneben Abrufe von Programmen, die sich als bekannter Anbieter ausgeben, ohne Bestätigung durch Cloudflare: ',
    unverifiedHintLabel: 'Warum diese Abrufe daneben stehen',
    unverifiedHint:
      'Jedes Programm kann sich als Suchmaschine oder KI-Assistent ausgeben. Cloudflare bestätigt nur die, die es wirklich sind; die übrigen stehen hier daneben und nie in der Summe.',
    empty: 'Noch keine Abrufe gezählt.',
    unverified: 'ohne Bestätigung',
  },

  sharedLinks: {
    title: 'Geteilte Links',
    headline: 'Vorschau-Abrufe in Messengern und sozialen Netzen',
    platformsLead: 'nach Plattform: ',
    pagesLead: 'meistgeteilt: ',
    alsoUnverified: '{{n}} ohne Bestätigung',
    unverifiedLine: 'dazu Vorschau-Abrufe ohne Bestätigung: ',
    unverifiedHintLabel: 'Warum diese Vorschau-Abrufe daneben stehen',
    unverifiedHint:
      'Teilt jemand einen Link, holt der Dienst ein Vorschaubild. WhatsApp, Signal und iMessage holen es vom Telefon des Absenders — das kann niemand bestätigen, und jedes Programm kann sich so ausgeben. Darum stehen diese Abrufe daneben und nie in der Summe. Ein Abruf ist auch keine Teilung: mancher Dienst holt die Vorschau einmal für alle, ein anderer mehrmals.',
    empty: 'Im Zeitraum noch nicht geteilt.',
    verified: 'bestätigt',
    unverified: 'ohne Bestätigung',
    // Display names of the platform keys api/shared_links.py writes; an
    // unknown key is shown as it comes.
    platforms: {
      telegram: 'Telegram',
      twitter: 'X (Twitter)',
      facebook: 'Facebook',
      linkedin: 'LinkedIn',
      pinterest: 'Pinterest',
      reddit: 'Reddit',
      tumblr: 'Tumblr',
      mastodon: 'Mastodon',
      slack: 'Slack',
      discord: 'Discord',
      viber: 'Viber',
      teams: 'Teams',
      snapchat: 'Snapchat',
      github: 'GitHub',
      embedly: 'Embedly',
      quora: 'Quora',
      whatsapp: 'WhatsApp',
      'whatsapp-lite': 'WhatsApp-ähnliche App',
      imessage: 'iMessage',
    } as Record<string, string>,
    // The page keys of OG_PAGES (api/shared_links.py), named as the visitor
    // knows the pages; an unknown key falls back to its route.
    pages: {
      home: 'Startseite',
      schriftkunde: 'Schriftkunde',
      lesen: 'Lesen',
      vergleichen: 'Lesart prüfen',
      schreiben: 'Schreiben',
      uebungsblatt: 'Übungsblatt',
      federprobe: 'Federprobe',
      tafel: 'Schreibtafel',
      quiz: 'Lese-Quiz',
      statistik: 'Statistik',
    } as Record<string, string>,
  },
} as const;
