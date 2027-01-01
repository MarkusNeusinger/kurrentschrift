# Kurzglossar — die Begriffe, die im Code stehen

> **Status (2026-12-10): lebend.** Die Kurzfassung von
> [`glossar.md`](glossar.md) für den Einstieg in eine Sitzung: **124
> Einträge**, gedacht als je ein bis zwei Sätze, jeder mit dem Sprung in
> seinen Themenblock des vollen Glossars. Zwischen dem letzten Commit vom
> 2026-09-25 und dem Nachlesen am 2026-12-10 haben sich im Repo nur zwei
> Abhängigkeiten bewegt (#666, #667).
> **Was gilt:** Nachzieh-Anlass ist der Begriff selbst — er wandert
> hierher, sobald er die Zwei-von-drei-Schwelle unten erreicht und in
> keine der drei Ausschluss-Klassen fällt, und wieder heraus, sobald er
> unter die Schwelle fällt; eine PR, die einen Begriff in Code oder
> Agenten-Datei bringt, nimmt ihn im selben Zug mit auf.
> **Was offen ist:** Die Zählung aus Schritt 1 stammt aus EINEM Lauf über
> die damals letzten 40 gemergten PRs (nach beiden Schritten 77 Einträge)
> und wird nicht laufend wiederholt. Am 2026-12-10 reichten die letzten 40
> von #623 bis #667, und eine Stichprobe darüber findet die Auswahl in
> beiden Richtungen verschoben: Mindestens neun Einträge der Mess-Kampagne
> kommen nur noch im Code vor (t-Brücke, Tinten-Klammer,
> Unstetigkeits-Preis, Saat-Form · Saat-Rampe, Zwei-Züge-Modell,
> Binnenflächen-Bedingung, Saat-Korrespondenz, Kringel-Landmarke,
> Schleifenbereich · Schleifen-Registrierung), und über der Schwelle
> fehlen mindestens „Fehlerschicht" (`apiErrorText`) und „Fassung".
> Gestrichen oder aufgenommen wurde dabei nichts — offen ist ein neuer
> Lauf beider Schritte. Über 10 000 Token, ab denen die Datei diesen Block
> schuldet, liegt sie seit 2026-09-19: am Vortag waren es 97 Einträge und
> rund 9 500 Token, am 2026-12-10 waren es 122 (seither kamen
> „Fußzeilen-Lift“ und „tail_adapt“ dazu) und rund 14 000 — kein Eintrag ging,
> und die 25 neuen sind im Median doppelt so lang wie die älteren (164
> gegen 82 Token). Der nächste Zuwachs lebt weiter davon, dass auch wieder
> ein Begriff unter die Schwelle fällt.
> **Wo das Detail steht:** Nachschlage-Instanz bleibt
> [`glossar.md`](glossar.md) samt alphabetischem Schnellindex; hier steht
> **nichts**, was dort nicht ausführlicher stünde. Wie die Auswahl
> entstand, sagen die beiden Schritte unter dieser Zeile.

**Warum es diese Datei gibt.** `glossar.md` trägt über 300 Einträge und
kostete am 2026-09-04 rund 56 000 Token — mehr als die Hälfte der
damaligen Pflichtlektüre; heute sind es gut 100 000. Wer
eine Sitzung beginnt, braucht aber nicht das Vokabular des ganzen
Projekts, sondern die Wörter, die ihm in der nächsten halben Stunde
begegnen: in einem Modulkommentar, in einer Auftragszeile, in einer
Skill-Anweisung. Genau die stehen hier.

**Wie die Auswahl entstanden.** In zwei Schritten, beide nachvollziehbar.

**Schritt 1 — gezählt.** Für jeden Eintragstitel des vollen Glossars (samt
seiner Zweitnamen und der Identifier in seiner ersten Zeile) wurde mit
Wortgrenzen gezählt, wie oft er in drei Quellen vorkommt: (1) `core/`,
`api/`, `tools/`, `alembic/`, `app/src/` (`.py`/`.ts`/`.tsx`, Identifier
und Kommentare), (2) die Agenten-Dateien `CLAUDE.md`,
`.github/copilot-instructions.md` und `.claude/**`, (3) die
Beschreibungen der letzten 40 gemergten PRs. **92 Einträge** kommen in
mindestens zwei der drei Quellen vor — das ist die Kandidatenliste.

**Schritt 2 — drei benannte Ausschlüsse.** Aus den 92 fallen heraus:

1. **Wortfalle** — Titel, deren Trefferzahl aus gewöhnlicher deutscher
   Prosa stammt statt aus dem Fachgebrauch (`einen`, `Quelle`,
   `Register`, `Bogen`, `Schriftkunde`, `Offenbacher`).
2. **schon abgedeckt** — Titel, deren Inhalt hier unter einem anderen
   Eintrag steht (`tracebench` in der Bench-Familie, `Oberlinie ·
   Mittellinie · …` in **Lineatur**, `Anker` in **Anker · Sample ·
   Schritt**, `glyph_key` mit Backticks geschrieben).
3. **Ein-Arm-Etiketten** — Messnamen, die genau ein §14-Abschnitt
   benutzt (`Plateau-Anker`, `Entdrillung`, `Stack-Sensor`,
   `Karten-Soll-Vollständigkeit`, `Marken-endständige Assembly`,
   `zonale Rückweisung`, `Lineal-Soll-Budget`, `Deckungslücke`,
   `Austritts-Trim`, `Spike-Verhältnis`, `Sprung-Gate`,
   `Nachbarbindung`, `Vorkommensschranke`, `like-for-like Gate`,
   `Apex-Übergabe`, `Säulenabgang`). Sie gehören ins volle Glossar, nicht
   in den Einstieg — auch dann, wenn ihr Identifier in `core/` steht:
   `Austritts-Trim` (`exit_trim`) ist der Präzedenzfall.

Dazu kommen die Begriffe, die `CLAUDE.md` namentlich als
nachschlagenswert ausweist (Duktus-Prior, Schwellzug,
`gen_chamfer`/`doff`/`dconn`, Bézier-Handle-Floor, Cusp-Connector, M1–M4,
AIoU/LDTW). Ergebnis: **77 Einträge**. Wer die Zählung wiederholt, prüft
jeden fehlenden Kandidaten gegen eine dieser drei Klassen.

---

## 1 · Schrift

**Duktus** — wie ein Buchstabe *geschrieben* wird: Strichreihenfolge,
Richtung, Absetzpunkte. Nicht die fertige Form, sondern der Weg dorthin.
Code-Identifier `ductus`. → [§1](glossar.md#1-schrift-und-paläografie)

**Duktus-Prior** — die Kernidee des Projekts: Aus einem Foto ist nicht
ablesbar, welcher Ast einer Kreuzung zu welchem Strich gehört, also gibt
man dieses Wissen vorher vor — als von Hand autorisierten Duktus je
Buchstabe. → [§1](glossar.md#1-schrift-und-paläografie) ·
architektur.md §2

**Allograph** — zwei gleichermaßen korrekte Schreibformen desselben
Buchstabens an verschiedenen Stellen (langes ſ innen, rundes s außen). Im
Repo **getrennte Glyphen** (`longs` vs. `s`), keine Varianten.
→ [§1](glossar.md#1-schrift-und-paläografie)

**Ligatur** — eine auf der Lehrtafel als eigene Einheit gelehrte
Verbindung; der geschlossene Satz ist `ch` · `ck` · `tz` · `ſt` · `St` ·
`qu` · `ß`. Eigene Glyphen mit eigenem Duktus („enumerieren, nicht
generieren“). → [§1](glossar.md#1-schrift-und-paläografie)

**Fuge** — die Naht im zusammengesetzten Wort (Donners·tag), wo trotz
Wortmitte das runde s steht. Manueller Marker `|` im Eingabetext,
`core/shaping.py::FUGE`. → [§1](glossar.md#1-schrift-und-paläografie)

**Lesart** — ein echtes Wort, das ein gelesenes ebenso gut sein könnte:
gleiche Länge, jeder Unterschied ein dokumentierter Verwechsler. Tabelle
`lesart_forms`, `GET /lesarten?text=`.
→ [§1](glossar.md#1-schrift-und-paläografie)

**Lineatur** — das Liniensystem: **Oberlinie · Mittellinie · Grundlinie ·
Unterlinie**, dazwischen Ober-, Mittel- und Unterlänge. Das Zonen-
Verhältnis ist ein Schriftmerkmal (Sütterlin 1:1:1, Offenbacher 2:3:2).
→ [§1](glossar.md#1-schrift-und-paläografie)

**Schräglage** — wie schräg die Schrift steht. **Messkonvention im ganzen
Repo: Winkel des Abstrichs zur Grundlinie, 90° = senkrecht.** Feld
`slant_deg`. → [§1](glossar.md#1-schrift-und-paläografie)

**Schwellzug** — das An- und Abschwellen der Strichbreite bei der
elastischen Spitzfeder (Druck spreizt die Zinken). Charakteristisch für
Kurrent. → [§1](glossar.md#1-schrift-und-paläografie)

**Gleichzug** — das Gegenteil: gleichbleibende Strichstärke mit der
Redisfeder, charakteristisch für Sütterlin. Zwei Schreibgeräte, deshalb
**zwei getrennte Metriken**.
→ [§1](glossar.md#1-schrift-und-paläografie)

**Federwinkel** *(`alpha`)* — Winkel der Bandzugfeder-Schneide zur
Schreiblinie; bei der Offenbacher lehrt Koch konstante 15°, woraus das
Breitengesetz folgt. `core/widths.py::BroadNib`, nie pro Quelle gefittet.
→ [§1](glossar.md#1-schrift-und-paläografie) · federmodelle.md §2

**Anstrich · Auslauf** — der Zustrich am Buchstabenanfang und der
Ausläufer am Ende. Im Wort **nicht gespeichert**, sondern vom Composer
aus dem Slot-Kontext gesetzt. → [§1](glossar.md#1-schrift-und-paläografie)

**Retrace** — die Feder fährt auf derselben Linie zurück (ſ, t, f). Für
die Bildanalyse ein Problemfall: zwei Striche als eine Tintenspur.
→ [§1](glossar.md#1-schrift-und-paläografie)

**Vorschrift** — auf einem Übungsblatt die vorgeschriebene Musterzeile,
die der Lernende darunter nachschreibt. `app/src/lib/uebungstext.ts`.
→ [§1](glossar.md#1-schrift-und-paläografie)

---

## 2 · Datenmodell

**Style** — die Grundvorlage/Schriftfamilie (Kurrent · Sütterlin ·
Offenbacher) mit ihren Voreinstellungen `width_resolver`,
`default_slant_deg`, `default_style_ratio`. Tabelle `styles`.
→ [§2](glossar.md#2-architektur-und-datenmodell)

**Template** — die kanonische Form einer Glyphe: **Anker**,
`half_widths`, `raw_path`, `entry`/`exit`/`advance`. Tabelle `templates`.
→ [§2](glossar.md#2-architektur-und-datenmodell)

**Variante** — eine zweite, von der Norm ebenfalls sanktionierte Form
desselben Buchstabens (die „A = A“ der Lehrtafeln), keine Abweichung.
Reserviert: **Variante 100 = Laufform**.
→ [§2](glossar.md#2-architektur-und-datenmodell)

**`glyph_key`** — der Schlüssel einer Glyphe als bare Basis (`a`,
`longs`, `ch`); seit Redesign R2 ohne Positions-Suffix.
→ [§2](glossar.md#2-architektur-und-datenmodell)

**Tafel · Chart · Chart-Zelle** — die gedruckte Buchstabentafel eines
Lehrbuchs und die Zelle darin, aus der ein Buchstabe geschnitten wird;
„Tafel-Form“ = die daraus autorisierte Grundform (Variante 0).
→ [§2](glossar.md#2-architektur-und-datenmodell)

**Specimen** — eine konkrete Wort- oder Paar-Probe auf einer Vorlage, mit
der gemessen wird (Sütterlin: 63 Wörter Abb. 19, 33 Paare Abb. 20, und
als **andere Hand** die 106 Wörter Abb. 22).
→ [§2](glossar.md#2-architektur-und-datenmodell)

**Instance** *(Vorkommen)* — ein beobachtetes Auftreten einer Glyphe auf
einer Vorlage samt Fit-Ergebnis. Rohdaten der Statistik; wirkt **nie**
direkt aufs Rendering. Tabelle `instances`.
→ [§2](glossar.md#2-architektur-und-datenmodell)

**Aggregat** — die verdichtete Statistik EINER Hand je `(glyph_key,
variant)`: Median-Anker, MAD-Hülle, `n_instances`. Tabelle `aggregates`,
Kern `core/aggregate.py`. → [§2](glossar.md#2-architektur-und-datenmodell)

**Hand** — der Schreiber, dem eine Vorlage zugerechnet wird; jede
Statistik ist hand-lokal. Auf der Duell-Seite heißt **Hand** zusätzlich
die eigene S-Pen-Nachfahrung, also die Referenz.
→ [§2](glossar.md#2-architektur-und-datenmodell) ·
[§4](glossar.md#4-metriken-und-benchmarks)

**Laufform** — die aus echten Wortvorkommen **gemessene** Form eines
Buchstabens (breiter, geneigter als die Tafelform). Liegt als
Template-Variante 100, `LAUFFORM_VARIANT = 100`, nur in fließenden Läufen.
→ [§2](glossar.md#2-architektur-und-datenmodell)

**Apply-Guard (Eigner-Regel)** — `templates` hängt am Stil, nicht an der
Hand, also darf eine Hand eine Laufform-Zeile nur schreiben, wenn sie die
auf der Tafel des Stils registrierte Hand ist (`sources.hand_id`,
`kind='chart'`) oder der Stempel der Zeile
(`trace_meta.laufform.hand_id`) sie nennt; sonst meldet `apply-laufform`
den Schlüssel als `foreign_hand` mit `owner_hand_id`. Der Stempel
schützt ohne jede Registrierung; frei bleibt nur eine Zeile ohne Stempel,
solange keine Tafel ihre Hand nennt.
→ [§2](glossar.md#2-architektur-und-datenmodell)

**Ernte-Fixpunkt · Chart-Saat** — die Ernte komponiert das Wort AUS den
Laufform-Zeilen und startet den Kettenlöser dort, liest also die Zeilen,
die sie ersetzen wird; die Iteration konvergiert nicht (0,005–0,063 xh je
Schritt). Die **Chart-Saat** (`chain_seed="chart"`) setzt den Lauf auf
einer Komposition OHNE Zeilen auf und macht die Karte in einem Schritt
byte-gleich reproduzierbar; sie ist seit A38 (2026-09-07) der
Ernte-Default, während Trace-Bench und Folger `composed` behalten. Vor
jedem Laufform-Write gilt weiter: zweimal ernten — jetzt als
Selbstprüfung mit erwartetem Ergebnis (`werkzeuge.md`).
→ [§4](glossar.md#4-metriken-und-benchmarks)

**Saat-Korrespondenz** — der Weg von einer dekodierten BAHN zu einem
Laufform-ANKERSATZ, ohne über die Bogenlänge zu verteilen: Dekoder-Zustand
→ Saat-Probe → Stelle im komponierten Buchstaben → Tafelzeilen-Anker. Das
mittlere Glied führt `core/compose.py` nicht Buch und wird deshalb je Punkt
als exakte affine Scheiben-Identität BEWIESEN; ein Anker ohne Beweis ist
ungedeckt und der Slot fällt als `tintenpfad_gap` heraus. Messarm
`harvest --occurrences tintenpfad` (A48).
→ [§3](glossar.md#3-mess--und-fit-vokabular)

**Kringel-Landmarke** — die Erwartung „diese Schleife muss offen bleiben"
je Buchstabe und je Schleife statt als eine Schwelle: Größenklasse
(`klein` · `mittel` · `groß`, gezählt in Breiten der Plattenfeder) plus
Zustand (`offen` · `wechselnd` · Punktkringel, aus dem Anteil der
Vorkommen, in denen die Platte ein Loch zeigt). Eingefroren in
`tools/tracebench/kringel_catalogue.json`, gelesen als Report-Spalte
`kringel_lost`. → [§4](glossar.md#4-metriken-und-benchmarks)

**Zwei-Züge-Modell** — die Feder herausrechnen statt den Klumpen zu
skelettieren: wo zwei Züge um eine kleine Binnenfläche verschmelzen, ist
die Tinte die Union zweier Kapseln bekannter Halbbreite, also darf keine
Stützstelle näher als `w_pen` an einer Binnenfläche stehen, die die
Platte offen hält. Loop-lokale Korrektur der Kette-Bahn, nur auf
Katalogschleifen `offen`/`klein`+`mittel`, C¹ ausgeblendet und mit
Rücknahme bei zerstörtem Schleifen-Schluss; `--zwei-zuege`, Vorgabe AUS.
→ [§4](glossar.md#4-metriken-und-benchmarks)

**Binnenflächen-Bedingung** — dieselbe Aussage als Term IM Folger-Solve
statt als Nachbearbeitung dahinter: ein quadratischer Hinge auf dem
vorzeichenbehafteten Abstandsfeld der `offen`-Binnenflächen, normiert wie
der Tinten-Term und auf die Anker zurückgefaltet, weil R3/R3b gemessen
haben, dass Treffgenauigkeit und Glätte einer punktweisen Korrektur an
derselben Blendenlänge hängen. Ohne Blende und ohne eigene Abnahmeregel,
sonst R3s Geltungsbereich; `--counter-constraint`, Vorgabe AUS.
→ [§3](glossar.md#3-mess--und-fit-vokabular)

**Strang · Strang-Dekodierung** — eine glatte Skelettkette ohne Prior, und
der **Tintenpfad**-Folger, der die komponierte Reihenfolge per Viterbi durch
die Stränge dekodiert: Tinte zuerst, Buchstaben danach. Seit dem
Autor-Entscheid A45 (2026-09-12) der **Standard-Folger** der Kampagne; die
Kette bleibt Baustein und messbar.
→ [§3](glossar.md#3-mess--und-fit-vokabular)

**Folger-Schalter der Ernte (`--follower`)** — welcher Folger die
gespeicherte Wortbahn legt: `tintenpfad` (Vorgabe seit A45) oder `chain`
(byte-gleich zum Stand davor). Er bewegt nur, was die Ernte ZEIGT — die
Vorkommen und Mediane kommen weiter aus dem Buchstabenfit.
→ [§4](glossar.md#4-metriken-und-benchmarks)

**Schleifenbereich · Schleifen-Registrierung** — der Anker-Indexbereich,
über den die TAFELZEILE eine Schleife schließt (`loop_ranges`), und der
Schritt, der jedes Vorkommen dort per Ähnlichkeit auf die Median-Schleife
des Stapels holt, bevor medianisiert wird (`align_loops`), damit der
Median nicht Form gegen Lage verrechnet. Gemessen und NICHT adoptiert;
`LAUFFORM_LOOP_WINDOW = 0` ist aus und byte-gleich.
→ [§2](glossar.md#2-architektur-und-datenmodell)

**Slot** — eine Position im komponierten Wort (ein `glyph_key` plus
Render-Kontext). Vorkommen und Übergänge werden über `(specimen_id,
slot)` zugeordnet. → [§2](glossar.md#2-architektur-und-datenmodell)

**Shaping** — Text → geordnete Glyph-Schlüssel: Lang-s-Regel,
Fugen-Marker, Ligatur-Erkennung, Positionszuweisung, Ligatur-Zerfall als
Rückfall. Existiert zweimal: `core/shaping.py` (maßgeblich) und
`app/src/domain/shaping.ts` (nur fürs Quiz), von einem Fixture
synchron gehalten. → [§2](glossar.md#2-architektur-und-datenmodell)

**Komposition** — Slots → fertiges Wort: Buchstaben setzen, Abstände
wählen, Übergänge erzeugen, Diakritika zurückstellen. `core/compose.py`
ist die **einzige** Quelle, gepinnt durch `compose_golden.json.gz`.
→ [§2](glossar.md#2-architektur-und-datenmodell)

**Übergang · Konnektor** — der Verbindungsstrich zwischen zwei
Buchstaben. Doktrin: **„Übergänge sind Konsequenz, keine Daten“** — sie
werden aus `exit`/`entry`-Tangenten erzeugt, nie gesammelt.
→ [§2](glossar.md#2-architektur-und-datenmodell) · architektur.md §4

**Klassenregel** — eine Regel für eine ganze Klasse von Übergängen (alle
d-Schleifen-Exits, alle Deckstrich-Bögen). Leitprinzip: **eine
Klassenregel hebt viele Paare, ein Override repariert eine Stelle.** Die
Buchstabenmengen in `core/compose.py` sind die Quelle.
→ [§2](glossar.md#2-architektur-und-datenmodell)

**Override** — eine für genau ein Buchstabenpaar hinterlegte, wörtlich
übernommene Verbindung (`glyph_pairs`); nur `approved`-Zeilen erreichen
den Composer, und der Regel-Fix geht immer vor.
→ [§2](glossar.md#2-architektur-und-datenmodell)

**Bbox** — die Zuschnitt-Konfiguration einer Chart-Zelle: Rechteck,
Radierer-Striche, gemalte Tinte, Lineatur-Kalibrierung, `patches`,
`locked`. Tabelle `bboxes`, Modul `core/chart.py`.
→ [§2](glossar.md#2-architektur-und-datenmodell)

**Provenance** — woher eine gespeicherte Geometrie stammt: `harvested` ·
`authored` · `traced`. Regel: eine `authored`-Zeile wird von einer neuen
Ernte **nie** überschrieben.
→ [§2](glossar.md#2-architektur-und-datenmodell)

**Open-Core-Moat** — Code ist MIT, die **gelernten Daten** sind es nicht:
Templates, Laufformen und Vorkommens-Statistik sind reserviert und
admin-gegatet. Der Moat ist die Datenbank, nicht die Webseite.
→ [§2](glossar.md#2-architektur-und-datenmodell) ·
quellen-und-rechte.md §5

---

## 3 · Fit und Messung

**Anker · Sample · Schritt** — die drei Punktsorten des Fits. **Anker**
sind die Freiheitsgrade (120 je Buchstabe), **Samples** liegen dazwischen
und sind die EINZIGEN Stellen, an denen die Zielfunktion Tinte abliest
(~180), **Schritt** ist der Ankerabstand. Wer am Ankerort misst,
beziffert eine Kraft, die nicht vorkommt.
→ [§4](glossar.md#4-metriken-und-benchmarks)

**M4-Fit** — die elastische Anpassung eines Templates an echte Tinte
(Warp auf das Skelett, Strichstruktur und Ecken bleiben erhalten).
`core/fit.py::fit_template_to_instance`, Tikhonov-regularisiert, L-BFGS-B.
Nicht die Kennzahl M4. → [§3](glossar.md#3-mess--und-fit-vokabular)

**Kettenfit** — Buchstabe → Verbinder → Buchstabe als EINE durchlaufende
Feder fitten statt als zwei Buchstaben plus zerlegten Strich. Reine
Messschicht, ändert kein Rendering.
→ [§3](glossar.md#3-mess--und-fit-vokabular)

**t-Brücke** — der Kette-Schalter `--bar-bridge`: der t-Balken wird wie
im Composer ohne Absetzen geplant (Stamm vom Fuß zurück zum Balken), statt
als eigener Zug. → [§3](glossar.md#3-mess--und-fit-vokabular)

**Tinten-Klammer** — `--paper-weight`: steiler Preis für jede Stützstelle
weiter als eine Federbreite vom Skelett; in der Tinte kostenlos.
→ [§3](glossar.md#3-mess--und-fit-vokabular)

**Tinten-Soll** — `--soll-source ink`: der Topologie-Wächter verlangt eine
Kompositions-Kreuzung nur, wenn das Skelett dort einen Verzweigungspunkt
hat (die Haarnadel-e dieser Hand hat keinen).
→ [§3](glossar.md#3-mess--und-fit-vokabular)

**Unstetigkeits-Preis** — `--kink-weight`: Richtungswechsel zwischen
Nachbarproben ohne Duktus-Ereignis kosten; Umkehrpunkte und Absetzer sind
ausgenommen. Die Term-Seite des Unstetigkeits-Sensors.
→ [§3](glossar.md#3-mess--und-fit-vokabular)

**Saat-Form · Saat-Rampe** — `--chain-seed grid-scale --seed-ramp`: die
Saat-Suche je Buchstabe über Ort UND Breite, und der Verbinder folgt dem
skalierten Austritt statt eine Sehne durchs Papier zu ziehen.
→ [§3](glossar.md#3-mess--und-fit-vokabular)

**M1 · M2 · M3 · M4** — die vier Kettenfit-Kennzahlen (Konvergenz · heute
unmessbare Übergänge · Verbinderform · Buchstabenform gegen das Rauschen).
Gleiche Buchstaben wie die MVP-Meilensteine und der M4-Fit, andere
Bedeutung — im Zweifel den Kontext prüfen.
→ [§3](glossar.md#3-mess--und-fit-vokabular)

**Deckung** *(coverage)* — die Gegenrichtung des Fits: nicht nur „liegt
mein Template auf Tinte“, sondern „ist jede Tinte erklärt“. Ohne sie zieht
sich ein Fit auf einen Teilstrich zurück und sitzt dort perfekt.
→ [§3](glossar.md#3-mess--und-fit-vokabular)

**Stub · Kopplungs-Stub** — die kurzen An- und Absatzstriche an einer
isolierten Tafelzelle. Im verbundenen Wort existieren sie **nicht**; wer
über sie hinweg verbindet, baut ein „Shelf“ ins Wortbild.
→ [§3](glossar.md#3-mess--und-fit-vokabular)

**tail_adapt · head_adapt · gemessene Kopplungshöhe** — was ein Übergang mit
den Buchstaben macht: wie viel Bogenlänge die echte Feder am Ende von A und
am Anfang von B umformt, und auf welcher Höhe sie A verlässt und B erreicht
(`real_*`). `target_*` ist das Strichende im Fit, nicht immer die Kopplung.
→ [§3](glossar.md#3-mess--und-fit-vokabular)

**Bézier-Handle-Floor** — die Untergrenze 0,05 xh der Bézier-Griffe im
Verbinder-Generator. Bei fast aufeinandersitzenden Buchstaben überschreibt
sie den Entwurfswert, und die Kubik kehrt um.
→ [§3](glossar.md#3-mess--und-fit-vokabular)

**Cusp-Connector** — das Ergebnis davon: ein Verbinder, der in einer
Spitzkehre zusammenfällt. Als Bild egal, als Startwert für einen
Optimierer fatal. → [§3](glossar.md#3-mess--und-fit-vokabular)

**Tintenfolger** — die Verfeinerungsstufe ÜBER dem Kettenfit: Ordnung und
Kreuzungsauflösung aus dem Prior, Geometrie ganz aus der Tinte. Der
Maßstab ist der nachgefahrene Referenzsatz.
→ [§3](glossar.md#3-mess--und-fit-vokabular) · proposals/tintenfolger.md

---

## 4 · Kennzahlen und Benches

**Score · loss · `bench_loss`** — Score 0–100, `loss = 1 − score/100`,
`bench_loss` der **Mittelwert** (nicht Median) über alle Fixtures, damit
eine einzelne verschlechterte Glyphe die Kopfzahl bewegt. Absturz = 1,0.
→ [§4](glossar.md#4-metriken-und-benchmarks) · qualitaetsmetrik.md §1

**`pair_loss`** — dieselbe Kopfzahl für das getrennte Set der isolierten
Buchstabenpaare. Wörter und Paare werden **nie** gemittelt; der aktuelle
Stand steht nur im Status-Blockquote von `qualitaetsmetrik.md`.
→ [§4](glossar.md#4-metriken-und-benchmarks)

**`gen_chamfer`** — die Auditzahl „gemessen vs. komponiert“: Abstand
zwischen erzeugtem und aus der Vorlage gemessenem Übergang. Grundlage
jeder Entscheidung über eine Klassenregel, deshalb nie von
generator-abstammender Geometrie gespeist.
→ [§4](glossar.md#4-metriken-und-benchmarks)

**`doff`** — *Platzierung*: der horizontale Versatz zwischen komponierter
und gemessener Verbindung, im Körper-Rahmen abgelesen. Nur x.
→ [§4](glossar.md#4-metriken-und-benchmarks)

**`dconn`** — *Form*: mittlerer punktweiser Abstand der beiden
Verbindungs-Mittellinien, start-aligniert und damit translationsfrei — die
Platzierung ist allein Sache von `doff`.
→ [§4](glossar.md#4-metriken-und-benchmarks)

**`dspan`** — dasselbe Maß, aber nur über den GEMEINSAMEN Abschnitt: beide
Kurven vom gemeinsamen Ende auf `min(Bogenlänge)` zurückgeschnitten. Damit
blind gegen eine Regel, die den Verbinder am Kopf verlängert, ohne seine
Form zu ändern — der Artefakt, an dem `dconn` bei Arm J4 scheiterte.
→ [§4](glossar.md#4-metriken-und-benchmarks)

**`meas`** — die Report-Spalte, die `doff` und `dconn` je komponierter
Verbindung im Wordbench-Report ausweist, samt `meas_excluded` (gezählt,
nie stillschweigend). → [§4](glossar.md#4-metriken-und-benchmarks)

**`dtw_xh`** — die Headline-Distanz des tracebench: unconstrained DTW in
xh, normalisiert durch die Länge des optimalen Warping-Pfads, beide Bahnen
arc-length-uniform resampelt. **Nur vorwärts** — die Richtung ist
Duktus-Wahrheit. → [§4](glossar.md#4-metriken-und-benchmarks)

**DTW · LDTW · AIoU** — die externen Vergleichsmaße: DTW als Klassiker,
**LDTW** als längenunabhängige Variante (Divisor ist die Pfadlänge),
**AIoU** als adaptive Flächenüberdeckung. Publizierte Werte sind mit
unseren Wort-Zahlen **nicht** vergleichbar — deshalb der eigene Name
`dtw_xh`. → [§6](glossar.md#6-extern--forschung-und-vergleichsmaße)

**Marke** — die Strichklasse, die der tracebench VOR dem Body-Vergleich
herauslöst und separat zählt (i-Punkt, Umlaut, u-Deckstrich):
nicht-erster Strich über `DIACRITIC_MIN_Y`.
→ [§4](glossar.md#4-metriken-und-benchmarks)

**Frozen-Reference-Regel** — die Torpfosten stehen fest: Maske, Skelett,
EDT, geshapte Slots, Template-Zeilen, gepoolter Nib. Während eines
Optimierungs-Loops sind auch Metrik-Module und Tests eingefroren —
**geändert wird der Composer, nie das Lineal.**
→ [§4](glossar.md#4-metriken-und-benchmarks)

**Same-Hand-Disziplin** — Kopfzahlen entstehen nur gegen Vorlagen
**derselben Hand**; die Abb.-22-Schülerschrift läuft als eigenes Set mit
eigener Zahl. Fremde Hände sind Kontext, nie Maßstab.
→ [§4](glossar.md#4-metriken-und-benchmarks)

**Re-Baseline** — der bewusst entschiedene Neu-Export dieser Referenzen.
**Zahlen über eine Re-Baseline hinweg sind nicht vergleichbar** und werden
im Journal als solche markiert.
→ [§4](glossar.md#4-metriken-und-benchmarks)

**Vorregistrierung** — der Auswerteplan wird geschrieben, **bevor** die
Zahlen da sind. Was nicht im Plan steht, ist eine nachträgliche Idee und
wird datiert als solche gekennzeichnet.
→ [§4](glossar.md#4-metriken-und-benchmarks) ·
menschliche-bewertung.md §4

**Wurzel-Digest** *(`root_digest`)* — SHA-256 über die sortierte Liste
aus (Pfad, Größe, Byte-Hash) aller Dateien einer Fixture-Wurzel: man sieht
einer Kennzahl an, worauf sie gemessen wurde. Wordbench und Spur-Werkzeuge
drucken `root:`/`digest=`, `--expect-root <Präfix>` bricht vor dem Messen ab.
→ [§4](glossar.md#4-metriken-und-benchmarks)

**glyphbench · wordbench · tracebench · pairlab · chainbench ·
glyphlab/wordlab** — die Werkzeugfamilie. **Benches messen** (Buchstabe ·
komponiertes Wort · Wortbahn-Kandidat), **Labs zeigen** (matplotlib-PNGs
nach `temp/`, `--extra viz`). Keins schreibt je in die DB.
→ [§4](glossar.md#4-metriken-und-benchmarks) · werkzeuge.md

**Duell-Namen** — die lesbaren Verfahrensnamen der Tracing-Routen:
**Tintenpfad** (die Strang-Dekodierung, seit A45 der Standard-Folger) ·
**Kette** (Kettenfit mit Struktur-Wächter, seit v5 der Default von
`pairlab.follow`) · **Lotse** · **InkSight** · **Nullprobe** (die
prior-freie Kontrolle, technisch Route G).
→ [§4](glossar.md#4-metriken-und-benchmarks)

**Verfahrensseite** — die Registerseite einer Duell-Route
(`verfahren-kette.md` …): Steckbrief plus Versions-/Arm-Ledger mit Verdikt
und §14-Anker. Register, keine zweite Wahrheit — jede Zahl dort ist ein
datiertes Zitat. → [§4](glossar.md#4-metriken-und-benchmarks) ·
verfahren.md

**Bewertungsdurchgang** — eine Runde, in der ein Mensch gefittete
Buchstaben **blind** beurteilt (`tools/humanbench`), mit
sechsteiliger Fehler-Taxonomie und vorregistriertem Auswerteplan.
→ [§4](glossar.md#4-metriken-und-benchmarks) · menschliche-bewertung.md

**Messjournal** — die Datei [`messjournal.md`](messjournal.md), seit
2026-09-04 die Heimat von §14: 138 datierte Abschnitte (Stand 2026-12-10),
je einer pro Mess-Runde. Einstieg ist das **Register** im Kopf, nicht die
Datei.
→ [§5](glossar.md#5-werkbank-und-prozess)

---

## 5 · Werkbank und Prozess

**Werkbank** — der Admin als EINE Arbeitsfläche: Vorlagen-Auswahl und
darunter drei Ansichten (Buchstaben · Übergänge · Wörter), jede nach dem
Muster Übersicht ⇄ Detail mit dem Subjekt in der URL.
→ [§5](glossar.md#5-werkbank-und-prozess) · optimierungs-werkbank.md

**Arbeitsliste** — eine Übersicht als gefilterte, sortierte Liste mit
Zähler statt als Kartenwand: eine Zeile je Subjekt mit Chips und Zahlen und
ohne Bild, Bilder erst aufgeklappt oder in der Galerie. Ansicht, Filter,
Sortierung und Seite stehen in der URL, nie im Browser — ein Korb-Link auf
einem anderen Gerät muss dieselbe Ansicht öffnen.
→ [§5](glossar.md#5-werkbank-und-prozess) · `shell/listState.ts`

**Auftragskorb** *(`work_items`)* — statt Screenshots eine Tabelle: Der
Autor markiert einen Buchstaben, ein Paar oder ein Wort und legt daraus
einen Auftrag ab. Mehr ist von der Mensch-Seite nicht gefordert.
→ [§5](glossar.md#5-werkbank-und-prozess)

**Auftragskorb-Protokoll** — der Rest ist Protokoll, und die API
**erzwingt** es: die Beanstandung zurückformulieren und sagen, ob sie sich
reproduzieren ließ, BEVOR gearbeitet wird; zum Schließen die diagnostizierte
Stufe plus `resolution`. → [§5](glossar.md#5-werkbank-und-prozess)

**Landmarken-Linse** — die Ebene der Buchstaben-Ansicht, die die ERKANNTE
Struktur auf der geschriebenen Form zeigt: Kreuzung, Retrace-Zone,
Absetzen, Umkehrecke, Kringel (Kreis im Maß von `D0`), Verschmelzung — mit
denselben Erkennern, mit denen die Bench misst (`core/landmarks.py`).
Generierte Ebene, also nur bemängelbar: ⚑ legt einen `landmark`-Auftrag ab,
und ein Klick ins Leere meldet eine FEHLENDE Marke.
→ [§5](glossar.md#5-werkbank-und-prozess) · optimierungs-werkbank.md §8

**Abzugs-Linse · Abzugsstelle** — die Auskunft, WO die Gleichzug-Metrik
abzieht, im Tafel-Ausschnitt und mit dem unveränderten Lineal
(`core/quality_localize.py`, Route `…/penalty-sites`, Schalter „Abzüge“ der
Buchstaben-Ansicht, `letters/PenaltyPanel.tsx`): Jede Abzugsstelle
trägt ihren Teil der gezeigten Kategoriezahl, die Teile einer Kategorie
summieren sich auf diese Zahl bis zur vierten Stelle, und was keinen Ort
hat (der Kanten-Saum der Deckungslücke), steht als „ohne Ort“. ⚑ legt
einen Buchstaben-Auftrag ab.
→ [§5](glossar.md#5-werkbank-und-prozess) · werkbank §9 · qualitaetsmetrik.md §5

**Kreuzungsflucht** — der Anzeigename des Kollinearitäts-Abzugs
(`collinearity`): Läuft ein gerader Strich durch eine Kreuzung, sollen die
Gerade davor und die dahinter EINE Flucht bilden. Bis 2026-09-23 hieß die
Kategorie „Kreuzung“ — wie die Kreuzungs-Marke der Landmarken-Linse auf
derselben Seite; die Marke behält ihr Wort.
→ [§4](glossar.md#4-metriken-und-benchmarks) · qualitaetsmetrik.md §5

**Stufen-Doktrin** — **Manuell hinzufügen nur, wo Ground Truth entsteht,
die das System nicht selbst herleiten kann. Alles Generierte wird
bemängelt.** Tafel-Duktus und Wort-Nachfahren sind Menschenarbeit;
Laufform, Übergangs-Grammatik und Platzierung sind Algorithmus-Territorium.
→ [§5](glossar.md#5-werkbank-und-prozess) · optimierungs-werkbank.md §3

**Triage-Pflicht · Regel-Fix vor Override** — die Prüfreihenfolge:
Tafel-Duktus? → Laufform/Fit? → Klassenregel? → Platzierung? → **erst
zuletzt** ein Override. Ein Override ohne vorherige Regel-Prüfung ist ein
Doktrin-Verstoß. → [§5](glossar.md#5-werkbank-und-prozess)

**Rückgabe an Autor** *(`returned`)* — der ehrliche Ausgang, wenn die
Triage eine Ground-Truth-Lücke ergibt. Die Zeile bleibt im Korb sichtbar:
**sie wartet auf den Autor, nicht auf den Algorithmus.**
→ [§5](glossar.md#5-werkbank-und-prozess)

**Rettungsweg** — die beim VERWERFEN einer Maßnahme benannte Idee, die
sie doch noch ins Ziel bringen könnte: immer ein NEUER Mechanismus, neue
Evidenz oder ein neuer Sensor mit frischer Vorregistrierung — nie derselbe
Knopf mit weicheren Gates. Stehende Liste: tintenfolger.md §7.9.
→ [§5](glossar.md#5-werkbank-und-prozess)

**Verworfen** — Abschnitte mit dieser Überschrift sind **geschlossene**
Entscheidungen samt Begründung; sie werden nie geschwächt oder gelöscht.
Neue Argumente gehen nach `docs/proposals/`.
→ [§5](glossar.md#5-werkbank-und-prozess)

**Status-Vokabular der Docs** — jedes Doc trägt unter der Überschrift
einen Status mit absolutem Datum: bindend · lebend · teil-umgesetzt ·
umgesetzt-historisch · offen · Befund-Journal · statisch. Ab rund 10 000
Token wird der Kopf zum **Stand-Block** (bis zu 40 datierte Zeilen).
→ [§5](glossar.md#5-werkbank-und-prozess) ·
[dokument-status.md](../dokument-status.md)

**Ebenen-Token · Rollen-Token** *(`layer`/`layerDash`, `role`/`roleDash` in
`app/src/styles/paper.ts`)* — Farbe UND Strichart der Admin-Overlays (Spur ·
Pfad · Engine) und der drei Rollen. **Deckend** erreicht jede
Ebenenfarbe 3 : 1 gegen weiß und gegen Platten-Tinte, keine Rolle
trägt Viridian; die zwei Ausnahmen (Ocker/Zinnober für Deuteranope; der
durchscheinende Overlay, 0,42 → 1,81 : 1) trägt die Strichart, und
`paper.test.ts` misst sie namentlich.
→ [§5](glossar.md#5-werkbank-und-prozess) · concepts/design-system.md §2

**Strichart-Regel** — Farbe ist nie der einzige Kanal: **Rollen-Etikett +
Position + Strichart**. Eine Strichart ist Muster UND Linienende
(`{ dash, cap }`; gepunktet = Null-Strich, rundes Ende), genau eine je
Ebene/Rolle, und die Legende `LayerDot` zeigt sie mit; Flächen tragen Deckkraft
statt Strichart; **keine Farbnamen in Ebenen-/Rollen-Texten**.
→ [§5](glossar.md#5-werkbank-und-prozess)

**Boot-Smoke** *(`app/scripts/boot-smoke.mjs`)* — öffnet jede öffentliche
Seite des fertigen Builds in einem echten Chrome und verlangt Titel und h1
ihres Prerenders; in der CI gegen das App-Image, nach dem Deploy gegen die
Live-Seite.
→ [§5](glossar.md#5-werkbank-und-prozess) · frontend-stack.md §6

**Changelog-Fragment** *(`changelog.d/<slug>.md`)* — der
Changelog-Beitrag einer PR als eigene Datei statt als Bullet unter
`[Unreleased]`, damit Geschwister-Merges sich nicht an einer Zeile
treffen. Kein `(#NNN)`-Platzhalter.
→ [§5](glossar.md#5-werkbank-und-prozess)

**Eigenhand-Erfassung** — die Kette, mit der der Autor seine eigene Hand
erfasst: Wortvorrat → Streifenplan → Bogen drucken → schreiben → einlesen
→ **Siebung** → Streifenkartei → Bestandsbericht. `tools/eigenhand/`.
→ [§5](glossar.md#5-werkbank-und-prozess) · eigenhand-erfassung.md

**Siebung** — der Annehmen/Verwerfen-Schritt je Bogenzeile. **Sieb-
Disziplin:** verworfen wird nur nach Schreibqualität, nie wegen
Verbindungsenge — Ausfälle müssen zufällig sein, nicht selektiv.
→ [§5](glossar.md#5-werkbank-und-prozess)

**Bahn** — die gefolgte oder nachgefahrene Linie eines Wortes, beidseitig:
die des Folgers wie die von Hand gezogene. Seit dem Autor-Entscheid
2026-09-18 (Q8 b) das EINE Substantiv dafür in jeder deutschen
Admin-Zeichenkette, auf der Platte wie auf dem Streifen — „Pfad", „Spur"
und „Nachfahrung" sind abgelöst, „Streifen-Pfad" bleibt der Glossar-Name
des Felds. Die Herkunft trägt ein Chip: „automatisch (Tintenpfad)" auf dem
Streifen, der sein `verfahren` führt, nur „automatisch" auf der Platte,
die keines führt. `locales/de/admin.vocabulary.test.ts`.
→ [§5](glossar.md#5-werkbank-und-prozess) · admin-redesign.md §5.0

**Übergabekarte** — die Karte im Admin für einen Schritt, der am Rechner
laufen muss: Titel, Warum, Befehl mit echten Parametern, „Danach hier",
Reihenfolge — sichtbar nur, solange der Zustand fehlt. Welche fällig ist,
entscheidet EINMAL der Server (`core/eigenhand/faellig.py`, Feld `faellig`
am Bestand); der Zwilling am Rechner ist `tools.eigenhand.report
--faellig`, der einzige Modus dieses Werkzeugs, der die API liest. Ein
Kopierknopf reicht nie einen Befehl weiter, der Vorhandenes ersetzt:
`--apply` und der Schnappschuss stehen im Reihenfolge-Hinweis.
→ [§5](glossar.md#5-werkbank-und-prozess) · admin-redesign.md §9.2

**Scope-Leiste** — die Zeile unter der Admin-Kopfleiste mit zwei Feldern,
„Vorlage:" und „Hand:", die den Arbeitsbereich ZEIGEN und nie umschalten;
hervorgehoben ist das Feld, um das es auf dieser Seite geht. Das Hand-Feld
nennt immer die Eigenhand samt Rollen-Zusatz, der Korb-Zähler sitzt
sichtbar im Vorlagen-Feld. **Hand-Stil-Kopplung (V19):** die aktive Hand
gehört immer zum Stil der Vorlage — sonst die zuletzt für diesen Stil
gewählte, sonst die einzige des Stils, sonst keine.
`shell/ScopeBar.tsx` · `shell/handScope.ts`.
→ [§5](glossar.md#5-werkbank-und-prozess) · admin-redesign.md §7.2

**Roving-Liste** — eine Übersicht, die als Ganzes EIN Tab-Stopp ist: Tab
hinein auf die zuletzt besuchte Zeile, ↑/↓ zwischen Zeilen, ←/→ zwischen den
Bedienelementen einer Zeile, `Home`/`End` an die Enden, Tab hinaus; kein
Umlauf, und in einer umbrechenden Kachelfläche nur ←/→. Der Fokus hängt am
Zeilenschlüssel, nicht am Index, und landet nie auf `<body>`.
`hooks/useRovingList.ts` · `lib/roving.ts`.
→ [§5](glossar.md#5-werkbank-und-prozess) · design-system.md §9.5

**Subjekt-Stepper** — die ‹ ›-Knöpfe um den Gegenstand eines Detailkopfs
plus Alt+Umschalt+←/→. Er folgt der Reihenfolge der Übersicht, aus der der
Leser kam (Filter und Sortierung eingeschlossen), und der Kopf nennt sie
sichtbar; ohne veröffentlichte Reihenfolge gilt die Registerfolge.
`shell/SubjectStepper.tsx` · `shell/subjectNav.ts`.
→ [§5](glossar.md#5-werkbank-und-prozess) · design-system.md §9.5

**Kurztasten-Schalter** — der Schalter am Ende der Scope-Leiste, der den
Subjekt-Stepper abschaltet; Voreinstellung AN, Zustand als sichtbares Wort.
Der einzige Admin-Zustand in `localStorage`, weil er dem Leser gehört und
nicht dem Gegenstand. Aus ist nichts gebunden, die ‹ ›-Knöpfe bleiben, die
Roving-Listen auch. `shell/shortcuts.ts`.
→ [§5](glossar.md#5-werkbank-und-prozess) · design-system.md §9.5

**Beleg (Eigenhand)** — ein Vorkommen eines Übergangsraum-Items in den
angenommenen Fassungen einer Hand; die Zähleinheit des Bestandsberichts.
Nie ein Zähler für Bahnen — ein Wort kann mehrere Bahnen tragen, ohne ein
Beleg zu sein.
→ [§5](glossar.md#5-werkbank-und-prozess)

**Grundwortschatz (Eigenhand)** — die Kurationsschicht `everyday`: die Wörter,
aus denen Alltagstext besteht (`ich`, `ist`, `nicht`), je Wortart mit einem
**Boden** an Mindest-Einplanungen. Nötig, weil die Auswahl ein Wort an seinen
Übergängen misst und die mit der Wortlänge wachsen — `Schwindsucht` schlug
`ist` in jeder Runde. Der Boden läuft als Phase A0 ZUERST und ist gedeckelt.
`tools/eigenhand/corpus.py::EVERYDAY_WORDS`.
→ [§5](glossar.md#5-werkbank-und-prozess) · eigenhand-erfassung.md §4

**Alltagswelle** — die angehängte Welle, die den Grundwortschatz auf Streifen
bringt, und ihr Planblock `everyday`. Gepackt statt ein Wort je Streifen, und
sie führt die Planreihenfolge nicht an, sondern **verschränkt** sich: fünf
Alltagszeilen, zwei eingefrorene, damit jeder Bogen beides trägt.
`core/eigenhand/plan.py::EVERYDAY_PATTERN`.
→ [§5](glossar.md#5-werkbank-und-prozess) · eigenhand-erfassung.md §4

**Streifen-Befund** — was eine geschriebene Fassung über sich sagt: Feder,
Unstetigkeit, Kringel, Duktus, Deckung, Lesbarkeit — plus ein **Vorschlag**
(`sauber` · `brauchbar` · `neu schreiben`) und der eine Grund, der ihn
dominiert. Verwirft nie etwas; der Haken auf dem Blatt bleibt das Urteil.
Gespeichert wird nur die Messung, Vorschlag und Rang entstehen beim Lesen.
`core/eigenhand/befund.py`.
→ [§5](glossar.md#5-werkbank-und-prozess) · eigenhand-erfassung.md §7.3

**Fleckenmaske** — die Toner-Punkte des Druckers als Kreisliste in den
Millimetern des Streifen-Crops, beim Abruf mit lokaler Papierfarbe gefüllt.
Das abgelegte Bild bleibt unberührt (`?flecken=mit` zeigt es roh). Automatik
nur weit weg von der Schrift; i-Punkte, Kommas und eigene Kleckse gehören
dem runden Pinsel in der Werkbank. `core/eigenhand/flecken.py`.
→ [§5](glossar.md#5-werkbank-und-prozess) · eigenhand-erfassung.md §7.4

**Streifen-Pfad** — die gefolgte Federbahn je geschriebenem Wort, als Daten
neben dem Streifenbild: Züge in den Einheiten des Wortes, Registrierung in
den Pixeln des Streifens, dazu Verfahren, Datum und die Maskengröße, unter
der gefolgt wurde. Der Name gehört dem FELD (`eigenhand_strips.pfade`) und
ist nie ein UI-Wort — in der Oberfläche heißt die Linie **Bahn**.
Außerhalb gerechnet (`tools.eigenhand.pfad`, Trockenlauf
als Vorgabe), über die Admin-API abgelegt, in der Werkbank nur gezeigt —
Reihenfolge, Richtung und Absetzer. Die Saat ist der Tafel-Duktus, nicht
diese Hand. `core/eigenhand/pfad.py`.
→ [§5](glossar.md#5-werkbank-und-prozess) · eigenhand-erfassung.md §7.5

**Skip-Eintrag** — ein Eintrag der Pfad-Liste OHNE Züge, der sagt, warum ein
Wortkasten keine Bahn hat: `status: "skipped"` plus ein `grund` aus einer
geschlossenen Liste (`not_selected` · `no_geometry` · `unauthored` ·
`gave_up` · `other`). Vorher waren diese vier Lagen ein einziger Zustand
„kein Eintrag" — und „übersprungen: unautoriert" ist ein Absprung zur Tafel,
keine Nachfahr-Arbeit. Ab PFAD_FORMAT 2 (Autor-Entscheid C, 2026-09-20);
geschrieben werden drei der fünf Gründe (`not_selected` nie, weil `--box`
den Lauf eingrenzt und nicht die Zeile beurteilt), und ein Skip verdrängt
nie eine gespeicherte Bahn.
→ [§5](glossar.md#5-werkbank-und-prozess) · admin-redesign.md §6.3

**Span-Herkunft** — `auto` oder `authored` je Buchstabengrenze einer Bahn
(`letter_spans`, ab PFAD_FORMAT 2 ein geprüftes Feld statt einer Zeile im
freien `meta`): die Indizes werden gegen die Zuglängen geprüft, und eine von
Hand korrigierte Grenze ist FELDWEISE geschützt — ein gewöhnliches
Neu-Folgen desselben Kastens geht durch, solange es sie mitbringt.
→ [§5](glossar.md#5-werkbank-und-prozess) · admin-redesign.md §6.3

**Eingabestufen (Streifen-Folger)** — was der Tintenpfad auf einem
Eigenhand-Streifen BEKOMMT, nie sein Dekoder (der bleibt A45):
Beschriftungszonen (Vorgabe seit 2026-09-24, aus mit `--no-mask-labels`),
Plattenmaßstab (`--resample-plate`) und Saat-Registrierung
(`--register-seed {k,ky}`: `k` nur die x-Skala, `ky` dazu x-Höhe und
Grundlinie), die beiden letzten aus. Jede Stufe muss den Plattenpfad
stehen lassen (Platten-Wächter); die Saat-Registrierung läuft darum nur auf
Bogen-Streifen (`origin` `eigenhand:`, das Stufe-3-Tor).
`core/eigenhand/follower_input.py`.
→ [§5](glossar.md#5-werkbank-und-prozess) · messjournal.md §14 „Folger-Eingabe-Leiter `sep24`"

**Span-Zuordner** — setzt die Buchstabengrenzen einer Bahn, hinter der keine
Dekodierung steht (A48: für von Hand nachgefahrene Bahnen ist die Zuordnung
neue Arbeit). Ordnet jeden Stützpunkt der Bahn einem Punkt derselben Saat zu,
gegen die der Folger dekodiert — monoton je Zug, Züge einzeln. Ersetzt nie
einen authored-Span und bewegt keine Koordinate einer Bahn
(`tools/eigenhand/spans.py`, Modus `pfad --spans`).
→ [§5](glossar.md#5-werkbank-und-prozess) · messjournal.md §14 „Span-Zuordner `sep20`"

**Tintentreue** — die referenzfreie Ampel je Wortkasten über einer Bahn:
`folgt` · `folgt teils` · `folgt nicht`, dazu ein grauer Zustand mit Grund
im Text. Der schlechteste Sensor entscheidet, eine feste Sensor-Ordnung
benennt bei Gleichstand den Kasten; die Schwellen sind datierte Konstanten
je Hand im Code und bis zur blinden Kalibrierung „vorläufig". Eine Fassung
bekommt nur einen Zähler, nie eine Farbe. Ein Skip-Eintrag wird vor jedem
Sensor gelesen und grau als „übersprungen: …" beantwortet — beurteilt
wird nur, was eine Bahn hat. `core/eigenhand/tintentreue.py`.
→ [§5](glossar.md#5-werkbank-und-prozess) · admin-redesign.md §6.3

**Tintentreue-Kalibrierung** *(der Streifen-Modus)* — die EINE blinde Runde
je Hand, die die geborgten Schwellen durch gemessene ersetzt: 30 Kästen, je
genau EINE Stufe plus beliebig viele Merkmale, die die Stufe nicht löschen.
Die Abbildung ist nicht interpretativ, gezogen wird nach der vorläufigen
Stufe geschichtet (die Prävalenz sagt also nichts über die Hand),
geschnitten am 90-%-Quantil und strenger gerundet. Die Seite bleibt lokal —
sie trägt reservierte Pixel. `tools/eigenhand/tintentreue_calibration.py`.
→ [§5](glossar.md#5-werkbank-und-prozess) · menschliche-bewertung.md §8b

**Offen (Streifen-Kasten)** *(`offen`, `_offen`)* — ob ein Wortkasten noch
Nachfahr-Arbeit ist, aus der Tintentreue abgeleitet und je Kasten
mitgeliefert. Erledigt sind genau zwei Zustände: `folgt`, und eine von Hand
gezeichnete, noch ungemessene Bahn (Wahrheit, kein Mangel). Alles andere ist
offen, auch jeder Skip-Eintrag. Nicht das „offen" des Nachfahr-Stands, das
an der Tafel-Wortprobe hängt. `GET /eigenhand/pfade/{hand}?nur=offen`.
→ [§5](glossar.md#5-werkbank-und-prozess) · admin-redesign.md §6.4

**Nachfahr-Liste** — die Arbeitsliste der Eigenhand, eine Zeile je WORTKASTEN:
Tintentreue-Stufe mit benennendem Sensor, Herkunft, Absetzer-Soll und der EINE
nächste Schritt. „übersprungen: unautoriert" springt zur Tafel, „Maske
geändert" verlangt erst `pfad --apply` (bei einer gezeichneten Bahn `pfad
--messen --apply`), und auf einem von Hand gezogenen Kasten wird nie zum
Neu-Folgen eingeladen. Ordnung in Phase 2: Schwere →
Streifen; sie steht auf `?reiter=streifen` neben der Galerie, gewählt mit
`?ansicht=liste|galerie`. `app/src/sections/admin/eigenhand/stripBoxRows.ts`.
→ [§5](glossar.md#5-werkbank-und-prozess) · admin-redesign.md §6.4

**Streifen-Editor** — die Vollbildfläche, auf der der Autor einen Wortkasten mit
dem Stift nachfährt, aus einer Nachfahr-Zeile geöffnet. Ein zweiter, schlanker
Editor neben dem Platten-Editor (Autor-Entscheid G), der dieselbe
Zeichenfläche (`shell/TraceCanvas`) und dasselbe Registrierungsmodul benutzt.
Unterlage ist ein Blob (die Streifen-Route ist admin-gegatet), Rahmen ist die
Registrierung der Bahn minus Kastenrechteck, „Speichern & weiter" geht auf der
zurückgegebenen ETag-Marke zum nächsten Kasten. Daneben stehen Absetzer-Soll
und die verschiebbaren Buchstabengrenzen.
`app/src/sections/admin/eigenhand/StripTraceEditor.tsx`.
→ [§5](glossar.md#5-werkbank-und-prozess) · admin-redesign.md §6.4

**Trainingssatz · Rückhaltemenge (Eigenhand)** — der lokale, gitignorte Baum
mit den von Hand nachgefahrenen Bahnen als Lehrmaterial, geschnitten wie der
Folger sie liest; Statusfilter aus dem Archiv-Read, ausdrücklich KEINE
Bench-Wurzel (ein Streifen hat keine Referenzspur). Geteilt wird in `uebung`
und ZWEI Rückhaltemengen — `holdout-follower`, `holdout-release`. Die
Ziehung ist ein einmaliger Akt mit Schlüssel, Einheit ist der STREIFEN,
gezogen über den eingefrorenen Plan (ohne Netz, ohne eine einzige Bahn); ein
zweites Ziehen wird verweigert. Begriff deutsch, Bezeichner englisch
(Sprachregelung §5). `tools/eigenhand/training_set.py`.
→ [§5](glossar.md#5-werkbank-und-prozess) · eigenhand-erfassung.md §7.5

**Fokusring** *(`focusRing`)* — der eine sichtbare Tastaturfokus: 2 px
Viridian, 2 px Abstand, exportiert aus `app/src/styles/focusRing.ts` und vom
Theme in seine drei MUI-Regeln gereicht. Wer ein eigenes fokussierbares
Element baut (ein nacktes `<button>`), nimmt `focusRingSx` daraus — nie einen
handgeschriebenen `outline`.
→ [§5](glossar.md#5-werkbank-und-prozess) · design-system.md §9.1

**Fußzeilen-Lift** *(`useFooterLift`)* — am Seitenende hebt sich die
schwebende Rückkehr an den Seitenanfang (`BackToTop`) um die Strecke, die der
Footer ins Bild reicht, und steht so über ihm statt auf seiner Linkzeile — bei
jeder Breite. Dass nichts Schwebendes ein Ziel verdeckt, prüft
`npm run touch-targets` in einem zweiten Durchgang am Seitenende.
→ [§5](glossar.md#5-werkbank-und-prozess) · design-system.md §7, §9.3

---

## 6 · Öffentliche Seiten

**Federprobe** *(`/federprobe`)* — die Schreibfläche für beliebigen Text,
live in Sütterlin mit den generierten Übergängen. Die öffentliche
Kostprobe der Komposition.
→ [§7](glossar.md#7-öffentliche-seiten--die-produktnamen)

**Tintenboden** — 14 px x-Höhe: die Untergrenze, unter der eine
geschriebene Zeile nicht kleiner gesetzt, sondern umgebrochen wird
(`lib/lineWrap.ts` `MIN_XHEIGHT_PX`). Beim **Umbruch der Federprobe** ist
dann jede Zeile eine eigene Komposition und ein eigener durchgehender
Federzug — „Zug um Zug“ gilt je Zeile.
→ [§7](glossar.md#7-öffentliche-seiten--die-produktnamen)

**Schreibtafel** *(`/tafel`)* — die Alphabet-Seite: die drei Grundtafeln
nebeneinander; die Sütterlin schreibt sich dort Zug um Zug selbst.
→ [§7](glossar.md#7-öffentliche-seiten--die-produktnamen)

**Lese-Quiz** *(`/quiz`)* — eine geschriebene Form, vier Antworten, nach
einem Fehlgriff beide Formen nebeneinander. Erklärt wird nur bei
dokumentierten Verwechslerpaaren — „no explanation is better than an
invented one“. → [§7](glossar.md#7-öffentliche-seiten--die-produktnamen)

**HTR · CER** — Handwritten Text Recognition und Character Error Rate.
Geplanter Lesepfad: Transkribus als Default (CER 5–7 %),
`dh-unibe/trocr-kurrent` als self-hosted Fallback (CER 2,65 %).
→ [§6](glossar.md#6-extern--forschung-und-vergleichsmaße) ·
htr-integration.md
