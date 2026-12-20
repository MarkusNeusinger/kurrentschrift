# Statistik-Seite — geteilte Links, Maschinenleser mit Cloudflare-Urteil, engagierte Besuche

> **Status (2026-12-20): teil-umgesetzt.** Gebaut ist PR 1, der
> Besucher-Tracker (§6, §10): Seitenaufruf von Hand an einer Stelle,
> `stayed_10s`, nichts auf `/admin*`, `page_not_found` entfernt. Gebaut
> ist auch PR 2, der Sprung-Weg (§3, §10): nginx schickt Urteils-Kopie,
> `live`/`synthetic` und Sprung-Beweis mit, der Apex-Worker löscht die
> Client-Kopien (wirksam nach S4). Gebaut ist auch PR 3, die
> Maschinenlese-Zeilen (§4, §10): `api/verdict.py` liest Urteil und
> Sprung-Beweis, API und nginx schreiben je Maschinen-Anfrage eine
> inhaltsfreie Zeile, die Views liegen in `api/telemetry/views/`, die
> Bot-Site ist im Code stillgelegt. Gebaut ist auch PR 4a, die API-Hälfte
> der geteilten Links (§5, §10): `GET /og/{page}.png`, die Tabelle
> `link_shares` (Migration `0033`) und `api/shared_links.py`. Gebaut ist
> auch PR 4b, die App-Hälfte (2026-12-20): `og:image` zeigt je Seite auf
> diese URLs, der Teilungs-Satz steht im Impressum. Gebaut ist auch PR 5,
> die Lese-API für Maschinen und Teilungen (2026-12-20): öffentlich
> `GET /stats/machine-readers` und `GET /stats/shared-links`, für den
> Eigner `GET /stats/detail`, BigQuery über den REST-Weg
> (`api/machine_reads_query.py`), der Prozess-Cache mit negativer
> Kurz-Speicherung (`api/stats_cache.py`). Gebaut ist auch PR 6, die
> Lese-API für Besuche (2026-12-20): öffentlich `GET /stats/visitors` über
> die Plausible-Stats-API v2 (`api/plausible_visitors.py`), engagierte
> Besucher ab `ENGAGED_SINCE` = 2026-12-20 (gemergt nach S12, live seit
> 2026-12-20). Gebaut ist auch PR 7, die Seite (2026-12-20): `/statistik`
> mit drei Kacheln, verlinkt nur im Footer und aus dem Impressum,
> `noindex`, `301` von `/stats` — live seit 2026-12-20 und nachgemessen
> (301, `noindex`, alle drei Kacheln `ok`, keine Konsolenfehler). Offen
> sind nur noch die Tag-eins-Prüfungen S13 (b), (c), (e) und die gefilterte
> Googlebot-Probe zu (a) (§9). **Alle neun Weichen hat der Eigner am 2026-12-19 entschieden** (§11); das
> Doc ist damit der Bauplan, nicht mehr eine Vorlage zur Wahl. Auftrag
> (2026-12-10): „wie bei anyplot, dass ich Shares und so in den Stats sehen
> kann … gesichert / nicht gesichert über Cloudflare … und das mit den aktiv
> 10 s … mit Aktion" und „Stats-Seite öffentlich wie bei anyplot". Gebaut wird
> anyplots Endstand mit voller Parität bei den Maschinenlesern (Log-Zeilen →
> Cloud Logging → BigQuery, §4), geteilten Links am Vorschaubild der API
> (§5), engagierten Besuchen aus Plausible (§6) und einer öffentlichen Seite
> in ihrer endgültigen Form vom ersten Tag an (§7). Drei Verbesserungen
> gegenüber anyplot sind übernommen: ein Sprung-Beweis
> `X-Prerender-Proof`, ohne den kein Crawler-Sprung öffentlich zählt, ein
> fälschungsfester Free-Plan-Ersatz für das Urteil und `private, no-store` statt
> fünf Minuten auf dem Vorschaubild (§3, §5). Wird ein PR aus §10 gebaut,
> wechselt der Status im selben PR auf `teil-umgesetzt` — Kopf hier und
> Status-Zelle in [`../index.md`](../index.md).

## 1. Ziel und Nicht-Ziele

**Ziel.** Eine öffentliche Seite `/statistik`, die drei Fragen über die
letzten 28 Tage beantwortet, jede in einer eigenen Kachel:

1. **Wie viele Menschen haben hier wirklich gelesen?** — engagierte Besuche:
   zehn Sekunden im Vordergrund UND mindestens eine echte Eingabe (§6).
2. **Welche Programme haben gelesen, und welche davon hat Cloudflare als die
   bestätigt, die sie zu sein behaupten?** — Maschinenleser, verifiziert /
   nicht verifiziert (§4).
3. **Wie oft wurde ein Link auf die Seite geteilt, wo, und welche Seite?** —
   geteilte Links, mit demselben Cloudflare-Urteil (§5).

Die Seite selbst ist die vierte Säule (§7). Die Mechanik folgt anyplots
Endstand (Belege je Säule), angepasst an das, was hier anders ist: zehn
statt 3 900 Seiten, ein statisches Vorschaubild, eine Free-Plan-Zone, ein
bindendes Design-System.

**Nicht-Ziele.**

- **Keine Fach-Nutzungsstatistik** (welche Werkzeuge wie oft benutzt werden,
  anyplots `ui_feature`): kann später dazukommen, gehört nicht zu den vier
  Säulen (§11 E3).
- **Kein „Bestand in Zahlen"** (Buchstaben je Vorlage, Laufformen): das
  berührt den Open-Core-Vorbehalt (`docs/reference/quellen-und-rechte.md`
  §5). Die Seite trägt nur Zähler über Besuche und Abrufe.
- **Kein MCP-Zähler** — es gibt hier keinen MCP-Server.
- **Kein Eintrag in der Kopf-Navigation** — die drei Bereiche sind bindend
  (`docs/concepts/design-system.md`); die Seite hängt im Footer wie
  `/impressum`.
- **Keine Plausible-Einbettung** (iframe des öffentlichen Dashboards) — das
  holte einen fremden Server in jeden Seitenaufruf.
