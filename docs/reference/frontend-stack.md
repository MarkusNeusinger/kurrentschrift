# Frontend-Stack

> **Status (2027-01-02): lebend.** Ist-Stand von Stack, Routen, i18n-Soll,
> Deploy, Admin-Gate und Crawler-Prerender.
>
> **Was gilt.** React 19 + Vite + MUI + React Router, EINE SPA für
> Endnutzer und Admin ([§1](#1-stack)). Öffentlich sind drei Bereiche plus
> Landing; der Admin hat drei Einträge: Wörter und Bögen für die Hand,
> Vorlage mit ihren drei Ansichten ([§2](#2-routenstruktur) — die Routenkarte
> ist `app/src/routes/paths.ts`, nicht diese Liste). Das Admin-Gate ist
> Cloudflare Access in Prod und `ADMIN_TOKEN`/`X-Admin-Token` lokal; davor
> liegt das **Origin-Geheimnis** — an der API scharf seit 2026-09-03, auf dem
> Admin-Weg vom Apex-Worker selbst gestempelt; am nginx der Website aus
> ausgeliefert, in Prod aber scharf (gemessen 2026-12-10;
> [§5](#5-auth-für-admin-routen), `infra/cloudflare/`). Gebaut und deployt
> wird auf Cloud Run: **Min-Instanzen API 1 · App 0, Max je 1** — die warme
> API-Instanz seit 2026-08-30, weil ein Kaltstart gemessen 9,4 s p50 kostet;
> `max=1` an der API seit 2026-09-11, weil jedes Hochskalieren ein solcher
> Kaltstart war ([§6](#6-build--deploy); dort auch die scharfe CSP). Crawler
> bekommen vorgerenderte Seiten über den `$is_bot`-Pfad der nginx-Config; in
> der SPA setzt `usePageMeta` die Meta-Tags je Route ([§4](#4-seo-strategie)).
> Was bewusst NICHT gemacht wird, steht in [§8](#8-was-wir-nicht-machen).
>
> **Was offen ist.** Als **Soll** beschrieben, nicht gebaut: i18n
> ([§3](#3-i18n) — die Website ist v1 deutsch, Englisch folgt) und in §5 die
> „Frontend-Seite". Die Komponenten-Map ([§7](#7-komponenten-map)) veraltet
> zuerst: ihr fehlen u. a. die Tastatur-Bausteine, `PathOverlay`,
> Nachfahr-Liste und Streifen-Editor.
>
> **Beschreibungsstände.** Am 2026-12-10 gegen Code und Prod gelesen, samt
> den Detailregeln aus `CLAUDE.md` (Vier-Flächen-Übersicht, Registrierungs-Regel,
> Kostenbudget, Cloud-Session-Betrieb); §4 und der Rest von §7 nur auf Pfade,
> in §4 seit 2026-12-25 Meta-Tags, Crawler-Verhalten und Sitemap am Code.
>
> **Nachzieh-Anlass.** Jede Änderung an `app/package.json`,
> `app/src/routes/paths.ts`, den Cloudbuild-/nginx-Dateien samt Gate-Vorlage,
> `app/security-headers.conf`, `api/security_headers.py`,
> `api/routers/csp.py`, `api/auth.py`, `api/origin_gate.py`,
> `api/body_limit.py`, `api/body_bounds.py`, der Middleware in `api/main.py`,
> `infra/cloudflare/`, `infra/monitoring/` oder `app/src/lib/seo/prerender.ts`.
> Für die öffentliche Gestaltung bindet [`design-system.md`](../concepts/design-system.md),
> nicht diese Datei.

Technische Spezifikation des Endnutzer-Frontends aus Vision §1 (Einstieg),
§2 (Lineatur-Konfigurator), §3 (Animation), §4 (Lesen üben), §5 (Lese-Hilfe
inkl. Lupe), §6 (Stil-Analyse-Upload + Hände-Vergleich), §7 (Open-Data) und
dem Zweisprachig-Leitprinzip (DE/EN). Ergänzt
[`architektur.md`](../concepts/architektur.md) §16.

**Kernprinzip:** anyplot-Stil — das gleiche Setup wie
`~/projects/anyplot/app/`, das anyplot.ai auf Cloud Run trägt. Eine SPA,
gemeinsam für Endnutzer und Admin, mit Auth-Gate für sensible Routen.

---

## 1. Stack

| Komponente | Version | Zweck |
|---|---|---|
| **React** | 19.x | UI-Framework. Server Components nicht genutzt — wir bleiben Client-Only. |
| **Vite** (mit `@vitejs/plugin-react-swc`) | 8.x | Build-Tool, schneller HMR. |
| **MUI** + **Emotion** | 9.x | Komponenten-Bibliothek. |
| **React Router** | 7.x | Client-Side-Routing. |
| **Meta-Tags je Route** | eigener Hook, kein Paket | `hooks/usePageMeta.ts` setzt Title, Description, Canonical und Open Graph/Twitter; Texte in `locales/de/seo.ts` ([§4](#4-seo-strategie)). |
| **`react-i18next`** | geplant (P1) | Internationalisierung DE/EN. Noch nicht installiert (siehe i18n unten). |
| **TypeScript** | 6.x | Typsicherheit. |
| **`vite-plugin-compression2`** | geplant (P1) | Gzip + Brotli-Pre-Compression. Noch nicht installiert. |

**Package Manager:** npm (wie heute im Repo — `app/package-lock.json` ist
checked in; anyplot nutzt yarn, wir bewusst nicht).

**Test-Abdeckung:** Vitest misst seit 2026-09-02 über die **ganze**
SPA-Quelle (`test.coverage.include: ['src/**/*.{ts,tsx}']` in
`app/vite.config.ts`, in Vitest 4 der Ersatz für das alte `all: true`) —
ohne diesen Block zählt nur, was ein Test zufällig importiert, was 82,7 %
meldete, wo über die ganze Quelle 19,2 % stehen. Eine Zahl, die ihre
eigene Testliste misst, ist schlechter als keine. Die Codecov-Ziele in
`codecov.yml` sind seither feste Böden je Flag statt `auto`.

**Begründung gegen andere Stacks (Verworfen-Sektion):**

- *Astro mit Islands-Architektur* — wäre für die SEO-Inhaltsseite ein
  besserer Fit, aber das jetzige `/app/` ist schon Vite+React+MUI. Ein
  zweiter Stack wäre Pflegeaufwand. SEO ist auch ohne ihn tragbar: Crawler
  bekommen vorgerenderte Seiten, in der SPA setzt `usePageMeta` die
  Meta-Tags je Route (§4, §6).
- *Next.js* — Vercel-zentriert, Cloud Run möglich aber Reibung. Größerer
  Footprint. Für uns keine RSC-Bedarfsfall.
- *Reine SSG* — Inhalt ist teilweise dynamisch (User-Renders, Stil-Analyse,
  HTR-Job-Status). SSG-only ohne Client-State wäre Brokerei.

---

## 2. Routenstruktur

### Öffentliche Routen (kein Auth) — Ist-Stand

So liegen die Routen heute im Code (`app/src/routes/paths.ts` +
`routes/sections/public.tsx`; die IA mit den drei Bereichen und den zwei
Hub-Seiten ist in [`design-system.md`](../concepts/design-system.md) §6
festgelegt). Die Pfade sind **ohne** Sprachpräfix notiert; im Ziel-Design
(P1, siehe i18n unten) wandern sie unter `/de/…` (Default) bzw. `/en/…` —
die englischen Slug-Varianten werden mit dem `locales/en/`-Bundle
definiert (P1-Arbeit).

| Pfad | Inhalt | Bereich |
|---|---|---|
| `/` | Landing (der Hero schreibt das Markenwort engine-first: `WrittenWord` über `/write/word`, die Engine bekommt so lange sie braucht — Owner-Entscheidung 2026-08-27; nur ein echter Fehler fällt auf den GLKurrent-Clip-Path-Wisch zurück — §7) | Einstieg |
| `/schriftkunde` | Überblick der deutschen Schreibschriften (der umbenannte frühere `/lehrbuch`) | Schriftkunde |
| `/lesen` | Hub → Quiz, Tafel | Lesen |
| `/quiz` | Lese-Quiz (Buchstaben + ganze Wörter) | Lesen |
| `/tafel[?g=<key>]` | Schreibtafel (Vorlage); mit `g` der Buchstabe im Detail unter dem Bogen (`sections/tafel/LetterDetail.tsx`, Vision Ziel 3: Strichfolge mit nummerierten Zügen und Stepper „Zug n von m", Ansatz/Auslauf-Ringe, Zug um Zug in zwei Tempi, Verwechsler als `SpecimenStrip`, Sprung in die Federprobe mit einem Bankwort — ein Tipp auf einen Buchstaben des Bogens setzt `g`, teilbar); seit 2026-08-29 mit „Lesetafel als PDF" — alle drei Vorlagen auf A4, im Browser gebaut (`lib/lesetafel.ts` auf `lib/pdf.ts`: die nachgeschriebene Schrift als gefüllte Silhouetten auf Lineatur mit Antiqua-Beschriftung, die anderen als ihre gemeinfreie Originaltafel, per Canvas zu JPEG gerastert und als DCTDecode-XObject eingebettet) | Lesen |
| `/lesen/vergleichen` | Lesart prüfen — eine Vermutung wird geschrieben, daneben die **echten Wörter**, die sich von ihr nur in Verwechslern unterscheiden (`GET /lesarten?text=…`: Verwechsler-Schlüssel + Rang aus `core/lesarten`, Vokabular `lesart_forms` = igerman98 ∪ Wortbank, geladen über `tools.lesarten.sync`; seit 2026-08-30 — davor Buchstabentausch ohne Wort dahinter), und die klassischen Verwechsler-Paare nebeneinander (`?text=` teilbar) | Lesen |
| `/schreiben` | Hub → Übungsblatt, Federprobe | Schreiben |
| `/schreiben/uebungsblatt` | Übungsblatt-Generator (Lineatur-Konfigurator, PDF); seit 2026-08-30 mit Übungstext — die Vorschrift-Zeilen serverseitig komponiert wie in der Federprobe (`/write/word`), im Browser in die Lineatur gesetzt (`lib/uebungstext.ts`) und in Vorschau wie PDF gleich gezeichnet | Schreiben |
| `/federprobe` | Live-Schreiber (Sütterlin-Synthese mit generierten Übergängen) | Schreiben |
| `/impressum` | Impressum, Datenschutz, Quellen | Footer |
| `/statistik` | Die Seite in Zahlen, `noindex`; `/stats` → 301 (statistik-seite.md §7) | Footer |
| `/lehrbuch` | Redirect → `/schriftkunde` (alter Name) | — |

### Geplante öffentliche Routen (P1+)

Noch nicht gebaut — Ziel-Routen aus der Vision, kommen mit den
Post-MVP-Phasen (architektur.md §10):

| Pfad | Inhalt | Vision-Bezug | Status |
|---|---|---|---|
| `/lernen` | Einstieg (Geschichte, Alphabet-Tafel, Lese-Regeln) | §1 | geplant (P1+) |
| `/animation` | Animierte Buchstaben-Tafel | §3 | geplant |
| `/lesen-ueben` | Beliebiger Text → Kurrent-Rendering | §4 | geplant (P2) |
| `/lese-hilfe` | Upload historischer Brief → HTR-Job | §5 | geplant (P1) |
| `/lese-lupe/:job` | Lese-Lupe für transkribierten Brief | §5 | geplant (P1+) |
| `/stil-analyse` | Upload Schrift-Probe → Statistik-Report | §6 | geplant (P3) |
| `/vergleich` | Hände vergleichen mit Heatmaps | §6 | geplant (P4) |
| `/open-data` | Daten-Export-Seite mit DOI-Verweis | §7 | zurückgestellt (Open-Core, architektur.md §17) |
| `/glossar` | Erklärungen (Rund-s, Ligaturen, Schwellzug…) | §1, §5 | geplant |

### Admin-Routen (hinter Auth)

| Pfad | Inhalt | Status |
|---|---|---|
| `/admin[?filter=][&gruppe=wort][&strip=&fassung=&box=]` | **Wörter** (Startseite seit 2027-01-02): jedes selbst geschriebene Wort als Bild mit dem Stand von Weg und Buchstaben. `gruppe=wort` legt die Kopien desselben Wortes zusammen, `strip`/`fassung`/`box` öffnen ein Wort groß. Gehört zu einer HAND und wartet auf keine Vorlage (`sections/admin/own-words/`, §7) | existiert |
| `/admin/vorlage` | **Die Vorlagen-Auswahl** (früher `/admin`). Die drei Ansichten darunter gehören zu genau einer Quelle; nur hier wartet der Admin auf die Tafel. Die **Scope-Leiste** nennt die aktive und führt hierher zurück. Die Wahl merkt sich der Browser in `localStorage`; Vorgabe ist `CONFIG.sourceId` (`app/src/global-config.ts`) — dieselbe Konstante hat Doppeldienst: Sie ist die Quelle, aus der die ÖFFENTLICHEN Seiten rendern (heute die Sütterlin-Ausgangsschrift 1922), UND die Vorauswahl des Admins | existiert |
| `/admin/buchstaben[?g=<key>][&ansicht=liste\|galerie&filter=&sort=&seite=]` | **Buchstaben.** Ohne `g` die Alphabet-Übersicht (ehemals `/admin/vergleich`-Tab) als **Arbeitsliste**: je Buchstabe EINE Zeile — Glyph, Schlüssel, Score-Chip, Abzüge, die Chips gesperrt · Laufform · Vorkommen · Korb und **kein Bild**; sie klappt an Ort und Stelle die VIER Flächen auf (Original (Chart-Crop) · Tafel-Form (Variante 0) · Laufform (Variante 100) · „Median & Vorkommen", die H1-Aggregat-Skizze), `ansicht=galerie` bringt die Kartenwand zurück (Vorgabe V14). Der Listenzustand (`ansicht` · `filter` · `sort` · `seite`) steht in der URL, nie im `localStorage`; Werte, Rückfall-Regel und Module im Glossar unter „Arbeitsliste" und in §7. Mit `g` der einzelne Buchstabe mit allen Werkzeugen: Tafel-Ausschnitt + Einrichtungs-Wizard + Diagnose + aufklappbarem Chart-Editor (ehemals `/admin/chart`), Tafel-Form neben Laufform, zuschaltbar Landmarken- und Abzugs-Linse ([Werkbank §8/§9](../proposals/optimierungs-werkbank.md)), die Vorkommen aus den Wörtern, die H1-Statistik samt Frische-Chip und Differenz-Skizze, die Absprünge zu Übergängen/Wörtern — und am Fuß, bewusst abgesetzt, der **Laufform-Übernahme-Block** mit Bestätigungsdialog (`sections/admin/letters/`, Issue #270) | existiert |
| `/admin/uebergaenge[?l=<key>][&r=<key>][&ansicht=liste\|galerie&filter=&sort=]` | **Übergänge.** Ohne Paar die Matrix aller Zweierkombinationen EINES Buchstabens (ehemals `/admin/paare`) als **Arbeitsliste**: je Zelle die Kombination und ihre Zähler in Worten — Vorkommen, Übersteuerung, Korb-Aufträge — und **kein Bild**; `ansicht=galerie` komponiert sie zusätzlich (V14). Chips mit Zählern, UND-verknüpft; kein `seite`, weil der Anker bereits blättert. `l=` allein ist kein Paar, sondern dieser Anker — auch zurück aus einem Übergang. Daneben das Freitextfeld für JEDE Kombination. Mit Paar die komponierte Verbindung, die H2-Statistik „gemessen vs. komponiert", die dissezierten Vorkommen und — als letztes Mittel — der Paar-Editor (`sections/admin/joins/`, `sections/admin/pairs/`) | existiert |
| `/admin/woerter[?w=<text>&s=<specimen>][&ansicht=liste\|galerie&filter=&sort=&status=&reiter=woerter\|andere\|nachgefahren&seite=]` | **Tafelwörter** (früher „Wörter"). Ohne `w` die Wortproben der Vorlage als **Arbeitsliste** (ehemals `/admin/vergleich`-Tabs Wörter/Andere Hand): je Wortprobe EINE Zeile — Wort, Bahnen, Nachfahr-Status, „Andere Hand" bei den Abb.-22-Proben, Korb-Aufträge, der Loss sobald berechnet — und **kein Bild**; sie klappt an Ort und Stelle die zwei Flächen auf (Original · Wie geschrieben), `ansicht=galerie` bringt die Kartenwand zurück (V14). Sechs Achsen (Entscheid Q5 a), Werte im Glossar; `filter` trägt hier den FREITEXT „Proben filtern". „Scores berechnen & sortieren" bewertet weiter den GANZEN Reiter und schreibt seine Rangfolge als `sort=schlechteste`, solange ein berechneter Loss sie trägt. Das Feld „Wort oder Satz" ist keine Achse: es schreibt ein Subjekt (`w=`). Mit `w` ein beliebiger Text: wie die Engine ihn schreibt, woraus er besteht (Buchstaben + Übergänge als Absprünge) und — wo eine Platte ihn enthält — die nachgefahrene Bahn mit Vorkommens-Overlay, Score und Wort-Editor (ehemals `/admin/belege` + `/admin/werkbank`-Rückgrat; `sections/admin/words/`) | existiert |
| `/admin/eigenhand[?reiter=bestand\|streifen\|statistik\|drucken][&item=&wort=][&ansicht=liste\|galerie&filter=&status=&seite=]` | **Bögen** (früher „Eigenhand"), gehört wie die Startseite zu einer HAND. EINE Route mit vier Unteransichten (Plan V2); ohne `reiter` — und bei jedem unbekannten Wert — landet man auf `bestand`. `reiter` heißt „welcher Reiter dieser Seite"; `ansicht` gehört der Liste/Galerie-Umschaltung der Übersichten (V14, Entscheid Q1 c) und wird hier nie als Unteransicht gelesen. **bestand**: Hand-Auswahl, stehendes Setup der Hand (Feder · Tinte · Papier · Gerät), die Zähler (Streifen belegt/unterwegs/geplant, Fassungen, Bögen), die Warteschlange, welche Zeichen und Übergänge belegt sind — gemessen an dem, was der Streifenplan hergibt, Groß-/Kleinbuchstaben, Ligaturen, Ziffern und Sonderzeichen getrennt — und die Quoten. **streifen**: seit 2026-09-20 zuerst die **Nachfahr-Liste** (eine Zeile je Wortkasten, von dort der Streifen-Editor; Glossar), mit `ansicht=galerie` die GESCHRIEBENEN Streifen, jede gespeicherte Fassung auf Klick, samt Ausschnitt je Wort — admin-gesichert, `private, no-store`, nie im Repository; der Filter steht in `item` (`a`, `a@medial`, `a>b`) und `wort` und wird deshalb von einer Zeichen-Zelle der Bestand-Ansicht als LINK gesetzt (samt `ansicht=galerie`), nicht mehr durch einen Sprung innerhalb der Seite. **statistik**: was die Tinte sagt — die Feder-Halbbreite der Hand (aus demselben Bestand-Abruf; `core.eigenhand.befund.hand_nib` über die angenommenen, gemessenen Fassungen der Kartei; eine fehlende Messung wird nie Null) und die Tintentreue-Verteilung (die Ampel je Kasten, über die ganze Hand GEZÄHLT; Glossar und §7), daneben beschriftete Leerflächen für Belegverlauf und Ausschnitt-Stapel. **drucken**: der Bogendruck (Stapel erzeugen, PDF öffnen). Der Bestand wird EINMAL für alle vier gelesen, die zuletzt gedruckten Bogen-Ids liegen in der Schale. Die HAND dagegen liegt im äußeren `AdminProvider` (`shell/handScope.ts`): unter „Vorlage" immer von deren Stil, auf Wörter und Bögen die dort gewählte (→ Hand-Stil-Kopplung, V19). Die Scans bleiben lokal; hochgeladen wird hier nichts (`sections/admin/eigenhand/`, [`../proposals/eigenhand-erfassung.md`](../proposals/eigenhand-erfassung.md) §7.1–§7.2) | existiert |
| `/admin/sources` | Source-Verwaltung | post-MVP |
| `/admin/jobs` | HTR-Job-Monitor (Quote-Übersicht) | post-MVP |

**`h=` — die Hand, überall optional.** Jede Admin-Route nimmt zusätzlich
`h=<schreiber>-<stil>`, den zweiten Arbeitsbereich neben der Vorlage: die
Korb-Links tragen ihn immer, jeder Sprung der Werkbank nimmt ihn mit —
Subjektwechsel wie Absprung in eine andere Ansicht —, Unsinn wird
verworfen, den Tab-Titel bewegt er nie. Letztes Argument jedes Bauers in
`focus.ts` — ohne ihn bleibt jede Adresse zeichengleich. Er wird
mitgeführt, aber noch nicht ÜBERNOMMEN: ein geöffneter Link sagt, unter
welcher Hand die Aufgabe entstand, schaltet die aktive Hand aber nicht um
(dafür braucht es eine Regel für den Widerspruch zur Auswahl; die Zeile
selbst bekommt in Phase 3 ihr `work_items.hand_id`, V7).

**Ausgeblendete Vorlagen.** Die Auswahl bietet nur die Quellen an, die
`CONFIG.hiddenSourceIds` (`app/src/global-config.ts`) nicht ausblendet —
heute `petzendorfer-1889`, das ZWEITE Kurrent-Chart (eine andere Hand mit
~57° gegenüber Loths ~50°), im Voraus eingesät für die Kurrent-Ziffernzeile,
die Loth 1866 fehlt: Solange dieses Autoring nicht beginnt, machen zwei
beide mit „Kurrent" beschriftete Karten die Einstiegswahl nur mehrdeutig.
Das Ausblenden ist eine reine Client-Liste und wird in
`context/AdminContext.tsx` an genau ZWEI Stellen angewandt (der einen
Verengung der Quellenliste und beim Lesen der gemerkten Auswahl, damit eine
gespeicherte ausgeblendete Id den Admin nicht auf einer Vorlage stranden
lässt, von der keine Karte wegführt). Gelöscht wird NICHTS — keine
Migration, keine DB-Änderung; die Zeile, ihre Chart-Bytes und jede
API-Route bleiben genau so, wie sie sind, und die Id aus der Liste zu
nehmen bringt sie zurück.

**Admin-Redesign 2026-08 (aus einem Guss):** Die fünf Seiten mit ihren
Tabs und der Dauer-Sidebar sind zu **drei Ansichten über einer Vorlage**
zusammengezogen — damit ist das in
[`optimierungs-werkbank.md`](../proposals/optimierungs-werkbank.md) §2/§6
angekündigte Aufgehen von Vergleich, Paar-Matrix und Belegen in der
Werkbank vollzogen. Jede Ansicht folgt demselben Muster **Übersicht ⇄
Detail**; das Subjekt steht in der Query (`sections/admin/shell/focus.ts`),
damit jeder Quer-Absprung ein normaler Link ist, der Zurück-Knopf die
Inspektionsgeschichte läuft und ein Reload dort landet, wo gearbeitet
wurde. Header, Scope-Leiste und die geteilte Datenschicht
(`shell/WorkbenchData.tsx`) liegen ÜBER dem Outlet, also kostet der Weg
Buchstabe → Übergang → Wort keinen neuen Ladevorgang. Die alten Pfade (`/admin/chart` · `/vergleich` · `/paare` · `/belege` ·
`/werkbank` · `/edit/:glyphKey`) bleiben als Redirects bestehen, damit
Lesezeichen und Notizen weiter tragen; `/edit/:glyphKey` nimmt dabei seinen
Buchstaben als `?g=` mit (seit 2026-09-24, vorher landete er auf der
Übersicht).

---

## 3. i18n

**Status: Ziel-Design für P1, noch nicht eingebaut.** Ist-Stand:
`react-i18next` ist nicht installiert; alle deutschen UI-Strings liegen
als Pre-i18n-TS-Namespaces unter `app/src/locales/de/`, das Routing kennt
keine Sprachpräfixe. Der Rest dieses Abschnitts beschreibt das Soll.

### Strategie

- **`react-i18next`** als Library.
- **URL-Präfix:** `/de/...` (Deutscher Default) und `/en/...` (Englisch).
  Verwerfen: Cookie-basiert (schlechte UX bei Link-Sharing), Domain-Switch
  (Hosting-Komplexität).
- **Lazy-Loaded Locale-Bundles** pro Sprache — JSON-Dateien unter
  `app/src/locales/{de,en}/...`.

### Konfiguration

```typescript
// app/src/i18n.ts (Skizze)
i18n
  .use(LanguageDetector)
  .use(HttpBackend)  // JSON-Files lazy laden
  .use(initReactI18next)
  .init({
    fallbackLng: 'de',
    supportedLngs: ['de', 'en'],
    detection: { order: ['path', 'htmlTag', 'navigator'] },
    interpolation: { escapeValue: false },
  });
```

### Inhalts-Pflege

- **MVP (DE only, Ist-Stand):** alle Strings nur in `locales/de/` (als
  TS-Namespaces, noch ohne i18n-Library); keine Sprachpräfixe im Routing.
- **P1+ (EN folgt):** `locales/en/` füllen. Reihenfolge: Lese-Hilfe-UI
  zuerst (Genealogie-Zielgruppe), dann Inhalts-Seiten (Einstieg, Glossar).
- **Hilfetexte und Pitch-Texte** bleiben in den Page-Komponenten als
  Trans-Keys; technische Strings (Button-Labels, Validierungen) kommen in
  ein gemeinsames `common.json`.

---

## 4. SEO-Strategie

### Meta-Tags je Route (`usePageMeta`)

Jede öffentliche Page-Komponente ruft den Hook `hooks/usePageMeta.ts` mit
ihrem Eintrag aus `locales/de/seo.ts` auf, die 404 und die Fehlerseite
(`routes/RouteError.tsx`) ebenso:

```tsx
export default function TafelPage() {
  usePageMeta(de.seo.tafel);
  return <TafelView />;
}
```

- **Je Route** setzt er `<title>`, `description`, Canonical, `og:title`,
  `og:description`, `og:url`, `twitter:title` und `twitter:description`.
  Canonical und `og:url` zeigen immer auf `https://kurrentschrift.ink`; ein
  Slash am Ende des Pfads fällt weg.
- **`noindex: true`** im Eintrag tauscht das Canonical gegen
  `robots: noindex,follow` (404, Fehlerseite, `/statistik`).
- **Was nicht wechselt**, steht fest in `app/index.html`: `og:image`,
  `og:type`, `og:site_name`, `og:locale`, `twitter:card`.

Der Hook wirkt nur, wo JavaScript läuft. Den Head der Crawler und
Link-Vorschauen schreibt der Prerender, aus denselben Texten
([§6](#6-build--deploy)).

**Ersetzt:** Für diese Aufgabe war `react-helmet-async` geplant (P1). Das
Paket wurde nie eingebaut; seit 2026-06-24 erledigt sie der Hook, ohne
Abhängigkeit.

### Titel und H1 (seit 2026-08-29)

Befund des SEO-Audits vom 2026-08-29: alle Titel waren markenintern
(„Lese-Quiz · kurrentschrift.ink", „Schreibtafel · …"), die H1s reine
Projektnamen — kein Titel außer der Startseite trug „Sütterlin",
„Kurrent" oder „alte deutsche Schrift", und die Seite war bei Bing nicht
indexiert. Regel seitdem (`app/src/locales/de/seo.ts`, gepinnt von
`routes/seoCoverage.test.ts`):

- **`<title>`: Suchbegriff vorn, Marke hinten, ≤ 80 Zeichen** — „Sütterlin-
  Quiz: alte deutsche Schrift lesen üben · kurrentschrift.ink". Jeder
  indexierbare Titel nennt Sütterlin, Kurrent, „deutsche Schrift" oder
  „Schreibschrift"; Impressum und die beiden noindex-Flächen ohne eigene
  Route (404 und Fehlerseite, `seo.notFound` · `seo.routeError`) sind
  ausgenommen.
- **H1 trägt das Suchwort, das Nav-Label bleibt der Kurzname.** Die
  Werkzeug-Seiten haben dafür neben `title` (Kurzname für Nav, Karten,
  Breadcrumbs) ein eigenes `heading` (`quiz.heading`, `tafel.heading`,
  `scribe.heading`; Hubs: `hub.*.heading`, der Kurzname wird ihr Eyebrow).
- **Die Hubs `/lesen` und `/schreiben` tragen je einen erklärenden Absatz**
  (`hub.*.about`: was die Schrift ist, für wen die Werkzeuge sind, Fakten
  aus der Schriftkunde) — vorher 139 bzw. 141 Wörter, zu dünn für einen
  Treffer. Seit dem Website-Audit 2026-09-02 gilt dasselbe für die beiden
  Werkzeug-Seiten: `quiz.about` und `scribe.about` stehen unter der H1, in
  der SPA wie im Prerender (vorher 111 bzw. 129 Wörter Hauptinhalt).
- **`description`: höchstens 155 Zeichen** (`seoCoverage.test.ts`). Google
  schneidet länger mitten im Satz ab, und verloren geht regelmäßig die
  letzte Teilaussage — genau dort steht die Zusage. Das Gate erlaubte bis
  zum Audit 2026-09-02 200 Zeichen; fünf Beschreibungen waren daraufhin auf
  bis zu 190 gewachsen. Dieselben Texte stehen als `og:description` im
  Prerender und (für die Startseite) in `app/index.html` — beim Kürzen
  mitziehen.
- **Was eine Seite verspricht, muss sie halten.** Der Prerender ist kein
  zweiter Textbestand, sondern dieselbe Locale in anderer Form: Wo die SPA
  eine Auswahl verbirgt, weil es sie nicht gibt (`quizOptions.offersChoice`),
  verbirgt die vorgerenderte Seite sie auch — sonst lesen Crawler und
  KI-Antworten ein Angebot, das die Seite nicht hat (Audit 2026-09-02:
  Kurrent, Offenbacher und drei Schwierigkeitsstufen im Quiz-Body). Gepinnt
  von `lib/seo/prerender.test.ts`.
- **`<lastmod>` in `sitemap.xml` ist die „Stand"-Zeile der Crawler-Seite**
  (`prerender.ts` liest sie von dort), nicht bloß Buchhaltung. Wer Copy
  ändert, zieht das Datum der betroffenen Route mit;
  `scripts/check-sitemap-lastmod.mjs` läuft im `npm run prerender` und
  hält jedes Datum gegen die Git-Historie der gerenderten Seite selbst
  (`app/prerender/<seite>.html`) — die Datei IST die Antwort auf „wann hat
  sich diese Seite geändert". Bis 2026-09-03 war der Vergleichsmaßstab eine
  handgepflegte Quellenliste je Seite (`PageSpec.sources`); die driftete in
  beide Richtungen — eine geteilte Datei wie `seo.ts` meldete Seiten stale,
  deren Text sich nicht bewegt hatte, und ein Body, der ein nicht gelistetes
  Modul las, änderte die Seite unbemerkt. Eine Folge ist einzukalkulieren:
  eine Änderung am Seitenrahmen (Nav-Beschriftung, Rechtehinweis) schreibt
  alle zehn Dateien neu und verlangt entsprechend alle zehn Daten — was den
  Crawler-Seiten tatsächlich passiert ist. Bei flacher Klonung (kein `git
  log`) überspringt der Wächter die Historien-Hälfte still, statt zehn
  Fehlalarme zu werfen; die Arbeitsbaum-Hälfte greift weiter.
- **`/seo-proxy` beantwortet HEAD** wie GET ohne Body (vorher 405 — für
  einen Link-Checker eine tote Seite).
- Der Prerender nimmt die Breadcrumb-Bezeichnung des letzten Glieds aus
  dem Nav-Label der Route, nicht mehr aus dem (jetzt langen) Titel.
- **Admin-Routen setzen ihren Tab-Titel selbst — nicht über `usePageMeta`
  oder `seo.ts`** (seit 2026-09-18). Vorher trug jede Admin-Seite den
  öffentlichen Standardtitel aus `app/index.html` oder den der zuletzt
  besuchten öffentlichen Seite; zwei offene Werkbank-Tabs waren nicht
  auseinanderzuhalten. Seitdem schreibt `layouts/admin/AdminLayout.tsx`
  `document.title` aus der reinen Funktion
  `sections/admin/shell/adminTitle.ts`, Muster **`<Subjekt> · Werkbank`**:
  „Buchstabe n · Werkbank", „Übergang e → n · Werkbank", „Wort lesen ·
  Werkbank"; Übersichten tragen ihren Bereichsnamen („Buchstaben ·
  Werkbank", „Tafelwörter · Werkbank"), die Bögen dazu ihre Unteransicht
  („Bögen · Bestand · Werkbank"), die Startseite `/admin` „Wörter ·
  Werkbank" und die Vorlagen-Auswahl `/admin/vorlage` „Vorlage ·
  Werkbank". Das Subjekt ist dasselbe, das die H1 der Ansicht nennt — die
  Funktion liest es mit denselben Lesern aus der URL wie `focus.ts`.
  Bewusst NICHT `usePageMeta`: der Hook schreibt zusätzlich Canonical,
  `og:*` und `twitter:*`, die eine hinter Cloudflare Access liegende und
  per `Disallow: /admin` ausgeschlossene Route nicht prägen darf — und
  `locales/de/seo.ts` ist auf die öffentlichen Routen abgezählt
  (`routes/seoCoverage.test.ts`), ein Admin-Eintrag dort macht die Suite
  rot.

Nicht Teil davon: `hreflang`/Englisch — kommt mit der englischen Lese-Hälfte
(Website-Audit 8/8). Owner-Schritt daneben: Search Console und Bing
Webmaster Tools anmelden, Sitemap einreichen.

### Crawler-Verhalten 2026

Was ein Crawler zu lesen bekommt, hängt seit 2026-08-28 zuerst davon ab, ob
ihn die `$is_bot`-Map in `app/nginx.conf` kennt ([§6](#6-build--deploy),
[`crawler-richtlinie.md`](crawler-richtlinie.md) §3). Ob er JavaScript
ausführt, zählt nur noch, wenn sie ihn nicht kennt:

- **Gemappt** (Google, Bing, DuckDuckGo und andere Suchmaschinen,
  KI-Agenten): bekommen je Route die vorgerenderte Seite mit eigenem Head
  und Text.
- **Social-Sharing (Open Graph):** Die Vorschau-Fetcher stehen in derselben
  Map und lesen Titel, Beschreibung und Bild aus derselben Seite.
- **Nicht gemappt:** bekommt die SPA-Hülle. Mit JavaScript setzt
  `usePageMeta` die Meta-Tags der Route; ohne bleiben die Startseiten-Werte
  aus `app/index.html` und dessen Verweis auf `llms.txt`.

### Sitemap

- `app/public/sitemap.xml` ist eine von Hand gepflegte Datei, kein
  Build-Produkt. `routes/seoCoverage.test.ts` verlangt darin genau die
  indexierbaren öffentlichen Routen aus `paths.ts` (`/statistik` ist
  `noindex` und fehlt); die `<lastmod>`-Regel steht oben unter „Titel und
  H1".
- Die Sprachpfade `/de/…` und `/en/…` kommen mit der i18n
  ([§3](#3-i18n)) dazu.

### Fallback-Pfad bei Bedarf

Sollte sich später herausstellen, dass SEO-Indexierung trotz Prerender zu
schwach ist (z.B. niedrige Rankings bei langem Inhalt), Migration möglich
auf:

- **vite-ssg** (statische Pre-Renderung der Inhalts-Routen) — kleine
  Migration, gleicher React-Code.
- **Astro mit React-Islands** — größere Migration, eigentliche
  SEO-First-Lösung.

Beide bleiben als Optionen dokumentiert, sind aber kein MVP-Pfad.

---

## 5. Auth für Admin-Routen

### Default: Cloudflare Access vor Cloud Run

Wie anyplot (`anyplot/api/routers/debug.py:require_admin`):

1. Cloudflare Access verifiziert Google-Identity am Edge.
2. Cloudflare leitet Request mit `Cf-Access-Jwt-Assertion`-Header an
   Cloud Run weiter.
3. FastAPI verifiziert das JWT (Issuer, Audience, Email-Allowlist).
4. Bei Erfolg: Endpoint freigegeben.

**Vorteile:**

- Auth-Komplexität an die Edge ausgelagert.
- Keine Cookies, kein Session-Management im Backend.
- Google-Login Out-of-the-Box.

### Implementiert dazu: X-Admin-Token-Fallback + Fail-Closed

`api/auth.py:require_admin` akzeptiert neben dem CF-Access-JWT einen
`X-Admin-Token`-Header als Shared-Secret-Fallback (lokale Entwicklung /
CI / Break-Glass): `ADMIN_TOKEN` im API-Env, das passende
`VITE_ADMIN_TOKEN` im SPA-Env. Ist keiner der beiden Pfade konfiguriert,
beantwortet das Gate jeden geschützten Request mit **503** — ein
fehlkonfiguriertes Prod-Deploy schlägt geschlossen fehl statt offen.

Die Entscheidung selbst (`api.auth.admin_refusal`) hat seit 2026-12-10 zwei
Aufrufer: das Gate und die Body-Grenze (`api/body_limit.py`), die einer Anfrage
nur mit diesem Credential mehr als 64 KiB Body zugesteht — FastAPI liest einen
Body, bevor das Gate antwortet (nächster Abschnitt).

### Body-Grenze — jeder Body, bevor ihn jemand liest

Die Grenze gilt der ganzen API, steht aber hier und nicht in `write-api.md`:
Jede Route mit größerer Grenze ist eine Admin-Route, die Grenze fragt das
Credential dieses Gates, und `write-api.md` liegt ganz im Lesepfad der
Komposition, den sie nicht betrifft.

FastAPI liest und parst den Body einer Route mit Body-Modell, BEVOR eine
Dependency läuft, `require_admin` eingeschlossen: ein anonymer 30-MB-Body hob
den Prozess vor der 401 von 168 auf 413 MB (Audit 2026-12-10). Seitdem steht
`api/body_limit.py` (nach anyplot #13172/#13178) vor dem Router, innerhalb von
CORS, Sicherheits-Headern, Origin-Gate und Limiter:

- **Jeder Body: höchstens 64 KiB** (`DEFAULT_MAX_BODY_BYTES`).
- **Mehr nur mit Admin-Credential.** Die Routen in `api/body_bounds.py` nehmen
  mehr, aber nur von einer Anfrage, die das Gate selbst durchließe
  (`api.auth.admin_refusal`). Anders als bei anyplot, dessen große Routen
  öffentlich sind: JSON billigster Form kostet geparst ~24-mal seine Größe,
  eine anonym gewährte Megabyte-Grenze gäbe einer einzigen Anfrage den ganzen
  Speicherspielraum.
- Ein erklärtes `Content-Length` darüber → **413 ungelesen**; ohne Länge wird
  mitgezählt und beim Überschreiten abgebrochen. Die 413 nennt die Zahl
  (`{"detail": …}`, `private, no-store`); `GET`/`HEAD`/`OPTIONS` passieren.

| Grenze | Routen | Herleitung |
|---|---|---|
| ≈ 10,7 MiB | Streifen-Upload | `MAX_STRIP_BYTES` als Base64 + 64 KiB |
| ≈ 15 MiB | Lesart-Wortladung | 20 000 Wörter × `WORD_MAX` Zeichen außerhalb der BMP (je zwei `\uXXXX`, 12 Bytes) + 64 KiB |
| ≈ 280 KiB | `PUT …/laufform` | 4096 Anker, längste Zahlen + 64 KiB |
| 32 MiB | Ernte-Batches, Bbox, Trace, Eigenhand-Sync/-Bogen/-Pfade/-Übergangsraum | Schema offen: die Grenze von Cloud Run selbst (`PLATFORM_MAX_BODY_BYTES`) |

Die offenen Routen stehen für den Admin bewusst auf der Plattformgrenze: Die
Ernten (`replace: true` nach den Drafts) und der Eigenhand-Sync samt
Archiv-Restore schicken je einen Batch in EINER Anfrage, eine kleinere Grenze
wäre ein neuer Abbruch mitten im Lauf. Die drei Werkzeuge messen ihre Batches
deshalb VOR dem ersten Schreiben gegen diese Grenze und brechen sonst ohne
Schreiben ab. Der Speicher eines großen Admin-Bodys (~12× geparst) ist damit
so begrenzt wie vor der Body-Grenze; die echten Bodies liegen weit darunter
(2026-12-10: Wort-Traces 1,7 MB, Vorkommen 0,63 MB).
`tests/test_api_body_limit.py` verlangt für jede Nicht-GET-Route eine
ausdrückliche Entscheidung. → Glossar „Body-Grenze“.

### Weiterleitungen bleiben auf https

TLS endet am Front-End von Cloud Run. `ForwardedProtoMiddleware`
(`api/main.py`, nach anyplot #12227) übernimmt aus `X-Forwarded-Proto: https`
NUR das Schema — vorher schickte der Slash-Redirect `/styles/` auf
`http://…/styles`, und ein 307 wiederholt Methode, Body und `X-Admin-Token`.
Nie `--forwarded-allow-ips=*`: das setzte auch den linken, clientgesteuerten
`X-Forwarded-For`-Eintrag als Peer ein.

### Davor: das Origin-Geheimnis (seit 2026-09-02)

Beide Cloud-Run-Dienste stehen mit `ingress=all` im Netz — es gibt keinen
Load Balancer, und einer würde mehr im Monat kosten als das ganze Projekt. Der
API-Dienst antwortet damit auf ZWEI Adressen: `https://api.kurrentschrift.ink`
(von Cloudflare proxied) und die rohe `*.run.app`-URL (nicht). Alles, was
Cloudflare durchsetzt — die Rate-Limiting-Regel, die WAF, der Cache — war über
die zweite Adresse umgehbar; das Audit vom 2026-09-02 hat genau das gemessen
(die `run.app`-Antwort trug keinen einzigen `cf-`-Header).

Eine **Cloudflare-Transform-Rule** stempelt deshalb auf jeden Request, den sie
für `api.kurrentschrift.ink` weiterreicht, den Header
`X-Origin-Secret: <Geheimnis>`. `api/origin_gate.py` verlangt ihn und antwortet
sonst **403** — vor dem Limiter, vor der Auth, vor jeder Datenbankabfrage. Das
ist **keine Authentifizierung**: der Header sagt „ich kam durch die Vordertür",
nichts darüber, wer da kommt. Wer etwas darf, entscheidet weiterhin
`api/auth.py`.

- **Unset heißt aus.** Ohne `ORIGIN_SECRET` in der Cloud-Run-Env ist die Prüfung
  komplett inaktiv — das ist zugleich der Rollback und der Grund, warum lokale
  Entwicklung und Testsuite sie nie sehen. **Achtung beim Rollback:** eine
  Änderung an Secrets oder Env legt eine NEUE Revision an, und der Dienst hängt
  nach jedem Deploy an einer namentlich festgenagelten Revision
  (`update-traffic --to-revisions=…`, `api/cloudbuild.yaml`) — die neue bekommt
  also erst Verkehr, wenn sie ausdrücklich promotet wird. Scharfschalten und
  Zurücknehmen sind deshalb je ZWEI Befehle: `services update …`, dann
  `services update-traffic --to-revisions=<neue Revision>=100`. Kein neuer
  Build, aber auch kein Selbstläufer.
- **Ausgenommen sind `/health` und `/seo-proxy/…`.** `/health` erreicht der
  Deploy-Smoke auf der `run.app`-Tag-URL der Kandidaten-Revision, die
  definitionsgemäß nie am Edge vorbeikommt — ein Gate davor ließe jeden Deploy
  geschlossen fehlschlagen. Gemeint ist genau dieser Pfad: `/health/ready`
  fragt die Datenbank und bleibt hinter dem Gate. `/seo-proxy/…` ist
  Gürtel-und-Hosenträger: das
  nginx der Website holt die Prerender-Seiten über `api.kurrentschrift.ink`
  (`app/nginx.conf` `@seo_proxy`), kommt also durch den Edge und trägt den
  Header — aber der Preis eines Irrtums wären 403 für jeden Crawler.
- **Der Admin-Weg stempelt selbst — das war der Befund des Rollouts.** Die
  Apex `/api/*` erreicht den Dienst über den Worker
  `kurrentschrift-api-proxy`, und ein **Worker-Subrequest an einen Host
  derselben Zone läuft an den Transform-Rules der Zone vorbei**. Die Regel
  greift also für Browser und Crawler, aber nicht für das `fetch()` aus dem
  Worker heraus: `/api/health` meldete nach dem Anlegen der Regel weiterhin
  `off`. Der Worker setzt den Header deshalb selbst aus einer
  `secret_text`-Bindung `ORIGIN_SECRET` (danach `off-seen`, nach dem
  Scharfschalten `ok`). Quelltext, Einstellungen und Deploy-Weg liegen seit
  2026-09-02 im Repo: [`infra/cloudflare/`](../../infra/cloudflare/README.md) —
  vorher existierte der Worker nur im Dashboard. nginx kennt kein `/api` und
  ruft nichts direkt auf.
- **`/health` meldet das Urteil** für den Request, mit dem es gefragt wurde:
  `origin_gate` = `off` · `off-seen` · `ok` · `missing` · `mismatch` (nie der
  Wert). Damit lässt sich JEDER Weg in den Dienst — `api.`-Host, Apex hinter
  Access, nginx, rohe `run.app` — prüfen, BEVOR das Gate scharf geschaltet
  wird: Transform-Rule anlegen, dann muss jeder Weg, der weiterlaufen soll,
  `off-seen` melden; erst danach die Env setzen. Genau diese Messung hat den
  Worker-Befund oben gefunden, bevor er den Admin lahmlegen konnte — sie ist
  nicht Zierrat, sondern der Grund, warum das Scharfschalten kein Sprung war.
- **Break-Glass braucht jetzt beide Header.** Der dokumentierte Notweg über die
  direkte `run.app`-URL mit `X-Admin-Token` läuft ins 403, solange nicht
  zusätzlich `X-Origin-Secret` mitgeschickt wird — beide Werte liegen im Secret
  Manager, wer den einen holen kann, holt auch den anderen. Wer die Tür ganz
  aufmachen will, entfernt für die Dauer des Notfalls die Env-Variable.

**Gegen die deployte API: nur über `api.kurrentschrift.ink`.** Die
Apex-Route `kurrentschrift.ink/api/*` liegt hinter Cloudflare Access und
antwortet schon an der Edge mit 302 auf den Login — der `X-Admin-Token`
erreicht Cloud Run dort nie. Das ist das Spiegelbild der Regel für
öffentliche Reads (`CONFIG.publicApiBase`): die offene Subdomain ist der
einzige Weg, auf dem ein selbst gesetzter Header ankommt. Verifiziert am
2026-08-01 — `GET /sources/<id>/work-items` mit `X-Admin-Token` gegen
`https://api.kurrentschrift.ink` antwortet auf allen vier Sources mit 200.

**Dritte Umgebung: die claude.ai/code-Cloud-Session.** Dort gibt es keine
`.env` — die Datei ist gitignoriert und liegt nie im Checkout —, und das
Cloud-SQL-Egress-Gate blockiert eine lokal gestartete API. Die **deployte
API ist deshalb der einzige Admin-Pfad**; `ADMIN_TOKEN`, `VITE_ADMIN_TOKEN`
und `API_BASE_URL` (= die api-Subdomain) sind dort als Umgebungsvariablen
konfiguriert. Vorhandensein prüft man am Exit-Code, nicht am Wert:
`printenv ADMIN_TOKEN >/dev/null && echo set` — den Token selbst nie
ausgeben.

**Fallstrick Zeilenumbruch.** Cloud Run injiziert Secret-Manager-Werte
byteweise als Env-Var. Eine mit `echo` angelegte Version trägt ein
abschließendes `\n`, das ein HTTP-Header nicht transportieren kann —
`secrets.compare_digest` lehnt dann *jeden* Tokenwert mit 401 ab. Genau
das war von der Anlage des Secrets (2026-05-27) bis 2026-08-01 der Fall:
der Break-Glass-Pfad war unbenutzbar, ohne dass es auffiel, weil der
Browser-Admin über den JWT-Zweig läuft. Diagnose ist die Byte-Differenz,
nicht der Wert:

```bash
gcloud secrets versions access latest --secret=ADMIN_TOKEN --project=kurrentschrift | wc -c
```

gegen die Länge desselben Werts in `$(…)` — die Kommando-Substitution
schluckt den Umbruch, ein naiver Fingerprint-Vergleich meldet also
fälschlich „identisch", während Prod weiter 401 sagt. Neue Versionen
darum immer mit `printf '%s'` anlegen; `core/config.py` strippt seit
PR #262 zusätzlich alle Secret-gestützten Settings (mit `origin_secret`
inzwischen fünf) und mappt Whitespace-only auf `None`, damit das Gate
weiter fail-closed bleibt.
Cloud Run löst `latest` beim **Instanz-Start** auf — eine neue
Secret-Version wirkt also erst mit dem nächsten Kaltstart oder Deploy,
und häufiges Polling hält die Instanz warm und verhindert genau das.

### Die zweite Tür: das nginx-Gate der Website (2026-09-04, aus ausgeliefert)

`api/origin_gate.py` hat die Tür des API-Dienstes zugemacht und die des
App-Dienstes zugleich als das benannt, was es von seiner Seite aus nicht
schließen konnte. `kurrentschrift-app` steht ebenfalls mit `ingress=all` im
Netz: Auf der rohen `*.run.app`-URL liefert es die ganze Website ohne
Bot-Challenge, ohne WAF und ohne Rate-Limit aus — **und** reicht einen
Crawler-UA über `@seo_proxy` an `https://api.kurrentschrift.ink` weiter, wo der
Edge das API-Geheimnis rechtmäßig stempelt. Das API-Gate kann das nicht sehen:
Der Request, den es bekommt, kam wirklich durch die Vordertür. Jeder solche
Umweg kostet einen Prerender-Read auf der API plus eine Maschinenlese-Zeile,
die sie dafür schreibt — `synthetic`, weil der Sprung `X-Prerender-Source:
synthetic` trägt (§6), also nie öffentlich gezählt.

`app/origin-gate.conf.template` ist dieselbe Mechanik in nginx — **ein**
Geheimnis, **fünf** Urteile (`off` · `off-seen` · `ok` · `missing` ·
`mismatch`), eine Rollout-Prozedur. Die Datei ist eine Vorlage, weil nginx die
Umgebung nicht lesen kann; das Basis-Image bringt den Entrypoint
`20-envsubst-on-templates.sh` bereits mit, das Geheimnis kommt also als
gewöhnliche Cloud-Run-Env-Variable herein und beim Containerstart läuft nichts
Neues.

- **Im Image aus, in Produktion scharf.** Das Image setzt `ORIGIN_GATE=off`. In
  Produktion ist das Gate inzwischen scharf — gemessen am 2026-12-10:
  `/_health` meldet über den Edge `ok` und auf der rohen `run.app`-URL
  `missing`, `/` und `/tafel` antworten dort 403; seit wann, steht nicht im
  Repository (der Bot-Wächter meldet `ok` schon im ältesten erhaltenen Log,
  dem Lauf vom 2026-09-12). `ORIGIN_GATE=on` mit
  leerem `ORIGIN_SECRET` schlägt **geschlossen** fehl — die Map-Schlüssel sind
  getaggt, ein vergessenes Geheimnis öffnet also nicht das ganze Internet.
- **`/_health` meldet das Urteil** im Header `X-Origin-Gate`, für den Request,
  mit dem es gefragt wurde (nie den Wert). Es ist der EINZIGE ausgenommene
  Pfad, exakt und ohne Präfix. Damit ist jeder Weg messbar, bevor scharf
  geschaltet wird: Transform-Rule auf `kurrentschrift.ink` erweitern, dann muss
  der Edge-Weg `off-seen` melden und die rohe `run.app`-URL weiter `off`; erst
  danach wird armiert.
- **Zwei Aufrufer kommen legitim am Edge vorbei** und stempeln jetzt selbst:
  der Deploy-Smoke in `app/cloudbuild.yaml` (liest `ORIGIN_SECRET` **im Schritt**
  aus dem Secret Manager, nicht über `availableSecrets`, und fragt `/_health`
  vor jeder Inhaltsprobe) und der tägliche Bot-Wächter
  `.github/workflows/bot-serving-check.yml` (aus dem Repository-Secret
  `ORIGIN_SECRET`; `missing`/`mismatch` sind dort harte Fehler mit einer
  Meldung, die das Secret beim Namen nennt — sonst würde ein scharfes Gate
  ohne Secret rund 38 rote Crawler-Checks erzeugen und ein Incident aufmachen, der
  „jede Crawler-Seite ist kaputt" behauptet).
- **Der Worker braucht hier nichts.** Anders als im Schwesterprojekt schickt
  `kurrentschrift-api-proxy.js` **jeden** Pfad an `api.kurrentschrift.ink`, und
  die Plausible-Aufrufe (`/js/script.js`, `/pa/event`) laufen über einen
  eigenen Worker direkt zu `plausible.io` — beides erreicht diesen Container
  nie. Das ist eine Eigenschaft des Codes, kein Naturgesetz:
  `tests/test_app_origin_gate.py` schlägt an, sobald ein Zweig einen Pfad an
  den eigenen Origin zurückgibt (dort wäre wieder zu stempeln, weil ein
  Worker-Subrequest in derselben Zone an den Transform-Rules vorbeiläuft).
- **Scharfschalten ist ein Block, kein Flag.** Auch dieser Dienst nagelt
  Verkehr namentlich fest (`app/cloudbuild.yaml` promotet mit
  `--to-revisions=…=100`), ein `services update` allein legt also eine
  armierte Revision an, die nichts ausliefert — beim API-Rollout (#493)
  gemessen, nicht angenommen. Der Block schickt trotzdem `--no-traffic` mit:
  Er liest `status.traffic`, prüft aber nie die Verkehrs-*Spezifikation*, und
  ein Dienst, den zuletzt ein blankes `gcloud run deploy` außerhalb der
  Pipeline angefasst hat, trägt dort `latestRevision: true` — dann wäre die
  Änderung sofort scharf, bevor irgendetwas gemessen ist. Wo der Verkehr
  ohnehin namentlich hängt, ist das Flag wirkungslos. Dazu: das Image der
  **ausliefernden** Revision pinnen (nicht die letzte), die Secret-Version als
  **Nummer** setzen (nie `:latest` — Cloud Run löst sie beim Instanz-Start
  auf, sonst gibt es sporadische 403 innerhalb einer Revision) und keinen Lauf
  starten, während ein Cloud Build unterwegs ist. Der vollständige Block, die
  Hostnamen-Tabelle und der Rollback stehen in
  [`infra/cloudflare/README.md`](../../infra/cloudflare/README.md)
  § „The site's own origin".
- **Ein Längen-Deckel auf dem Geheimnis.** nginx kann keinen `map`-Schlüssel
  hashen, der länger ist als ein Bucket; der Schlüssel ist `presented:` plus
  das ganze Geheimnis, die Vorlage setzt deshalb `map_hash_bucket_size 512`.
  Ab grob 500 Zeichen startet nginx nicht mehr — mit ausgeschaltetem Gate
  dagegen einwandfrei, der Fehler erschiene also erst im Moment des
  Scharfschaltens. Gefunden hat ihn der Container-Smoke im Schwesterprojekt;
  hier hält ihn der Job `app-image` in `.github/workflows/ci.yml` gefangen, der
  das echte Image mit einem produktionslangen Geheimnis dreimal fährt (aus,
  scharf, scharf ohne Geheimnis).

### Alternative: GCP Identity-Aware Proxy (IAP)

Wenn wir Cloudflare gar nicht im Stack haben wollen, ist GCP IAP die
äquivalente Lösung — IAP-Header werden statt CF-Access-Header gelesen.
Funktionsweise identisch.

### Frontend-Seite

**Soll, nicht gebaut** (gelesen 2026-12-10): In Prod fängt Cloudflare Access
`/admin` schon am Edge ab; auf 401/403 zeigt die Werkbank nur den Satz „Kein
Admin-Zugang — Anmeldung bzw. Token prüfen."
(`sections/admin/shell/apiErrorText.ts`). Geplant war:

- Admin-Routen sind im Router-Tree als geschützt markiert.
- Auf 401/403 zeigt die App eine „Sign-in"-Seite mit Redirect zum
  Auth-Provider.
- Existierende `DebugPage.tsx`-Logik in anyplot als Vorlage.

---

## 6. Build & Deploy

### Build

- `cd app && npm install && npm run build` → statisches `dist/` mit
  JS-Chunks + Assets.
- Geplant (P1, noch nicht in `vite.config.ts`):
  - Manual-Chunks wie anyplot — `mui-icons` separat (large, oft gecached),
    `mui` (MUI + Emotion), `vendor` (React + Router). Von Hand gezogene
    Chunk-Grenzen können die Ladereihenfolge so verschieben, dass ein Chunk
    schon beim Auswerten wirft: Der Build ist dann grün und die Seite leer.
    Der PR dazu gilt deshalb erst mit grünem Boot-Smoke als geprüft, vor dem
    Merge im `app-image`-Job und danach gegen die Live-Seite.
  - Gzip + Brotli pre-compressed via `vite-plugin-compression2`.

### Boot-Smoke: startet die gebaute Seite im Browser?

Build, Container-Smokes und Bot-Prüfung lesen nur Text, und den liefert nginx
auch dann mit 200 aus, wenn das Bundle in der ersten Zeile wirft: die Hülle mit
leerem `#root`. `app/scripts/boot-smoke.mjs` öffnet deshalb jede öffentliche
Seite in einem echten Chrome und verlangt Titel **und** h1 ihres Prerenders
(`app/prerender/`), keine unbehandelte Exception, keine fehlende eigene Datei
und nichts, was die CSP blockiert. Danach importiert es jeden JS-Chunk einmal;
so fallen auch Werkbank-Ansichten auf, die erst mit Daten laden.

- **Vor dem Merge:** im CI-Job `app-image` gegen das echte Image samt nginx und
  CSP, mit gesperrter API (`--no-api`): Geprüft wird das Bundle, nicht die
  Verfassung der Produktion.
- **Nach dem Merge:** sobald `deploy-app` durch ist, aus einem Checkout des
  neuen `main`:
  `npm --prefix app run boot-smoke -- --base https://kurrentschrift.ink`.
  Der Lauf braucht die Prerender desselben Stands, sonst meldet er
  Textänderungen als Fehler. Er ist vorerst ein Handgriff statt eines
  Workflows: Cloudflare hat die Adressen der GitHub-Runner mit 403 abgewiesen
  (`.github/workflows/bot-serving-check.yml`), und seit der Bot Fight Mode aus
  ist (2026-12-10), hat das niemand nachgemessen.
- **Grenzen:** Grün heißt „die Seite startet", nicht „alles geht". In der CI
  bekommt keine Seite Daten der API; ein Fehler in Komponenten, die geladene
  Daten zeichnen (geschriebene Wörter, Statistik-Kacheln), zeigt sich frühestens
  im Live-Lauf, und geklickt wird nirgends. `/quiz` zeigt ohne API keine h1,
  dort zählt in der CI nur der Titel. Die Werkbank wird live nicht geöffnet,
  davor steht Cloudflare Access.

### Deploy auf Cloud Run

**Zwei Services**, live seit 2026-05:

- **`kurrentschrift-api`** — FastAPI (`api/Dockerfile`);
  `api/cloudbuild.yaml` fährt vor dem Rollout einen
  Alembic-Migrate-Job (`kurrentschrift-migrate`).
- **`kurrentschrift-app`** — statisches Vite-Build hinter
  nginx-unprivileged (`app/Dockerfile` + `app/cloudbuild.yaml`).
- **CI/CD:** Cloud Build, je ein Trigger pro Service (deploy-api /
  deploy-app), deployt aus `main`.
- **Reihenfolge (seit 2026-12-25):** Je Dienst läuft immer nur ein Deploy,
  der älteste zuerst. Cloud Build startet je Push einen Build und hat keinen
  Schalter dafür; zwei schnelle Merges liefen deshalb nebeneinander, und live
  blieb der zuletzt fertige Stand statt des neuesten. Gebaut wird weiter
  gleichzeitig. Danach wartet der Schritt `wait-turn`
  (`infra/cloudbuild/wait_turn.py`), bis kein älterer Build desselben Dienstes
  mehr läuft; sein Log nennt den Build davor. Er bricht ab, ohne zu deployen,
  wenn das 40 Minuten dauert oder wenn er die Build-Liste nicht lesen kann. Das
  Build-Konto braucht dafür `roles/cloudbuild.builds.viewer`. Wer einen alten
  Build von Hand neu startet, stellt ihn hinten an und bringt damit den alten
  Stand live. Ein `gcloud builds submit` von Hand braucht
  `--region=europe-west4`, sonst bricht er am Warteschritt ab.
- **Was live ist:** `https://api.kurrentschrift.ink/health` nennt unter
  `revision` die laufende Revision der API. Ihr Name endet auf die ID des
  Cloud Builds, der sie deployt hat; dieselbe ID steht am Check `deploy-api`
  des Commits. Gehört sie zum gesuchten oder einem späteren Commit auf `main`,
  ist der Merge live. Gehört sie zu einem früheren, ist er es nicht: Sein Build
  wartet, läuft oder ist gescheitert, oder jemand hat zurückgerollt. Endet der
  Name auf keine Build-ID, stammt die Revision von Hand (Origin-Gate, §5) und
  der Name allein sagt nichts. `version` taugt dafür nicht, sie ändert sich nur
  mit einem Release.
- **Region:** europe-west4 — niedrige Latenz für deutschsprachige
  Hauptzielgruppe.
- **Min instances (Stand 2026-08-30):** API **1**, App **0**. Die frühere
  Annahme „Cold-Start akzeptabel für eine Lern-Webseite" beruhte auf einem
  geschätzten ~3-Sekunden-Start; gemessen sind es bei der API **p50 9 447 ms /
  p95 12 245 ms**, und 60 % aller Stunden sehen gar keine Anfrage, der Dienst
  ist also meist kalt. Rund 279 der 344 Starts in 30 Tagen waren nutzerseitig.
  98 % der Zeit gehen für Containerstart und Python-Import drauf, die Datenbank
  kostet 0,13 s. Die App bleibt bei 0 — sie startet in 170 ms und wäre eine
  warme Instanz nicht wert. Gegenfinanziert durch `anyplot-app`, das mit 99,56 %
  Leerlauf dauerwarm stand (anyplot#10812); netto ~0 €. Die Kostenrechnung
  dahinter: eine Mindestinstanz mit 1 vCPU kostet rund 8,50 €/Monat, weil
  Leerlauf-CPU zu ~10 % des Aktivsatzes abgerechnet wird, Leerlauf-Speicher
  aber zum vollen Satz.
- **Max instances:** API **1** (seit 2026-09-11, vorher 3), App 1 —
  Owner-Entscheid „eine Instanz je Dienst", dazu Concurrency 30 (API) · 80
  (App), weil diese Plätze bei `max=1` die ganze Kapazität sind. Am Durchsatz
  hängt die Zahl nicht — in 30 Tagen liefen ganze 3 Anfragen auf HTTP 429 —,
  sondern an den Kaltstarts, die `min=1` übrig gelassen hatte: Alle 14
  Scale-out-Starts der zehn Tage bis 2026-09-10 waren Bursts der eigenen
  Admin-Seite, die auf eine NEUE Instanz warteten. Die frühere Begründung für
  `max=3` (`min=1` mit `max=1` zwinge ein Deployment, die einzige Instanz zu
  **ersetzen**; „daher die ~73 Deploy-Kaltstarts") ist überholt:
  `--max-instances` gilt je REVISION, der Kandidat wärmt im Smoke seine eigene
  Instanz, bevor der Verkehr umzieht. Kämen je 429er, wäre `max=2` der
  nächste Schritt (Herleitung: Kommentar in `api/cloudbuild.yaml`).
- **Memory:** API **512 Mi** (gemessen 15 % Mittel / 25 % p99 von 1 GiB, also
  ~254 MiB Spitze — 512 Mi lässt doppelte Luft über p99; bei einer Dauerinstanz
  ist die Speicherstufe reine Standmiete), App 512 Mi. Sollte WeasyPrint oder
  später TrOCR mehr brauchen, wird hier wieder erhöht.
- **Datenbank:** Alle Daten liegen in Postgres — DB `kurrentschrift` auf
  der Cloud-SQL-Instanz von anyplot (Zugang über `.env`). **Die lokale
  Entwicklung schreibt DIESELBE Cloud-SQL-DB; eine separate lokale DB gibt
  es nicht.** Jeder Schreibvorgang aus einem Dev-Lauf trifft also die
  geteilten Echtdaten.

### Wer einen Ausfall meldet (seit 2027-01-01)

Drei Wege, alle enden in einer E-Mail an den Autor:

- **Seite oder API antwortet nicht, oder die API wirft 5xx:** Google Cloud
  Monitoring. Zwei Uptime-Checks fragen alle fünf Minuten durch den Edge
  `/index.html` und `/health/ready`. Eingerichtet wird das einmal von Hand mit
  `infra/monitoring/setup.sh`; Schwellen, Kosten und das Vorgehen bei einer
  Meldung stehen in [`infra/monitoring/`](../../infra/monitoring/README.md).
- **Ein Merge kommt nicht in Produktion an:** `.github/workflows/deploy-watch.yml`
  wartet nach jedem Push auf `main` die beiden Cloud-Build-Läufe ab und führt
  EIN Issue, dem Autor zugewiesen
  ([`werkzeuge.md`](werkzeuge.md#benches-und-generator-verweise),
  `tools/deploywatch`). Derselbe Lauf kommt jeden Morgen noch einmal, weil ein
  Merge mit `[skip ci]` in der Nachricht weder Build noch Workflow startet.
- **Crawler bekommen eine kaputte Seite:** täglich `bot-serving-check.yml`, mit
  demselben Issue-Muster.

`GET /health/ready` antwortet 200, wenn die Datenbank antwortet, sonst nach
höchstens fünf Sekunden 503, beides `no-store`. `GET /health` fragt die Datenbank
nicht: Es sagt, dass der Prozess lebt und welcher Stand läuft; der Deploy-Smoke
fragt weiter danach.

### Prerender für Crawler (seit 2026-08-28)

Crawler und KI-Agenten führen kein JavaScript aus; die SPA gäbe ihnen
auf jeder URL die leere Hülle mit dem Startseiten-Titel. Seit 2026-08-28
bekommen sie stattdessen **je Route eine vorgerenderte HTML-Seite** —
nach dem Muster von anyplot, mit derselben Crawler-Liste (Entscheid
des Autors: „identisch halten"). Der Markdown-Spiegel der Schriftkunde
(2026-08-27, `/schriftkunde.md`) war der Vorläufer für eine Seite und
ist in diesem Pfad aufgegangen.

- **Erkennung** in `app/nginx.conf`: die `map $http_user_agent $is_bot`
  ist WORTGLEICH mit `~/projects/anyplot/app/nginx.conf` (Suchmaschinen,
  KI-Crawler, nutzergesteuerte Fetcher, Social-/Messenger-Vorschauen,
  seit 2026-12-10 auch die Crawler der SEO-Werkzeuge; ein Eintrag nennt
  den Vorschau-Fetcher einer App, nie die App — crawler-richtlinie.md §3);
  eine Änderung wird in beiden Dateien im selben Zug gemacht. Ein
  gemappter UA landet über `error_page 418 = @seo_proxy` beim API-Host
  (`https://api.kurrentschrift.ink/seo-proxy$request_uri`, TLS-Prüftiefe
  4 — anyplots Vier-Wochen-502 wiederholt sich hier nicht; seit
  2026-12-10 gibt der Sprung nach 3 s Verbindungsaufbau und 10 s
  Wartezeit mit 504 auf statt erst nach den 60 s, die nginx sonst
  wartet), Menschen bekommen `index.html`. `robots.txt`, `llms.txt`,
  `sitemap.xml` und alle statischen Dateien (`og.png`, Favicon …) werden
  auch für Bots DIREKT bedient (`location =` bzw. die Regex-Location auf
  Dateiendungen) — sonst ginge das `og:image` einer Link-Vorschau an den
  Proxy. Seit 2026-12-20 (statistik-seite.md §10 PR 4b) zeigt `og:image`
  allerdings auf den API-Host, `https://api.kurrentschrift.ink/og/{key}.png`
  je Seite (`OG_PAGES` in `prerender.ts`, `home` in `index.html`), wo der
  Abruf als geteilter Link zählt; `/og.png` bleibt für ältere Vorschauen
  und für Impressum und 404, die keinen Schlüssel haben. Trailing Slashes
  werden relativ auf die kanonische Form umgeleitet (`absolute_redirect
  off`).
- **Sprung-Header** (seit 2026-12-19, [`statistik-seite.md`](../proposals/statistik-seite.md)
  §3 Teil 3, §10 PR 2): `@seo_proxy` setzt per `proxy_set_header` — das
  ersetzt eine mitgebrachte Kopie des Clients — `X-Prerender-Bot-Category`
  (das Cloudflare-Urteil, auf dem Sprung sonst verloren — nur neben
  `live`, Map `$hop_bot_category`; abseits der Kante schreibt der
  Aufrufer den Header selbst),
  `X-Prerender-Source` (`live` nur mit `$origin_gate_match` = 1 und einem
  Host, der nicht auf `.run.app` endet, sonst `synthetic`; Map
  `$machine_source`) und `X-Prerender-Proof` (Sprung-Beweis aus
  `SEO_HOP_SECRET`, gerendert aus `app/seo-hop.conf.template`; ohne
  Geheimnis leer, dann geht kein Header mit), dazu `X-Forwarded-Host` und
  `X-Hop-Id`. Gelesen werden sie von `api/verdict.py` und
  `api/machine_reads.py`, nur neben einem gültigen Beweis (Abschnitt
  „Maschinenlese-Zeilen" unten). `tests/test_app_crawler_path.py` hält Map, Header,
  Envsubst-Filter, Deploy und die Löschungen des Apex-Workers fest, der
  `app-image`-Job bootet das Image ohne und mit dem Geheimnis.
- **Inhalt**: `app/src/lib/seo/prerender.ts` rendert aus dem
  Locale-Katalog je öffentliche Route ein vollständiges Dokument — Head
  (Title/Description aus `seo.ts`, Canonical, OG/Twitter, JSON-LD:
  `WebSite` auf der Startseite, `BreadcrumbList` darunter), Body in der
  DOM-Reihenfolge der Seite (eine Regel je View-Komponente; Schriftkunde
  komplett, Landing samt Schriftstatus, Hubs, Impressum; die Werkzeuge
  Quiz/Tafel/Übungsblatt/Federprobe als beschriebene Auswahl mit dem
  Hinweis, dass das Werkzeug selbst im Browser läuft), Site-Nav auf
  jeder Seite, Footer mit Stand (aus dem Sitemap-`lastmod` der Route —
  deterministisch statt `new Date()`) und dem Rechtehinweis in-band
  (offene Politik `ai-train=yes` + Vorbehalt der Schriftdaten). Dazu die
  404-Seite mit `noindex`. Erste Zeile jeder Datei ist der Marker
  `<!-- kurrentschrift.ink prerender -->`, an dem der Bot-Serving-Check
  eine vorgerenderte Seite von der Hülle unterscheidet.
- **Erzeugung**: `npm run prerender` (läuft als `prebuild` vor jedem
  `vite build`; `--experimental-strip-types`, damit auch Node 22.15 den
  `.ts`-Renderer laden kann) schreibt `app/prerender/*.html` — die
  Dateien sind EINGECHECKT, denn das **API-Image** liefert sie aus
  (`api/Dockerfile` kopiert `app/prerender/`, `api/routers/seo.py`
  bedient `/seo-proxy/{route}` als reine Datei-Suche: keine DB, kein
  Template, nichts, das ein Crawler teuer machen kann; Unbekanntes
  bekommt die 404-Seite mit Status 404 — die Hülle antwortete 200).
- **Wächter**: `prerender.test.ts` — jede öffentliche Route hat eine
  Seite; die Inhaltsseiten (Landing, Schriftkunde, Hubs, Impressum)
  spiegeln jedes Locale-Blatt oder benennen es im SKIP; die
  eingecheckten Dateien sind byte-gleich mit einem frischen Render und
  nichts anderes liegt im Verzeichnis; Head, Marker, Nav und
  Rechtehinweis auf jeder Seite. `tests/test_api_seo_proxy.py` pinnt die
  API-Seite (Route → Datei, 404, keine Pfadtricks). Und weil der Pfad
  für Menschen unsichtbar ist: `.github/workflows/bot-serving-check.yml`
  ruft täglich den Cloud-Run-Origin mit Crawler-UAs an (Prerender je
  Route, Bypass der Maschinendateien, `og.png`, Trailing Slash, 404,
  SPA-Kontrolle) — anyplots Alarm, der dort vier stille Wochen beendet
  hat.
- Bewusst NICHT in `sitemap.xml` und ohne eigene URL: die Prerender-
  Seite IST die Route (gleiche URL, gleicher Canonical) — Google
  billigt das ausdrücklich, solange der Inhalt dem entspricht, was
  Menschen sehen.
- **Für Maschinen lesbar, nicht nur für Crawler erreichbar** (seit
  2026-08-28, nach dem Befund eines Assistenten, der die Seiten
  abgerufen hatte): Die drei Schriften tragen ihre **Kennwerte als
  Daten** — im Locale ein typisiertes `data` je Variante (`slantDeg`,
  `lineature`, `pen`, `stroke`, bei Bedarf `penAngleDeg`,
  `lineatureAlt`), im Prerender der Schriftkunde zweimal ausgegeben: als
  JSON-LD (`ItemList` aus `DefinedTerm`s mit `PropertyValue`s) im Head
  UND als sichtbarer `<pre><code class="language-json">`-Block im Body,
  weil die HTML→Markdown-Konverter, mit denen Assistenten Seiten
  abrufen, `<script>` verwerfen und `<pre>` behalten. Jeder Winkelwert
  in der Prosa nennt seine Bezugsgröße selbst („75–80° zur Grundlinie
  (90° = senkrecht)", „Federkante 15–20° zur Schreiblinie — nicht die
  Schräglage"), damit ein Chunk allein nicht Schräglage und
  Federwinkel zusammenwirft; `prerender.test.ts` hält Zahlen und Prosa
  zusammen. Die **Buchstaben selbst** sind über Rezepte abrufbar (Tafel-
  Seite „Buchstaben für Maschinen" + `llms.txt`): Inventar
  (`/templates`), Vorlage als PNG (`/bboxes/{glyph_key}/crop`,
  gemeinfrei), geschriebene Form als SVG (`/write/glyphs/{glyph_key}.svg`
  — neu, [`write-api.md`](write-api.md)), Geometrie und ganzes Wort als
  JSON, das ganze Wort auch als Bild (`/write/word.svg?text=`).

### Besucher-Zählung im Browser (seit 2026-12-19)

Plausible zählt die Besucher über den eigenen Weg `/js/script.js` →
`/pa/event` (Worker, nur auf `kurrentschrift.ink` geladen, `app/index.html`).
Die Init-Optionen `autoCapturePageviews: false` und `formSubmissions: false`
hält `plausibleInit.test.ts` fest; ausgehende Links und Downloads behalten
die Vorgaben des Skripts. `plausibleTransform` (ebenda, auch getestet)
nimmt den Ereignissen des Skripts selbst Abfrage und Anker — sie tragen
sonst `location.href` samt `?text=` — und verwirft einen Referrer von der
eigenen Seite. Alles Weitere liegt in `app/src/lib/analytics/`,
portiert aus anyplot ([`statistik-seite.md`](../proposals/statistik-seite.md)
§6, §10 PR 1):

- **Seitenaufruf von Hand, an einer Stelle:** `VisitTracker` sendet ihn aus
  einem Layout-Effekt, sobald die Seite steht — gerendert innerhalb des
  Suspense von `RootBoundary` und an seiner Stelle von
  `RouteError` (dort nicht während des automatischen Neuladens nach einem
  veralteten Chunk); ein 404 ist ein Seitenaufruf unter dem angefragten Pfad,
  eine aus dem Back-Forward-Cache zurückgeholte Seite ebenfalls
  (`pageshow` mit `persisted`).
  Gleicher Pfad mit anderer Abfrage ist kein neuer Aufruf, und die gesendete
  Adresse trägt aus der Abfrage nur `ref`, `source` und `utm_*` — ein in
  `?text=` getipptes Wort bleibt im Browser.
- **Geschlossene Event-Menge:** `pageview` und `stayed_10s`, sonst nichts;
  der Typ von `window.plausible` lässt keinen anderen Namen zu.
- **`stayed_10s`** (`stay.ts`, `useStay.ts`, wortgleich aus anyplot): nach
  zehn Sekunden sichtbar und fokussiert ein nicht-interaktives Event mit
  `input=yes|no` und bei `yes` `actions` aus `move · press · click · touch ·
  key · wheel` (Zeiger erst ab 4 px Weg); auf ein `no` folgt höchstens ein
  späteres `yes` bei der ersten echten Eingabe — der Engagierte Besuch.
  Gemessen wird je Laden des Dokuments: Ein volles Neuladen beginnt Uhr und
  Eingaben von vorn, obwohl Plausibles 30-Minuten-Besuch weiterläuft, weil
  ein Zusammenführen über Ladevorgänge Speicher im Browser bräuchte, den
  „keine Cookies" ausschließt (anyplot misst ebenso); in der SPA ist ein
  Neuladen selten. Auch die automatischen Ziele des Skripts (ausgehende
  Links, Downloads) gehen durch dieselbe Besuchsregel: `plausibleTransform`
  ruft dafür `window.plausibleNoteSent` (= `noteSent` aus `plausible.ts`) —
  ein Ziel hält den Besuch am Leben oder eröffnet nach 30 stillen Minuten den
  neuen, wie bei Plausible.
- **Stumm nur auf `/admin*`**, zum Zeitpunkt des Sendens aus der Adresse
  gelesen, so wie React Router sie trifft (erstes Segment dekodiert, ohne
  Groß-/Kleinschreibung: `/Admin`, `/%61dmin`); dieselbe Regel verwirft in
  `plausibleTransform` auch die Ereignisse des Skripts selbst. Kein
  Schalter. Nichts liegt im Browser-Speicher, „keine Cookies" bleibt wahr.
  Folge von E8: Ein Besuch des Eigners zählt mit seinen öffentlichen
  Seiten; kommen die zehn Sekunden im Admin, geht nichts, und eine Eingabe
  im Admin davor macht ihn erst zum `yes`, wenn der Moment auf einer
  öffentlichen Seite kommt.

Plausible selbst braucht dafür das Ziel `stayed_10s` und die Eigenschaften
`input`, `actions` (Eigner-Schritt S11 im Plan).

### Maschinenlese-Zeilen statt Bot-Site (seit 2026-12-19)

Wer die vorgerenderten Seiten liest, sieht die Besucher-Statistik nie —
kein JavaScript, kein Plausible-Skript. Gezählt wird darum am Server:
**eine inhaltsfreie JSON-Zeile je Maschinen-Anfrage** (Glossar
„Maschinenlese-Zeile", Bauplan
[`statistik-seite.md`](../proposals/statistik-seite.md) §4, Port von
anyplots Endstand). Sie ersetzt die Plausible-Bot-Site
`bots.kurrentschrift.ink` (2026-08-28 bis 2026-12-19, Glossar „Bot-Site"):
die sah nachweislich fast nichts (18 Events in 14 Tagen, Plausible
verwirft Rechenzentrums-Adressen), bekam die Crawler-IP und schickte mit
`asset_fetch.key` den angefragten Worttext an einen Dritten. Ihre
Historie ist ohne Export aufgegeben (Eigner, 2026-12-19).

**Wer schreibt.** Wer antwortet:

- **Die API** über die Middleware `record_machine_read` (`api/main.py`,
  innerhalb des Origin-Gates, an der Stelle der früheren
  `record_bot_fetch`) und `api/machine_reads.py`: jede Anfrage mit einem
  von drei Zeichen — UA in `AI_AGENTS` (`api/analytics.py`, mit anyplot
  wortgleich), ein Urteil in `X-Verified-Bot-Category`, oder der Pfad
  `/seo-proxy/*`. Ein Browser zeigt keins davon und schreibt nichts. Eine
  Middleware statt einer Router-Dependency, weil nur sie den STATUS sieht:
  eine 404 steht als 404 in der Zeile, nicht als Seitenaufruf.
- **nginx** dasselbe Schema für das, was es allein beantwortet —
  `robots.txt`, `llms.txt`, `sitemap.xml`, die Hülle für einen nicht
  vorgerenderten Crawler, `/lehrbuch` und die Schrägstrich-301, die 403 des
  Site-Gates — und für jeden Sprung zur API, wie er auch ausging
  (`log_format machine_read`, `access_log … if=$log_machine_read` auf
  http-Ebene, die Maps `$machine_*` in `app/nginx.conf`; `$machine_who`
  wiederholt `AI_AGENTS` Zeile für Zeile). Statische Dateien nie.

Ein HEAD-Vorabruf wird beantwortet, aber von keinem der beiden
geschrieben (anders als anyplot, wo er als GET zählt): `HeadAsGetMiddleware`
sitzt darum innen. Auch die eigenen Uptime-Checks (`infra/monitoring/`)
schreibt keiner: die API erkennt ihren am Pfad (`READY_PATH`), nginx seinen an
Pfad und User-Agent (`$own_uptime_check`). Geschrieben wird nur in Produktion
(`settings.is_production`); der Zähl-Teil ist ganz in `try/except`, ein
Fehler beim Urteil oder beim Schreiben ändert die Antwort nie.

**Die Zeile.** `log_type="machine_read"`, `schema`, `writer` (`api` ·
`nginx`), `service`, `revision`, `source` (`live` · `synthetic`),
`line_id`, `assistant`, `kind`, `verified_category`, `surface` (`page` ·
`shell` · `asset` · `og` · `machine_file` · `api` · `other`), `route`
(geschlossene Namen: die zehn Seiten, `statistik`, `lehrbuch`, die
öffentlichen API-Routen, die Maschinen-Dateien; ein Vorschaubild
`/og/{page}.png` heißt mit Fläche `og` wie die Seite, die es zeigt),
`host`, `method`, `status`, und nur
auf einer bedienten Antwort (2xx/304) die geschlossenen Ids `source_id`
(die Tafel) und `glyph_key`. **Nie** IP, User-Agent, Referer, Query,
Roh-Pfad, Rumpf, der Sprung-Beweis — und nie das angefragte Wort:
`/write/word` steht als Routenname da, der Text wird nicht einmal gelesen.
Die Zeile geht über einen eigenen, nicht propagierenden Logger nackt nach
stdout, damit Cloud Run sie als `jsonPayload` ablegt.

**Urteil und Herkunft** (`api/verdict.py`): `X-Verified-Bot-Category` von
der Kante (Transform-Rule, Cloudflares Kategorie oder `verified` aus dem
Free-Plan-Regelpaar; unbekannte Strings werden `other`). Auf `/seo-proxy/*`
glaubt die API nginx' Kopien (`X-Prerender-Bot-Category`,
`X-Prerender-Source`, `X-Forwarded-Host`) nur mit gültigem
`X-Prerender-Proof` = `SEO_HOP_SECRET`, zeitkonstant über
`secret_matches()`; ohne Beweis — auch bei leerem oder fehlendem
Geheimnis — ist der Abruf `synthetic`. Die Kante entfernt `X-Prerender-*`
auf `api.kurrentschrift.ink` nicht; der Beweis ist dort der einzige
Schutz. Ein `*.run.app`-Host ist `synthetic`, und abseits des Sprungs zählt
ein Abruf nur `live`, wenn er das `X-Origin-Secret` der Kante trägt — der
API-Host ist ein Domain-Mapping, mit falschem Host auch an Cloudflare vorbei
erreichbar. Jeder Sprung zählt genau einmal: nginx schreibt jeden Sprung,
den es macht (auch 504, 499, Wiederholung, Abweisung durch die Kante der
API), die API jeden bewiesenen, den sie beantwortet, unter nginx'
`$request_id` aus `X-Hop-Id` — die Basis-View behält nginx' Zeile mit dem
Status, den der Crawler bekam. Die API schreibt nicht im Event-Loop: eine
begrenzte Warteschlange (`LINE_QUEUE`, 10 000) und ein Schreib-Thread aus
dem Lifespan; volle Schlange oder kein Thread heißt Zeile verworfen und
gezählt, gemeldet nur vom Schreib-Thread (höchstens einmal je Minute).
Unter `--cpu-throttling` können eingereihte Zeilen sich bis zur nächsten
Anfrage verspäten, ein SIGKILL/OOM verliert sie; das Herunterfahren lässt
den Thread den Rest schreiben, wartet höchstens 2 s, zählt danach noch
Liegendes als verworfen (nie ein Schreibversuch auf dem Lifespan-Thread)
und schließt die DB in jedem Fall; die Zahl der liegengebliebenen Zeilen
loggt der Lifespan einmal, nach dem Schließen der DB.

**Wohin.** Senke `machine-reads` (Filter
`resource.type="cloud_run_revision" AND
resource.labels.service_name=("kurrentschrift-api" OR "kurrentschrift-app")
AND jsonPayload.log_type="machine_read"`) → Log-Bucket `machine-reads`
(`europe-west4`, 3650 Tage) → verknüpftes Dataset
`kurrentschrift.machine_reads_logs` → Views `kurrentschrift.machine_reads`
(`api/telemetry/views/01_reads.sql`, `02_daily.sql`; die Publikums-Faltung
`AUDIENCE_SQL` steht wortgleich in `api/machine_reads.py`). `_Default`
schließt dieselben Zeilen aus. Gelesen werden sie von den Statistik-Routen
(nächster Abschnitt).

**Blinde Flecken.** Kanten-Treffer aus dem Cache erreichen keinen
Schreiber: `/seo-proxy` antwortet darum `private, no-store` (Befund
2026-08-28: `cf-cache-status: HIT` und ein gezählter von zwanzig
Abrufen). Bei den Einzel-Assets bleiben die JSON-Reads und der Crop am
Edge gecacht (Tafel, Hero-Wort und Quiz hängen daran), ihre Zahl sind
also die Cache-MISSES; die SVG-Reads, die nur Assistenten anfragen,
antworten `private, max-age=300` und zählen jeden Abruf (`api/http.py`
`BROWSER_ONLY_CACHE`, Befund 2026-08-28: drei von vier
Assistenten-Abrufen waren Edge-HITs). Von Cloudflare abgewiesene Anfragen
sieht ebenfalls niemand. `/seo-proxy/*` ist von Gate und Rate-Limit
ausgenommen: ein direkter Aufrufer erzeugt dort ungedrosselt Zeilen
(`synthetic`, je rund 400 Bytes) — hingenommen, der Preis ist
Logging-Volumen.

### Statistik-Routen der API (seit 2026-12-20)

Die Lese-Hälfte zu Besuchen, Maschinenlese-Zeilen und geteilten Links
(Bauplan [`statistik-seite.md`](../proposals/statistik-seite.md) §7, PR 5
und PR 6; `api/routers/stats.py`). Drei öffentliche Routen, je eine
Kachel, die für sich lädt und scheitert, und eine für den Eigner ohne
eigene Oberfläche (§11 E4). Jede Antwort trägt `status`: `ok`,
`not_configured` (kein Plausible-Schlüssel, kein Dataset-Name bzw. keine
Datenbank) oder `unavailable` (der Dienst antwortet nicht oder weist ab,
Tabelle oder Dataset fehlen, keine Rechte). **Cache-Control:**
`STATS_CACHE` = `public, max-age=300, stale-while-revalidate=3600`
(`api/http.py`) nur auf `ok`, jeder andere Status `private, no-store` —
ein Ausfall landet nie für fünf Minuten an der Kante (anyplot stempelt nach
dem Pfad, egal welcher Status).

| Route | Quelle | Antwort |
|---|---|---|
| `GET /stats/visitors` | Plausible-Stats-API v2, Site `kurrentschrift.ink` | `status`, `days` (28), `timezone` (`Europe/Zurich` — die Tage der Plausible-Site, nicht UTC), `engaged_since`, `points[]` je Tag mit `visitors`, `visits`, `engaged` (`null` = nicht gezählt), `totals` (`engaged`, `visitors`, `counted_days` — nur über gezählte Tage), `generated_at` |
| `GET /stats/machine-readers` | BigQuery, `_AllLogs` von `<MACHINE_READS_DATASET>_logs` | `status`, `days` (28), `points[]` je UTC-Tag mit `for_person`, `index_training`, `search`, `unverified`, `totals` (dieselben vier), `generated_at` |
| `GET /stats/shared-links` | Postgres `link_shares` | `status`, `window_days` (28), `verified` (Hauptzahl), `unverified` (eigene Zeile, nie hineingerechnet), `days[]` je UTC-Tag mit beiden, `platforms[]` (`platform`, `verified`, `unverified`), `pages[]` (`page`, `route`, `verified`, `unverified`) — nur Einträge mit mindestens einem verifizierten Abruf, `generated_at` |
| `GET /stats/detail?days=7\|28` | beides, `require_admin` | `days`, `machine_readers` (Summen, `synthetic`, Anbieter-Matrix je Anbieter und Art mit allen Flächen, 404 und den fünf häufigsten `Fläche:Route`, Tageszeilen mit `seo`, `preview`, `other`), `shared_links` (öffentliche Zahlen, `other`, `other_verified`, `synthetic`, `rows[]` je Seite, Plattform und Herkunft) |

**Die Besuche** (`api/plausible_visitors.py`, Port von anyplots
`/insights/visitors`): zwei Abfragen zugleich über dasselbe ausdrückliche
Fenster `[heute−27, heute]` der Site-Zeitzone (Plausibles Vorgabe `28d`
endet gestern) — eindeutige Besucher und Besuche je Tag, und die
eindeutigen Besucher mit `stayed_10s` und `input=yes` (gefiltert nach dem
Event-Namen, nicht dem Ziel, das im Dashboard umbenannt werden kann).
`engaged` ist höchstens `visitors`; ein Tag ohne Zeile in einer Antwort,
die kam, zählt 0. Vor `ENGAGED_SINCE` (Vorgabe 2026-12-20, der erste volle
Tag des Events) und an jedem Tag, wenn die zweite Abfrage scheitert, ist
`engaged` `null` — „nicht gezählt", nicht 0 — und die Summen in `totals`
zählen nur Tage mit Wert, beide: die Zeile „alle Besucher" vergleicht so
nie einen gemessenen Teil mit einem ungemessenen Ganzen. Beide Summen
addieren TÄGLICHE eindeutige Besucher (wie anyplot). Ohne
`PLAUSIBLE_API_KEY` `not_configured`; scheitert die erste Abfrage, fehlt
die Zeitzonen-Datenbank oder weist Plausible ab, `unavailable` — gemerkt
45 s, jede Abweisung mit 4xx außer 408 (Schlüssel, Tarif, Site, Abfrage)
10 min, eine Ratenbremse (429) so lange `Retry-After` sagt (Sekunden oder
HTTP-Datum), mindestens 45 s, höchstens 1 h; scheitern beide Abfragen,
gilt die längere Wartezeit. Scheitert ab `ENGAGED_SINCE` nur die zweite
Abfrage, ist die Antwort **vermindert**: sie ersetzt nie eine gehaltene
gute Antwort (die Erneuerung gilt als gescheitert, die gute bleibt), wohl
aber eine gehaltene verminderte; sie geht `private, no-store` hinaus und
wird nach der Wartezeit ihres Fehlers erneut gefragt. Die Seite nimmt
„heute" aus `points[-1].date`, nicht aus der Uhr des Browsers. Der
Schlüssel steht nur im `Authorization`-Kopf, nie in einer Log-Zeile (der
Anfang einer Plausible-Antwort steht dort auf einer Zeile, in Anführung,
mit dem Schlüssel und jedem `Bearer …` geschwärzt); er gilt
kontoweit (liest auch anyplots Sites) und kommt darum nur als Secret über
`--update-secrets` in `api/cloudbuild.yaml` — das Secret muss vor dem
ersten Deploy existieren (Bauplan §9 S12). Site, Zeitzone und
`ENGAGED_SINCE` sind keine Geheimnisse und haben ihre Vorgaben in
`core/config.py` (`PLAUSIBLE_SITE_ID`, `PLAUSIBLE_TIMEZONE`,
`ENGAGED_SINCE` überschreiben sie).

**Was öffentlich zählt.** Maschinenleser: `live`, von Cloudflare
verifiziert, bedient (2xx/304), auf den Flächen `page`, `shell`, `asset`,
gefaltet nach `AUDIENCE_SQL` in drei Publika; `unverified` sind dieselben
Abrufe benannter Anbieter aus `AI_AGENTS` ohne Urteil. Ein Vorschaubild
(`og`) zählt hier nie — das ist eine Teilung. Geteilte Links: `live`-Abrufe
einer benannten Plattform; die verifizierten sind die Hauptzahl, die
unverifizierten stehen daneben (WhatsApp, Signal und iMessage holen vom
Telefon und sind nie verifiziert; ein gefälschter Abruf ist es auch nie).
Plattformen und Seiten erscheinen nur mit einem verifizierten Abruf und
sind nach ihm geordnet, ihr unverifizierter Teil steht daneben — so ändern
beliebig viele gefälschte Abrufe keine öffentliche Zahl außer den
unverifizierten. `other`, die Proben (`synthetic`), die Anbieter und
Einträge mit nur unverifizierten Abrufen stehen nur in `/stats/detail`.

**Dieselbe Regel wie die Views.** Die Abfragen lesen `_AllLogs` direkt
(die Basis-View dedupliziert über den ganzen Bucket, das beschneidet keine
Zeitbedingung): erst `timestamp` ab einem Tag vor dem Fenster
(`DEDUP_MARGIN`, damit beide Zeilen eines Sprungs über den Fensteranfang
dabei sind — eine unter `--cpu-throttling` eingereihte API-Zeile kann
Stunden später landen; eine begrenzte Näherung an die View, rund 4 % mehr
Scan), dann je `line_id` nginx' Zeile zuerst, dann die früheste — genau
die `QUALIFY`-Klausel von `api/telemetry/views/01_reads.sql`, die ein Test
aus der Datei liest —, erst danach der Schnitt aufs Fenster `@since` bis
ausschließlich `@until`, damit jedes Feld dieselben UTC-Tage deckt;
`SERVED` und die drei Flächen sind die von `02_daily.sql`, ebenso gepinnt.
Der BigQuery-Weg ist anyplots REST-Client (`jobs.query` über google-auths
`AuthorizedSession`, `decode_rows`), keine BigQuery-Bibliothek im Image;
jede Abfrage läuft in `europe-west4` mit `maximumBytesBilled` = 1 GiB
(gescannt werden Megabytes; darüber scheitert sie statt abzurechnen), eine
zweite Ergebnisseite wird als Fehler gemeldet statt still abgeschnitten;
jeder Thread hat seine eigene Session, keine Abfrage wartet auf eine
andere, und die zwei Hälften des Details laufen nebeneinander.
`MACHINE_READS_DATASET` setzt `api/cloudbuild.yaml` mit der Vorgabe
`kurrentschrift.machine_reads` bei jedem Deploy. Der Laufzeit-Account
braucht `roles/bigquery.jobUser` im Projekt und Leserechte auf
`kurrentschrift.machine_reads_logs` (Bauplan §9 S6, S8, beide seit
2026-12-19 erledigt); fehlten sie, antwortete die Kachel `unavailable`.

**Prozess-Cache** (`api/stats_cache.py`, Port von anyplots
`get_or_set_cache`): eine Kachel bleibt 1 h, danach geht die alte Antwort
sofort raus und EINE Erneuerung läuft im Hintergrund, nach 6 h verfällt
sie; das Detail bleibt 600 s. Je Schlüssel läuft höchstens eine Abfrage,
als eigene Aufgabe: ein kalter Abruf wartet höchstens 5 s (`WAIT_S`) und
antwortet dann `unavailable`, die Abfrage läuft weiter und legt ihre
Antwort für den nächsten ab; die Abfrage selbst endet spätestens nach 60 s
(`FACTORY_TIMEOUT_S`), eine hängende wird als Fehler gemerkt und
freigegeben. Vor `close_db()` nimmt `stats_cache.shutdown` keine Abfrage
mehr an und bricht die laufenden ab. Ein Fehler wird 45 s gemerkt
(`RETRY_AFTER_S`, negative Kurz-Speicherung), eine von BigQuery nicht
fertig gewordene Abfrage 5 min: so lange antwortet jeder Abruf
`unavailable`, ohne den Dienst erneut zu fragen. Der UTC-Tag steht an der
Antwort, nicht im Schlüssel: nach Mitternacht geht die gestrige Antwort
noch sofort hinaus, während eine Erneuerung im Hintergrund das neue
Fenster rechnet — nach dem Tageswechsel kann die Kachel also eine Weile
das Fenster von gestern zeigen; unter `--cpu-throttling` wird eine
Erneuerung womöglich erst mit einem späteren Abruf fertig (so gewollt,
begrenzt durch das Verfallen). Die Besuche-Kachel wechselt ihren Tag um
Mitternacht der Site-Zeitzone statt UTC. Im schlimmsten Fall (jede Erneuerung
scheitert) sind öffentliche Zahlen mit der Altphase der Kante rund sieben
Stunden alt, nie älter.

### Schrift-Auslieferung (seit 2026-08-27)

- Alle `@font-face`-Regeln stehen früh in `app/index.html`; die Dateien
  liegen selbst gehostet unter `app/public/fonts/` (16 wörtliche
  woff2-Kopien aus `@fontsource/{eb-garamond,playfair-display}` v5.3.0,
  Subsets latin + latin-ext, plus die beiden Show-Fonts GLKurrent/
  Suetterlin-TTF). Die `@fontsource`-Pakete sind devDependencies —
  Bezugsquelle und Update-Kanal, kein Laufzeitpfad; `npm run fonts:sync`
  kopiert nach einem `npm update` neu und prüft Byte-Identität
  (Lizenzbedingung: verbatim, nie re-subsetten — `app/THIRD_PARTY_NOTICES.md`).
- Zwei Above-the-fold-Schnitte sind per `<link rel="preload" as="font">`
  vorgeladen (Playfair 600 + Garamond 400, latin) — das einzige
  layoutunabhängige Startsignal, weil `#root` bis zum Entry-Chunk leer
  ist; `crossorigin` ist auch same-origin Pflicht. Die Zahl ist gemessen,
  nicht gesetzt: im Fast-3G-A/B kostete jeder weitere Preload den
  Entry-Chunk mehr, als er brachte.
- Die `/fonts/`-URLs sind UNGEHASHT: nginx cached sie 30 Tage (nicht
  `immutable`); wird je eine Datei wirklich getauscht, muss der DATEINAME
  mitversioniert werden und `index.html` mitziehen. Die gehashten
  `/assets/`-Bundles cachen `immutable`/1 Jahr (`app/nginx.conf`).

### CLS auf `/tafel`: gemessen, und nicht die Schrift (2026-09-03)

Der Website-Audit vom 2026-09-02 hat den Layout-Sprung auf `/tafel` der
nachgeladenen GLKurrent-Initiale zugeschrieben und daraus die offene
`font-display`-Frage abgeleitet. Die Nachmessung in **Produktion** widerlegt
das: der Sprung passiert, **nachdem** die Schrift geladen ist.

Aufbau — echtes Chrome über CDP (nicht headless; vom 2026-09-03 bis zum
2026-12-10 stand Cloudflare Bot Fight Mode vor der Zone, eine Challenge wäre
also möglich gewesen, die ausgelieferte Seite wurde je Lauf gegengeprüft), `ignoreCache`, Slow 4G +
4× CPU, je drei Läufe, gemessen mit einem `PerformanceObserver` auf
`layout-shift`:

| Ansicht | CLS | Ursache |
|---|---|---|
| Mobil 390×844 | 0,0948 · 0,0948 · 0,0979 | ein einziger Shift bei ~1,9–2,3 s |
| Desktop 1280×800 | 0,112 · 0,112 · 0,112 | derselbe Shift |

Ursachenanteil, aus den Shift-Quellen und einer Zeitreihe der Dokumenthöhe:

- **Tafelscans: 0.** Sie tragen seit #476 ihr `chart_size` als
  `aspect-ratio` (1633/1869 · 1614/1300 · 2190/1029) und reservieren ihren
  Platz, bevor ein Byte Bild da ist.
- **Geschriebene Initiale (GLKurrent): 0.** `document.fonts.check('40px
  GLKurrent')` ist in JEDEM Lauf schon `true`, bevor der Shift eintritt.
- **Später Aufbau der drei Schrift-Abschnitte: alles.** Bis ~1,4 s ist das
  Dokument 844 px hoch (Kopf + Einleitung), dann springt es in EINEM Schritt
  auf 3132 px (mobil) bzw. 4494 px (Desktop), sobald `/sources` beantwortet
  ist. Die Fußzeile, die bis dahin bei y≈649 im Sichtfeld stand, verlässt es —
  genau dieser eine Shift IST der CLS.

Folge für die offene Entscheidung: `font-display: optional` für die Initiale
würde diese Zahl **nicht** bewegen. Wer den CLS senken will, reserviert die
Höhe der drei Abschnitte (Skelett), solange die Quellen laden — das ist eine
Gestaltungsfrage (eine hohe leere Fläche statt einer kurzen Seite) und keine
Schriftfrage.

#### Das Skelett, gebaut und gegengemessen (2026-09-04)

Genau diese Reservierung steht jetzt: `TafelSkeleton` zeichnet vom ersten Bild
an den eigenen Seitenkopf und die drei Abschnitte in ihrer fertigen Höhe, statt
eine Bildschirmhöhe „lade Vorlage …" zu zeigen. Reserviert wird, was sich sonst
bewegt — die echten Schriftnamen und Feder-Zeilen (feste Texte, also von Anfang
an richtig), ein Kasten in Größe des Status-Chips, die Tafel im eigenen
Seitenverhältnis (`RESERVED_CHART_RATIO` in `useGrundtafeln.ts`, Spiegel von
`sources.chart_size`) und die Herkunftskarte. Die Ratios sind **nur
Reservierung**: `OriginalScan` nimmt sein `aspect-ratio` weiterhin aus der
Antwort, eine ausgetauschte Tafel kostet also einen kleinen Shift, nie ein
falsch geformtes Bild.

Gegengemessen mit demselben Aufbau wie oben (echtes Chrome über CDP, Slow 4G +
4× CPU, Cache aus, je drei Läufe). Beide Stände als lokaler `preview`-Build
gegen `https://api.kurrentschrift.ink` — die Zone hatte damals Bot Fight Mode, und der
Basis-Build reproduziert die Produktionszahl auf zwei Stellen genau (0,0969 vs.
0,0948–0,0979 mobil; 0,1125 vs. 0,112 Desktop), samt identischer Dokumenthöhe
3132/4494 px:

| Ansicht | vorher | nachher | Rest |
|---|---|---|---|
| Mobil 390×844 | 0,0969 · 0,0969 · 0,0969 | 0,0007 · 0,0007 · 0,0007 | Kopfzeilen-Fontswap |
| Desktop 1280×800 | 0,1125 · 0,1125 · 0,1125 | 0,0004 · 0,0004 · 0,0004 | derselbe |

Der Beitrag der Seite selbst ist damit 0: was übrig bleibt, ist der Schriftwechsel
in der Navigation des gemeinsamen Seitenkopfs (0,00073 mobil / 0,00033 Desktop) —
den hatte die alte Seite genauso, er gehört nicht `/tafel`.

Genauigkeit der Reservierung, gemessen als Höhe des reservierten gegen den
fertigen Abschnitt: Kurrent und Offenbacher 0–1 px, Sütterlin 39 px (mobil) bzw.
57 px (Desktop). Diese Differenz ist die Original/Geschrieben-Umschaltung, die es
nur auf der nachgeschriebenen Schrift gibt — welche das ist, weiß erst
`/sources`, und sie liegt auf beiden Ansichten unter der Falzkante, wo eine
Verschiebung nichts kostet. Der Schimmer läuft unter
`prefers-reduced-motion: reduce` gar nicht (`animation={false}`, geprüft: keine
`MuiSkeleton-wave`-Klasse, `animation: none`).

### Sicherheits-Header und Cache-Control (seit 2026-09-02)

Bis zum Audit vom 2026-09-02 lieferte `kurrentschrift.ink` **keinen einzigen**
der sechs üblichen Sicherheits-Header und auch kein `Cache-Control` auf der
SPA-Hülle aus; das Schwesterprojekt trug beides schon. Seither stehen sie in
`app/security-headers.conf` — eine eigene Datei, weil nginx `add_header`
**nicht über Ebenen hinweg vererbt**: Sobald ein `location`-Block einen eigenen
`add_header` setzt, fallen sämtliche geerbten weg. Die Datei wird darum im
Server-Block UND in jedem solchen `location` per `include` gezogen; wer irgendwo
einen `add_header` ergänzt, ergänzt die `include`-Zeile daneben.
`tests/test_csp_policy.py` hält genau das fest.

| Header | Wert | Warum |
|---|---|---|
| `Content-Security-Policy` | siehe unten | Erlaubt-Liste der tatsächlichen Quellen der Seite; **scharf seit 2026-09-05**, davor seit dem 2026-09-02 `-Report-Only` |
| `Strict-Transport-Security` | `max-age=15552000` | 180 Tage, **ohne** `includeSubDomains`, **ohne** `preload` (Autor-Entscheid 2026-09-02, wie anyplot) |
| `X-Content-Type-Options` | `nosniff` | |
| `X-Frame-Options` | `SAMEORIGIN` | die alte Hälfte von `frame-ancestors` |
| `Referrer-Policy` | `strict-origin` | seit 2026-12-19, vorher `strict-origin-when-cross-origin`: das schickte gleichherkünftigen Anfragen die volle Adresse samt `?text=` (Skript-Laden, `/pa/event` → plausible.io); dieselbe Regel als `<meta name="referrer">` in `app/index.html` |
| `Permissions-Policy` | Geo/Kamera/Mikro/Payment/USB/MIDI/Serial aus | alles Ungenannte behält seine Vorgabe — u. a. `clipboard-write`, das „Link kopieren" braucht. `bluetooth` steht bewusst NICHT drin: Chromium kennt das Token nicht und schreibt dafür „Unrecognized feature" in jede Besucher-Konsole (im Durchgang vom 2026-09-02 gesehen) |

**Die CSP nennt die gemessenen Quellen, nicht die vermuteten.** `script-src`
kommt **ohne** `'unsafe-inline'` aus: Die beiden Inline-Skripte in
`app/index.html` (Hero-Vorwärmer und Plausible-Stub) laufen über ein **Nonce
pro Antwort**, der Plausible-Loader `/js/script.js` und das Vite-Modul sind
`'self'`.

Bis 2026-09-04 standen dort zwei sha256-Hashes, und der Tausch hat einen
gemessenen Grund. Ein Hash gilt für die **Bytes** — und ein *drittes*
Inline-Skript kommt hinzu, das dieses Repository nicht schreibt: Cloudflares
JavaScript Detections spritzt es an der Kante in jede HTML-Antwort ein, mit
Ray-ID und Zeitstempel pro Antwort im Rumpf. Dafür kann es keinen Hash geben,
und eine reine Hash-Policy blockiert genau dieses eine Skript (im
Schwesterprojekt gemessen, anyplot #11213) — auf einer Free-Plan-Zone, auf der
JavaScript Detections bei aktivem Bot Fight Mode nicht einmal abschaltbar ist.
Heute spritzt die Kante hier nichts mehr ein: Bot Fight Mode ist seit dem
2026-12-10 aus, JavaScript Detections seit dem 2026-12-19 per API
(`infra/cloudflare/README.md`, Abschnitt „Bot Fight Mode and JavaScript
Detections"). Das Nonce bleibt trotzdem: es kostet nichts und hält, falls
eine der beiden Einstellungen je wieder angeht.

Das Nonce ist Cloudflares eigene Empfehlung: Die Kante liest den
**Response-Header** und stempelt ihr eingespritztes Skript damit — am
2026-09-04 auf anyplot.ai live nachgemessen, inklusive der beiden Skripte, die
Cloudflare in seinem versteckten iframe erzeugt. Erzeugt wird es von nginx als
`$request_id` (16 Zufallsbytes, 32 Hex-Ziffern); `sub_filter` stempelt
dieselbe Variable auf jedes `<script`-Tag der Shell, und
`tests/test_csp_policy.py` lässt die beiden Hälften nicht auseinanderlaufen.
Ein Nebeneffekt, der in `app/nginx.conf` steht: `sub_filter` löscht
`Last-Modified` und `ETag`, deshalb bringt das frühere `no-cache` auf der Shell
kein 304 mehr und der Header heißt jetzt `no-store` — gleiche Bytes, aber die
Zusage, dass kein genonctes Dokument im Cache liegt.

`style-src` behält `'unsafe-inline'`, und zwar nicht mehr mangels Nonce —
nginx kann eines erzeugen, siehe oben —, sondern weil die Theme-Tokens auf
inline-`style`-**Attributen** reiten, die ein Nonce grundsätzlich nicht deckt,
und weil Emotion (MUI) sein Stylesheet zur Laufzeit weiterschreibt.

**Report-Only ab dem 2026-09-02, scharf seit dem 2026-09-05** (Autor-Entscheid).
Die Policy ging zuerst als `Content-Security-Policy-Report-Only` live und
blockierte damit nichts, sondern meldete nur — ein Fehler in ihr macht die
Werkbank unbenutzbar, und die Werkbank ist genau die Fläche, die kein
automatischer Durchgang öffnen kann. Diese Zeit — davon rund 30 Stunden auf dem
Nonce-Pfad, also seit dem Merge von #532 am 2026-09-04 um 15:23Z — hat **keine
einzige Meldung aus dem Code der Seite** erzeugt: Angekommen sind nur die absichtliche
Sonde vom 2026-09-04T15:29Z (`CSP_PROBE_2026_09_04`) und, einmal, am
2026-09-05T12:58Z zwei Meldungen eines einzelnen Clients, dessen
eingespritztes Cloudflare-JavaScript-Detections-Skript
(`window.__CF$cv$params…`, Quellzeile 61 von `/`, samt dessen verstecktem
iframe) kein Nonce trug. Jeder Abruf seither — mit Chrome-UA wie mit `curl` —
zeigt alle fünf Skript-Tags inklusive Cloudflares mit dem Nonce des Headers;
und scharf führt so ein Client schlicht Cloudflares Bot-Skript nicht aus, die
Seite selbst bleibt unberührt. Was ein Melde-Kanal nicht sehen kann, wurde
stattdessen im Code nachgelesen: keine Worker, kein WebAssembly, kein `eval`
und kein `new Function`, und `createObjectURL` nur für Downloads und Bilder —
was `blob:` in `img-src` ohnehin erlaubt. anyplot.ai fährt dieselbe Policy seit
dem 2026-09-04 scharf, ohne eine eigene Meldung. Der Entscheid, fünf Tage vor
dem ursprünglich geplanten Termin scharf zu schalten, steht damit auf gemessener
Stille plus gelesenem Code, nicht auf Zuversicht.
Gemeldet wird an `POST /csp-report` auf dem API-Host (`api/routers/csp.py`):
zählt und loggt, schreibt nichts, kennt beide Wire-Formate (`report-uri` schickt
ein Objekt, die Reporting-API ein Array mit camelCase-Feldern) und ist die
einzige öffentliche Schreiboperation dieser API — als solche in
`tests/test_api_public_surface.py::PUBLIC_WRITES` benannt und begründet. Vom
Rate-Limiter ist sie **nicht** ausgenommen (der weite Eimer ist genau das Netz,
das eine offene POST-Route braucht), vom Origin-Gate ebenfalls nicht: Reports
laufen wie jeder Browser-Aufruf über den Edge, der den Header stempelt.

**Gemeldet wird ausschließlich per `report-uri` — gemessen, nicht vermutet.**
Die naheliegende Fassung deklariert beide Kanäle, `report-uri` für Firefox und
Safari, `report-to` samt `Reporting-Endpoints` für Chromium. Im Browser-Durchgang
vom 2026-09-02 kostete genau das jede Chromium-Meldung: Mit `report-to` in der
Policy ignoriert Chromium `report-uri` (so ist es spezifiziert) und lieferte
dann **gar nichts** — in 200 Sekunden erreichte keine Anfrage den Endpunkt.
Ohne `report-to` kam dieselbe Verletzung in unter einer Sekunde an. Ein Kanal,
der den funktionierenden stilllegt, ohne ihn zu ersetzen, ist schlechter als
keiner; `report-to` kommt zurück, sobald eine Meldung nachweislich über HTTPS
darüber ankommt. Der Endpunkt versteht das Reporting-API-Format trotzdem
schon — dann ändert sich nur der Header.

**Kommt nichts an, ist zuerst der Kanal zu prüfen** — Stille ist zweideutig:
Sie kann heißen, dass niemand die Policy verletzt, oder dass niemand den
Endpunkt erreicht. Die Sonde geht den Weg eines echten Reports:

```bash
curl -sS -o /dev/null -w '%{http_code}\n' -X POST \
  -H 'Content-Type: application/csp-report' \
  --data '{"csp-report":{"document-uri":"https://kurrentschrift.ink/","effective-directive":"probe","blocked-uri":"probe"}}' \
  https://api.kurrentschrift.ink/csp-report      # erwartet: 204
```

`403` heißt: Die Cloudflare-Transform-Rule stempelt `X-Origin-Secret` nicht auf
POST-Anfragen (§5). Die Meldungen selbst stehen als `WARNING` im Log der API,
eine Zeile je *verschiedener* Verletzung und danach eine je hundertster
Wiederholung — eine Verletzung, die zehntausendmal feuert, ist ein anderer
Befund als eine, die zweimal feuert, und der mitlaufende Zähler ist die Stelle,
an der man das sieht. Jeder geloggte Wert wird entschärft: Die Felder kommen
aus einer anonymen POST-Anfrage, ein Zeilenumbruch darin würde sonst weitere
Log-Einträge erfinden.

`report-uri` steht auch in der scharfen Policy — eine tatsächlich blockierte
Quelle will man erst recht erfahren. Auseinanderhalten lassen sich die beiden
Modi am Feld `disposition`, das jede Log-Zeile mitführt: `report`, solange eine
Policy nur zusah, `enforce`, sobald sie handelt.

**Zurückrollen ist dieselbe eine Zeile:** In `app/security-headers.conf` den
Header-Namen wieder zu `Content-Security-Policy-Report-Only` ändern und
deployen — oder, schneller als ein Build, den Verkehr auf die vorige Revision
zurücklegen:

```bash
gcloud run services update-traffic kurrentschrift-app \
  --region=europe-west4 --project=kurrentschrift \
  --to-revisions=<vorige>=100
```

**`Cache-Control` auf der Hülle.** `location = /index.html` setzt `no-store`
(seit 2026-09-04; davor `no-cache`). Ohne Header trug die Antwort nur
`Last-Modified`, der Browser cachte die Hülle heuristisch mit ~10 % ihres
Alters und verlangte nach einem Deploy `/assets/`-Hashes, die es nicht mehr
gibt: weiße Seite. Das war der ursprüngliche Anlass.

`no-cache` war danach die bewusst *engere* Wahl gegenüber anyplots `no-store`:
„vor Gebrauch nachfragen", die Kopie bleibt liegen, der gemessene Weg endet in
einem 304 mit null Bytes. Diese Ersparnis gibt es seit dem Nonce nicht mehr —
`sub_filter` schreibt die Hülle pro Antwort um und nginx löscht dabei
`Last-Modified` und `ETag`, sonst könnte ein 304 einen frischen Header über
einen gespeicherten Rumpf mit altem `nonce="…"` legen. Gegengemessen an genau
dieser Konfiguration: kein `Last-Modified` im Kopf, und ein bedingter GET
antwortet 200 mit vollen 17 287 Bytes statt 304. `no-cache` hieß damit „behalte
eine Kopie, die du nie revalidieren kannst, und lade sie trotzdem jedes Mal neu"
— gleiche Bytes wie `no-store`, ohne dessen Zusage. Das ist **nicht** der
Schwesterdatei-Abgleich, vor dem der Kommentar dort gewarnt hat; die Zahlen
stehen als Kommentar daneben.

**Der API-Host hat seine eigenen drei.** `api.kurrentschrift.ink` ist ein
zweiter öffentlicher Host mit eigenen Antworten; `api/security_headers.py`
hängt `nosniff`, `Referrer-Policy` und HSTS an jede von ihnen — auch an die 403
des Origin-Gates, die 429 des Limiters und die 413 der Body-Grenze, denn die
Middleware sitzt außerhalb aller drei. **HSTS muss hier wiederholt werden, gerade WEIL der Apex bewusst ohne
`includeSubDomains` fährt:** Der Header gilt im Browser für den Hostnamen der
Antwort, die ihn trug — der Apex sagt über diesen Host nichts aus, auch nicht
als Geschwister, und dass Cloudflare für beide Namen TLS terminiert, ändert
daran nichts (Copilot-Review, PR #497). `app/nginx.conf` blendet die drei am
Crawler-Proxy per `proxy_hide_header` aus, weil die Seite sie dort selbst setzt.
Eine Antwort erreicht die Middleware nie: Starlette baut
`ServerErrorMiddleware` AUSSERHALB jeder User-Middleware, die 500 einer
unbehandelten Ausnahme ist also schon auf der Leitung. Dafür registriert
`api/main.py` einen `Exception`-Handler — genau die Antwort, die jene
Middleware sendet — und stempelt die Header dort.
Keine CSP dort: `/docs` und `/redoc` laden Swagger UI bzw. ReDoc von
`cdn.jsdelivr.net` und führen Inline-Skripte aus; eine Policy, die streng genug
wäre, um etwas zu taugen, würde die eigene API-Dokumentation zerlegen.

**Keine gemeldete URL wird ganz geloggt.** `/federprobe?text=…` und
`/lesen/vergleichen?text=…` tragen, was der BESUCHER getippt hat — sie sind
zum Teilen gemacht —, und ein Report zitiert `document-uri` wörtlich. Query und
Fragment werden abgeschnitten, bevor irgendetwas geloggt oder gemerkt wird
(`api/routers/csp.py::_path_only`); eine Sicherheitsmaßnahme soll nicht
nebenbei mitschreiben, was Fremde schreiben.

### Reverse-Proxy / Routing

- `/api/*` → der Cloudflare-Worker `kurrentschrift-api-proxy` leitet auf
  `api.kurrentschrift.ink` (FastAPI) um; nginx im App-Container kennt
  kein `/api` (siehe Kopfkommentar `app/nginx.conf`). Weil ein
  Worker-Subrequest die Transform-Rules der eigenen Zone NICHT durchläuft,
  stempelt dieser Worker das Origin-Geheimnis aus §5 selbst — Quelltext und
  Einstellungen: [`infra/cloudflare/`](../../infra/cloudflare/README.md). nginx
  muss nichts mitschicken: sein einziger Ausgang (`@seo_proxy`) geht über
  `api.kurrentschrift.ink` und damit durch den Edge, wo die Regel greift.
- `/admin/*` → React-SPA (Auth-Gate am Edge via Cloudflare Access, §5).
- alles andere → React-SPA mit Fallback `index.html` (nginx).

---

## 7. Komponenten-Map

### Existierend (im jetzigen `/app/`)

Struktur seit dem Restructure (2026-06): `routes/` (Pfad-Konstanten +
lazy Public/Admin-Sections) · `pages/` (dünne Route-Mounts) · `sections/`
(Feature-Views mit Logik) · `components/` (wiederverwendbar) ·
`layouts/admin/` · `theme/` (Farbwahrheit in `styles/paper.ts`) ·
`lib/api/` (Fetch-Client mit Frist pro Versuch, Retry für Reads bei
Kaltstart und 429 — die Regeln in
[`write-api.md` „Ratenbegrenzung“](write-api.md#ratenbegrenzung--zwei-buckets-eng-vor-weit) — und
typisiertem `ApiError`, Wire-Typen handsynchron zu `api/schemas.py`) · `domain/glyphs.ts`
(Alphabet-Registry + Lock/Split-Helfer) · `context/AdminContext.tsx` ·
`locales/de/` (alle deutschen UI-Strings als Pre-i18n-Namespaces) ·
`hooks/`.

- `routes/index.tsx` — Router-Assembly (Suspense-Fallback, errorElement);
  `routes/paths.ts` ist die einzige Quelle der URLs.
- **Die Fehlerflächen des Routers** (seit 2026-12-10). `routes/RouteError.tsx`
  ist das `errorElement` der Wurzelroute und steht im öffentlichen Rahmen
  (`PublicLayout`: Kopfleiste, ein `<main>`, Fußzeile mit Impressum) mit
  `PageHeader`-H1, Neuladen-Knopf und einem Weg zur Startseite, wie die 404 —
  vorher ein nacktes Blatt mit h5, einem Satz für jeden Fall und der englischen
  Rohmeldung darunter. Zwei Texte: **veralteter Chunk** (ein Deploy hat die
  Dateien ersetzt, die ein offener Tab noch anfragt — Neuladen hilft) und
  **unerwarteter Fehler** (ein Fehler im Code, den Neuladen selten heilt). Die
  Rohmeldung steht nur in der Konsole, wo React und React Router jeden
  gefangenen Fehler ohnehin protokollieren; wirft der Rahmen selbst, fällt die
  Seite auf dieselbe Meldung auf nacktem Papier zurück, statt den Tab zu
  leeren. Die Werkbank trägt eine eigene Fehlerfläche, `routes/AdminRouteError.tsx`,
  als `errorElement` einer pfadlosen Route zwischen `AdminLayout` und den
  Ansichten (`routes/sections/admin.tsx`): eine scheiternde Ansicht lässt
  Kopfleiste, Scope-Leiste und die geladenen Daten der Provider stehen. Beide
  liegen unter `routes/`, weil die Routentabelle im Entry-Chunk ausgeliefert
  wird — dort darf der Admin-Katalog nicht hin.
- **Das automatische Neuladen nach einem veralteten Chunk**
  (`routes/staleChunk.ts`): einmal je ADRESSE, nicht einmal je Tab-Sitzung.
  `sessionStorage` merkt sich den Pfad, für den neu geladen wurde; scheitert
  das neu geladene Dokument an derselben Adresse wieder, kommt statt einer
  Schleife die Seite mit dem Neuladen-Knopf, an jeder anderen Adresse gibt
  es ein eigenes Neuladen. Sobald eine Route an einer anderen Adresse
  gerendert hat, ist die Episode vorbei (`routes/ReleaseReloadGuard.tsx`,
  innerhalb des Suspense-Rands und innerhalb des Elements, das eine
  Fehlerfläche ersetzt — eine gescheiterte Ansicht gibt nie frei). Öffentlich
  sitzt diese Freigabe in `RootBoundary`; die Werkbank fängt tiefer, lässt
  `RootBoundary` also stehen, und gibt deshalb aus ihrer eigenen pfadlosen
  Schicht frei (`handle: RELEASE_OWNER_HANDLE`, vor dem die Wurzel-Freigabe
  zurücktritt). Die eigene Adresse gibt der Erfolgsweg bewusst nie frei:
  das `AdminLayout` committet seinen Boot-Schirm, bevor es den Chunk der
  Ansicht anfragt — eine Freigabe dort ließe jedes Dokument einer Schleife
  wieder neu laden. Ohne `sessionStorage`, oder wenn der Eintrag nicht
  haftet, gibt es kein automatisches Neuladen (fail closed). Bis
  2026-12-10 war das eine Neuladen nach dem ersten Mal für die ganze
  Tab-Sitzung verbraucht.
- `sections/landing/` — `LandingView` + `HeroWritten` (das Markenwort
  engine-first von `WrittenWord` geschrieben, seit 2026-08-27; der
  GLKurrent-Clip-Path-Wisch ist nur noch der Fallback bei echtem Fehler) +
  `Reveal` (Scroll-Reveal; ohne IntersectionObserver und im Druck sofort
  sichtbar).
- `sections/schriftkunde/` — der `/schriftkunde`-Überblick (Grundbegriffe,
  drei Ausgangsschriften mit Specimen, drei Federn, Tinte & Papier,
  Buchstaben-Besonderheiten, Zahlen & Zeichen, Chronologie). Die drei
  Ausgangsschriften stehen bewusst in DREI verschiedenen
  Specimen-Techniken da: Kurrent in der GLKurrent-Schauschrift-Font,
  Sütterlin LIVE von der Engine geschrieben, Offenbacher als
  PD-Specimen unter Nennung seiner Quelle. Seit 2026-08-29 trägt jeder
  Abschnitt eine stabile Sprungmarke (`sections.ts`: `#grundbegriffe`,
  `#buchstaben`, `#entziffern` …, die drei Schrift-Karten `#kurrent` /
  `#suetterlin` / `#offenbacher` — dieselben Ziele, auf die das
  Kennwerte-JSON-LD des Prerenders zeigt) und unter dem Seitenkopf steht
  die Sprungliste „Auf dieser Seite“; die Buchstaben-Besonderheiten
  schreiben die Buchstaben, von denen die Zeile spricht (ſ · s · f, u · n,
  e · n · ä, ſ · z · ß), als `WrittenGlyph`-Streifen live daneben —
  markiertes Specimen auf eigener Fläche mit Antiqua-Beschriftung
  (design-system.md §9), nachgeladen erst in Sichtweite, ausgeblendet
  statt Fehlerkasten, wenn die Engine nicht erreichbar ist. Der Prerender
  setzt dieselben Ids auf seine `<h2>`, dieselbe Liste als `<nav>` und
  nennt die Schriftproben je Zeile nur beim Antiqua-Namen.
- `sections/vergleichen/` — `VergleichenView`, die Lesart-Seite
  (`/lesen/vergleichen`, Website-Audit 2026-08-29, 4/8): die getippte
  Vermutung als `WrittenWord`, darunter die Lesarten aus `lib/lesarten.ts`
  (je Karte genau EIN Buchstabe gegen seinen dokumentierten Verwechsler
  getauscht — n/u, e/n, n/m, i/j, t/l, f/h, ſ/f für ein nicht-finales s,
  Umlaut ↔ Grundbuchstabe, die Versalien-Cluster L/K/R, N/M, B/V —,
  höchstens acht, Klick übernimmt die Lesart), darunter die klassischen
  Verwechsler-Paare als `SpecimenStrip` mit dem unterscheidenden Merkmal.
  Kein HTR: die Person liest, die Engine liefert die Kandidaten
  (Vision Ziel 5, didaktische Hälfte).
- `components/SpecimenStrip/` — Buchstaben „wie geschrieben" als
  markiertes Specimen auf eigener Fläche (design-system.md §9), Antiqua-
  Beschriftung, Klick schreibt neu; die Seite holt die Payloads aller
  Streifen in EINEM Batch (`useSpecimenPayloads`), jeder Streifen montiert
  seine Zellen erst in Sichtweite und zieht sich zurück, wenn nichts
  schreibbar ist. Genutzt von der Schriftkunde (Buchstaben-Besonderheiten)
  und der Lesart-Seite.
- `sections/hub/` — `HubView` (die `/lesen`- und `/schreiben`-Bereichs-Hubs).
- `sections/worksheet/` — `WorksheetView` + `ConfigPanel` + `PreviewSvg`
  (Lineatur-Konfigurator, `/schreiben/uebungsblatt`) + `useWorksheetText`
  (Browser-Hälfte des Übungstexts: eine Komposition je Zeile über den
  geteilten Render-Cache, entprellt, nach Text gemerkt; das Platzieren
  auf die Zeilen ist die reine `lib/uebungstext.ts`).
- `sections/scribe/` — der `/federprobe`-Live-Schreiber (Text →
  serverseitig komponiertes Wort, `WrittenWord`).
- `sections/tafel/` — die `/tafel`-Schreibtafel (Vorlage-Zeilen „wie
  geschrieben") + `useLesetafelPdf` (Browser-Hälfte der druckbaren
  Lesetafel: Render-Payloads im Batch, Originaltafeln per Canvas → JPEG,
  Download). `lib/pdf.ts` ist seit 2026-08-29 ein kleiner
  Dokument-Builder (`PdfDocument` + `ContentStream`: Linien, gefüllte
  Ringe even-odd, Helvetica-Text, JPEG-XObjects; Latin-1-Body, damit die
  xref-Offsets Stringlängen bleiben), auf dem `lineaturePdf` (Übungsblatt)
  und `lib/lesetafel.ts` (Lesetafel: Zeilen-Reflow mit proportionalen
  Breiten wie `WrittenSheet`, Lineatur je Zeile, Seitenumbruch) sitzen —
  clientseitig, weil alle Blätter reine Vektor-/Bild-Inhalte sind — seit
  2026-08-30 auch das inhaltsbewusste Übungsblatt (`lib/uebungstext.ts`,
  `ContentStream.polyline` für die Übergänge); der WeasyPrint-Pfad
  (architektur.md §15) ist damit für das Einzelblatt nicht mehr nötig.
- `sections/quiz/` — `QuizView` + `useQuizEngine` (gesamte Quiz-Logik ohne
  JSX) + Setup/Play/Results-Panels + `QuestionVisual` + `lesefallen.ts`
  (die Regel-Erklärung nach einem Fehlgriff: gezeigte Form gegen geratenen
  Buchstaben, Katalog aus `orthographie-regeln.md`; Sätze in
  `locales/de/quiz.ts` unter `play.rules`).
- `sections/impressum/` — Impressum/Datenschutz/Quellen als Dokumentspalte.
- `sections/admin/chart/` — `ChartView` (Pointer-Routing) + `useChartViewport`
  (Zoom/Pan/Pinch) + `useBboxEditing` (Bbox-Commits, Lock) +
  `BboxOverlay`/`ChartToolbar` + pure `bboxGeometry`.
- `sections/admin/setup-wizard/` — `SetupWizard` (Dialog-Shell) + `useWizard`
  (State + Server-Mutationen) + `useCropView` (Crop-Viewport) + `WizardCanvas`
  + `steps/{Mask,Lineatur,Slant,Trace,Overview}Step`. Einzige Autoren-Fläche.
- `sections/admin/diagnostics/` — `DiagnosticDialog` (3-Spalten + M4-Fit;
  unter `md` Vollbild wie der Wizard), `DiagnosticView`/`FitView`. Ihre
  Spaltenbreite kommt aus `useColumnWidth`, das den CONTAINER misst
  (ResizeObserver) und nicht das Fenster — die Fensterbreite kennt die
  Ränder des Dialogs nicht und ließ das Modal bei 390 px quer scrollen.
- `sections/admin/own-words/` — die Seite „Wörter" (`/admin`): alle selbst
  geschriebenen Wörter einer Hand als Bilder, in Schreibreihenfolge je
  Bogen oder mit allen Kopien eines Wortes beieinander, darunter je ein
  Zeichen für Weg und Buchstaben (fehlt noch · Vorschlag der
  Maschine · von Hand). `ownWords.ts` (rein) macht aus Bestand und
  Pfad-Kästen die Liste, ihre Filter und die zwei Gruppierungen,
  `useFassungMedia` lädt Bild und Weg erst, wenn eine Kachel in Sicht
  kommt, und je Streifen einmal. `OwnWordDialog` zeigt ein Wort groß
  (Tinte, Weg oder Reihenfolge), nennt die anderen Kopien und reicht in
  den Streifen-Editor und den Korb weiter. `OwnWordGrid` ist die Bilderwand
  als eigenes `memo`: Öffnen und Blättern stehen in der Adresse und dürfen
  nicht Hunderte Kacheln neu zeichnen. Nennt ein Link eine Hand (`h=`),
  stellt die Seite erst auf sie um, denn jede Hand hat einen Streifen dieser
  Nummer. Wörter, deren Blindtest noch
  aussteht, stehen ohne Weg und alle gleich da (`eigenhand/heldStrips.ts`).
- `sections/admin/shell/` — die Werkbank-Hülle, die alle Seiten
  teilen: `AdminHeader` (die drei Einträge Wörter · Bögen · Vorlage und der
  Korb-Einstieg; welcher Eintrag gilt, entscheidet allein `adminArea.ts`;
  Vorlage, Hand und die offene Korb-Zahl stehen darunter in der
  `ScopeBar`), `HandScope` (die Hand-Auswahl von „Wörter" und „Bögen"),
  `StartView` (`/admin/vorlage`, die Vorlagen-Auswahl; ihre Zeile mit den
  drei Ansichten setzt `layouts/admin/VorlageLayout.tsx`), `LetterPicker`
  (Buchstaben-Grid aus `domain/glyphs.ts` — als Popover statt als
  Dauer-Sidebar), `WorkbenchData` (die EINE geteilte Datenschicht:
  Vorkommen je Quelle + die admin-gesicherten Statistik-Schichten je Hand,
  über dem Outlet montiert, geladen beim ersten Besuch unter „Vorlage"),
  `KorbContext` (⚑ von überall, Korb als
  Drawer) + `KorbPanel`/`MarkDialog`, `LensStats` (H1/H2-Blöcke),
  `AggregateSketch` (die aus `LensStats` herausgelöste
  H1-Aggregat-Zeichnung hinter einem `height`-Prop — die Miniatur im Raster
  ist damit buchstäblich DIESELBE Zeichnung wie die in der Linse) über der
  puren `sketchGeometry.ts` (`isPoint` · `boundsOf` · `pathOf` ·
  `letterSketchAnchors` · `occurrenceChainsOf` · `SKETCH_FRAME`),
  `OccurrenceThumb`, `Panel`/`ViewHeader` (die geteilten Layout-Bausteine)
  und die puren, getesteten `focus.ts` (Subjekt ⇄ URL) + `model.ts`.
- **Registrierungs-Regel für jede „gemessen gegen komponiert"-Zeichnung der
  Werkbank:** SOWOHL die gespeicherte Bahn ALS AUCH die Engine-Tinte reiten
  auf der eigenen gemessenen Registrierung der Zeile
  (`measurements.registration_px` + `xh_px`), und zwar über die geteilten,
  unit-getesteten `shell/model.ts::traceFrameOf`/`traceMatrix` — Bahn und
  Komposition liegen im identischen Rahmen (Grundlinie = 0, 1 Einheit =
  x-Höhe), es wird also nichts nach Augenmaß ausgerichtet. Die Komposition
  stattdessen an die LINKE CROP-KANTE zu heften setzte sie über die 63
  Sütterlin-Wortzeilen im Median 8,9 px (~0,3 xh) links neben die Tinte und
  ließ damit jede Komposition schlechter aussehen, als sie ist (gemessene
  Registrierung: Median 1,1 px; was an der rechten Kante bleibt, ist der
  echte Breitenunterschied). Die Links-Kanten-Heftung überlebt NUR dort, wo
  es keine nachgefahrene Zeile gibt.
- **Zuschnitt-Regel von `OccurrenceThumb`:** Das gespeicherte
  Vorkommens-Kästchen stammt aus dem M4-Fit und umschließt die
  CENTERLINE — die Tinte läuft also darüber hinaus. Die Luft um den
  Ausschnitt ist deshalb proportional, `max(7, 0.18·√(w·h))` Crop-Pixel
  (der Anteil wird auf dem GEOMETRISCHEN MITTEL genommen, nicht auf der
  langen Seite, weil die gespeicherten Kästchen in beiden Richtungen
  extrem ausfallen), und `THUMB_H` ist 80 statt 64. Ein fester Rand von
  4 px schnitt in den Buchstaben hinein.
- `sections/admin/letters/` — `LetterView` (`/admin/buchstaben`): Übersicht
  über `LetterOverview`, das die Werkzeugleiste, den Score-Read und „Neu
  laden" hält und darunter entweder die **Arbeitsliste** (`LetterList`,
  Vorgabe) oder die **Galerie** (`compare/GlyphComparison`) zeigt. Die Zeile
  der Liste trägt Glyph, Schlüssel, Score, Abzüge und Chips, aber kein Bild;
  aufgeklappt mountet sie dieselbe `compare/CompareCard` wie die Galerie
  (`unmountOnExit`, also lädt eine geschlossene Zeile nichts). Welche Zeilen
  überhaupt auf dem Schirm sind, entscheidet EINE Stelle — Filter, Sortierung
  und Seite aus der URL über `shell/listState.ts` und `letters/letterRows.ts`
  —, damit Liste und Galerie nie verschiedene Antworten geben. Die Karte
  selbst zeigt unverändert jeden autorierten Buchstaben mit
  VIER Flächen: Original (der Chart-Crop) · Tafel-Form (Variante 0, „wie
  geschrieben") · Laufform (Variante 100) · „Median & Vorkommen" (die
  H1-Aggregat-Skizze: Anker-Median, die Vorkommensketten dünn dahinter,
  MAD-Kreise, die aktuell gerenderte Laufform gestrichelt). Jede Fläche
  trägt einen EHRLICHEN Leerzustand statt einer stillen Lücke („noch keine
  Laufform"; bei der Skizze ein Hinweis, der lädt / keine Hand / kein
  Admin-Read / wirklich kein Aggregat unterscheidet). Die Flächen sind
  `flex: 1 1 150px`, brechen auf dem Telefon also zu 2×2; der
  Überlagerungs-Modus klappt weiterhin die ersten beiden zur
  Rot-Silhouetten-Überlagerung zusammen. Jede Kachel zeigt ihre
  Kennzahlen — Vorkommenszahl, mittleres Fit-Residuum über die
  gespeicherten Vorkommen, den gespeicherten Bildraum-Score und dessen
  Abzüge je Kategorie — und öffnet ihren Buchstaben; sortiert wird über
  die URL-Achse `sort` (Alphabet · Schlechteste zuerst). **Das Kostenbudget
  dieser Übersicht ist eine stehende Auflage, kein Zufall:** die
  Render-Payloads der GANZEN angezeigten Seite (seit dem Pager vom
  2026-09-19; davor des ganzen Alphabets) kommen aus ZWEI Batch-Requests
  (Variante 0 und Variante 100 über `/write/glyphs`), die Statistik aus
  der geteilten Werkbank-Datenschicht (gar kein Request), die Scores aus
  dem EINEN admin-gesicherten Batch-Read der Qualität — und das teure
  `/diagnostic` je Glyph, das das Raster früher einmal pro Karte feuerte,
  wird NUR noch für den Überlagerungs-Modus geholt, der seine
  Umriss-Geometrie braucht. Im Detail Tafel-Ausschnitt, Tafel-Form
  neben Laufform, Vorkommen, H1-Statistik, Absprünge — plus
  `LaufformApplyDialog`, die EINE rendernde Aktion des Admins
  (`POST …/aggregates/apply-laufform`): Warnung, Vorschau je Buchstabe
  (Vorkommen · Abstand · „neu"), Bestätigung, danach der Bericht. Zwei
  zuschaltbare Linsen, beide zu, beide `unmountOnExit`: `LandmarkPanel`/
  `LandmarkOverlay` auf der geschriebenen Form (Werkbank §8) und
  `PenaltyPanel`/`PenaltyOverlay` — die **Abzugs-Linse** — über dem
  Tafel-Ausschnitt in dessen eigenen Pixeln (Werkbank §9); ihre reinen
  Entscheidungen (Markenform je Kategorie, Legenden-Chips, „gespeichert"-
  Zeile, Pin-Stellung) stehen in `letters/penaltyLens.ts`, die Farben in
  `styles/paper.ts` `penalty`.
- `sections/admin/joins/` — `JoinView` (`/admin/uebergaenge`): Matrix +
  Freitext-Kombination, komponierte Verbindung, H2-Statistik, Vorkommen,
  Paar-Editor. Die Matrix (`pairs/PairMatrix`) ist die **Arbeitsliste** der
  Ansicht: sie hält den Ankerbuchstaben (`l=`), die Werkzeugleiste und den
  Override-Read, das Zeilenmodell `pairs/pairRows.ts` sagt je Zelle, was sie
  weiß, und `pairs/PairCells.tsx` zeichnet sie — in der Vorgabe als ZÄHLER
  IN WORTEN ohne Komposition, in der Galerie zusätzlich komponiert. Unter
  einem fokussierten Übergang steht dieselbe Matrix `embedded`: eigener
  Anker, komponierte Zellen, nichts davon in der URL — sie ist ein
  Unterblock des Details und nicht die Fläche, die die URL beschreibt.
- `sections/admin/words/` — `WordView` (`/admin/woerter`, „Tafelwörter"): Freitext-Wort,
  „woraus es besteht", die Bahnen je Specimen über `WordSpineCard`. Die
  Übersicht liegt in `words/WordOverview`, das die sechs URL-Achsen und den
  Wortproben-Abruf hält und darunter entweder die **Arbeitsliste**
  (`words/WordList` über `words/wordRows.ts`) oder die **Galerie** zeigt —
  beide aus DENSELBEN Zeilen, damit ein Umschalten die eben bezahlten Scores
  nicht verwirft. Die Scores und der Bewertungslauf liegen eine Ebene höher,
  in `WordView`: die Übersicht wird ausgehängt, sobald ein Wort geöffnet
  wird, und eine Rangfolge, die 63 CPU-teure Abrufe gekostet hat, darf ein
  Klick in ihre eigene Zeile nicht wegwerfen. Trägt keine Zeile mehr einen
  Loss, verlässt `sort=schlechteste` die URL (Glossar „Arbeitsliste").
  Beide mounten dieselbe `compare/WordCard`; in der Liste tut das nur eine
  aufgeklappte Zeile (`unmountOnExit`), eine geschlossene lädt nichts. Was von
  `compare/WordComparison` bleibt, ist der eine Aufrufer ohne Liste: die
  eingeklappten Verbindungs-Platten der Übergänge-Übersicht. Diese
  Karte ist wie eine Buchstaben-Kachel aus ZWEI Flächen gebaut: links die
  MESSUNG (Platten-Crop + die gespeicherte Bahn in Grün + je gefittetem
  Buchstaben ein gestricheltes Kästchen und je Übergang ein Punkt, alles
  anklickbar — der Weg in die beiden anderen Ansichten; die Engine-Tinte
  legt sich durchscheinend dazu, wenn der „Überlagern"-Schalter an ist),
  rechts die EIGENE Antwort der Engine für sich allein. Beide werden im
  selben px-pro-Einheit-Maßstab auf derselben Grundlinien-Zeile gezeichnet,
  damit Breite, Schräglage und Rhythmus ohne gedankliches Umskalieren
  vergleichbar sind. Je Karte „Bewerten" (der Admin-`/score`) und
  „Nachfahren" (der Wort-Editor).
- `sections/admin/eigenhand/` — der Bestand einer HAND (nicht einer Vorlage)
  und der Bogendruck. `EigenhandView` ist seit dem `?reiter=`-Split (V2)
  nur noch die **Schale**: sie hält die Hand, den EINEN Bestand-Abruf
  hinter allen vier Unteransichten, die zuletzt gedruckten Bogen-Ids und
  den Umschalter, und rendert dann genau eine von `BestandView`,
  `StripsPanel`, `StatistikView`, `DruckenView`. Ein Abruf je Ansicht hätte
  denselben Payload viermal geholt und dabei den `angenommen`-Zähler
  verloren, an dem die Streifen-Galerie ihren Cache bricht; deshalb bleibt
  auch das eine Fehler-Gatter oben statt vier Spinnern unten. Der
  Umschalter ist eine `ToggleButtonGroup` aus `ToggleButton
  component={RouterLink}` — Links, damit Mittelklick, „Link kopieren" und
  der Zurück-Knopf weiter tragen; MUI-`Tabs` hat in `app/src` keinen
  Präzedenzfall. Die Zahlen kommen fertig aus `GET
  /eigenhand/bestand/{hand}` — dieselbe Rechenschicht, die das Terminal
  druckt —, das PDF wird geholt statt verlinkt, weil das Admin-Token in der
  Entwicklung ein HEADER ist, den ein `<a href>` nicht mitschickt. Daneben
  `SetupPanel` (das stehende Setup der Hand) und `StripsPanel` (die
  geschriebenen Streifen): dessen Bilder werden aus demselben Grund als
  Blob geholt und zusätzlich erst auf Klick, weil ein Streifen ~350 KB
  wiegt und zum reservierten Datensatz gehört; die Object-URLs werden von
  Hand wieder freigegeben. Die Herkunft einer Bahn steht dort als eigener
  Chip und darf den Folger NENNEN — „automatisch (Tintenpfad)" oder „von
  Hand" —, weil die Streifenzeile ihr `verfahren` selbst führt; die Platte
  bekommt in `werkbank.provenanceTraced` nur „automatisch", weil
  `word_instances` keinen Folger notiert. Beschriftet wird die Herkunft von
  der puren `eigenhand/pfadHerkunft.ts` (`verfahrenLabel` zeigt ein
  unbekanntes `verfahren` roh, `herkunftChipLabel` schweigt nur, wenn die
  VERFAHREN einer Fassung auseinandergehen — verschiedene Tage sind Sache
  der Bildunterschrift). Was nur am Rechner laufen kann, steht als
  **Übergabekarte** (`Uebergabekarte.tsx` + die reine `uebergabe.ts`): auf
  *bestand* ein Block „Am Rechner weiter" in Server-Reihenfolge, an der
  Fassung die Karte „Bahn folgen". Fällig ist, was der Server sagt — das
  Feld `faellig` reist auf demselben Bestand-Abruf, die BEFEHLE kommen als
  Code von dort, die deutsche Fassung steht nach Regel-Id im Katalog, und
  eine unbekannte Id ergibt keine Karte statt einer leeren. Deshalb tragen
  Setup-Panel, Druck-Ergebnis, Quoten-Tafel und leere Streifen-Liste keinen
  eigenen Befehl mehr: derselbe Schritt stand sonst an zwei Stellen, und
  der `pull`-Hinweis unter dem Druck überlebte nicht einmal ein Neuladen.
  Der Streifen-Filter liegt seit dem Split in der
  URL (`item`/`wort`), weil Erzeuger (Zeichen-Zelle auf `bestand`) und
  Verbraucher (`streifen`) sich keine Komponente mehr teilen; die reinen
  Helfer (`befundOrder` · `coverageLabels` · `flecken` · `pfadHerkunft` ·
  `pfadRohzahlen`) bleiben testbar daneben liegen. Was der Bestand trägt,
  holt keine Fläche noch einmal: auch die Feder-Halbbreite der
  Statistik-Ansicht steht im Bestand-Payload (`nib_median`), weil die
  gespeicherten Streifenbilder ein Opt-in-Upload sind und eine Hand, deren
  Pixel im Privatarchiv liegen, sonst als ungemessen gälte. Die
  Kasten-Frage beantwortet der Bestand dagegen nicht: die
  Tintentreue-Verteilung (`TintentreuePanel`) liest wie Nachfahr-Liste und
  Galerie `GET /eigenhand/pfade/{hand}` über `useEigenhandPfadBoxes` und
  zählt mit der reinen `tintentreueDistribution.ts` — über dieselben Zeilen
  (`stripBoxRows.ts`) wie die Liste, damit „4 folgen nicht" hier und die
  vier roten Zeilen dort nicht auseinanderlaufen. Ein Link in die Liste
  steht nur, wo eine bestehende Achse (`filter=`/`status=`) GENAU die
  gezählten Kästen wählt; eine Achse je Ampelstufe hat die Liste mit
  Absicht nicht.
- `sections/admin/chart/`, `setup-wizard/`, `diagnostics/`, `compare/`,
  `pairs/`, `belege/`, `quality/` bleiben die WERKZEUGE, die diese drei
  Ansichten einsetzen (Chart-Editor, Wizard, Diagnose, Vergleichsraster,
  Paar-Editor, Wort-Editor + die pure `registration.ts`, Score-Darstellung)
  — sie haben seit dem Redesign keine eigene Route mehr.
  `quality/scoreParts.tsx` hält `scoreColor`, den Score-Chip und die
  Aufschlüsselung je Kategorie; das liegt AUSSERHALB des Wizards, damit die
  Wizard-Vorschau, das Diagnose-Modal (das die Aufschlüsselung dadurch
  bekam, die es nie zeigte, obwohl sein Payload sie immer trug) und die
  Buchstaben-Übersicht dieselbe Zahl auf dieselbe Weise lesen; die Breite der
  Beschriftungsspalte misst das Nachbarmodul `quality/labelColumn.ts`
  (`labelColumnChars`, in `ch`) aus den Bezeichnern selbst — eigenes Modul,
  weil `scoreParts.tsx` unter der react-refresh-Regel nur Komponenten
  exportieren darf. `setup-wizard/steps/previewParts.tsx` behält nur noch die
  Silhouetten-Überlagerung. Der Tooltip des Chips sagt ausdrücklich, dass
  die gespeicherte Zahl der Score ZUM ZEITPUNKT DES AUTORIERENS ist und
  keine Neubewertung mit der heutigen Metrik.
- `components/` — `PaperBackground` (Papier-Atmosphäre), `PublicHeader`
  (3-Bereiche-Nav), `PublicFooter`, `PageContainer` (eine Inhaltsspalte,
  drei Breiten 760/1152/1280), `Prose` (Lesemaß ~66 Zeichen), `PageHeader`
  (einheitlicher Seitenkopf: Bereichs-Eyebrow + Playfair-Titel + Intro),
  `CategoryHeading` (Abschnittstitel mit Viridian-Kurrent-Initiale),
  `InfoHint` (Kurrent-„i"-Popover, die eine Info-Affordanz app-weit),
  `inkReveal/` (geteilte „wie geschrieben"-Primitiven: Silhouette,
  maskiert von einer gesweepten Centerline + Ink-Bleed/Settle),
  `WrittenGlyph` (ein Glyph als Duktus-Animation), `WrittenWord` (ganzes
  Wort/Zeile, serverseitig komponiert via `GET /write/word`), `BootStatus`
  (Boot/Fehler-Screens). Vollinventar mit Kern-APIs:
  [`design-system.md`](../concepts/design-system.md) §7.

### Neu (kommt mit Phasen P1–P5)

Bereits gebaut (siehe oben): Landing (`sections/landing/`),
Schriftkunde (`sections/schriftkunde/`), die Bereichs-Hubs
(`sections/hub/`), Lineatur-Konfigurator (`sections/worksheet/`,
`/schreiben/uebungsblatt`), Federprobe (`sections/scribe/`), Schreibtafel
(`sections/tafel/`), Lese-Quiz (`sections/quiz/`). Neue Features
kommen als je eine
`sections/<feature>/`-View + dünner `pages/`-Mount + Eintrag in
`routes/paths.ts`:

- `sections/learn/` — Einstieg (P1+).
- `sections/animation/` — Animierte Tafel (P1+).
- `sections/render/` — Text → Kurrent (P2).
- `sections/htr/` — Upload + Job-Polling (P1) und Lese-Lupe (P1+).
- `sections/style-analysis/` — Stil-Analyse-Upload (P3).
- `sections/hand-compare/` — Heatmaps Side-by-Side (P4).
- `sections/open-data/` — Daten-Export-Seite (P5).
- `components/GlyphAnimation` — abgespeckte MVP-Animation (heute schon
  als `WrittenGlyph` im Quiz).
- `components/KurrentRenderer` — Text → SVG-Render.
- `components/HeatmapView` — D3.js-Heatmap-Komponente.
- `components/IiifViewer` — Annotorious + OpenSeadragon wrapper.

---

## 8. Was wir nicht machen

- **Keine eigene Komponenten-Bibliothek.** MUI 9 deckt unsere
  UI-Bedürfnisse. Custom-Komponenten nur dort, wo es unvermeidbar ist
  (Animation, Lineatur, Heatmap). Die verbindliche Bauvorschrift
  (Tokens, Typo-Leiter, Flächen) ist
  [`design-system.md`](../concepts/design-system.md) — das ist ein
  Regelwerk ÜBER MUI, keine eigene Bibliothek.
- **Kein State-Management-Framework** (Redux/Zustand/Recoil). React-Context
  + lokaler Component-State reichen für unsere Use-Cases.
- **Keine GraphQL-Schicht.** REST über FastAPI ist genug.
- **Kein Service Worker / PWA-Modus** im MVP. Kann später als progressive
  Erweiterung kommen.

---

## 9. Quellen

- [React 19 Release Notes](https://react.dev/blog/2024/12/05/react-19)
- [Vite Docs](https://vite.dev/)
- [MUI v9](https://mui.com/)
- [React Router 7](https://reactrouter.com/)
- [react-helmet-async](https://github.com/staylor/react-helmet-async) (durch `usePageMeta` ersetzt, nicht verwendet)
- [react-i18next](https://react.i18next.com/)
- [Astro vs Next.js 2026 — alexbobes.com](https://alexbobes.com/programming/astro-vs-nextjs/) (Vergleich, nicht verwendet)
- [Cloudflare Access](https://www.cloudflare.com/products/zero-trust/access/)
- [GCP Identity-Aware Proxy](https://cloud.google.com/iap)
- [Cloud Run](https://cloud.google.com/run)
- [anyplot.ai-Repo](https://github.com/MarkusNeusinger/anyplot) (interner
  Maintainer; bewusst gleicher Stack)
