# Statistik-Seite — geteilte Links, Maschinenleser mit Cloudflare-Urteil, engagierte Besuche

> **Status (2026-12-18): offen.** Ein Vorschlag zur Freigabe durch den
> Eigner, nichts davon ist gebaut: keine Route, keine Tabelle, kein Tracker,
> keine Cloudflare-Regel. Auftrag des Eigners (2026-12-10): „wie bei anyplot,
> dass ich Shares und so in den Stats sehen kann … gesichert / nicht
> gesichert über Cloudflare … und das mit den aktiv 10 s … mit Aktion" und
> „Stats-Seite öffentlich wie bei anyplot". Das Doc legt die vier Säulen fest
> (§4–§7, mit dem gemeinsamen Cloudflare-Unterbau in §3), die
> Datenschutz-Texte (§8), die Eigner-Schritte (§9), den Bauplan in sieben
> kleinen PRs (§10) und neun Weichen, die nur der Eigner stellt (§11).
> Zweitmeinung (2026-12-18) eingearbeitet: Herkunft `live`/`synthetic` in
> jedem Zähler, fälschungsfester Free-Plan-Ersatz und Plan-Prüfung als Tor,
> absolute API-URL und `no-cache` für das Vorschaubild, `$prerender`
> ausgegliedert, S3 sofort; dazu ein Sprung-Beweis `X-Prerender-Proof`,
> ohne den ein `/seo-proxy`-Abruf nie öffentlich zählt.
> Wird ein PR aus §10 gebaut, wechselt der Status im selben PR auf
> `teil-umgesetzt` — Kopf hier und Status-Zelle in
> [`../index.md`](../index.md).

## 1. Ziel und Nicht-Ziele

**Ziel.** Eine öffentliche Seite `/statistik`, die drei Fragen über die
letzten 28 Tage beantwortet, jede in einer eigenen Kachel:

1. **Wie viele Menschen haben hier wirklich gelesen?** — engagierte Besuche:
   zehn Sekunden im Vordergrund UND mindestens eine Aktion (§6).
2. **Welche Programme haben gelesen, und welche davon hat Cloudflare als die
   bestätigt, die sie zu sein behaupten?** — Maschinenleser, verifiziert /
   nicht verifiziert (§4).
3. **Wie oft wurde ein Link auf die Seite geteilt, wo, und welche Seite?** —
   geteilte Links, mit demselben Cloudflare-Urteil (§5).

Die Seite selbst ist die vierte Säule (§7).

Die Mechanik folgt anyplots Endstand (Belege je Säule), angepasst an das,
was hier anders ist: zehn statt 3 900 Seiten, ein statisches Vorschaubild,
eine Free-Plan-Zone, kein BigQuery, ein bindendes Design-System.

**Nicht-Ziele.**

- **Kein BigQuery, keine Log-Senke, kein Log-Bucket** (§4, Verworfen). Der
  Eigner hätte acht GCP-Schritte zu tun für eine Zahl, die hier im
  Dutzend-Bereich je Woche liegt.
- **Keine Fach-Nutzungsstatistik** (welche Werkzeuge wie oft benutzt werden,
  anyplots `ui_feature`): kann später dazukommen, gehört nicht zu den vier
  Säulen (§11 E3 Option C).
- **Kein „Bestand in Zahlen"** (Buchstaben je Vorlage, Laufformen): das
  berührt den Open-Core-Vorbehalt (`docs/reference/quellen-und-rechte.md`
  §5). Die Seite trägt nur Zähler über Besuche und Abrufe.
- **Kein MCP-Zähler** — es gibt hier keinen MCP-Server.
- **Kein Eintrag in der Kopf-Navigation** — die drei Bereiche sind bindend
  (`docs/concepts/design-system.md`); die Seite hängt im Footer wie
  `/impressum`.
- **Keine Plausible-Einbettung** (iframe des öffentlichen Dashboards) — das
  holte einen fremden Server in jeden Seitenaufruf.

## 2. Ausgangslage am 2026-12-18

Grundlage ist die Recherche vom 2026-12-10 (fünf Leser, anyplot `0508c4de9`,
kurrentschrift `97962e6`), gegen `origin/main` = `2b271ae` nachgeprüft.

**Was heute läuft.**

- Plausible zählt Besucher über den eigenen Pfad `/js/script.js` +
  `/pa/event` (zweiter Cloudflare-Worker, nicht in `infra/` gespiegelt,
  `infra/cloudflare/README.md` Hostnamen-Tabelle), mit
  Seitenaufruf-Automatik und ohne Admin-Stummschaltung (`app/index.html`
  Plausible-Block). Einziges eigenes Event: `page_not_found` mit freiem
  `path` (`app/src/pages/NotFoundPage.tsx`, `app/src/lib/analytics.ts`).
- Crawler-Abrufe gehen als `bot_fetch`/`asset_fetch` an die zweite
  Plausible-Site `bots.kurrentschrift.ink`, mit der Crawler-IP in
  `X-Forwarded-For` (`api/analytics.py`, Middleware in `api/main.py`).
  Gemessen am 2026-12-18 über die Stats-API: **18 Events in 14 Tagen**
  (2026-12-04 bis 12-17; 10 `bot_fetch`, 8 `asset_fetch`) — Plausible
  verwirft Rechenzentrums-Adressen, die Site sieht fast nichts.
- Das Vorschaubild ist EINE statische Datei `/og.png` aus nginx, 7 Tage
  Cache, an der Kante gecacht (`app/nginx.conf` Regex-Location für
  statische Endungen; `app/src/lib/seo/prerender.ts` `OG_IMAGE`). Ein
  Vorschau-Abruf erreicht keinen Code, der zählen könnte.
- **Kein Cloudflare-Urteil im Code:** keine Datei liest
  `X-Verified-Bot-Category`, keine Transform-Rule setzt es (grep über
  `api/`, `app/nginx.conf`, `infra/`, `docs/`: null Treffer), und der
  Apex-Worker klont jeden Client-Header außer `X-Origin-Secret`
  (`infra/cloudflare/kurrentschrift-api-proxy.js`).

**Was die Recherche vom 2026-12-10 inzwischen überholt hat.**

- `AI_AGENTS` ist seit #698 wieder anyplots Tabelle (55 Zeilen, Art `seo`)
  — die „20 fehlenden Tokens" sind nachgezogen.