- **Nicht Teil davon:** anyplots `$prerender`-Maps (#13073) — eine
  Auslieferungs-Entscheidung, keine Zählfrage (§3, letzter Absatz).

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
  `X-Forwarded-For` (`api/analytics.py`, Middleware in `api/main.py`), und
  `asset_fetch` schickt den angefragten Worttext als `key` mit
  (`classify_asset`, `track_asset_fetch`) — freie Eingabe bei einem
  Dritten. Gemessen am 2026-12-18 über die Stats-API: **18 Events in 14
  Tagen** (2026-12-04 bis 12-17; 10 `bot_fetch`, 8 `asset_fetch`) —
  Plausible verwirft Rechenzentrums-Adressen, die Site sieht fast nichts.
- Das Vorschaubild ist EINE statische Datei `/og.png` aus nginx, 7 Tage
  Cache, an der Kante gecacht (`app/nginx.conf` Regex-Location für
  statische Endungen; `app/src/lib/seo/prerender.ts` `OG_IMAGE`). Ein
  Vorschau-Abruf erreicht keinen Code, der zählen könnte.
- **Kein Cloudflare-Urteil im Code:** keine Datei liest
  `X-Verified-Bot-Category`, keine Transform-Rule setzt es, und der
  Apex-Worker klont jeden Client-Header außer `X-Origin-Secret`
  (`infra/cloudflare/kurrentschrift-api-proxy.js`).
- Keine BigQuery-Nutzung, keine Log-Senke, kein Plausible-Stats-Schlüssel.

**Was die Recherche vom 2026-12-10 inzwischen überholt hat.**

- `AI_AGENTS` ist seit #698 wieder anyplots Tabelle (55 Zeilen, Art `seo`).
- Die `$is_bot`-Map ist seit #698 wieder byte-gleich mit anyplot;
  `@seo_proxy` hat die Zeitgrenzen 3 s / 10 s / 10 s. anyplots
  `$prerender`-Maps sind bewusst nicht portiert.
- Bytespider ist nicht mehr ausgesperrt (robots.txt und Kante, #698).
- Bot Fight Mode ist seit dem 2026-12-10 AUS (Eigner). Am Cookie-Befund
  ändert das nichts (§8.1). Die drei Stellen in
  `docs/reference/frontend-stack.md`, die ihn noch als aktiv nannten, sind
  seit 2026-12-20 nachgezogen.
- Seit #709 ist jeder anonyme Nicht-GET-Rumpf auf 64 KiB begrenzt
  (`api/body_limit.py`). Dieser Plan legt keine Rumpf-Route an: Besucher-
  Events gehen über den Plausible-Worker, gezählt wird bei GETs.
- Zeilenangaben der Recherche zu `app/nginx.conf`, `api/main.py` und
  `api/analytics.py` sind verschoben; dieses Doc nennt Datei und Element.

## 3. Gemeinsamer Unterbau: das Cloudflare-Urteil und der Sprung-Beweis

Säule A und B hängen am selben Signal. **Verifiziert** heißt: Cloudflare hat
den Abrufer (IP/ASN + User-Agent oder Signatur) als den Bot erkannt, der er
zu sein behauptet. **Nicht verifiziert** ist kein Urteil gegen den Abruf —
WhatsApp und Signal holen die Vorschau vom Telefon des Absenders, und das
kann niemand bestätigen.

**anyplot** (#12864, #12962, #13053, #13074): eine Transform-Rule setzt
zonenweit `X-Verified-Bot-Category` aus `cf.verified_bot_category`; ein Set
mit leerem Wert entfernt den Header. nginx kopiert das Urteil auf seinem
Sprung zur API in `X-Prerender-Bot-Category`, die API glaubt die Kopie auf
Sprung-Pfaden; der Apex-Worker löscht beide Header; ein `*.run.app`-Host ist
`synthetic`.

**anyplots Mechanismus ist nie auf einer Free-Zone gelaufen:** die Zone
`anyplot.ai` wechselte am 2026-11-09 auf Pro, am selben Tag kam die Regel
(anyplot `infra/cloudflare/README.md`). Ob der Free-Plan
`cf.verified_bot_category` in einer Transform-Rule liefert, ist ungeprüft —
und im Dashboard nicht entscheidbar: dass der Editor das Feld annimmt,
beweist nicht, dass Free es füllt. Darum hängt **kein PR an der Antwort**:
`verified_category` ist eine Obermenge (Cloudflares Kategorie-Strings
plus `verified`), und entschieden wird am ersten Tag (§9 S13): tragen die
`page`-Zeilen von Googlebot ein Urteil, bleibt die eine Regel, sonst
kommt das Regelpaar aus Teil 1.

**So wird es gebaut, fünf Teile:**

1. **Transform-Rule** (Eigner, §9 S2), Ausdruck `true`, Set
   `X-Verified-Bot-Category` ← `cf.verified_bot_category`. Weil der Ausdruck
   jede Anfrage trifft, überschreibt oder entfernt die Regel jeden vom
   Client mitgebrachten Wert. **Ersatz, falls Free das Feld nicht hat:**
   zwei Regeln, die zusammen wieder jede Anfrage treffen — `cf.client.bot`
   → Set statisch `verified`, `not cf.client.bot` → Header entfernen. Mit
   dem Wert `verified` fällt die Publikums-Faltung (§4) auf `kind` aus
   `AI_AGENTS` zurück, und „Vorschau" erkennt man an den `SHARE_TOKENS`
   des User-Agents (§5), nicht an der Kategorie `Page Preview` — derselbe
   Code trägt beide Fälle.
2. **Apex-Worker** `infra/cloudflare/kurrentschrift-api-proxy.js` löscht
   `X-Verified-Bot-Category`, `X-Prerender-Bot-Category` und
   `X-Prerender-Source` (Eigner deployt, §9 S4) — ein Worker-Unterabruf
   derselben Zone überspringt die Transform-Rules.
3. **`@seo_proxy`** in `app/nginx.conf` setzt per `proxy_set_header` (das
   ersetzt einen gleichnamigen Client-Header) drei Header:
   `X-Prerender-Bot-Category` aus dem eingehenden Urteil,
   `X-Prerender-Source` = `live` nur, wenn das Site-Gate die Anfrage als
   von der Kante kommend erkannt hat (`$origin_gate_match` = 1 aus
   `app/origin-gate.conf.template`) UND der Host nicht auf `.run.app`
   endet, sonst `synthetic`. Der Host allein reicht nicht:
   `kurrentschrift.ink` ist ein Cloud-Run-Domain-Mapping
   (`infra/cloudflare/README.md`), also auch ohne Cloudflare erreichbar —
   heute schließt das scharfe Site-Gate diesen Weg. Nach seinem Rückbau
   (`ORIGIN_GATE=off`, das Geheimnis bleibt am Dienst) wäre er offen,
   zählte aber weiter `synthetic`: `$origin_gate_match` wird in jedem
   Modus berechnet (präzisiert beim Bau von PR 2). Fehlt `ORIGIN_SECRET`
   am Dienst, oder halten Kante und Dienst während einer Rotation
   verschiedene Werte, wird eben nichts `live` gezählt statt Gefälschtes.
   Diese Abhängigkeit steht im Rückbau-Block des README. Dazu **`X-Prerender-Proof`** = das
   Sprung-Geheimnis `SEO_HOP_SECRET` (§9 S3), eingesetzt wie
   `ORIGIN_SECRET` über das envsubst-Template: in `app/Dockerfile` ein
   eigenes `ENV SEO_HOP_SECRET=""` (envsubst ersetzt nur Namen, die in der
   Umgebung stehen; ohne Vorgabe startete nginx nicht) und der Filter
   `NGINX_ENVSUBST_FILTER` um genau diesen Namen erweitert; der
   App-Image-Job in `.github/workflows/ci.yml` bootet ohne das Geheimnis.
   Ans Laufen kommt es über `--update-secrets=SEO_HOP_SECRET=…` in
   `app/cloudbuild.yaml` (PR 2) und `api/cloudbuild.yaml` (PR 3) — nie per
   `gcloud run services update`, das die jüngste, noch nicht beförderte
   Kandidaten-Revision klont (`infra/cloudflare/README.md`, „Arming, in
   full"). Nötig,
   weil `/seo-proxy/*` vom Origin-Gate ausgenommen ist
   (`api/origin_gate.py` `EXEMPT_PREFIXES`) und die Transform-Rule nur
   `X-Verified-Bot-Category` anfasst: ohne Beweis könnte jeder
   `https://api.kurrentschrift.ink/seo-proxy/…` direkt abrufen und beide
   `X-Prerender-*`-Header selbst mitschicken. Das Origin-Geheimnis taugt
   dafür nicht: die Kante stempelt `X-Origin-Secret` auf JEDE Anfrage an
   den API-Host, auch auf die eines direkten Aufrufers — es beweist „kam
   über die Kante", nicht „kam von nginx". anyplot hat diesen Beweis nicht;
   er ist ein Übertragungs-Kandidat für das Schwesterprojekt.
4. **Herkunft `source` ∈ `live` · `synthetic`** auf jeder Maschinenlese-Zeile
   und im Schlüssel von `link_shares`; öffentlich zählt nur `live`. Ohne sie
   würden die eigenen Proben zur größten Leserin:
   `.github/workflows/bot-serving-check.yml` fragt täglich den Roh-Origin
   `kurrentschrift-app-…run.app` mit rund zwanzig Crawler-UAs ab, der
   Deploy-Smoke in `app/cloudbuild.yaml` je Deploy noch einmal — beides läuft
   über `@seo_proxy` zur API (rund 600 Zeilen je 28 Tage gegen echte Zahlen
   im Dutzend je Woche). Die Besuchszahlen (§6) kommen aus Plausible und
   brauchen diese Spalte nicht: die Proben sind `curl`-Aufrufe ohne
   JavaScript, also lädt nie `/js/script.js`; ein automatisierter Browser
   bleibt draußen, weil Plausibles Skript bei `navigator.webdriver` nichts
   sendet (gemessen 2026-12-18, §8.1); und das Skript lädt nur auf dem
   Hostnamen `kurrentschrift.ink` (`app/index.html`), nie auf `run.app`.
5. **`api/verdict.py`** mit `verified_category(headers, path)` und
   `source_of(headers, host, path)` (anyplot `api/machine_reads.py`). Auf
   `/seo-proxy/*` gilt: stimmt `X-Prerender-Proof` mit `SEO_HOP_SECRET`
   überein — über `secret_matches()` aus `api/secret_compare.py`, nicht
   `hmac.compare_digest` auf zwei `str`, das bei einem Byte ≥ 0x80 im
   Header einen `TypeError` wirft; `/seo-proxy` ist gate-frei, jeder könnte
   so eine Crawler-Seite in eine 500 verwandeln —, liest die API Kategorie und Herkunft aus
   den `X-Prerender-*`-Headern; sonst ignoriert sie beide und schreibt den
   Abruf als `synthetic` — auch, solange das Geheimnis nicht gesetzt ist
   (geschlossen scheitern: die Kachel zeigt dann weniger, nie Gefälschtes).
   Auf allen anderen Pfaden (`/og/*`, Assets) gilt nur
   `X-Verified-Bot-Category` von der Kante und die Herkunft aus dem Host. Es
   entsteht im ersten PR, der es liest (PR 3). Kein `tools/`-Import
   (`tests/test_imports.py`). Der Zähl-Teil der Middleware ist ganz in
   `try/except` gefasst: ein Fehler beim Urteil, bei der Zeile oder beim
   Teilungs-Zähler wird geloggt und ändert die ausgelieferte Antwort nie.

Restrisiko, kleiner als bei anyplot: wer `/og/*` oder ein Asset über die
Kante mit einem Messenger- oder Crawler-UA abruft, zählt als `live`, aber
**unverifiziert** — das Urteil selbst kann er nicht mitbringen. Er bläht
höchstens die Zeile „nicht verifiziert" auf, wie jeder echte Abruf ohne
Urteil. Das gilt auch für die Vorschau-Abrufe: ein Messenger-UA auf
`/og/*` landet in `link_shares` mit `verified=false`. Darum nennt die
öffentliche Kachel als Hauptzahl nur **verifizierte** Vorschau-Abrufe und
die unverifizierten in einer eigenen Zeile („nicht verifiziert: N"), wie
bei den Maschinenlesern (§5, §7); gefälschte Abrufe verschieben nur diese
Nebenzeile. Echte Abrufe ohne Urteil (etwa iMessage) stehen ebenfalls
dort — ehrlich benannt statt verschwiegen.

**Getrennt davon:** anyplots `$prerender`-Maps (#13073) geben einem
verifizierten Inhaltsleser ohne bekannten UA die vorgerenderte Seite. Das
entscheidet, was Crawler bekommen, nicht, was gezählt wird — es bleibt die
Spiegel-Aufgabe aus #698 und braucht nur die Regel aus Teil 1.

**Verworfen:** das Urteil aus dem User-Agent ableiten („bekannte Bots") —
genau das ist die Behauptung, die bestätigt werden soll. Eine einzelne Regel
nur auf `cf.client.bot` — sie ließe einen gefälschten Header bei allen
anderen stehen.

## 4. Säule A — Maschinenleser, verifiziert / nicht verifiziert

**Entschieden (§11 E2): anyplots BigQuery-Kette, volle Parität.**

**anyplot** (#12962, #13015, #13053, #13070, #13072;
`docs/reference/machine-readers.md`): eine inhaltsfreie JSON-Zeile je
Maschinen-Anfrage aus API und nginx nach stdout → Log-Senke → eigener
Log-Bucket → verknüpftes BigQuery-Dataset (`_AllLogs`) plus Views; die API
liest per BigQuery-REST für die Kachel, 1 h Prozess-Cache. Die
Plausible-Bot-Site wurde stillgelegt.

**Die Zeile.** Ein Port von anyplots `MachineRead` (`extra="forbid"`, jedes
Feld ein `Literal`, eine begrenzte Zahl oder eine musterbeschränkte Id; eine
ungültige Zeile fällt mit einer Warnung, die das Feld nennt, nie den Wert):
`log_type="machine_read"`, `schema`, `writer` (`api` · `nginx`),
`service`, `revision`, `source`, `line_id`, `assistant`, `kind`,
`verified_category`, `surface` (`page` · `shell` · `asset` · `og` ·
`machine_file` · `api` · `other`), `route` (geschlossene Namen der zehn
vorgerenderten Seiten und der öffentlichen API-Routen), `host`, `method`,
`status`. Ohne MCP-Felder. **Nie** IP, User-Agent, Referer, Query,
Roh-Pfad oder Rumpf — und nie das angefragte Wort (heutiges
`asset_fetch.key`); Ids nur, wo sie geschlossen sind (`source` der Tafel,
`glyph_key`), und nur auf einer bedienten Antwort. Geschrieben über einen
eigenen, nicht propagierenden Logger als nackte JSON-Zeile, damit Cloud Run
sie als `jsonPayload` ablegt (sonst `textPayload`, und die Senke fände
nichts).

**Wer schreibt.** Wer antwortet, schreibt:

- **die API** jede Maschinen-Anfrage, die sie beantwortet — vorgerenderte
  Seiten über `/seo-proxy`, Assets, `/og/*`, öffentliche Lese-Routen. Die
  Middleware `record_machine_read` ersetzt `record_bot_fetch` an derselben
  Stelle im Stapel (innerhalb des Origin-Gates, `api/main.py`).
- **nginx** dasselbe Schema für das, was es allein beantwortet:
  `robots.txt`, `llms.txt`, `sitemap.xml` (hier statisch, anders als bei
  anyplot), die Hülle für einen nicht vorgerenderten Crawler, den
  `/lehrbuch`-301, die 403 des Site-Gates — und jeden Sprung zur API, wie er
  auch ausging (unten, „Blinde Flecken"). Dazu `log_format machine_read
  escape=json`, ein `access_log … if=$log_machine_read` auf http-Ebene und die Maps
  `$machine_who` (= `AI_AGENTS` Zeile für Zeile, gleiche Reihenfolge),
  `$machine_category`, `$machine_route`, `$machine_surface`,
  `$machine_host`, `$machine_source`, `$machine_method`.

Eine Anfrage ist eine Maschinen-Anfrage bei einem von drei Zeichen: UA in
`AI_AGENTS`, ein Urteil, oder der Pfad `/seo-proxy/*`; nginx zählt
zusätzlich `$is_bot`. Ein Browser zeigt keins davon und schreibt nichts.

**Wohin.** Projekt `kurrentschrift` (dort laufen die Dienste und schreiben
ihre Logs; die Cloud-SQL-Instanz liegt im Projekt `anyplot`, das spielt hier
keine Rolle):

| Ressource | Name | Anmerkung |
|---|---|---|
| Log-Bucket | `machine-reads` in `europe-west4` | Aufbewahrung 3650 Tage (§11 E5), Log Analytics an |
| Senke | `machine-reads` | Filter: `resource.type="cloud_run_revision" AND resource.labels.service_name=("kurrentschrift-api" OR "kurrentschrift-app") AND jsonPayload.log_type="machine_read"` |
| Ausschluss | auf `_Default`, gleicher Filter | dieselben Bytes nur einmal |
| Verknüpftes Dataset | `kurrentschrift.machine_reads_logs` | `_AllLogs`, nur lesend |
| Views-Dataset | `kurrentschrift.machine_reads` | `api/telemetry/views/01_reads.sql`, `02_daily.sql` aus anyplot, Projektname getauscht; `AUDIENCE_SQL` aus anyplot, um den Ersatz-Wert `verified` ergänzt (fällt auf `kind` zurück), und ein Test hält Python-Faltung und View gleich |

**Lesen.** `api/machine_reads_query.py` fragt `_AllLogs` direkt mit
`timestamp >= @since` (Partitionen werden beschnitten), nicht über die Views.
Der BigQuery-Client ist anyplots kleiner REST-Weg (`jobs.query` über
google-auths `AuthorizedSession`, `decode_rows`, `DATASET_PATTERN`) — keine
BigQuery-Bibliothek, kein gRPC im Image; `google-auth` steht schon transitiv
im Venv und wird ausdrücklich gepinnt. `MACHINE_READS_DATASET` kommt über
die Substitution `_MACHINE_READS_DATASET` in die `--set-env-vars`-Zeile von
`api/cloudbuild.yaml` (die ersetzt bei jedem Deploy alle einfachen
Variablen; von Hand gesetzt wäre es beim nächsten Deploy fort). Anders als
anyplot steht der Wert `kurrentschrift.machine_reads` als Vorgabe in den
Substitutionen der Datei selbst — er ist kein Geheimnis, also braucht es
keinen Trigger-Eingriff. Der eine Wert nennt beide Datasets: die Abfrage
liest `_AllLogs` aus `<MACHINE_READS_DATASET>_logs` (anyplots
`LOGS_SUFFIX`, also `kurrentschrift.machine_reads_logs`, das verknüpfte
Dataset aus S8), die Views liegen im Dataset selbst. Leer →
`not_configured`; gesetzt, aber noch ohne Dataset oder Rechte →
`unavailable`.

**Öffentlich** (Kachel, §7): je Tag die `live`-, verifizierten, bedienten
(2xx/304) Abrufe der Flächen `page`, `shell` und `asset`, gefaltet nach
`AUDIENCE_SQL` (erst `kind`, dann Kategorie) in drei Publika — für eine
Person · KI-Index & Training · Suchmaschinen. **Ausgelassen** sind die
Publika `seo`, `preview` und `other`, wie bei anyplot. Das ist nötig, weil
jede Teilung auch einen Seitenabruf erzeugt: Slackbot, LinkedInBot,
WhatsApp & Co. stehen in `$is_bot` und holen die Seite über `/seo-proxy`,
bevor sie das Bild holen. „Nicht verifiziert: N" zählt nur benannte
Anbieter aus `AI_AGENTS` ohne Urteil. `og` zählt hier nicht — das sind die
geteilten Links (§5). Die Anbieter-Matrix, `other` und die Proben
(`synthetic`) stehen nur in der Admin-Route (§11 E4).

**Blinde Flecken**, auf der Kachel benannt („Abrufe, die den Server
erreicht haben"): Kanten-Treffer aus dem Cache (`/write/*` mit
`s-maxage`), von Cloudflare abgewiesene Anfragen. Ein Sprung von nginx zur
API zählt genau einmal: nginx schreibt **jeden** Sprung, den es macht — eine
200, eine 504 nach seiner 10-s-Lesegrenze, eine 499 (Crawler weg), einen
wiederholten Versuch („502, 200"), eine Abweisung durch die Kante der API
(WAF-403, Rate-Limit-429) —, die API schreibt jeden, den sie beantwortet;
beide Zeilen tragen dieselbe `line_id` (nginx reicht `$request_id` als
`X-Hop-Id` weiter, die API übernimmt sie nur neben dem Beweis), und die
Basis-View behält nginx' Zeile, den Status, den der Crawler bekam. Eine
Rückmeldung der API an nginx gibt es dafür nicht mehr (das frühere
`X-Machine-Read` ist entfernt). Rest: ein Sprung ohne gültigen Beweis
(Geheimnis falsch konfiguriert) steht zweimal da, unter zwei Ids — nginx'
Zeile mit der Herkunft, die nginx sah (über die Kante also `live`), die der
API `synthetic`; öffentlich zählen kann davon nur nginx' Zeile, der Sprung
also weiterhin höchstens einmal. Dasselbe Doppel entsteht im
**Deploy-Übergang**, weil App und API getrennt ausgeliefert werden: ein
altes nginx schickt keine `X-Hop-Id`, eine alte API übernimmt sie nicht —
bis beide Seiten neu sind (oder nach einem einseitigen Rückbau) stehen
Sprünge doppelt, die API-Zeile mit eigener Id. Hingenommen und hier
benannt statt einer Brücke im Code (Review PR 3): ein Deploy dauert
Minuten, und die Kachel zählt Tage. Ebenso hingenommen: ein
**prozentkodierter Pfad** (`/%71uiz`) heißt in nginx' Zeile `other`, weil
`$machine_route` den rohen `$request_uri` liest, in der der API `quiz`;
die Basis-View behält nginx' Zeile, der Abruf fällt so aus der Seite
heraus. Kein Crawler kodiert Buchstaben eines Pfads, der keine braucht;
wird es je sichtbar, nimmt die View den Status von nginx und die Route von
der API. Die API schreibt ihre Zeilen über eine begrenzte
Warteschlange (10 000 Zeilen) und einen eigenen Schreib-Thread, damit ein
stockendes stdout nie den Event-Loop aufhält: ist die Schlange voll oder
läuft kein Schreib-Thread, fällt die Zeile weg und wird gezählt
(`DROPPED`, gemeldet vom Schreib-Thread höchstens einmal je Minute, nie
vom Anfrage-Thread) — bei einem Sprung steht dann nginx' Zeile allein, ein
anderer Abruf ist verloren. Scheitert das Schreiben selbst, zählt
`WRITE_FAILURES`. Der Thread
läuft unter Cloud Runs `--cpu-throttling`: nach der Antwort hat die Instanz
kaum CPU, eingereihte Zeilen können sich darum bis zur nächsten Anfrage
verspäten (der Zeitstempel in Cloud Logging ist der des Schreibens; über
einen Tageswechsel kann ein Abruf so im Folgetag landen), und
ein SIGKILL oder OOM verliert, was noch in der Schlange liegt. Ein normales
Herunterfahren lässt den Schreib-Thread den Rest schreiben, wartet aber
höchstens 2 s, damit ein blockiertes stdout die DB nicht offen hält, und
schließt die DB auch, wenn der Lifespan mit einer Ausnahme endet. Was danach
noch in der Schlange liegt (der Thread war schon tot), wird als `DROPPED`
gezählt und nie auf dem Lifespan-Thread geschrieben — ein Schreibversuch
dort hinge am selben stdout wie der Thread (Review PR 3). Wie viele Zeilen
so liegen blieben (verworfen oder hinter einem hängenden Schreibvorgang),
meldet der Lifespan einmal, nach dem Schließen der DB. Bleibt der Thread dabei in einem
blockierten Schreibvorgang hängen, hält er die Sperre des Log-Handlers, und
Pythons `logging.shutdown()` beim Prozessende kann daran warten; unter Cloud
Run ist stdout eine Pipe, die die Plattform leert, und spätestens das
SIGKILL nach der Schonfrist beendet den Prozess — hingenommen, kein Code
dagegen.

**Kosten.** anyplot rechnet für rund 30 000 Zeilen je Woche (≈ 80 MB im
Monat) unter 1 $ im Monat (`machine-readers.md` §Cost). Hier ist es ein
Bruchteil: weit innerhalb der freien 50 GiB von Cloud Logging, Aufbewahrung
über 30 Tage hinaus rund 0,01 $ je GiB und Monat — bei MB-Mengen auch über
zehn Jahre Cent-Beträge —, und jede Abfrage scannt MB, weit unter dem
freien TiB von BigQuery. Die Prozess-Caches (1 h Kachel, 600 s Admin)
begrenzen, wie oft gefragt wird; der BigQuery-Ergebnis-Cache hilft nicht,
weil `_AllLogs` sich mit jeder Zeile ändert. **Ungedrosselt, bewusst
hingenommen:** `/seo-proxy/*` ist von Origin-Gate und Rate-Limit
ausgenommen, ein direkter Aufrufer kann dort also beliebig viele Zeilen
erzeugen — je rund 400 Bytes, ohne Beweis `synthetic`, nie öffentlich
gezählt; der Preis ist Cloud-Logging-Volumen, sonst nichts (Review PR 3).

**Die Bot-Site** wird im Schreiber-PR stillgelegt (`track_bot_fetch`,
`track_asset_fetch`, `plausible_bots_domain`, `bot_analytics`, der
XFF-Zweck in `@seo_proxy`), nachdem der Eigner ihre Historie exportiert hat
(§11 E7). Damit endet auch das Leck des Worttexts an plausible.io.
**Nachtrag 2026-12-19 (Eigner):** der CSV-Export (S5) entfällt — die
Historie der Bot-Site wird ohne Export aufgegeben; stillgelegt ist sie mit
PR 3.

**Verworfen** (§11 E2):

- **Tageszähler in Postgres** (die frühere Empfehlung) — weniger
  Infrastruktur, aber keine Parität mit anyplot, keine Zeilen für das, was
  nginx allein beantwortet, und kein gemeinsamer Werkzeugkasten (Views,
  Looker Studio) mit dem Schwesterprojekt.
- **Zeilen nur in `_Default`, gelesen über die Logging-API** — 30 Tage,
  dann sind sie weg; widerspricht §11 E5.
- **Die Bot-Site über die Plausible-Stats-API lesen** — kein Urteil
  möglich, sie sieht nachweislich fast nichts (§2).
- **Cloudflares eigene Analytics (GraphQL)** — braucht ein Cloudflare-Token
  auf dem Server, die Bot-Felder dort sind planabhängig.

## 5. Säule B — Geteilte Links

**Entschieden (§11 E1): gezählt am Vorschaubild, das die API je Seite
ausliefert.**

**anyplot** (#13055, #13071, #13074): eine Teilung ist ein ausgelieferter
Vorschaubild-Abruf eines Messengers oder sozialen Netzes; die og-Bilder
liegen auf der API; Tabelle `link_shares` in Postgres (Tag, Plattform aus
geschlossener Liste, `verified`, Seite, Ids, Anzahl), unbefristet, nur
Produktion; KI-Abrufer zählen als Maschinenleser, nicht als Teilung.

**Postgres, nicht BigQuery — wie anyplot.** anyplot hat die Teilungen auch
nach der BigQuery-Kette in Postgres gelassen, und hier spricht nichts
dagegen: eine Teilung ist ein Zähler, keine Zeile je Anfrage; die Zeilen
sind unbefristet (§11 E5), was in Postgres nichts kostet; und der
Lese-Weg der Kachel bleibt eine SQL-Abfrage ohne BigQuery-Rechte. Der
Bild-Abruf schreibt zusätzlich seine Maschinenlese-Zeile (`surface=og`,
§4), die öffentlich nicht zählt.

**So wird es gebaut.**

- Neue Route `GET /og/{page}.png` auf `api.kurrentschrift.ink`, `page` aus
  einer geschlossenen Liste der vorgerenderten öffentlichen Seiten
  (`home`, `schriftkunde`, `lesen`, `vergleichen`, `schreiben`,
  `uebungsblatt`, `federprobe`, `tafel`, `quiz`, `statistik`; ohne
  `impressum` und 404). Die Namen sind **Schlüssel, keine Pfade** (kein `/`
  in der URL): eine Tabelle in `api/shared_links.py` ordnet jedem die
  kanonische Route aus `app/src/routes/paths.ts` zu (`vergleichen` →
  `/lesen/vergleichen`, `uebungsblatt` → `/schreiben/uebungsblatt`, die
  übrigen → `/<name>`, `home` → `/`), und ein Test hält Tabelle und
  `paths.ts` gleich; `prerender.ts` führt dieselbe Zuordnung als von Hand
  gepflegten Zwilling `OG_PAGES`, den `tests/test_shared_links.py` gegen die
  Python-Tabelle hält (Schlüssel, Routen, Reihenfolge). Jede Seite liefert
  vorerst dieselben Bytes (`og.png` ins API-Image, `api/Dockerfile`), mit
  `Cache-Control:
  private, no-store` wie `/seo-proxy` — nicht anyplots `max-age=300`, und
  auch nicht `no-cache`: Cloudflare cacht den API-Host per Regel
  (`docs/reference/frontend-stack.md`, Abschnitt zum Edge-Cache), und bei
  einstelligen Teilungen im Monat ist ein zweiter Dienst binnen Minuten der
  typische Fall, den die Kante sonst ungezählt beantwortete. Eine Antwort
  304 zählt als bedient. Nach dem Deploy mit `cf-cache-status` nachmessen.
  Unbekannte Seite → 404, ungezählt.
- Die URL ist **absolut und auf dem API-Host**:
  `https://api.kurrentschrift.ink/og/{page}.png` in `prerender.ts`
  (`ogImageFor(route)` über `OG_PAGES` und `ogImageUrl`, je Seite) und in
  `app/index.html` (`og:image`, `twitter:image` → `home`). Auf dem Apex
  träfe `/og/*.png` die Regex-Location für statische Endungen in
  `app/nginx.conf` (404), und
  jeder Umweg über nginx verlöre das Urteil. `/og.png` bleibt aus nginx
  erreichbar (alte Vorschauen) und ist das Bild der beiden Seiten ohne
  Schlüssel, Impressum und 404 — mit dem Schlüssel `home` zählten ihre
  Teilungen als Teilungen der Startseite (PR 4b).
- `api/shared_links.py` als Port von anyplot: `SHARE_TOKENS`,
  `share_platform` (WhatsApp vs. `whatsapp-lite`, iMessage, `other`),
  `record_share`, Schreibgrenzen (zwei Pool-Verbindungen, Rückstau 256,
  Fehler still geloggt, nur `settings.is_production` — die DB ist geteilt).
  Migration `0033_link_shares`, Schlüssel `(day, platform, verified, page,
  source)` + `fetches`, CHECK auf `page`, keine Id-Spalten; öffentlich nur
  `live`. „Meistgeteilt" nennt Seiten.
- Der Zähler schreibt nach der Antwort im Hintergrund — darum gilt für ihn
  dieselbe Verspätung unter `--cpu-throttling` wie für die
  Maschinenlese-Zeilen (§4): ein Upsert kann bis zur nächsten Anfrage oder
  bis zum SIGTERM liegen. Der Tag (`day`) wird beim Abruf festgelegt, nicht
  beim Schreiben, ein verspäteter Upsert landet also nie im Folgetag. Beim
  Herunterfahren wartet der Lifespan **vor** `close_db()` höchstens 2 s auf
  die laufenden Upserts, bricht den Rest ab (geloggt als Anzahl) und nimmt
  keine neuen mehr an — sonst öffnete ein später Upsert über
  `get_db_context()` mitten im Herunterfahren eine neue Engine.
- Freitext-Zustände (`/federprobe?text=…`, `/lesen/vergleichen?text=…`)
  werden nie gespeichert — die Bild-URL trägt sie gar nicht.
- Erwartung ehrlich: einstellig je Monat (Referrer-Spuren: LinkedIn 3,
  Gmail 1 in 91 Tagen). Auch drei Teilungen im Monat sind eine Auskunft.

**Verworfen** (§11 E1): den Seitenabruf am `/seo-proxy` zählen (Urteil nur
über die Sprung-Kopie, Neuabrufe ohne Teilung zählten mit); vorerst gar
nicht zählen (der Eigner will die Zahl); zählen in nginx (schreibt keine
Datenbank); die Teilungen als Log-Zeilen nach BigQuery (anyplot tut es
nicht, und ein unbefristeter Zähler ist in Postgres billiger).

## 6. Säule C — Engagierte Besuche (zehn Sekunden und eine echte Eingabe)

**Entschieden (§11 E3): die Aktion ist jede echte Eingabe.**

**anyplot** (#12860, #13046, #13060, #13100, #13277; Entscheid
`docs/decisions/2026-11-19-visitors-who-stayed-and-did-something.md`):
`stay.ts`/`useStay.ts` zählen sichtbare UND fokussierte Zeit
(Zeitstempel-Bank, kein Tick) über den ganzen Besuch; nach 10 s geht EIN
Event `stayed_10s` mit `input=yes|no` und `actions` aus der geschlossenen
Liste `move · press · click · touch · key · wheel`; ein `no` kann später
genau ein `yes` nachschicken; `interactive: false`, damit Absprungrate und
Besuchsdauer ihre Bedeutung behalten. Die API holt über die
Plausible-Stats-API v2 zwei Abfragen (Besucher je Tag; Besucher mit
`stayed_10s` + `input=yes`). Dazu: Seitenaufruf von Hand an EINER Stelle
(`autoCapturePageviews: false`), geschlossene Event-Menge,
`formSubmissions: false`, Admin-Stummschaltung, keine Freitext-Props.

**So wird es gebaut.**

- `app/src/lib/analytics/` statt der einen Datei: `stay.ts` und `useStay.ts`
  wortgleich, die geschlossene Event-Union, `inProduction()` für
  `kurrentschrift.ink`, der Seitenaufruf aus einem Layout-Effekt über
  `PublicLayout` UND Admin, `page_not_found` fällt weg (404 = Seitenaufruf
  unter dem angefragten Pfad).
- **Die Aktion** ist die rohe Eingabe: Zeiger ≥ 4 px, Druck, Klick,
  Berührung, Taste, Mausrad. Ein Schriftkunde-Leser hat oft nichts zu
  klicken. Ehrlich benannt: weil 4 px Mausweg reichen, heißt „Aktion"
  praktisch „ein Mensch mit Zeiger, Finger oder Tastatur" — die Kachel sagt
  es so.
- **Stumm nur auf `/admin*`** (§11 E8): dort wird nichts gesendet; auf
  öffentlichen Seiten zählt der Eigner wie jeder Besucher. Kein Schalter,
  kein Merkzeichen im Browser.
- API: `plausible_api_key`, `plausible_site_id`, `plausible_api_url` in
  `core/config.py`; `PLAUSIBLE_TIMEZONE` = Zeitzone der Plausible-Site (die
  Stats-API antwortet mit `+01:00`, den IANA-Namen liest der Eigner ab);
  `ENGAGED_SINCE` = der erste volle Tag nach dem Tracker-Deploy.
- **Vom ersten Tag an die endgültige Kachel** (§11 E9): sie zeigt immer
  engagierte Besuche, keine Umschaltung von „Besuchern", kein „seit Datum".
  Tage vor `ENGAGED_SINCE` tragen keinen Wert und erscheinen als Boden mit
  „nicht gezählt" (dieselbe Regel wie jeder ungezählte Tag); die Summe
  zählt nur gezählte Tage. In den ersten Wochen zeigt die Kachel also wenig
  — gewollt.
- Erwartung: ~10 Besucher/Tag, Absprung 60 %, 214 s Besuchsdauer (30 Tage
  bis 2026-12-09) — vermutlich 4–6 engagierte je Tag.

**Verworfen:** eine Fachaktion als „Aktion" (verlöre die reinen Leser);
Fachaktionen zusätzlich als eigene Events (später möglich, nicht jetzt);
der Eigner per Browser-Merkzeichen auch öffentlich ausgenommen (§11 E8);
die Absprungrate als „engagiert" (anyplot #13088, dort selbst abgelöst);
`stayed_10s` interaktiv senden (die öffentlichen Plausible-Zahlen änderten
rückwirkend ihre Bedeutung); den Besuch im Browser speichern (sonst fiele
„keine Cookies").

## 7. Säule D — die öffentliche Seite `/statistik`

**Entschieden (§11 E4, E9): alle drei Kacheln öffentlich, in endgültiger
Form vom ersten Tag an.**

**anyplot:** `/stats` in der Kopf-Navigation, drei Kacheln über dem
Katalog-Teil; je Kachel eigener Abruf, `public, max-age=300,
stale-while-revalidate=3600` an der Kante, 1 h Prozess-Cache mit
Stampede-Sperre, Status `ok` · `not_configured` · `unavailable`; jeder
Leser verträgt die ältere und die neuere API-Form.

**So wird es gebaut.**

- Route `/statistik` (deutsch wie alle Routen in `app/src/routes/paths.ts`),
  Footer-Link „Statistik" neben „Impressum"; Zeile in der Routentabelle von
  `docs/concepts/design-system.md` und `docs/reference/frontend-stack.md`
  §2. `noindex` wie die Fehlerseiten seit #708 — die Seite handelt von der
  Website, nicht von der Schrift; kein Sitemap-, kein `llms.txt`-Eintrag.
  Ein `301` von `/stats` in nginx kostet eine Zeile.
- API: `GET /stats/visitors`, `/stats/machine-readers`,
  `/stats/shared-links` (öffentlich, in `PUBLIC` von
  `tests/test_api_public_surface.py`) und `GET /stats/detail`
  (`require_admin`, in `RESERVED`: Anbieter-Matrix, `other`, Proben,
  Teilungen je Seite) — ohne eigene Oberfläche. Neue Konstante
  `STATS_CACHE = "public, max-age=300, stale-while-revalidate=3600"` in
  `api/http.py` — nicht `CACHE_CONTROL`, dessen `s-maxage=86400` die Zahlen
  einen Tag einfröre. `STATS_CACHE` nur auf einer `ok`-Antwort; jeder andere
  Status (`not_configured`, `unavailable`) trägt `NO_STORE` — anyplot
  stempelt den Header nach dem Pfad, egal welcher Status (`api/main.py`
  dort), das wird nicht übernommen. Den Prozess-Cache (1 h mit
  Hintergrund-Erneuerung und Stampede-Sperre) gibt es hier noch nicht
  (kein `api/cache.py`): er ist ein Port aus anyplot. Ein Fehler wird nicht
  als Wert gecacht, aber 30–60 s lang negativ, damit ein Ausfall von
  BigQuery oder Plausible nicht jeden Aufruf erneut an den Dienst schickt.
- Gestaltung nach `docs/concepts/design-system.md`, NICHT als Kopie:
  `PageContainer width="text"`, `PageHeader` „Die Seite in Zahlen", das
  Intro als Kind des `PageHeader`, der es ins `Prose`-Maß setzt (was gezählt wird, nichts Persönliches, Link aufs öffentliche
  Plausible-Dashboard und den Datenschutz-Absatz). Je Kachel ein
  Tagesstreifen als Bild mit EINEM Namen, keine 28 Tab-Stopps, die
  Tageszahlen sichtbar in einer Aufklapp-Tabelle „Tageswerte" (§9.3/§9.4:
  44-px-Ziele, keine Zahl nur im Tooltip); Balken mit ≥ 3:1 gegen das
  Papier (`styles/paper.test.ts`); Hinweise als `InfoHint`; Zahlen `de-DE`;
  Reihenfolge Besuche · Maschinenleser · Geteilte Links.
- **Was die Zahlen genau sind, so benannt:** Die Besuche-Kachel summiert
  wie anyplot die täglichen eindeutigen Besucher
  (`api/routers/insights.py` dort) — dieselbe Person an zwei Tagen zählt
  zweimal. Kopfzeile darum: „Besucher je Tag, die zehn Sekunden blieben und
  dabei Maus, Finger oder Tastatur benutzten · Summe der letzten 28 Tage ·
  N", darunter „alle Besucher je Tag, summiert: N" mit `InfoHint`. Die
  Teilungs-Kachel zählt Vorschau-Abrufe, nicht Teilungen (ein Dienst cacht
  die Vorschau, ein anderer holt sie mehrfach): Titel „Geteilte Links",
  Kopfzeile „Vorschau-Abrufe in Messengern und sozialen Netzen". **Tage:**
  die Maschinenleser- und Teilungs-Kacheln zählen UTC-Tage, die
  Besuche-Kachel die Tage der Plausible-Site-Zeitzone; die
  Tageswerte-Tabelle jeder Kachel sagt, welche.
- Keine Seiten-Sperre: Kopf und Intro stehen sofort, jede Kachel lädt und
  scheitert für sich.

**Verfallsregel je Kachel.**

| Kachel | Zustand | Die Kachel zeigt |
|---|---|---|
| alle | lädt | reservierte Streifenhöhe + „Zahlen werden geladen …" |
| alle | Abruf scheitert, kein JSON, fremde Form | „Diese Zahlen sind gerade nicht verfügbar." — die anderen Kacheln unberührt |
| Besuche | kein Schlüssel (`not_configured`) oder Plausible antwortet nicht | Satz oben + Link auf das öffentliche Plausible-Dashboard |
| Besuche | Tage vor `ENGAGED_SINCE` oder die zweite Abfrage scheitert für einen Tag | Boden-Balken, „nicht gezählt" in der Tabelle, aus beiden Summen heraus; Kopfzeile bleibt |
| Besuche | erste Tage, kaum Werte | dieselbe Kachel mit kleinen Zahlen — kein Sonderfall |
| Maschinenleser | `MACHINE_READS_DATASET` ungesetzt (`not_configured`) | Satz oben |
| Maschinenleser | BigQuery antwortet nicht, Rechte fehlen (`unavailable`, `NO_STORE`, 30–60 s negativ gecacht) | Satz oben; danach fragt der nächste Aufruf neu |
| Maschinenleser | Dataset da, aber noch leer (Senke frisch) | Streifen aus Böden, „Noch keine Abrufe gezählt." |
| Maschinenleser | ~~noch kein Urteil verdrahtet~~ | entfallen (PR 7): das Urteil kam mit der ersten Maschinenlese-Zeile (PR 3), einen Zeitraum ohne gibt es nicht, und Anbieter bleiben im Admin (E4). Hauptzahl immer die bestätigten Abrufe, die unbestätigten auf eigener Zeile als Behauptung benannt |
| Geteilte Links | Tabelle fehlt (`unavailable`) | Satz oben |
| Geteilte Links | `ok`, null Teilungen | Streifen aus Böden, „Im Zeitraum noch nicht geteilt." |
| Geteilte Links | ~~ältere API-Form ohne `verified`~~ | entfallen (PR 7): diese API hat nie ohne `verified` und `status` geantwortet; ein Körper ohne `status` gilt als fremd → „nicht verfügbar" |
| Besuche | im Fenster kein Tag gezählt / nur ein Teil | statt beider Summen „nicht gezählt" / „an N von 28 Tagen gezählt" in der Kopfzeile (PR 7) |

**Verworfen:** Kacheln nur im Admin oder nur Summen öffentlich (§11 E4);
erst mit vollem Fenster starten oder von „Besuchern" umschalten (§11 E9);
ein Kopf-Navigationseintrag (Design-System §6); anyplots `DayStrip` mit
fokussierbaren Bildern und Tooltip-Zahlen (bricht §9.4).

## 8. Datenschutz und Impressum

### 8.1 Gemessen am 2026-12-18

Headless Chrome 131 (Playwright) gegen `https://kurrentschrift.ink/` und
`/schriftkunde`, frischer Kontext, öffentliche GETs:

- **Cookie `cf_clearance`** auf `.kurrentschrift.ink`, `HttpOnly`, ein Jahr
  gültig, gesetzt von `POST /cdn-cgi/challenge-platform/h/g/jsd/oneshot/…` —
  Cloudflares **JavaScript Detections**, deren Skript die Kante in jede
  HTML-Antwort spritzt. Bot Fight Mode ist aus; JS Detections laufen
  trotzdem.
- **RUM-Beacon:** der Browser lädt `beacon.min.js` von
  `static.cloudflareinsights.com` (200) und schickt `POST /cdn-cgi/rum`
  (204) — Cloudflare Web Analytics.
- Die HTML-Antwort selbst setzt kein Cookie; Plausible sendete im Test
  nichts (es verweigert `navigator.webdriver`).

Damit stimmen heute zwei Sätze der Seite nicht: „keine Cookies"
(`privacy.intro`) und „Dein Browser spricht nur mit uns, nicht mit einem
fremden Server" (`privacy.analyticsBeforeLink`). **Entschieden (§11 E6):
beides abschalten, sofort** (§9 S1) — dann sind beide Sätze wieder wahr,
und `intro` bleibt unverändert. Das Urteil (`cf.verified_bot_category`)
hängt nicht an den JS Detections. anyplot hat das RUM-Beacon schon aus,
die JS Detections aber noch an. „Keine Cookies" setzt außerdem voraus, dass
keine WAF-Regel und keine Sicherheitsstufe einem Besucher eine Challenge
stellt — auch die legt `cf_clearance` ab; das prüft der Eigner mit S1. Die
CSP muss dafür nicht geändert werden: sie nennt
`static.cloudflareinsights.com` nicht (das Beacon lief über das Nonce der
Kante). Für den Zehn-Sekunden-Tracker (§6) gilt dieselbe Lage wie für
Plausible: er legt nichts auf dem Gerät ab und liest nichts von dort, nur
Speicher während des Besuchs — die Abwägung unter § 25 TDDDG ist dieselbe
wie für das bestehende Plausible (Einschätzung, keine Rechtsauskunft).

### 8.2 Textänderungen in `app/src/locales/de/impressum.ts`

Form bleibt: sechs kurze Absätze, keine Zwischentitel (Autor, 2026-09-03).
Jede Änderung geht in den PR, der das Gezählte einführt; `npm run
prerender` im selben Push. Neue Schlüssel brauchen ihre Zeile in
`impressumBody` (`app/src/lib/seo/prerender.ts`).

- **`intro`** — unverändert (nach §9 S1 wieder wahr).
- **`data`** — „Zweierlei" wird „Einiges", und am Ende kommt hinzu (mit
  PR 3 bzw. PR 4): „Liest ein Programm eine Seite — eine Suchmaschine, ein
  KI-Assistent, ein anderer Crawler —, schreibt der Server dazu eine
  Zeile ohne IP-Adresse, ohne Browser-Kennung und nie mit eingegebenen
  Wörtern: nur Zeitpunkt, Anbieter, Art, welche Seite oder welcher
  Buchstabe abgerufen wurde, die Antwort und ob Cloudflare den Abrufer als
  den bestätigt hat, der er zu sein behauptet. Diese Zeilen liegen bei
  Google Cloud in den Niederlanden und werden nach zehn Jahren gelöscht.
  Teilt jemand einen Link auf diese Seite in einem Messenger oder sozialen
  Netz, wird ein Vorschaubild abgerufen; gezählt wird je Tag, Dienst und
  Seite, ebenfalls mit Cloudflares Urteil, in der Datenbank und ohne Frist.
  In keiner dieser Zahlen steckt eine Person."
- **`analyticsBeforeLink`** (mit PR 1) — „Und gezählt wird, was sich ohne
  Namen zählen lässt: Seitenaufrufe und Besuche — und ob ein Besuch zehn
  Sekunden lang im Vordergrund war und dabei jemand Maus, Finger oder
  Tastatur benutzt hat. Gezählt wird davon nur ja oder nein und welche
  Art, nie was getippt wurde oder wo. Dafür sorgt Plausible — ohne
  Cookies, ohne Kennung, die dich über fremde Seiten oder über den Tag
  hinaus wiedererkennt, und ohne dass deine IP-Adresse dort gespeichert
  würde. Eingebunden ist es über einen eigenen Weg auf dieser Domain: Dein
  Browser spricht nur mit uns, nicht mit einem fremden Server. Die Zählung
  steht " — „nicht Personen" fällt, weil die Kachel Besucher zählt; „über
  den Tag hinaus" ist Plausibles tägliche Salz-Rotation.
- **`analyticsAfterLink`** (mit PR 7) — „ — wer mag, sieht genau das, was
  ich sehe. Aufbereitet, mit den geteilten Links und den lesenden
  Programmen, stehen die Zahlen auf der " + neuer Link-Schlüssel
  `statsLinkText: 'Statistik-Seite'` → `/statistik` + „."
- **`hosting`** (mit PR 3) — nach dem Cloudflare-Satz: „Cloudflare sagt der
  Seite bei jeder Anfrage, ob sie von einem Programm kommt, das es als
  bekannten Bot bestätigt hat, und von welcher Art; behalten wird nur
  dieses Urteil." Und „Die Seite selbst läuft auf Google Cloud in den
  Niederlanden" schließt die Protokoll-Auswertung (Cloud Logging,
  BigQuery) dort ein — gleiche Region `europe-west4`.
- **`basis`** — unverändert. Der Satz ist wörtlich vom Autor; „wie oft sie
  gelesen wird" deckt Lesen durch Programme und Teilen als Lesespur.
- **`rights`** — unverändert; anyplots Satz „Zeilen lassen sich nicht
  einzeln löschen" liest sich direkt nach dem Löschversprechen als
  Verweigerung, und die neuen Zeilen betreffen keine Person.
- **`lastUpdated`** — Monat des jeweiligen PRs.
- **Anker** (gebaut mit PR 7): in `ImpressumView.tsx` trägt der
  `data`-Absatz die `id` `geteilte-links` (dort stehen der Teilungs- und
  der Maschinenlese-Satz; Ziel der Teilungs- und der Maschinenleser-Kachel)
  und der `analytics*`-Absatz die `id` `zaehlung` (Ziel der Besuche-Kachel
  und des Intros); die vorgerenderte Seite trägt dieselben `id`s.

Nicht übernommen aus anyplots Rechtsseite (#13182/#13203): Tabellenform,
Feedback-/KI-Sätze (Leitsatz „keine KI-Offenlegung"), Turnstile.

## 9. Eigner-Schritte (produktionsberührend)

Jeder Schritt braucht die ausdrückliche Bestätigung in der Sitzung
(CLAUDE.md); GCP-Schritte nach anyplots Rezept
(`docs/reference/machine-readers.md` §„Set up the Google Cloud side"), mit
Projekt `kurrentschrift`, Diensten `kurrentschrift-api`/`-app` und dem
Laufzeit-Account `kurrentschrift-runtime@kurrentschrift.iam.gserviceaccount.com`
(`api/cloudbuild.yaml` `_RUNTIME_SA`).

| # | Schritt | Wo | Wann |
|---|---|---|---|
| S1 | JavaScript Detections und Web Analytics (RUM) abschalten; prüfen, dass keine WAF-Regel und keine Sicherheitsstufe Besucher herausfordert (auch das setzt `cf_clearance`); mit dem Probe aus §8.1 nachmessen. Die CSP braucht keine Änderung (§8.1). **Erledigt am 2026-12-19** (Eigner): RUM aus, JavaScript Detections per API aus (`enable_js: false`, auf Free gibt es dafür keinen Schalter; nach jedem Umschalten des Bot Fight Mode wiederholen, `infra/cloudflare/README.md`); der Probe aus §8.1 fand danach kein Cookie und keinen fremden Host | Cloudflare | **sofort**, vor allem anderen — `privacy.intro` ist heute falsch |
| S2 | Transform-Rule anlegen: eine Regel, Ausdruck `true`, Set `X-Verified-Bot-Category` ← `cf.verified_bot_category`, Phase `http_request_late_transform`. Ob Free das Feld füllt, entscheidet erst S13 (Googlebot-Zeilen); fehlt das Urteil dort, das Regelpaar aus §3 Teil 1 nachziehen. Kein PR hängt an der Antwort. **Erledigt am 2026-12-19** (Eigner): Regel `verified-bot-category`, ID und Stellung in `infra/cloudflare/README.md`; das Regelpaar wird nach heutigem Stand nicht gebraucht, die Googlebot-Probe aus S13 (a) steht noch aus | Cloudflare | vor PR 3 (dem ersten, der die Header liest); vorher harmlos |
| S3 | Secret `SEO_HOP_SECRET` (Zufallswert, nie mit `echo`) in Secret Manager anlegen und dem Laufzeit-Account `secretAccessor` geben — mehr nicht: an die Dienste hängen ihn `--update-secrets` in `app/cloudbuild.yaml` (PR 2) und `api/cloudbuild.yaml` (PR 3), nie ein manuelles `gcloud run services update` (klont den unbeförderten Kandidaten). Nicht das Origin-Geheimnis (§3 Teil 3). **Formprüfung vor dem Deploy von PR 2**, die nur Zahlen druckt: `gcloud secrets versions access latest --secret=SEO_HOP_SECRET --project=kurrentschrift \| grep -cE '^[0-9a-f]{64}$'` → `1` (genau 64 Hex-Zeichen, nichts, was das Template bräche), und dasselbe mit `\| wc -c` → `64` (kein Zeilenumbruch, der den Header zerbräche). Sonst eine neue Version, ohne Umbruch, und die alte deaktivieren | Secret Manager, IAM | vor PR 2 — ein Deploy mit fehlendem Secret scheitert, einer mit falsch geformtem schickt einen kaputten Beweis |
| S4 | Apex-Worker aus der gespiegelten `.js` neu deployen (vier Header-Löschungen: `X-Verified-Bot-Category` und die drei `X-Prerender-*`) | Cloudflare Workers | direkt nach PR 2 |
| S5 | ~~Historie von `bots.kurrentschrift.ink` als CSV exportieren~~ — **entfällt** (Eigner, 2026-12-19): die Historie wird ohne Export aufgegeben | plausible.io | — |
| S6 | BigQuery-API im Projekt aktivieren; `roles/bigquery.jobUser` für den Laufzeit-Account (anyplots Account hatte die Rolle schon, dieser vermutlich nicht). **Erledigt** (Eigner) | GCP | vor PR 3 |
| S7 | Log-Bucket `machine-reads` (`europe-west4`, `--retention-days=3650`, `--enable-analytics`, ohne `--locked`, damit die Aufbewahrung änderbar bleibt), Senke `machine-reads` mit dem Filter aus §4, Ausschluss auf `_Default` | Cloud Logging | **vor dem Merge von PR 3** — eine Zeile vor der Senke landet 30 Tage in `_Default` und nie in BigQuery |
| S8 | Bucket verknüpfen (`gcloud logging links create machine_reads_logs --bucket=machine-reads --location=europe-west4 --project=kurrentschrift` → `kurrentschrift.machine_reads_logs`), Views-Dataset `kurrentschrift:machine_reads` anlegen, `api/telemetry/views/0*.sql` ausführen, `READER` für den Laufzeit-Account auf beiden Datasets (Zugriffsliste per `bq show` → bearbeiten → `bq update --source`; vorher sichern). **Erledigt am 2026-12-19** (Eigner): `machine_reads_logs` verknüpft, `READER` auf beiden Datasets, Views `reads` und `daily` angelegt | BigQuery | nach dem Merge von PR 3, vor PR 5 |
| S9 | **entfällt** — der Dataset-Name ist kein Geheimnis: PR 5 setzt `_MACHINE_READS_DATASET: kurrentschrift.machine_reads` als Vorgabe in die Substitutionen von `api/cloudbuild.yaml`, kein Trigger-Eingriff. Die Nummer bleibt frei, damit S10–S13 ihre Namen behalten | — | — |
| S10 | Bot-Site löschen — unumkehrbar, darum vorher prüfen, dass es wirklich `bots.kurrentschrift.ink` ist und nicht `kurrentschrift.ink` (ein CSV-Export entfällt, S5). Vorher in der Site nachsehen, dass seit dem Deploy von PR 3 kein `bot_fetch`/`asset_fetch` mehr ankommt. **Erledigt am 2026-12-20** (Eigner) | plausible.io | nach dem Deploy von PR 3 |
| S11 | Plausible: Ziel `stayed_10s`, Eigenschaften `input`, `actions`; `page_not_found` + `path`/`source` löschen, sobald nichts mehr ankommt; Site-Zeitzone ablesen. **Erledigt am 2026-12-19** (Eigner): Ziel `stayed_10s` mit beiden Eigenschaften angelegt, Site-Zeitzone `Europe/Zurich` bestätigt | plausible.io | nach PR 1 |
| S12 | Prüfen, ob der Plausible-Tarif die Stats-API enthält; Schlüssel anlegen — er gilt kontoweit, liest also auch anyplots Sites, darum nur als Secret; `PLAUSIBLE_API_KEY` in Secret Manager (nie mit `echo`), Accessor für den Laufzeit-Account. **Erledigt am 2026-12-20** (Eigner): eigener Stats-API-Schlüssel, 64 Zeichen ohne Zeilenumbruch; `/stats/visitors` antwortet nach dem Deploy von PR 6 `ok` | plausible.io, Secret Manager | vor PR 6 |
| S13 | Tag-eins-Prüfung, nach anyplots Liste: (a) die `page`-Zeilen von Googlebot tragen ein Urteil — sonst füllt Free das Feld nicht, und S2 bekommt das Regelpaar; (b) ein gefälschter Urteils-Header mit einem Nicht-Google-UA (AhrefsBot) auf `kurrentschrift.ink/impressum` landet unverifiziert; (c) ein direkter Abruf von `api.kurrentschrift.ink/seo-proxy/…` mit selbst gesetzten `X-Prerender-*` landet `synthetic`; (d) die Zeilen sind `jsonPayload`, kein `textPayload`, und stehen im Bucket, nicht in `_Default`; (e) eine Slack-/LinkedIn-Vorschau landet verifiziert. **(d) zuerst, gleich nach dem Deploy von PR 3** (Absicherung): `gcloud logging read 'jsonPayload.log_type="machine_read"' --project=kurrentschrift --bucket=machine-reads --location=europe-west4 --view=_AllLogs --freshness=1h --limit=3` muss Zeilen zeigen, sobald ein Crawler oder `curl -A Googlebot https://kurrentschrift.ink/robots.txt` die Seite erreicht hat. **Kommt dort binnen einer Stunde nichts an, sofort den Ausschluss auf `_Default` entfernen, damit keine Zeile verloren geht:** `gcloud logging sinks update _Default --project=kurrentschrift --remove-exclusions=machine-reads` — dann liegen die Zeilen wenigstens 30 Tage in `_Default`, und die Senke wird in Ruhe repariert **Stand 2026-12-20:** (d) bestanden am 2026-12-19 (Zeilen von nginx und API als `jsonPayload` im Bucket). (a) zur Hälfte: `/stats/machine-readers` zählt verifizierte Abrufe, und weil nur die eine Regel aus S2 läuft, kann ein Urteil auf einer Zeile nur aus `cf.verified_bot_category` selbst stammen — Free füllt das Feld also für manche verifizierten Bots. Die Zahl mischt aber alle Anbieter und die Flächen `page`/`shell`/`asset`; ob gerade Googlebots `page`-Zeilen ein Urteil tragen und welche Zeichenkette, zeigt erst die gefilterte Spalte `verified_category` (der `gcloud logging read` oben) — der steht aus. (b), (c), (e) stehen aus | `gcloud logging read`, `bq query`, Admin-Route | (d) direkt nach dem Deploy von PR 3, der Rest nach PR 3 bzw. PR 4 |

Die Migration `0033_link_shares` läuft über den `kurrentschrift-migrate`-Job
im Deploy von PR 4a (automatisch, aber gegen die geteilte DB; vorher
`/verify-migrations`).

## 10. Bauplan

Sieben PRs (PR 4 in zwei Schritten), jeder für sich auslieferbar; jeder
mit Changelog-Fragment, Glossar-Nachzug („(geplant)" fällt) und
Status-Nachzug hier.

1. **Besucher-Tracker** — manueller Seitenaufruf, geschlossene Events,
   Stummschaltung auf `/admin*`, `formSubmissions: false`,
   `stay.ts`/`useStay.ts`, `stayed_10s` nicht-interaktiv, `page_not_found`
   raus; `analyticsBeforeLink`. Prüft: Vitest-Port der anyplot-Tests,
   `/verify-frontend`, Plausible zeigt `stayed_10s` ab Tag 1, `/admin`
   verschwindet aus den Seiten. ZUERST, damit `ENGAGED_SINCE` früh liegt.
   **Gebaut (2026-12-19)** in `app/src/lib/analytics/` (`plausible.ts`,
   `stay.ts`, `useStay.ts`, `VisitTracker.tsx`), gerendert von
   `RootBoundary` und an seiner Stelle von `RouteError`; zusätzlich zum
   Plan: die gesendete Adresse trägt aus der Abfrage nur die
   Kampagnen-Parameter, damit ein in `?text=` getipptes Wort nicht zu
   Plausible reist. Ausgehende Links und Downloads behalten die Vorgaben
   des Skripts (wie anyplot). S11 ist erledigt (2026-12-19), und
   `ENGAGED_SINCE` = 2026-12-20 ist der erste volle Tag nach dem Deploy.
2. **Sprung-Weg** (nach S3; S2 erst vor PR 3) — Worker löscht die
   Urteils- und Sprung-Header (gebaut: vier),
   `@seo_proxy` setzt `X-Prerender-Bot-Category`, `X-Prerender-Source`
   (`live` nur mit `$origin_gate_match` und ohne `run.app`) und
   `X-Prerender-Proof`; `app/Dockerfile` bekommt `ENV SEO_HOP_SECRET=""`
   und den erweiterten Envsubst-Filter, `app/cloudbuild.yaml`
   `--update-secrets=SEO_HOP_SECRET=SEO_HOP_SECRET:latest`; Doku der Regel
   und der Gate-Abhängigkeit (Rückbau-Block) in
   `infra/cloudflare/README.md`. Kein Lesecode. Prüft: nginx-Test aus dem
   Konfig-Text (`tests/test_app_crawler_path.py`: jeder Sprung trägt die
   drei Header, `run.app` oder kein Gate-Treffer → `synthetic`,
   `SEO_HOP_SECRET` im Filter), der App-Image-Job in `.github/workflows/ci.yml`
   bootet ohne das Geheimnis, Worker-Test der Löschungen.
   **Gebaut (2026-12-19).** Das Geheimnis steht nicht in `app/nginx.conf`
   (das kopiert das Image wörtlich, envsubst rendert nur Templates), sondern
   in einem eigenen `app/seo-hop.conf.template` als `$seo_hop_proof`; die
   Herkunft ist die Map `$machine_source` (Name wie anyplot, damit PR 3 sie
   für nginx' eigene Zeilen weiterverwendet). Das Urteil geht als roher Wert
   von `X-Verified-Bot-Category` mit, aber **nur neben `live`** (Map
   `$hop_bot_category`, sonst leer, also kein Header): abseits der Kante
   schreibt der Aufrufer diesen Header selbst, und er reiste sonst neben
   einem echten Beweis. Der Beweis sagt also nur „kam von unserem nginx";
   verbürgt sind darunter die Herkunft und ein Urteil allein bei `live`.
   Die geschlossene Kategorie-Liste kommt mit PR 3. Der Worker löscht
   zusätzlich `X-Prerender-Proof`, damit der Apex-Pfad nie ein Sprung ist.
   Der App-Image-Job bootet das Image ohne und mit Geheimnis (`nginx -t`,
   gerenderter Wert, saubere Logs); der Worker-Test führt das Modul mit
   einem Stub-`fetch` aus. Offen: **vor dem Merge** die Formprüfung des
   Geheimnisses aus §9 S3 — PR 2 hängt es schon an und schickt es als
   Header, ein Zeilenumbruch, ein `"` oder ein `$` im Wert bräche oder
   verfälschte den gerenderten Beweis; S4 nach dem Merge; S2 ist Vorbedingung
   für PR 3, den ersten, der die Header liest — davor ist ihr Fehlen
   harmlos (kein Urteil, also nichts verifiziert).
3. **Maschinenlese-Zeilen** (nach S5–S7) — `api/verdict.py` (mit
   `secret_matches()`), `--update-secrets=SEO_HOP_SECRET=…` in
   `api/cloudbuild.yaml`,
   `api/machine_reads.py` (Modell, Logger, `AUDIENCE_SQL`), Middleware statt
   `record_bot_fetch`, nginx-`log_format`/Maps/`access_log`,
   `api/telemetry/views/`, `hosting`- und `data`-Satz, Bot-Site
   stillgelegt, `crawler-richtlinie.md` §3, `frontend-stack.md` §6 und
   `write-api.md` (Zählung der Assets) neu, Glossar „Bot-Site" als
   abgelöst. Prüft: Port von anyplots `test_machine_reads.py` und
   `test_machine_reads_nginx.py` (`$machine_who` = `AI_AGENTS`, Schlüssel
   gleich, kein Rohwert in einer Zeile, `AUDIENCE_SQL` = View), ein Schritt
   im App-Image-Job von `.github/workflows/ci.yml` (Browser schreibt keine
   Zeile, ein Crawler auf `robots.txt` genau eine), Middleware-Tests (nur
   Produktion, Sprung ohne gültigen Beweis → `synthetic`, auch bei leerem
   Geheimnis, ein Proof-Header mit Byte ≥ 0x80 → `synthetic` und keine
   500, gefälschtes Urteil über Kante und Worker → unverifiziert, ein
   Fehler im Zähl-Teil ändert die Antwort nicht).
   **Aus dem Review von PR 2, für den Bau:** ein leer konfiguriertes
   Geheimnis passt nie zu einem fehlenden oder leeren Header; verglichen
   wird zeitkonstant über `secret_matches()`; die API loggt
   `X-Prerender-Proof` nie (kein Header-Dump, keine Fehlermeldung mit dem
   Wert); die Kante entfernt `X-Prerender-*` auf `api.kurrentschrift.ink`
   nicht, der Beweis ist dort also der einzige Schutz. Die Formprüfung
   des Geheimnisses gehört schon vor den Deploy von PR 2 (§9 S3).
   **Gebaut (2026-12-19)**, ohne S5 (Eigner: kein Export). `api/verdict.py`
   (`hop_proven`, `verified_category`, `source_of`; Kategorie-Liste =
   Cloudflares 17 plus `verified`, Unbekanntes wird `other`),
   `api/machine_reads.py` (Modell, Logger `kurrentschrift.machine_reads`,
   Routen-Tabelle, `AUDIENCE_SQL` mit einer ausdrücklichen Zeile für
   `verified` → `other`, also Faltung allein über `kind`), Middleware
   `record_machine_read` an der Stelle von `record_bot_fetch`, nur in
   Produktion; `SEO_HOP_SECRET` in der bestehenden
   `--update-secrets`-Zeile von `api/cloudbuild.yaml`. nginx: `log_format
   machine_read`, `access_log … if=$log_machine_read` auf http-Ebene, die
   Maps `$machine_who` (= `AI_AGENTS`), `$machine_agent`, `$machine_kind`,
   `$machine_category` (auch `verified`), `$machine_route`,
   `$machine_surface` (über `$is_bot`, anyplots `$prerender` ist nicht
   portiert), `$machine_host`, `$machine_method`, `$log_machine_read`;
   `$hop_bot_category` reicht jetzt den geschlossenen `$machine_category`
   weiter statt des Rohwerts, und `@seo_proxy` sendet `X-Forwarded-Host`
   (von der API nur mit Beweis gelesen). Abweichungen vom Plan und von
   anyplot: **Ids** heißen `source_id` und `glyph_key` (`source` ist schon
   `live`/`synthetic`); **HEAD** schreibt in beiden Schreibern keine Zeile
   (die bestehende Regel „ein Vorabruf ist kein Lesen" — anyplot zählt ihn
   als GET); **ein Sprung**: nginx schreibt jeden, die API jeden
   bewiesenen unter nginx' Id, die View behält nginx' Zeile (anyplot: die
   API lässt nginx die 5xx, nginx schreibt nur sie — ein von der API-Kante
   abgewiesener oder verspäteter Sprung fiele dort heraus oder doppelt an;
   so gebaut im Nachzug zu PR 3);
   **`live` abseits des Sprungs** verlangt das `X-Origin-Secret` der Kante
   (anyplot: Host allein); **Fläche `asset`** sind die
   fünf früheren `asset_fetch`-Routen (Buchstabe JSON/SVG, Wort JSON/SVG
   in Query- und Pfad-Form, Tafel-Ausschnitt), der Batch-Read und die
   Wortproben-Ausschnitte sind `api`; Hop-Pfad ist nur `/seo-proxy/*`
   (Sitemap und `llms.txt` liefert nginx hier selbst). `visitor_ip` ist mit
   der Bot-Site entfernt. Geprüft: `tests/test_machine_reads.py`,
   `tests/test_machine_reads_nginx.py`, die angepassten Middleware-Tests in
   `test_api_http.py`/`test_api_origin_gate.py`, ein Schritt
   „Machine-read lines" im App-Image-Job. Offen: S8 (Views ausführen), S10,
   S13 (d) direkt nach dem Deploy — mit dem Rückweg aus der S13-Zeile.
4. **Geteilte Links** — braucht PR 3 (`api/verdict.py`). In zwei Schritten,
   weil App und API getrennt deployen und eine Vorschau sonst kurz auf eine
   404 zeigte: **4a** (API) `/og/{page}.png` mit `private, no-store`,
   `og.png` im API-Image, Migration `0033_link_shares` mit `source`,
   `api/shared_links.py`, der Teilungs-Satz im `data`-Absatz; **4b** (App),
   erst wenn 4a live ist, die absoluten API-URLs in
   `prerender.ts`/`index.html`. Prüft: `/verify-migrations`, Port von
   anyplots `test_shared_links.py` (304 zählt als bedient),
   `cf-cache-status` auf der neuen URL nach dem Deploy.
   **4a gebaut (2026-12-19).** Route `api/routers/og.py` (öffentlich,
   hinter dem Origin-Gate wie jede Lese-Route, nicht ausgenommen), Karte
   `app/public/og.png` über `settings.og_image_path`, im Image per
   `COPY` (der App-Image-Job in `ci.yml` prüft Datei und Auslieferung);
   starkes `ETag` aus den Bytes, damit eine bedingte Anfrage
   wirklich 304 bekommen kann; unbekannter Schlüssel und fehlende Karte →
   404, ungezählt. `api/shared_links.py` mit `OG_PAGES` (Schlüssel →
   Route), anyplots Plattform-Tabelle und Schreibgrenzen wörtlich;
   **verifiziert** heißt wie bei anyplot: Urteil der Kante UND `live`
   (abseits der Kante ist der Urteils-Header der des Aufrufers). Migration
   `0033_link_shares`: Schlüssel `(day, platform, verified, page, source)`,
   CHECK auf `page` und zusätzlich auf `source`, keine Id. Die Schlüssel
   sind zugleich die Routennamen der Maschinenlese-Zeile (Fläche `og`);
   `statistik` steht schon in der Liste (Bild und CHECK existieren, die
   Seite kommt mit PR 7), der Abgleich mit `paths.ts` führt sie als
   „ausstehend" und schlägt an, sobald PR 7 die Route einträgt. Zusätzlich
   zum Plan: ein HEAD-Vorabruf zählt keine Teilung (dieselbe Regel wie bei
   den Zeilen; `HeadAsGetMiddleware` markiert den umgeschriebenen Scope).
   Der Teilungs-Satz im `data`-Absatz wandert nach **4b**: er beschreibt,
   was erst `og:image` auf der API-URL auslöst, und geht mit der App aus,
   wie das Impressum selbst. Geprüft: `tests/test_shared_links.py`,
   `/verify-migrations` (Kette, `alembic check` ohne Drift, Rundweg).
   Offen: Deploy (der Migrate-Job läuft `0033` gegen die geteilte DB),
   dann 4b, dann `cf-cache-status` messen.
   **4b gebaut (2026-12-20)**, nachdem 4a live war (`/og/{page}.png`
   antwortete 200 `image/png`, `private, no-store`). `prerender.ts` führt
   `OG_PAGES` als TS-Zwilling der Python-Tabelle (wörtliche Routen, damit
   `tests/test_shared_links.py` das Objekt als Text lesen und Schlüssel,
   Routen und Reihenfolge gleichhalten kann; die Python-Tabelle hält
   weiterhin `paths.ts`); jede vorgerenderte Seite nimmt ihr `og:image`
   und `twitter:image` über `ogImageFor(route)` aus ihr, `index.html` zeigt
   auf `home` (derselbe Test pinnt beide Zeilen). Abweichung vom Plan:
   **Impressum und 404** haben keinen Schlüssel und behalten das ungezählte
   `/og.png` des Apex, statt die Karte von `home` zu leihen — sonst stünde
   eine geteilte Impressums-Seite in „Meistgeteilt" als Startseite (§5).
   Die SPA setzt `og:image` zur Laufzeit nicht (`usePageMeta` nur Titel,
   Beschreibung, URL), dort war nichts nachzuziehen. Der Teilungs-Satz steht
   im `data`-Absatz vor dem Schlusssatz (§8.2), `lastUpdated` war schon
   Dezember 2026. Weil sich der Kopf jeder vorgerenderten Seite ändert,
   verlangte die Lastmod-Wache alle zehn `<lastmod>` in `sitemap.xml`
   neu. Die Anker `zaehlung`/`geteilte-links` bleiben für PR 7, der die
   Kacheln baut, die darauf verlinken. Im Satz heißt es „wird ein
   Vorschaubild abgerufen", nicht „holt dieser Dienst": bei WhatsApp,
   Signal und Viber holt es das Telefon des Absenders. Aus dem Review:
   `bot-serving-check.yml` prüft täglich zusätzlich `/og/home.png` am
   Cloud-Run-Origin der API, als HEAD mit Browser-Kennung, damit die Probe
   keine Teilung und keine Zeile schreibt (ein Test pinnt 200 `image/png`
   ohne Zählung); und ein Test hält jedes Teilungs-Token, das die Seite
   liest, in `$is_bot` (ausgenommen die reinen Bild-Abrufer
   `slack-imgproxy` und `github-camo`) — ein Dienst außerhalb bekäme die
   SPA-Hülle und zählte jede Teilung als `home`. Heute fehlt keines. CSP und
   `crawler-richtlinie.md` brauchten nichts.
   Geprüft: `tests/test_shared_links.py`, `prerender.test.ts`, Build,
   Playwright gegen den Build. Offen: `cf-cache-status` auf
   `/og/home.png` nach dem App-Deploy messen und eine erste echte
   Teilung in `link_shares` sehen.
5. **Lese-API für Maschinen und Teilungen** (nach S8) —
   `api/machine_reads_query.py` + REST-Client, `/stats/machine-readers`,
   `/stats/shared-links`, `/stats/detail` (Admin), `STATS_CACHE` nur auf
   `ok`, sonst `NO_STORE`, der portierte Prozess-Cache mit negativer
   Kurz-Speicherung, `_MACHINE_READS_DATASET` als Vorgabe in
   `api/cloudbuild.yaml`.
   Prüft: Port von anyplots `test_machine_reads_query.py`, `/verify-api`,
   `test_api_public_surface.py`.
   **Gebaut (2026-12-20).** `api/machine_reads_query.py` (Port: `public_sql`,
   `detail_sql`, `read_public`, `read_detail`, der REST-Client
   `BigQueryRest` mit `decode_rows`, `DATASET_PATTERN`, `query_client`),
   `api/routers/stats.py`, die Lese-Hälfte in `api/shared_links.py`
   (`public_numbers`, `detail_numbers` über EINE Abfrage
   `LinkShareRepository.window`), `STATS_CACHE` in `api/http.py`,
   `machine_reads_dataset` in `core/config.py`, `_MACHINE_READS_DATASET` mit
   der Vorgabe `kurrentschrift.machine_reads` in der `--set-env-vars`-Zeile;
   `google-auth` und `requests` stehen ausdrücklich in `pyproject.toml`.
   **Gleich wie die Views, gepinnt:** die Abfragen deduplizieren wie
   `01_reads.sql` (je `line_id` nginx' Zeile zuerst, dann die früheste —
   anyplot nimmt nur die früheste), ein Test liest die `QUALIFY`-Klausel aus
   der View und vergleicht sie mit `DEDUP_PARTITION`/`DEDUP_ORDER`; `SERVED`
   ist der `served`-Ausdruck von `02_daily.sql`, die öffentlichen Flächen
   `page` · `shell` · `asset` sind die, die deren Kopf nennt; `og` kommt in
   der öffentlichen Abfrage nicht vor (Test, aus dem Review von PR 4a).
   Damit ein Sprung über den Fensteranfang so zählt wie in der View, liest
   die Deduplizierung einen Tag mehr (`DEDUP_MARGIN`; eine unter
   `--cpu-throttling` eingereihte API-Zeile kann Stunden nach nginx' Zeile
   landen) und das Fenster wird erst danach geschnitten, an beiden Enden:
   `@since` bis ausschließlich `@until` (Beginn des nächsten UTC-Tags), so
   deckt jedes Feld einer Antwort dieselben Tage. Das ist eine begrenzte
   Näherung an die View, die über den ganzen Bucket dedupliziert; der Tag
   mehr kostet rund 4 % Scan, weiter Megabytes. Eine Zeile ohne Anbieter oder Art heißt
   `unknown`, die Anbieter-Zeilen summieren sich so zu `requests`;
   `synthetic` ist jede Zeile, die nicht `live` ist.
   **Der BigQuery-Aufruf** läuft in `europe-west4` (Ort des Buckets) mit
   `maximumBytesBilled` = 1 GiB: das Fenster scannt Megabytes, eine
   Abfrage nahe an einem Gibibyte hieße verlorene Partitions-Beschneidung
   und soll scheitern statt abrechnen. Eine zweite Ergebnisseite
   (`pageToken`) wird als Fehler gemeldet statt still abgeschnitten; jeder
   Thread hat seine eigene Session, so wartet keine Abfrage auf eine
   andere. Die beiden Hälften des Admin-Details laufen nebeneinander.
   **Der Prozess-Cache** `api/stats_cache.py` ist anyplots
   `get_or_set_cache`, auf die wenigen Schlüssel verschmälert: eine Kachel
   1 h, danach die alte Antwort sofort und EINE Erneuerung im Hintergrund,
   nach 6 h verfallen; das Admin-Detail 600 s ohne Altphase; je Schlüssel
   eine Abfrage zugleich, als eigene Aufgabe: ein kalter Abruf wartet
   höchstens 5 s (`WAIT_S`) und antwortet dann `unavailable`, die Abfrage
   läuft weiter und legt ihre Antwort für den nächsten ab — bei einer
   Instanz mit 30 Plätzen hält so kein Abruf einen Platz für eine ganze
   BigQuery-Zeitgrenze. Die Abfrage selbst ist auf 60 s begrenzt
   (`FACTORY_TIMEOUT_S`): eine hängende wird aufgegeben, als Fehler gemerkt
   und freigegeben, ein späterer Abruf versucht es neu. Beim Herunterfahren
   nimmt `stats_cache.shutdown` vor `close_db()` keine Abfrage mehr an und
   bricht die laufenden ab, damit keine späte Erneuerung die DB-Engine neu
   öffnet. Ein Fehler wird 45 s gemerkt (`RETRY_AFTER_S`), eine
   von BigQuery nicht fertig gewordene Abfrage 5 min (sie hat ihren Scan
   schon abgerechnet); in der Zeit antwortet jeder Abruf `unavailable`
   ohne neue Abfrage — auch nach einer gescheiterten
   Hintergrund-Erneuerung, die alte Antwort bleibt dann stehen. Der UTC-Tag
   steht nicht im Schlüssel, sondern an der Antwort: nach Mitternacht geht
   die gestrige Antwort noch einmal sofort hinaus, und eine Erneuerung im
   Hintergrund rechnet das neue Fenster — nach dem Tageswechsel kann die
   Kachel also eine Weile das Fenster von gestern zeigen. Wie lange, hängt
   an `--cpu-throttling`: nach der Antwort hat die Instanz kaum CPU, eine
   Erneuerung kann erst mit einem späteren Abruf fertig werden. So gewollt
   (stale-while-revalidate); begrenzt ist es durch das Verfallen nach 6 h.
   **Antwort-Formen.** `/stats/machine-readers`: `status`, `days` (28),
   `points` (je UTC-Tag `for_person`, `index_training`, `search`,
   `unverified`), `totals` (dieselben vier), `generated_at`.
   `/stats/shared-links`: `status`, `window_days` (28), `verified` (die
   Hauptzahl), `unverified` (die Zeile daneben, nie hineingerechnet),
   `days` (je UTC-Tag beide), `platforms` und `pages` (je `verified` und
   daneben `unverified`, nie eine Summe; die Seite mit `route`; gelistet
   nur, was mindestens einen verifizierten Abruf hat, geordnet nach ihm),
   `generated_at`.
   `/stats/detail?days=7|28` (`require_admin`): `machine_readers`
   (Summen, `synthetic`, die Anbieter-Matrix je Anbieter und Art mit allen
   sieben Flächen, 404 und den fünf häufigsten Routen als
   `Fläche:Route Id`, je Tag auch `seo`, `preview`, `other`) und
   `shared_links` (öffentliche Zahlen, `other`, `other_verified`,
   `synthetic`, Zeilen je Seite, Plattform und Herkunft). Jede Hälfte
   scheitert für sich. Ausführlich in `docs/reference/frontend-stack.md` §6.
   **Abweichungen.** Von anyplot: die Teilungs-Hauptzahl zählt nur
   verifizierte Abrufe (anyplot summiert), und Plattformen und Seiten
   erscheinen nur mit einem verifizierten Abruf und nach ihm geordnet —
   ein gefälschter Abruf ist immer unverifiziert und ändert so keine
   öffentliche Zahl außer den unverifizierten (ein Test mit 10 000
   gefälschten Abrufen pinnt das); reine Unverifiziert-Einträge stehen nur
   im Admin-Detail. Das Admin-Fenster
   ist 7/28 statt 7/30 (gleich dem öffentlichen); je Tag steht auch
   `unverified`; ein Fehler wird kurz gemerkt (anyplot: nie). Ohne
   Datenbank antwortet `/stats/shared-links` `not_configured` wie bei
   anyplot, eine fehlende Tabelle `unavailable`. Die Maschinenlese-Zeile
   nennt die beiden öffentlichen Routen `stats_machine_readers` und
   `stats_shared_links` (Fläche `api`), `/stats/detail` wie jede
   Admin-Route `other`. **Ein
   Widerspruch im Plan:** die Verfallsregel (§7) will im Fall „noch kein
   Urteil verdrahtet" eine neutrale Zeile „nach Anbieter: …", E4 legt die
   Anbieter-Matrix aber ins Admin. PR 5 hält E4: öffentlich gibt es keine
   Anbieter; die Kachel erkennt den Fall an `totals` (alle drei Publika
   null, `unverified` größer null) und kann die Zahl neutral nennen — PR 7
   entscheidet die Zeile, der Eigner gegebenenfalls die Weiche. Die
   Draht-Typen in `app/src/lib/api/` kommen mit PR 7, der sie liest.
   Geprüft: `tests/test_machine_reads_query.py`,
   `tests/test_stats_cache.py`, `tests/test_api_stats.py`, die Lese-Fälle in
   `tests/test_shared_links.py`, `test_api_public_surface.py` (zwei
   öffentliche Routen, `/stats/detail` reserviert), `/verify-api` ohne
   Datenbank und Dataset. S6 und S8 (Rechte des Laufzeit-Accounts, Views)
   sind seit dem 2026-12-19 erledigt; offen ist nur, nach dem Deploy
   einmal `/stats/machine-readers` und `/stats/detail` gegen Produktion zu
   lesen.
6. **Lese-API für Besuche** (nach S12) — `/stats/visitors` über die
   Stats-API v2, `ENGAGED_SINCE`, Secret in `--update-secrets`. Prüft: Port
   der neun anyplot-Fälle (`tests/test_api_stats.py`).
   **Gebaut (2026-12-20)** in `api/plausible_visitors.py`, die Route in
   `api/routers/stats.py` auf demselben Prozess-Cache und denselben
   Cache-Köpfen wie PR 5. Zwei Abfragen zugleich über `[heute−27, heute]`
   der Site-Zeitzone: eindeutige Besucher und Besuche je Tag, und die mit
   `stayed_10s` + `input=yes`. **Antwort-Form:** `status`, `days` (28),
   `timezone`, `engaged_since`, `points` (je Tag `visitors`, `visits`,
   `engaged` — `null` heißt „nicht gezählt"), `totals` (`engaged`,
   `visitors`, `counted_days`), `generated_at`. Einstellungen in
   `core/config.py`: `plausible_api_key` (Secret), `plausible_site_id`
   (`kurrentschrift.ink`), `plausible_api_url`, `plausible_timezone`
   (`Europe/Zurich`), `engaged_since` (2026-12-20, Eigner); nur der
   Schlüssel steht in `api/cloudbuild.yaml`, die übrigen tragen ihre
   Vorgabe im Code, damit es nur eine Stelle gibt. **`ENGAGED_SINCE`:** wie
   anyplot ist `engaged` vor dem Datum `null`, und nach §7 zählen beide
   Summen in `totals` nur gezählte Tage — auch die Zeile „alle Besucher",
   die so nie ungezählte Tage gegen gezählte stellt; die Tagesbesucher
   davor stehen in `points` weiter bereit. Scheitert nur die zweite
   Abfrage, bleibt die Antwort `ok` mit `engaged` = `null` an jedem Tag
   (die Verfallsregel aus §7) — ab `ENGAGED_SINCE` aber als **verminderte
   Antwort**: sie ersetzt nie eine gehaltene GUTE Antwort (die Erneuerung
   scheitert stattdessen, die gute Antwort bleibt), wohl aber eine
   gehaltene verminderte, damit die Besucherzahlen weiterlaufen; sie geht
   `private, no-store` hinaus und wird nach der Wartezeit ihres Fehlers
   erneut gefragt (45 s, eine Abweisung 10 min, eine Ratenbremse ihr
   `Retry-After`), nie eine Stunde gehalten. Scheitern beide Abfragen,
   gilt die längere Wartezeit.
   **Abweichungen von anyplot:** die drei Status statt
   `points: []` für „keine Daten"; `timezone` und `totals` in der Antwort;
   Zeitzone, Site und Datum als Einstellungen statt Modul-Konstanten; jede
   Abweisung mit 4xx außer 408 (Schlüssel, Tarif, Site, Abfrage) wird
   10 min gemerkt, eine Ratenbremse (429) so lange `Retry-After` sagt
   (Sekunden oder HTTP-Datum; mindestens 45 s, höchstens 1 h, ohne Kopf
   10 min), jeder andere Fehler 45 s (anyplot merkt keinen Fehler); die
   Log-Zeile nennt Status und Anfang der Plausible-Antwort auf einer Zeile
   und in Anführung, mit dem Schlüssel und jedem `Bearer …` geschwärzt, nie
   die Anfrage mit dem Schlüssel. Die Maschinenlese-Zeile nennt die Route `stats_visitors`.
   Anyplots Fälle sind es heute zehn, nicht neun (die Tages-Fälle
   dreifach parametrisiert); alle zehn sind portiert, dazu Abweisung,
   Cache und Schlüssel-Schutz. **Vor dem Merge:** S12 — ohne das Secret
   scheitert der Deploy-Schritt (der Kandidat dient nie, aber kein
   späterer Deploy gelingt, bis S12 erledigt ist); S11 ist erledigt.
   Danach einmal `/stats/visitors` gegen Produktion lesen: `status: ok`,
   28 Punkte, der letzte mit dem heutigen Zürcher Datum — und sobald es
   echte engagierte Besucher gibt, ausdrücklich `totals.engaged > 0`
   (bleibt es bei 0, obwohl Plausible `stayed_10s` mit `input=yes` zeigt,
   stimmt der Filter nicht). **Für PR 7:** die Seite nimmt „heute" aus
   `points[-1].date`, nicht aus der Uhr des Browsers — die Tage sind die
   der Plausible-Site, und ein Leser in einer anderen Zeitzone sähe sonst
   den falschen letzten Tag.
7. **Die Seite** — `/statistik`, drei Kacheln in endgültiger Form, Footer,
   `seo.ts` (`noindex`), Prerender, Design-System-Routenzeile,
   `analyticsAfterLink`. Geht live, sobald PR 5 und 6 stehen — sie wartet
   nicht auf ein volles Fenster (§11 E9). Prüft: `/verify-frontend`
   (Typ-Boden, Touch-Ziele, Tastatur, CVD), `seoCoverage.test.ts`, je
   Kachel ein Seiten-Test, in dem nur ihr Abruf scheitert. Die
   Besuche-Kachel nimmt „heute" aus `points[-1].date` der Antwort, nicht
   aus der Uhr des Clients (PR 6).
   **Gebaut (2026-12-20).** Route `paths.statistik` (lazy
   `pages/StatistikPage.tsx`), die Seite in `sections/statistik/`:
   `StatistikView` (`PageContainer width="text"`, `PageHeader` „Die Seite
   in Zahlen" ohne Eyebrow, Intro mit Link auf `/impressum#zaehlung` und
   das Plausible-Dashboard), drei Kacheln mit je eigenem Abruf
   (`useTileRead`, ein Wiederholversuch) und eigenem Verfall, die Teile
   in `TileParts.tsx`. Die Antworten liest `readers.ts` tolerant: fehlende
   Felder sind „nichts gezählt", unbekannte werden übergangen; ein
   Körper ohne oder mit unbekanntem `status` (`{}`, `{"error": …}`, die
   HTML-Seite eines 502) ist fremd und „nicht verfügbar" statt einer
   Ausnahme — diese API hat nie ohne `status` geantwortet, anyplots
   Altformen werden nicht gelesen. Draht-Typen in `lib/api/types.ts`,
   der Abruf `getStatsTile` in `lib/api/endpoints.ts`, Texte in
   `locales/de/statistik.ts` (nicht im `de`-Fass, wie die Schriftkunde).
   **Tagesstreifen:** ein Farbton (Viridian, 3,72 : 1 auf `paper.hi`,
   3,28 : 1 auf `paper.bg`, `paper.test.ts`), ein Tag ohne Zahl ist ein
   durchgezogener Boden, ein nicht gezählter Tag derselbe Boden
   gepunktet (Strichart statt Farbe); der Streifen ist EIN `role="img"`
   mit einem Namen (Zeitraum, stärkster Tag, Zahl ungezählter Tage,
   Verweis auf die Tabelle), kein Balken ist fokussierbar. „Tageswerte"
   ist ein natives `<details>` mit 44-px-`summary` und dem Fokusring;
   die Tabelle nennt ihre Tage (UTC bzw. die Zeitzone der Antwort), die
   Daten aus der Antwort, nie aus der Uhr; „heute" heißt keine Zeile,
   denn nach Mitternacht kann die gehaltene Antwort noch das Fenster von
   gestern sein (Prozess-Cache, PR 5). Die Besucher eines ungezählten Tags
   stehen in der Tabelle (sie wurden gezählt), nur die beiden Summen
   lassen ihn aus (InfoHint); ist kein Tag gezählt, steht statt beider
   Summen „nicht gezählt", ist es nur ein Teil, sagt die Kopfzeile „an N
   von 28 Tagen gezählt". Die alleinstehenden Links („Wie gezählt wird",
   der Plausible-Link einer ausgefallenen Besuche-Kachel) tragen
   `hitArea()`, Zeilen mit InfoHint sind auf 44 px gepolstert, damit zwei
   untereinander sich die Trefferflächen nicht nehmen; die
   Fünf-Spalten-Tabelle passt auf 390 px (knappe Zellen, Silbentrennung
   in den Köpfen).
   **Entscheide beim Bau.** (1) Die Anker: `geteilte-links` sitzt auf
   dem `data`-Absatz, denn dort steht der Teilungs-Satz — und daneben der
   Maschinenlese-Satz, darum verlinkt auch die Maschinenleser-Kachel
   dorthin; `zaehlung` sitzt auf dem `analytics*`-Absatz („Und gezählt
   wird …"), auf den die Besuche-Kachel und das Intro zeigen. Ein
   Sprung auf `/impressum#…` scrollt nach dem Laden des Chunks
   (wie die Schriftkunde), `scrollMarginTop` hält die Kopfleiste frei;
   die vorgerenderte Impressum-Seite trägt dieselben `id`s. (2) Der
   Widerspruch §7 ↔ E4 (siehe PR 5): E4 gilt, öffentlich gibt es keine
   Anbieter — und die neutrale Zeile der Verfallsregel entfällt ganz: die
   Maschinenlese-Zeilen gibt es erst seit PR 3 (2026-12-19), und das
   Urteil kam mit ihnen, einen Zeitraum ohne Urteil gibt es in den Daten
   nicht. Die Hauptzahl ist immer die Summe der drei bestätigten Publika
   (mehr zählt die öffentliche Abfrage nicht), die unbestätigten stehen
   immer auf eigener Zeile, als Behauptung benannt („Abrufe von
   Programmen, die sich als bekannter Anbieter ausgeben, ohne Bestätigung
   durch Cloudflare"). (3) Die ältere Teilungs-Form ohne `verified`
   entfällt ebenso (siehe oben). (4) `/stats` ist in nginx'
   `$machine_route` `other`, `/statistik` bekommt den Namen `statistik`
   (nginx-Karte und `PAGE_ROUTES`; der Name stand im Typ schon bereit),
   `PENDING_ROUTES` in `tests/test_shared_links.py` ist entfallen.
   **Abweichungen vom Plan.** Vorgerendert wird die Seite doch (die
   Prerender-Abdeckung verlangt jede Route): `noindex`, ohne `canonical`
   (wie `usePageMeta` bei `noindex`), mit den Kachel-Titeln, ihren
   Kopfzeilen und den drei JSON-Adressen; sie steht in keiner Sitemap und
   nimmt darum wie die 404 das neueste Datum der Datei. Die
   Crawler-Navigation und der Crawler-Footer nennen sie nicht — erreichbar
   ist sie dort aus dem Impressum, so bleiben die übrigen Seiten
   unverändert. `seoCoverage.test.ts` und `prerender.test.ts` führen
   `noindex`-Routen als eigene Menge.
   Geprüft: Vitest (u. a. `StatistikView.test.tsx` mit je Kachel einem
   Seiten-Test, in dem nur ihr Abruf scheitert, `readers.test.ts` für die
   Verfallsregel), `tests/test_shared_links.py`,
   `tests/test_machine_reads*.py`, Build, Prerender, Playwright gegen
   `vite preview` mit abgefangener API (alles ok, eine Kachel scheitert,
   alles `not_configured`; 1440 und 390 px; Tastatur-Durchgang; keine
   Konsolenfehler außer dem absichtlichen 502). Offen: nach dem Deploy
   `/statistik` gegen Produktion ansehen und `/stats` → 301 messen.

## 11. Entschieden 2026-12-19, Eigner

Alle neun Weichen sind gestellt. Die verworfenen Optionen bleiben mit einer
Zeile Begründung stehen.

**E1 — Wo wird eine Teilung gezählt? → A: am Vorschaubild der API**
(`https://api.kurrentschrift.ink/og/{page}.png`, `private, no-store`, §5;
die Form des Cache-Headers ist eine Bau-Einzelheit, keine neue Weiche).
Verworfen: B, der Seitenabruf am `/seo-proxy` — Urteil nur über die
Sprung-Kopie, Neuabrufe ohne Teilung zählten mit. C, vorerst gar nicht —
der Eigner will die Zahl.

**E2 — Wo liegen die Maschinenleser-Zahlen? → C: anyplots BigQuery-Kette,
volle Parität** (§4) — gegen die damalige Empfehlung A. Verworfen: A,
Tageszähler in Postgres — keine Parität, keine nginx-Zeilen. B, Zeilen in
`_Default` über die Logging-API — nach 30 Tagen weg.

**E3 — Was ist „die Aktion"? → A: jede echte Eingabe** (Zeiger ≥ 4 px,
Druck, Klick, Berührung, Taste, Mausrad; §6). Verworfen: B, eine Fachaktion
— verlöre die reinen Leser. C, Fachaktionen zusätzlich als Events — mehr
Pflege für eine Frage, die niemand gestellt hat.

**E4 — Was ist öffentlich? → A: alle drei Kacheln mit Plattform- und
Publikums-Aufschlüsselung;** `other`, Anbieter-Matrix und Proben nur in
`GET /stats/detail` (`require_admin`) ohne Oberfläche (§7). Verworfen: B,
öffentlich nur Summen — nimmt die Auskunft, um die es geht. C, die Seite
nur im Admin — der Auftrag lautet „öffentlich".

**E5 — Wie lange bleibt es stehen? → A: unbefristet.** Für `link_shares`
heißt das wörtlich ohne Frist (Postgres, kein Aufräum-Job). Für die
Maschinenlese-Zeilen gibt es keine eigene Aggregat-Tabelle: der Log-Bucket
IST der Bestand, und er bekommt die längste Aufbewahrung, die Cloud
Logging kennt (3650 Tage; anyplot: 180). Die Views halten keine Daten,
also läuft dort nichts ab, und das verknüpfte Dataset folgt dem Bucket.
Eine Zeile enthält nichts Persönliches (keine IP, kein UA, keine Query,
kein Rumpf, §4); das Server-Protokoll mit IP und UA bleibt davon getrennt
bei seinen 30 Tagen. Ehrlich dazu: eine Zeile trägt einen vollen
Zeitstempel und ließe sich in diesen 30 Tagen mit dem Server-Protokoll
zusammenführen; danach gibt es nichts mehr, womit sie zusammenginge.
Verworfen: B, 13 Monate — kein Grund, Zahlen ohne
Person zu verlieren. C, 30 Tage — nur das Fenster der Kachel.

**E6 — Cloudflares Cookie und Beacon? → A: JavaScript Detections und Web
Analytics abschalten, sofort** (§9 S1, §8.1). Verworfen: B, beides lassen
und benennen — das Beacon von einem fremden Host fällt unter keine
Ausnahme für unbedingt Erforderliches (§ 25 Abs. 2 TDDDG) und bräuchte eine
Einwilligung, die die Seite nicht kennt.

**E7 — Was wird aus `bots.kurrentschrift.ink`? → A: im Schreiber-PR
stilllegen, nach dem CSV-Export** (§9 S5, S10). Verworfen: B, 28 Tage
parallel — eine Site mit 18 Events in 14 Tagen, die Crawler-IPs und
eingegebene Wörter an einen Dritten schickt, liefert keinen Vergleich.

**E8 — Zählt der Eigner auf öffentlichen Seiten? → B: ja; stumm ist nur
`/admin*`** (§6). Verworfen: A, ein Schalter mit Merkzeichen im
`localStorage` — mehr Mechanik, und seine Besuche sind echte Besuche. C,
Plausibles `plausible_ignore` von Hand — dasselbe ohne Knopf.

**E9 — Was zeigt die Besuche-Kachel am Anfang? → die endgültige Fassung
vom ersten Tag an** (Antwort des Eigners, keine der drei Optionen): immer
engagierte Besuche, Tage vor `ENGAGED_SINCE` als „nicht gezählt", auch
wenn die Kachel in den ersten Tagen fast nichts zeigt (§6, §7). Verworfen:
A, die Seite erst mit vollem Fenster starten — vier Wochen ohne Seite. B,
mit „Besuchern" starten und umschalten — die Hauptzahl wechselte ihre
Bedeutung. C, ein Fenster „seit Datum" — ein Sonderfall in Code und
Kopfzeile.

Keine Weiche war die Herkunft `source`: sie ist übernommen (§3 Teil 4),
weil ohne sie die eigenen Proben die öffentliche Zahl stellen.

## 12. Nachzieh-Funde (eigener kleiner PR)

Beim Prüfen gesehen, nicht Teil dieses Plans und hier nicht korrigiert:

- `docs/reference/frontend-stack.md` nennt Bot Fight Mode an drei Stellen
  als aktiv (Abschnitte zum CLS auf `/tafel` und zur CSP); seit dem
  2026-12-10 ist er aus.
- `infra/cloudflare/README.md` sagt im Kopf, das Site-Gate werde
  ausgeschaltet ausgeliefert, ohne dazuzusagen, dass es in Produktion
  scharf ist (`docs/reference/frontend-stack.md`, gemessen 2026-12-10) —
  und §3 Teil 3 hängt jetzt daran.