- Die `$is_bot`-Map ist seit #698 wieder byte-gleich mit anyplot (`signal`
  und `snapchat` raus, `snap url preview` und sechs SEO-Tokens drin);
  `@seo_proxy` hat die Zeitgrenzen 3 s / 10 s / 10 s. Bewusst NICHT portiert
  sind anyplots `$prerender`-Maps (#13073), weil sie die Transform-Rule
  voraussetzen — sie bleiben eine eigene Auslieferungs-Entscheidung
  außerhalb dieses Vorschlags (§3, letzter Absatz).
- Bytespider ist nicht mehr ausgesperrt (robots.txt und Kante, #698).
- Bot Fight Mode ist seit dem 2026-12-10 AUS (Eigner). Das ändert am
  Cookie-Befund nichts (§8.1): JavaScript Detections und Cloudflares
  RUM-Beacon laufen weiter. `docs/reference/frontend-stack.md` nennt Bot
  Fight Mode an drei Stellen noch als aktiv.
- Seit #709 ist jeder Nicht-GET-Rumpf anonym auf 64 KiB begrenzt
  (`api/body_limit.py`, `api/body_bounds.py`). Dieser Vorschlag legt
  **keine** neue Rumpf-Route an: Besucher-Events gehen über den
  Plausible-Worker, nie über die API; Zähler werden bei GETs geschrieben.
- Zeilenangaben der Recherche zu `app/nginx.conf`, `api/main.py` und
  `api/analytics.py` sind verschoben (die Dateien sind gewachsen); dieses
  Doc zitiert darum Datei und Element, nicht Zeilen.

## 3. Gemeinsamer Unterbau: das Cloudflare-Urteil

Säule A und B hängen am selben Signal. **Verifiziert** heißt: Cloudflare hat
den Abrufer (IP/ASN + User-Agent oder Signatur) als den Bot erkannt, der er
zu sein behauptet. **Nicht verifiziert** ist kein Urteil gegen den Abruf —
WhatsApp und Signal holen die Vorschau vom Telefon des Absenders, und das
kann niemand bestätigen.

**anyplot** (#12864, #12962, #13053, #13074): eine Transform-Rule setzt
zonenweit `X-Verified-Bot-Category` aus `cf.verified_bot_category`; ein Set
mit leerem Wert entfernt den Header, also kann ein Client ihn durch die
Kante nicht fälschen. nginx kopiert das Urteil auf seinem eigenen Sprung zur
API in `X-Prerender-Bot-Category`, die API glaubt die Kopie nur auf
Sprung-Pfaden; der Apex-Worker löscht beide Header; ein `*.run.app`-Host ist
`synthetic` und nie verifiziert.

**anyplots Mechanismus ist nie auf einer Free-Zone gelaufen:** die
Zone `anyplot.ai` wechselte am 2026-11-09 auf Pro, am selben Tag kam die
Regel (anyplot `infra/cloudflare/README.md`, Abschnitte „Security rules"
und „Transform rule: verified bot category"). Ob der Free-Plan
`cf.verified_bot_category` in einer Transform-Rule liefert, ist ungeprüft —
darum ist diese Prüfung ein **Tor vor PR 2** (§9 S1), kein Detail: ihr
Ergebnis entscheidet zwischen den beiden Schemata unten.

**Empfehlung für hier, fünf Teile:**

1. Transform-Rule (Eigner, §9 S1), Ausdruck `true`, Set
   `X-Verified-Bot-Category` ← `cf.verified_bot_category`. Weil der Ausdruck
   jede Anfrage trifft, überschreibt oder entfernt die Regel jeden vom
   Client mitgebrachten Wert. **Ersatz, falls Free das Feld nicht hat:**
   zwei Regeln, die zusammen wieder jede Anfrage treffen — `cf.client.bot`
   → Set statisch `verified`, `not cf.client.bot` → Header entfernen. Eine
   Regel nur auf `cf.client.bot` ließe einen gefälschten Header bei allen
   anderen stehen und ist verworfen. Ohne Kategorie gilt dann ein kleineres
   Schema: `verified_category` speichert nur `verified` oder `''`, die
   Publikums-Faltung (§4) geht allein über `kind` aus `AI_AGENTS`, und
   „Vorschau" erkennt der Zähler an den `SHARE_TOKENS` des User-Agents
   (§5), nicht an der Kategorie `Page Preview`.
2. `infra/cloudflare/kurrentschrift-api-proxy.js` löscht
   `X-Verified-Bot-Category`, `X-Prerender-Bot-Category` und
   `X-Prerender-Source` (Eigner deployt, §9 S2).
3. `@seo_proxy` in `app/nginx.conf` setzt per `proxy_set_header` (das
   ersetzt einen gleichnamigen Client-Header) drei Header:
   `X-Prerender-Bot-Category` aus dem eingehenden Urteil,
   `X-Prerender-Source` = `synthetic`, wenn der eingehende Host auf
   `.run.app` endet, sonst `live` (anyplots `$machine_source`; den Host kann
   am Google-Frontend niemand fälschen), und **`X-Prerender-Proof`** = ein
   eigenes Sprung-Geheimnis `SEO_HOP_SECRET` (§9 S9), eingesetzt wie
   `ORIGIN_SECRET` über das envsubst-Template (`app/Dockerfile`
   `NGINX_ENVSUBST_FILTER`, Muster `app/origin-gate.conf.template`). Nötig,
   weil `/seo-proxy/*` vom Origin-Gate ausgenommen ist
   (`api/origin_gate.py` `EXEMPT_PREFIXES`) und die Transform-Rule nur
   `X-Verified-Bot-Category` anfasst: ohne Beweis könnte jeder
   `https://api.kurrentschrift.ink/seo-proxy/…` direkt abrufen und beide
   `X-Prerender-*`-Header selbst mitschicken. Das vorhandene
   Origin-Geheimnis taugt dafür nicht: die Kante stempelt `X-Origin-Secret`
   auf JEDE Anfrage an den API-Host, auch auf die eines direkten
   Aufrufers — es beweist „kam über die Kante", nicht „kam von nginx"
   (nginx leert es auf dem Sprung ohnehin, `@seo_proxy`).
4. **Herkunft `source` ∈ `live` · `synthetic` in jedem Schlüssel der beiden
   Postgres-Zähler** (`machine_reads_daily`, `link_shares`), öffentlich
   zählt nur `live`. Ohne sie würden die eigenen Proben zur
   größten Leserin: `.github/workflows/bot-serving-check.yml` fragt täglich
   den Roh-Origin `kurrentschrift-app-…run.app` mit rund zwanzig
   Crawler-UAs ab, der Deploy-Smoke in `app/cloudbuild.yaml` je Deploy
   noch einmal — beides läuft über `@seo_proxy` zur API und wäre unter der
   Pfad-Regel aus §4 ein benannter, unverifizierter Leser (rund 600 je 28
   Tage gegen echte Zahlen im Dutzend je Woche).
   Die Besuchszahlen (§6) kommen aus Plausible und haben keine solche
   Spalte; sie brauchen sie nicht. Die Proben der Repos sind `curl`-Aufrufe
   (`bot-serving-check.yml`, Smoke in `app/cloudbuild.yaml`) und führen kein
   JavaScript aus, also lädt nie `/js/script.js` und es entsteht kein
   Plausible-Event; und ein automatisierter Browser bleibt draußen, weil
   Plausibles Skript bei `navigator.webdriver` nichts sendet (gemessen
   2026-12-18, §8.1). Dazu sendet das Skript nur auf dem Hostnamen
   `kurrentschrift.ink` (`app/index.html`), nie auf einer `run.app`-URL.
5. Ein kleines Modul `api/verdict.py` mit `verified_category(headers, path)`
   und `source_of(headers, host, path)` (anyplot `api/machine_reads.py`).
   Auf `/seo-proxy/*` gilt: stimmt `X-Prerender-Proof` mit
   `SEO_HOP_SECRET` überein (`hmac.compare_digest`), liest die API
   Kategorie und Herkunft aus den `X-Prerender-*`-Headern; sonst ignoriert
   sie beide und zählt den Abruf als `synthetic` — auch, solange das
   Geheimnis nicht gesetzt ist (geschlossen scheitern: die Kachel zeigt dann
   weniger, nie Gefälschtes). Auf allen anderen Pfaden (`/og/*`, Assets)
   gilt nur `X-Verified-Bot-Category` von der Kante und die Herkunft aus
   dem Host. Es entsteht im ersten PR, der es benutzt (PR 3), nicht vorher.
   Kein `tools/`-Import (`tests/test_imports.py`).

Restrisiko, kleiner als bei anyplot (dort ist die Sprung-Kopie ohne Beweis
fälschbar): wer `/og/*` oder ein Asset über die Kante mit einem Messenger-
oder Crawler-UA abruft, zählt als `live`, aber **unverifiziert** — das
Urteil selbst kann er nicht mitbringen, weil die Transform-Rule es auf jeder
Anfrage setzt oder entfernt. Er bläht also höchstens die Zeile „nicht
verifiziert" auf, so wie jeder echte Abruf ohne Urteil.

**Getrennt davon, nicht Teil dieses Vorschlags:** anyplots
`$prerender`-Maps (#13073), die einem verifizierten Inhaltsleser ohne
bekannten UA die vorgerenderte Seite geben. Das ist eine
Auslieferungs-Entscheidung (was Crawler bekommen), keine Zählfrage — sie
bleibt die Spiegel-Aufgabe aus #698 und braucht nur die Regel aus Teil 1.

**Verworfen:** das Urteil selbst aus dem User-Agent ableiten („bekannte
Bots") — genau das ist die Behauptung, die bestätigt werden soll.

## 4. Säule A — Maschinenleser, verifiziert / nicht verifiziert

**anyplot** (#12962, #13015, #13053, #13070, #13072): eine inhaltsfreie
JSON-Zeile je Maschinen-Anfrage aus API und nginx nach stdout → Log-Senke →
Log-Bucket (180 Tage) → BigQuery; die API liest per BigQuery-REST, Kachel
1 h gecacht; öffentlich zählen nur verifizierte, bediente Abrufe auf
Inhaltsflächen, je Publikum (für eine Person · KI-Index & Training ·
Suchmaschinen), dazu „nicht verifiziert: N" (benannte Anbieter ohne
Urteil). Die Plausible-Bot-Site wurde stillgelegt.

**Hier heute:** die Bot-Site mit 18 Events in 14 Tagen, kein Urteil, nur
`/seo-proxy` und Einzel-Assets, und `asset_fetch.key` trägt den
angefragten Worttext (freie Eingabe).

**Empfehlung: ein Tageszähler in Postgres, geschrieben von der API**
(§11 E2 Option A).

- Tabelle `machine_reads_daily`, Schlüssel `(day, assistant, kind,
  verified_category, surface, outcome, source)` + `reads`. `assistant`/`kind` aus
  `AI_AGENTS` (unbekannt → `other`/`unknown`), `verified_category` ist
  Cloudflares Kategorie oder `''`, `surface` ∈ `page` · `asset` · `api` ·
  `og`, `outcome` ∈ `served` · `not_found` · `error`. UTC-Tag. Kein Text,
  keine IP, kein User-Agent, keine Query — insbesondere nie das angefragte
  Wort.
- Ein Abruf zählt, wenn eines von drei Zeichen vorliegt: UA in `AI_AGENTS`,
  ein Urteil, oder der Pfad `/seo-proxy/*`. Ein Browser zeigt keins davon und
  schreibt nichts.
- Schreiben nach anyplots Muster für `link_shares`: ein `INSERT … ON CONFLICT
  DO UPDATE SET reads = reads + 1` als Hintergrundaufgabe, höchstens zwei
  Pool-Verbindungen, Rückstau-Grenze 256, Fehler still geloggt, **nur in
  Produktion** (`settings.is_production`) — die DB ist geteilt, lokale
  Entwicklung schreibt sonst Prod-Daten. Die Middleware ersetzt
  `record_bot_fetch` an derselben Stelle im Stapel (innerhalb des
  Origin-Gates, `api/main.py`).
- Öffentlich: `live`, verifizierte, bediente Abrufe der Flächen `page` und
  `asset`, gefaltet nach anyplots `AUDIENCE_SQL` (erst `kind`, dann
  Kategorie) als Python-Funktion in drei Publika — für eine Person ·
  KI-Index & Training · Suchmaschinen. **Ausgelassen** sind die Publika
  `seo`, `preview` und `other` (anyplot `docs/reference/machine-readers.md`,
  Abschnitt zum öffentlichen Endpunkt). Das ist nötig, weil jede Teilung
  auch einen Seitenabruf erzeugt: Slackbot, LinkedInBot, WhatsApp & Co.
  stehen in `$is_bot` und holen die Seite über `/seo-proxy`, bevor sie das
  Bild holen — dieser Abruf schreibt eine Maschinenleser-Zeile, zählt aber
  in der Kachel nicht mit. „Nicht verifiziert: N" zählt nur benannte
  Anbieter aus `AI_AGENTS` ohne Urteil, nie `other`. `og` zählt hier
  ebenfalls nicht — das sind die geteilten Links (§5).
- Blinde Flecken, auf der Kachel benannt („Abrufe, die der Server
  beantwortet hat"): was nginx allein beantwortet (`robots.txt`,
  `llms.txt`, `sitemap.xml`, die Hülle für einen nicht vorgerenderten
  Crawler) und Kanten-Treffer auf `/write/*`.
- Die Bot-Site wird im selben PR stillgelegt (`track_bot_fetch`,
  `track_asset_fetch`, `plausible_bots_domain`, `bot_analytics`, der
  XFF-Zweck in `@seo_proxy`), nachdem der Eigner ihre Historie exportiert
  hat (§9 S5, §11 E7). Damit endet auch ein heutiges Leck: `asset_fetch`
  schickt den angefragten Worttext als `key` an plausible.io
  (`api/analytics.py` `classify_asset`, `track_asset_fetch`) — freie
  Eingabe bei einem Dritten.

**Verworfen:**

- **BigQuery wie anyplot** — acht Produktionsschritte (Bucket, Senke,
  Ausschluss, Link, Dataset, Views, IAM inkl. `bigquery.jobUser`,
  Trigger-Substitution), ein neues Projekt-API, ein REST-Client im Image;
  für zweistellige Wochenzahlen nicht verhältnismäßig. Rückweg, wenn das
  Volumen es verlangt: §11 E2 Option C.
- **Die Bot-Site über die Plausible-Stats-API lesen** — kein Urteil
  möglich, und sie sieht nachweislich fast nichts (§2).
- **Cloudflares eigene Analytics (GraphQL)** — braucht ein Cloudflare-Token
  auf dem Server, und die Bot-Felder dort sind planabhängig.
- **Ein Zähler im Arbeitsspeicher** — die API läuft mit genau einer Instanz,
  aber jeder Deploy löscht ihn; kein 28-Tage-Fenster.

## 5. Säule B — Geteilte Links

**anyplot** (#13055, #13071, #13074): eine Teilung ist ein ausgelieferter
Vorschaubild-Abruf eines Messengers oder sozialen Netzes; die og-Bilder
liegen auf der API, 5 min Cache, damit fast jeder Abruf den Server
erreicht; Tabelle `link_shares` (Tag, Plattform aus geschlossener Liste,
`verified`, Seite, Ids, Anzahl), unbefristet, nur Produktion;
KI-Abrufer zählen als Maschinenleser, nicht als Teilung; Kachel mit
Tagesbalken, „Cloudflare verifiziert: Teams 143 · Slack 95 …", „nicht
verifiziert: N", „meistgeteilt".

**Hier heute:** nichts gezählt; ein Bild für alle Seiten, an der Kante
gecacht (§2). Freitext-Zustände (`/federprobe?text=…`,
`/lesen/vergleichen?text=…`) dürfen nie gespeichert werden.

**Empfehlung: das Vorschaubild kommt von der API, je Seite eine URL**
(§11 E1 Option A).

- Neue Route `GET /og/{page}.png` auf `api.kurrentschrift.ink`, `page` aus
  einer geschlossenen Liste der vorgerenderten öffentlichen Seiten
  (`home`, `schriftkunde`, `lesen`, `vergleichen`, `schreiben`,
  `uebungsblatt`, `federprobe`, `tafel`, `quiz`, später `statistik`; ohne
  `impressum` und 404). Jede Seite liefert vorerst dieselben Bytes
  (`og.png` ins API-Image, `api/Dockerfile`), `Cache-Control: no-cache` —
  NICHT anyplots `max-age=300`: bei einstelligen Teilungen im Monat ist
  ein zweiter Dienst innerhalb von fünf Minuten der typische Fall (dieselbe
  Nachricht in zwei Gruppen), und die Kante beantwortete ihn aus dem Cache,
  ungezählt. `no-cache` lässt die Kante bei jedem Abruf beim Server
  nachfragen; ein Bild aus dem Prozess-Speicher kostet nichts. Nach dem
  Deploy mit `cf-cache-status` nachmessen. Unbekannte Seite → 404, ungezählt.
- Die URL ist **absolut und auf dem API-Host**:
  `https://api.kurrentschrift.ink/og/{page}.png` in `prerender.ts`
  (`OG_IMAGE`, je Seite) und in `app/index.html` (`og:image`,
  `twitter:image` → `home`). Auf dem Apex träfe `/og/*.png` die
  Regex-Location für statische Endungen in `app/nginx.conf` (404), und
  jeder Umweg über nginx verlöre das Urteil. `/og.png` bleibt aus nginx
  erreichbar (alte Vorschauen).
- Der Bild-Abruf läuft Kante → API direkt: das Urteil kommt ohne nginx-Kopie
  an (§3) — der eine Vorteil gegenüber Option B, der die Wahl entscheidet.
- `api/shared_links.py` als Port von anyplot: `SHARE_TOKENS`,
  `share_platform` (WhatsApp vs. `whatsapp-lite`, iMessage, `other`),
  `record_share`, Schreibgrenzen; Tabelle `link_shares` mit Schlüssel
  `(day, platform, verified, page, source)` + `fetches`, CHECK auf `page`,
  keine Id-Spalten; öffentlich nur `live` (die Probe der neuen URL, die
  PR 4 in `bot-serving-check.yml` ergänzt, fragt den Roh-Origin mit einem
  Vorschau-UA und darf keine Teilung sein). „meistgeteilte Specs/Bibliotheken" wird „meistgeteilte Seiten".
- Erwartung ehrlich: einstellig je Monat (Referrer-Spuren: LinkedIn 3,
  Gmail 1 in 91 Tagen). Auch drei Teilungen im Monat sind eine Auskunft.

**Verworfen:**

- **Option B, den Seitenabruf am `/seo-proxy` zählen** — keine URL-Änderung,
  aber das Urteil müsste über die fälschbare nginx-Kopie kommen, und
  Neuabrufe sozialer Crawler ohne Teilung zählten mit. Rückweg, falls der
  Eigner keine neuen Bild-URLs will.
- **Zählen in nginx** — nginx schreibt keine Datenbank.
- **Einen Teilen-Knopf messen** — es gibt keinen, und die meisten Teilungen
  passieren über die Adressleiste.

## 6. Säule C — Engagierte Besuche (zehn Sekunden und eine Aktion)

**anyplot** (#12860, #13046, #13060, #13100, #13277; Entscheid
`docs/decisions/2026-11-19-visitors-who-stayed-and-did-something.md`):
`stay.ts`/`useStay.ts` zählen sichtbare UND fokussierte Zeit
(Zeitstempel-Bank, kein Tick) über den ganzen Besuch; nach 10 s geht EIN
Event `stayed_10s` mit `input=yes|no` und `actions` aus der geschlossenen
Liste `move · press · click · touch · key · wheel`; ein `no` kann später
genau ein `yes` nachschicken („Kaffee-Beispiel"); `interactive: false`,
damit Absprungrate und Besuchsdauer ihre Bedeutung behalten. Die API holt
über die Plausible-Stats-API v2 zwei Abfragen (Besucher je Tag; Besucher
mit `stayed_10s` + `input=yes`), `ENGAGED_SINCE` ist der erste volle Tag
nach dem Deploy, und die Kachel schaltet erst um, wenn das ganze
28-Tage-Fenster danach liegt. Dazu: Seitenaufruf von Hand an EINER Stelle
(`autoCapturePageviews: false`), geschlossene Event-Menge,
`formSubmissions: false`, Admin-Stummschaltung, keine Freitext-Props.

**Hier heute:** Automatik-Seitenaufrufe, `/admin/*` mitgezählt (Eigner-
Sitzungen erscheinen in den öffentlichen Zahlen), `page_not_found` mit
freiem Pfad, kein Stats-API-Schlüssel auf der API.

**Empfehlung: den Endstand ohne Abstriche portieren** (Aktion = jede echte
Eingabe, §11 E3 Option A).

- `app/src/lib/analytics/` statt der einen Datei: `stay.ts` und `useStay.ts`
  wortgleich, die geschlossene Event-Union, `inProduction()` für
  `kurrentschrift.ink`, Stumm-Regel „auf `/admin*` wird nichts gesendet",
  der Seitenaufruf aus einem Layout-Effekt über `PublicLayout` UND Admin,
  `page_not_found` fällt weg (404 = Seitenaufruf unter dem angefragten
  Pfad).
- Die Aktion ist die rohe Eingabe, nicht eine Fachaktion: ein
  Schriftkunde-Leser hat oft nichts zu klicken, und dann bedeuten beide
  Seiten dasselbe. Ehrlich benannt: weil schon 4 px Mausweg reichen, heißt
  „Aktion" praktisch „ein Mensch mit Zeiger oder Finger" — die Kachel sagt
  das so („…und dabei Maus, Finger oder Tastatur benutzt"), nicht
  „…und etwas getan".
- Der Eigner zählt nicht mit: Stummschaltung auf `/admin*` ist gesetzt;
  ob er auch auf öffentlichen Seiten ausgenommen wird, ist §11 E8.
- API: `plausible_api_key`, `plausible_site_id`, `plausible_api_url` in
  `core/config.py`; `PLAUSIBLE_TIMEZONE` = Zeitzone der Plausible-Site (die
  Stats-API antwortet am 2026-12-18 mit `+01:00`, den IANA-Namen liest der
  Eigner ab); `ENGAGED_SINCE` setzt der Lese-PR.
- Zeitplan: der Tracker-PR geht ZUERST (§10 PR 1), weil die Kachel erst 28
  volle Tage danach umschaltet; was die Kachel bis dahin zeigt, ist §11 E9.
- Erwartung: ~10 Besucher/Tag, Absprung 60 %, 214 s Besuchsdauer (30 Tage
  bis 2026-12-09) — vermutlich 4–6 engagierte je Tag.

**Verworfen:**

- **Absprungrate als „engagiert"** (anyplot #13088, dort selbst abgelöst) —
  ein einziges Nicht-Seitenaufruf-Event hebt den Absprung auf.
- **`stayed_10s` interaktiv senden** — die öffentlichen Plausible-Zahlen
  änderten rückwirkend ihre Bedeutung.
- **Den Besuch im Browser speichern** (localStorage, Session-Cookie) — der
  Besuch lebt im Speicher, wie bei anyplot; sonst fiele „keine Cookies".

## 7. Säule D — die öffentliche Seite `/statistik`

**anyplot:** `/stats` in der Kopf-Navigation, drei Kacheln
(`VisitorsTile`, `MachineReadersTile`, `SharedLinksTile`) über dem
Katalog-Teil; je Kachel eigener Abruf, `public, max-age=300,
stale-while-revalidate=3600` an der Kante, 1 h Prozess-Cache mit
Stampede-Sperre, Status `ok` · `not_configured` · `unavailable`; jeder
Leser verträgt die ältere und die neuere API-Form.

**Empfehlung.**

- Route `/statistik` (deutsch wie alle Routen in `app/src/routes/paths.ts`),
  Footer-Link „Statistik" neben „Impressum"; Zeile in der Routentabelle von
  `docs/concepts/design-system.md` und `docs/reference/frontend-stack.md`
  §2. `noindex` wie die Fehlerseiten seit #708 — die Seite handelt von der
  Website, nicht von der Schrift, und ihre vorgerenderte Fassung trüge
  ohnehin keine Zahlen; damit kein Sitemap- und kein `llms.txt`-Eintrag.
- API: `GET /stats/visitors`, `/stats/machine-readers`,
  `/stats/shared-links` (öffentlich, in `PUBLIC` von
  `tests/test_api_public_surface.py`), neue Konstante
  `STATS_CACHE = "public, max-age=300, stale-while-revalidate=3600"` in
  `api/http.py` — nicht `CACHE_CONTROL`, dessen `s-maxage=86400` die
  Zahlen einen Tag einfröre. Prozess-Cache 1 h mit Hintergrund-Erneuerung;
  Fehler werden nie gecacht.
- Gestaltung nach `docs/concepts/design-system.md`, NICHT als Kopie:
  `PageContainer width="text"`, `PageHeader` „Die Seite in Zahlen", Intro in
  `Prose` (was gezählt wird, nichts Persönliches, Link aufs öffentliche
  Plausible-Dashboard und den Datenschutz-Absatz). Je Kachel ein
  Tagesstreifen als Bild mit EINEM Namen („Besuche je Tag, 21. Nov. bis
  18. Dez. 2026, höchster Tag 9"), keine 28 Tab-Stopps, die Tageszahlen
  sichtbar in einer Aufklapp-Tabelle „Tageswerte" (§9.3/§9.4:
  44-px-Ziele, keine Zahl nur im Tooltip); Balken mit ≥ 3:1 gegen das
  Papier (`styles/paper.test.ts`); Hinweise als `InfoHint`; Zahlen
  `de-DE` (`60.932`, nie `60.9K`); Kachel-Reihenfolge Besuche ·
  Maschinenleser · Geteilte Links.
- Keine Seiten-Sperre: Kopf und Intro stehen sofort, jede Kachel lädt und
  scheitert für sich (anyplots Seite blendet alle drei aus, wenn ihr
  Katalog-Abruf scheitert — das wird nicht kopiert).

**Verfallsregel je Kachel.**

| Kachel | Zustand | Die Kachel zeigt |
|---|---|---|
| alle | lädt | reservierte Streifenhöhe + „Zahlen werden geladen …" |
| alle | Abruf scheitert, kein JSON, fremde Form | „Diese Zahlen sind gerade nicht verfügbar." — die anderen Kacheln unberührt |
| Besuche | kein Schlüssel (`not_configured`) oder Plausible antwortet nicht | Satz oben + Link auf das öffentliche Plausible-Dashboard |
| Besuche | Fenster beginnt vor `ENGAGED_SINCE`, oder die zweite Abfrage scheitert | eindeutige Besucher je Tag, Kopfzeile ohne „zehn Sekunden" |
| Besuche | ein Tag ohne Zahl im gezählten Fenster | Boden-Balken, „nicht gezählt" in der Tabelle, aus beiden Summen heraus |
| Maschinenleser | Tabelle fehlt (Migration noch nicht gelaufen) → `unavailable` | Satz oben |
| Maschinenleser | noch kein Urteil verdrahtet (alles unverifiziert) | EINE neutrale Zeile „nach Anbieter: …", nichts wird „nicht verifiziert" genannt |
| Geteilte Links | `ok`, null Teilungen | Streifen aus Böden, „Im Zeitraum noch nicht geteilt." |
| Geteilte Links | ältere API-Form ohne `verified` | neutrale Zeile „nach Plattform: …" |

Die neutrale Zeile ist zugleich der Schutz vor einem halben Ausbau: solange
kein einziger Abruf ein Urteil trägt, behauptet die Seite keins.

**Verworfen:** ein Kopf-Navigationseintrag (§6 des Design-Systems bindet
drei Bereiche); anyplots `DayStrip` mit fokussierbaren Bildern und
Tooltip-Zahlen (bricht §9.4); `/stats` als Pfad der Seite (alle Routen
sind deutsch) — ein `301` von `/stats` auf `/statistik` in nginx kostet
eine Zeile und bleibt im Bau-PR offen.

## 8. Datenschutz und Impressum

### 8.1 Gemessen am 2026-12-18

Headless Chrome 131 (Playwright) gegen `https://kurrentschrift.ink/` und
`/schriftkunde`, frischer Kontext, öffentliche GETs:

- **Cookie `cf_clearance`** auf `.kurrentschrift.ink`, `HttpOnly`, ein Jahr
  gültig, gesetzt von `POST /cdn-cgi/challenge-platform/h/g/jsd/oneshot/…` —
  Cloudflares **JavaScript Detections**, deren Skript
  (`/cdn-cgi/challenge-platform/scripts/jsd/main.js`) die Kante in jede
  HTML-Antwort spritzt. Bot Fight Mode ist aus; JS Detections laufen
  trotzdem.
- **RUM-Beacon:** der Browser lädt `beacon.min.js` von
  `static.cloudflareinsights.com` (200) und schickt
  `POST /cdn-cgi/rum` (204) — Cloudflare Web Analytics.
- Die HTML-Antwort selbst setzt kein Cookie; Plausible sendete im Test
  nichts (es verweigert `navigator.webdriver`).

Damit stimmen heute zwei Sätze der Seite nicht: „keine Cookies"
(`privacy.intro`) und „Dein Browser spricht nur mit uns, nicht mit einem
fremden Server" (`privacy.analyticsBeforeLink`). Rechtlich ist der
Unterschied zwischen beiden groß: `cf_clearance` kann sich für EU-Besucher
auf die Ausnahme „unbedingt erforderlich" berufen (in Deutschland § 25
Abs. 2 TDDDG, Sicherheit des Dienstes), das RUM-Beacon von einem fremden
Host als reine Leistungsmessung nicht. Das ist unabhängig von diesem
Vorschlag; darum steht S3 (§9) **sofort** an, vor jedem PR, und nicht erst
mit PR 1 (§11 E6).

### 8.2 Textänderungen in `app/src/locales/de/impressum.ts`

Form bleibt: sechs kurze Absätze, keine Zwischentitel (Autor, 2026-09-03).
Jede Änderung geht in den PR, der das Gezählte einführt; `npm run
prerender` im selben Push (`/write-docs` „Shortening a text"). Neue Schlüssel
brauchen ihre Zeile in `impressumBody` (`app/src/lib/seo/prerender.ts`).

- **`intro`** — bei E6 Option A unverändert. Bei Option B:
  „Wer diese Seiten besucht, bleibt unbehelligt: kein Konto, keine eigenen
  Cookies, kein Verzeichnis der Besucher. Nur Cloudflare, die Schutzschicht
  vor der Seite, legt ein Cookie ab (`cf_clearance`), mit dem es Menschen
  von Programmen unterscheidet; es läuft nach einem Jahr ab. Verantwortlich
  für die Datenverarbeitung ist der oben genannte Betreiber."
- **`data`** — „Zweierlei" wird „Einiges", und am Ende kommt hinzu (mit
  PR 3 bzw. PR 4): „Zwei Zähler schließlich führt die Datenbank, beide ohne
  IP-Adresse und ohne Browser-Kennung. Teilt jemand einen Link auf diese
  Seite in einem Messenger oder sozialen Netz, holt dieser Dienst ein
  Vorschaubild; gezählt wird je Tag, Dienst und Seite. Liest ein Programm
  eine Seite — eine Suchmaschine, ein KI-Assistent, ein anderer Crawler —,
  wird je Tag, Anbieter und Art gezählt. Bei beiden steht dabei, ob
  Cloudflare den Abrufer als den bestätigt hat, der er zu sein behauptet.
  In keiner dieser Tageszahlen steckt eine Person; sie bleiben ohne Frist
  stehen." (Letzter Halbsatz je nach §11 E5.)
- **`analyticsBeforeLink`** (mit PR 1) — „Und gezählt wird, was sich ohne
  Namen zählen lässt: Seitenaufrufe und Besuche — und ob ein Besuch zehn
  Sekunden lang im Vordergrund war und dabei jemand Maus, Finger oder
  Tastatur benutzt hat. Gezählt wird davon
  nur ja oder nein und welche Art, nie was getippt wurde oder wo. Dafür
  sorgt Plausible — ohne Cookies, ohne Kennung, die dich über fremde Seiten
  oder über den Tag hinaus wiedererkennt, und ohne dass deine IP-Adresse
  dort gespeichert würde. Eingebunden ist es über einen eigenen Weg auf
  dieser Domain: Für die Zählung spricht dein Browser nur mit uns, nicht mit
  einem fremden Server. Die Zählung steht " — „nicht Personen" fällt, weil
  die Kachel Besucher zählt; „über den Tag hinaus" ist Plausibles tägliche
  Salz-Rotation.
- **`analyticsAfterLink`** (mit PR 7) — „ — wer mag, sieht genau das, was
  ich sehe. Aufbereitet, mit den geteilten Links und den lesenden
  Programmen, stehen die Zahlen auf der " + neuer Link-Schlüssel
  `statsLinkText: 'Statistik-Seite'` → `/statistik` + „."
- **`hosting`** (mit PR 3) — nach dem Cloudflare-Satz einfügen: „Cloudflare
  sagt der Seite bei jeder Anfrage, ob sie von einem Programm kommt, das es
  als bekannten Bot bestätigt hat, und von welcher Art; behalten wird nur
  dieses Urteil."
- **`basis`** — unverändert. Der Satz ist wörtlich vom Autor; „wie oft sie
  gelesen wird" deckt Lesen durch Programme und Teilen als Lesespur. Will
  er „und geteilt" ergänzen, ist das seine Formulierung.
- **`rights`** — unverändert. anyplots Satz „Zeilen lassen sich nicht
  einzeln löschen" wird nicht übernommen: direkt nach dem Versprechen,
  löschen zu lassen, liest er sich als Verweigerung, und die neuen Zähler
  enthalten nichts, was eine Person betrifft.
- **`lastUpdated`** — Monat des jeweiligen PRs.
- **Anker:** die Absätze `data` und `analytics*` bekommen in
  `ImpressumView.tsx` die `id`s `zaehlung` und `geteilte-links`, damit die
  Kacheln darauf verlinken.

Nicht übernommen aus anyplots Rechtsseite (#13182/#13203): Tabellenform,
Feedback-/KI-Sätze (Leitsatz „keine KI-Offenlegung"), Turnstile.

## 9. Eigner-Schritte (produktionsberührend)

Jeder Schritt braucht die ausdrückliche Bestätigung in der Sitzung
(CLAUDE.md). Code-PRs funktionieren vorher, zeigen dann aber „nicht
verfügbar" oder die neutrale Zeile.

| # | Schritt | Wo | Vor welchem PR |
|---|---|---|---|
| S3 | JavaScript Detections und Web Analytics (RUM) abschalten — bei §11 E6 Option A — und mit dem Probe aus §8.1 nachmessen | Cloudflare | **sofort**, vor allem anderen: `privacy.intro` ist heute falsch |
| S1 | **Tor:** zuerst prüfen, ob die Free-Zone `cf.verified_bot_category` in einer Transform-Rule anbietet; ja → eine Regel, Ausdruck `true`, Set `X-Verified-Bot-Category` ← Feld, Phase `http_request_late_transform`; nein → das Regelpaar `cf.client.bot` / `not cf.client.bot` aus §3. Das Ergebnis wählt das Schema von PR 3 | Cloudflare, Zone `kurrentschrift.ink` | PR 2 |
| S2 | Apex-Worker aus der gespiegelten `.js` neu deployen (drei Header-Löschungen) | Cloudflare Workers | direkt nach PR 2 |
| S4 | Plausible: Ziel `stayed_10s`, Eigenschaften `input`, `actions`; `page_not_found` + `path`/`source` löschen, sobald nichts mehr ankommt; Site-Zeitzone ablesen | plausible.io | nach PR 1 |
| S5 | Historie von `bots.kurrentschrift.ink` als CSV exportieren, Site danach löschen (§11 E7) | plausible.io | PR 3 |
| S6 | Prüfen, ob der Plausible-Tarif die Stats-API enthält; Schlüssel anlegen — er gilt kontoweit, liest also auch anyplots Sites, darum nur als Secret und nie im Repo; Secret `PLAUSIBLE_API_KEY` anlegen (nie mit `echo`), Accessor für den Laufzeit-Account | plausible.io, Secret Manager | PR 6 (Cloud Run verweigert einen Deploy mit fehlendem Secret, `api/cloudbuild.yaml`) |
| S7 | Migrationen `0033`/`0034` laufen über den `kurrentschrift-migrate`-Job im Deploy | — (automatisch, aber geteilte DB) | PR 3, PR 4 |
| S8 | Tag-eins-Prüfung: gefälschter Header auf `kurrentschrift.ink/impressum` landet unverifiziert; ein direkter Abruf von `api.kurrentschrift.ink/seo-proxy/…` mit selbst gesetzten `X-Prerender-*` landet `synthetic`; eine Slack-/LinkedIn-Vorschau landet verifiziert | Prüf-Abruf + Admin-Detail | nach PR 4 |
| S9 | Secret `SEO_HOP_SECRET` anlegen (Zufallswert, nie mit `echo`) und an App- UND API-Dienst hängen, Accessor für beide Laufzeit-Accounts — ein neues Geheimnis, nicht das Origin-Geheimnis (§3 Teil 3) | Secret Manager, Cloud Run | PR 2 (App) bzw. PR 3 (API) — Cloud Run verweigert einen Deploy mit fehlendem Secret |

## 10. Bauplan

Sieben PRs, jeder für sich auslieferbar; jeder mit Changelog-Fragment,
Glossar-Nachzug („(geplant)" fällt) und Status-Nachzug hier.

1. **Besucher-Tracker** — manueller Seitenaufruf, geschlossene Events,
   Admin-Stummschaltung, `formSubmissions: false`, `stay.ts`/`useStay.ts`,
   `stayed_10s` nicht-interaktiv, `page_not_found` raus; Datenschutz
   `intro`/`analyticsBeforeLink`. Prüft: Vitest-Port der anyplot-Tests,
   `/verify-frontend`, Plausible zeigt `stayed_10s` ab Tag 1, `/admin`
   verschwindet aus den Seiten. ZUERST, weil das 28-Tage-Fenster läuft.
2. **Urteils-Weg** (nach dem Tor S1) — Worker löscht die drei Header,
   `@seo_proxy` setzt `X-Prerender-Bot-Category`, `X-Prerender-Source` und
   `X-Prerender-Proof` (envsubst-Template, `SEO_HOP_SECRET` am App-Dienst
   nach S9), Doku der Regel in `infra/cloudflare/README.md`. Kein Lesecode,
   keine `$prerender`-Maps. Prüft: nginx-Test aus dem Konfig-Text
   (`tests/test_app_crawler_path.py` erweitert: jeder Sprung trägt die drei
   Header, `run.app` → `synthetic`, `SEO_HOP_SECRET` steht im
   Envsubst-Filter), Worker-Test der Löschungen.
3. **Maschinenleser-Zähler** — `api/verdict.py`, Migration
   `0033_machine_reads_daily` mit `source`, Middleware statt
   `record_bot_fetch`, `hosting`-Satz, Bot-Site stillgelegt,
   `crawler-richtlinie.md` §3 und `frontend-stack.md` §6 neu, Glossar
   „Bot-Site" als abgelöst. Prüft: `/verify-migrations`, Middleware-Tests
   (Browser schreibt nichts, kein Text im Schlüssel, nur Produktion, eine
   Probe über `run.app` landet `synthetic`, ein gefälschter Header über
   Kante und Worker landet unverifiziert, `/seo-proxy` ohne gültigen
   `X-Prerender-Proof` landet `synthetic` und seine `X-Prerender-*`
   werden ignoriert, auch bei leerem Geheimnis).
4. **Geteilte Links** — `/og/{page}.png` mit `no-cache`, `og.png` im
   API-Image, absolute API-URLs in `prerender.ts`/`index.html`, Migration
   `0034_link_shares` mit `source`,
   `api/shared_links.py`, `data`-Absatz. Prüft: `/verify-migrations`,
   Port von anyplots `test_shared_links.py`, `cf-cache-status`/`age` auf
   der neuen URL nach dem Deploy.
5. **Lese-API für Maschinen und Teilungen** — `/stats/machine-readers`,
   `/stats/shared-links`, `STATS_CACHE`, Prozess-Cache, reservierte
   Admin-Detailroute je §11 E4. Prüft: `/verify-api`,
   `test_api_public_surface.py`.
6. **Lese-API für Besuche** — `/stats/visitors` über die Stats-API v2,
   `ENGAGED_SINCE`, Secret in `--update-secrets`. Prüft: Port der neun
   anyplot-Fälle (`tests/test_api_stats.py`).
7. **Die Seite** — `/statistik`, drei Kacheln, Footer, `seo.ts`
   (`noindex`), Prerender, Design-System-Routenzeile, `analyticsAfterLink`
   mit Link. Prüft: `/verify-frontend` (Typ-Boden, Touch-Ziele,
   Tastatur, CVD), `seoCoverage.test.ts`, je Kachel ein Seiten-Test, in dem
   nur ihr Abruf scheitert.

## 11. Offene Entscheidungen

Je Frage die Empfehlung zuerst.

**E1 — Wo wird eine Teilung gezählt?**
(A) Am Vorschaubild, das künftig die API je Seite ausliefert
(`https://api.kurrentschrift.ink/og/{page}.png`, `no-cache`) — **empfohlen**: Urteil ohne fälschbare
Kopie, Seite in der URL, anyplot-gleich. (B) Am Seitenabruf des
Vorschau-Abrufers am `/seo-proxy` — keine neuen Bild-URLs, aber Urteil nur
über die nginx-Kopie und Neuabrufe ohne Teilung zählen mit. (C) Vorerst gar
nicht; Kachel ohne Teilungen.

**E2 — Wo liegen die Maschinenleser-Zahlen, ohne BigQuery?**
(A) Tageszähler `machine_reads_daily` in Postgres, von der API geschrieben —
**empfohlen**: keine GCP-Infrastruktur, dasselbe Muster wie die
Teilungen; nginx-Alleinantworten bleiben ungezählt. (B) Inhaltsfreie
JSON-Zeilen nach stdout (API + nginx), gelesen über die Cloud-Logging-API
aus `_Default` (30 Tage reichen für 28) — zählt auch `robots.txt` & Co.,
braucht aber `logging.viewer` für den Laufzeit-Account und einen
Logging-Client. (C) anyplots BigQuery-Kette — volle Parität, acht
Eigner-Schritte.

**E3 — Was ist „die Aktion" bei engagierten Besuchen?**
(A) Jede echte Eingabe (Maus ≥ 4 px, Druck, Klick, Berührung, Taste,
Mausrad) — **empfohlen**: zählt den Schriftkunde-Leser, gleiche Bedeutung
wie anyplot. (B) Eine Fachaktion (Übungsblatt geladen, Wort in der
Federprobe geschrieben, Quiz begonnen, Lesetafel gebaut) — verliert die
reinen Leser. (C) A für die Kachel, dazu die Fachaktionen als eigene
Plausible-Events (einmal je Besuch, nur geschlossene Werte) — mehr
Auskunft, ein Event-Katalog mehr zu pflegen.

**E4 — Was ist öffentlich, was nur für den Eigner?**
(A) Alle drei Kacheln öffentlich wie anyplot, mit Plattform- und
Publikums-Aufschlüsselung; `other` (unbekannte Abrufer) und die
Anbieter-Matrix nur in einer reservierten JSON-Route
(`/stats/detail`, `require_admin`) ohne eigene Oberfläche — **empfohlen**.
(B) Öffentlich nur die Summen je Kachel, jede Aufschlüsselung im Admin
neben `/admin/eigenhand`. (C) Die ganze Seite nur im Admin.

**E5 — Wie lange bleiben die Tageszähler stehen?**
(A) Unbefristet — **empfohlen**: eine Zeile trägt Tag, geschlossene Namen
und eine Zahl, keine Person; Jahresvergleiche bleiben möglich. (B) 13
Monate, ein Aufräum-Job im Deploy. (C) 30 Tage wie die Protokolle — nur
das Fenster der Kachel.

**E6 — Cloudflares Cookie und Beacon (§8.1)?**
(A) JavaScript Detections und Web Analytics abschalten; „keine Cookies"
und „nur mit uns" werden wieder wahr — **empfohlen**: das Urteil
(`cf.verified_bot_category`) hängt nicht an den JS Detections, Plausible
zählt bereits, und das Beacon von einem fremden Host fällt unter keine
Ausnahme für unbedingt Erforderliches (§ 25 Abs. 2 TDDDG). Sofort, als
Schritt S3, unabhängig von jedem PR. (B) Beides lassen und im Datenschutz
benennen (Text in §8.2 `intro`, dazu ein Satz zum Beacon) — für das Beacon
dann mit einer Einwilligungsfrage, die die Seite heute nicht kennt.

**E7 — Was wird aus `bots.kurrentschrift.ink`?**
(A) Im Zähler-PR stilllegen, nach dem CSV-Export — **empfohlen**: 18
Events in 14 Tagen, und sie schickt Crawler-IPs und mit `asset_fetch.key`
den frei eingegebenen Worttext an einen Dritten. (B) 28 Tage parallel
laufen lassen und vergleichen, dann stilllegen.

**E8 — Zählt der Eigner auf den öffentlichen Seiten mit?**
(A) Ein Schalter auf der Admin-Seite setzt im Browser des Eigners ein
Merkzeichen im `localStorage` (kein Cookie, nur auf diesem Gerät), und mit
ihm sendet die Seite nichts an Plausible — **empfohlen**: seine Prüfrunden
über Tafel und Federprobe sind bei ~10 Besuchern am Tag ein spürbarer
Anteil; die Datenschutz-Aussage bleibt wahr, weil Besucher das Zeichen nie
bekommen. (B) Stumm nur auf `/admin*`, öffentliche Seiten zählen ihn mit —
einfacher, seine Besuche stehen in den Zahlen. (C) Plausibles eigener
Ausschluss (`plausible_ignore` im `localStorage`, von Hand gesetzt) — gleich
wirksam wie A, aber ohne Knopf und leicht vergessen.

**E9 — Was zeigt die Besuche-Kachel, bevor `ENGAGED_SINCE` das ganze
Fenster deckt?**
(A) Die Seite geht erst live, wenn das Fenster voll ist (PR 7 rund 28 Tage
nach PR 1), bis dahin bauen PR 2–6 — **empfohlen**: die Seite startet mit
der Zahl, für die sie gebaut ist, und PR 1 läuft ohnehin zuerst. (B) Sie
startet sofort mit „Besuche" (eindeutige Besucher) und schaltet von selbst
um, wie anyplot — früher sichtbar, aber die Hauptzahl wechselt nach vier
Wochen ihre Bedeutung. (C) Sie zeigt engagierte Besuche über das kürzere
Fenster seit `ENGAGED_SINCE` („seit 21. Dezember") und wächst auf 28 Tage —
keine falsche Zahl, aber ein Sonderfall im Code und in der Kopfzeile.

Keine Weiche mehr ist die Herkunft `source`: sie ist übernommen (§3 Teil 4),
weil ohne sie die eigenen Proben die öffentliche Zahl stellen.
