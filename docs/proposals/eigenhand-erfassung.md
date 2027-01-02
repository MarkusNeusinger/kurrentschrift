# Eigenhand-Erfassung: Wortvorrat, Streifen, Bögen

> **Status (2026-09-24): teil-umgesetzt.** Seit dem Autor-Entscheid vom
> 2026-09-07 ist der Bestand nicht mehr nur Datenquelle: die Eigenhand
> **wird die ausgelieferte Schreibhand der Seite**, sobald sie Alphabet und
> Übergänge deckt (§2; die bindende Rollenteilung Tafel · Platte ·
> Eigenhand steht in [`../concepts/vision.md`](../concepts/vision.md)).
> Am Werkzeug und am Ablauf ändert das nichts. Die Werkzeugkette der Phasen 1–4
> (`tools/eigenhand/`: Wortvorrat + Streifenplan · Bogen-Druck · Einlesen +
> Siebung · Kartei/Bericht/Archiv) ist mit diesem Proposal im selben PR
> gebaut und getestet (`tests/test_eigenhand_*.py`); die Ausbaustufen
> 4a–4f (DB-Buchführung · Streifen in der DB · Sitzungs-Blocker ·
> Übergangsraum-Gewichte · Beleg-Galerie · Farb-Streifen, §11) sind bis
> 2026-08-27 nachgezogen, seit 2026-09-07 dazu **4g: der Streifen-Befund**
> (§7.3) — die Sauberkeits-Schleife, die unfertige Streifen erlaubt und
> sichtbar macht, welche neu zu schreiben sind — und seit 2026-09-12
> **4h: der Streifen-Pfad** (§7.5), die gefolgte Federbahn je Wort als
> Daten neben dem Bild, sichtbar in der Werkbank neben den Wort-Pfaden.
> Die Wellen 0 bis 2
> des Streifenplans sind committet (Streifen 1–180: Buchstaben, Ziffern,
> Zeichen, Mindestbelegung ≥3 je Glyphe), dazu seit 2026-09-06 die erste
> Anheftung (`S0181` = „Kurrentschrift", §4) und seit 2026-09-19 die
> Referenzwörter (`S0182`–`S0188`: §9-Wörter + Entwicklungssatz dev-19,
> Autor-Entscheid Q17). **Seit 2026-09-21 der Grundwortschatz** (§4): der
> Autor bemerkte beim Schreiben der ersten Bögen, dass der Plan fast nur
> lange, schwere Wörter verlangt — nachgemessen stand genau EINES der 50
> häufigsten deutschen Wörter in den ersten 40 Streifen, weil die Auswahl
> ein Wort an seinen Übergängen misst und die mit der Wortlänge wachsen.
> Repariert in drei Teilen: Kurationsschicht `everyday`, die Alltagswelle
> `S0189`–`S0265` und ein Boden als Phase A0 vor der Deckung; die
> Alltagsstreifen führen die Reihenfolge nicht an, sondern verschränken
> sich mit den eingefrorenen (fünf zu zwei, Autor-Entscheid). 265 Streifen,
> 867 distinkte Wörter.
> **Der erste echte Bogen
> `B0001` ist gedruckt, geschrieben und eingelesen** (2026-09-07: drei
> Fassungen mit Befund und Fleckenmaske §7.4 in der DB, erster
> Archiv-Snapshot). Zukunft ist Phase 5 (§9: Anschluss an Fit/Ernte) sowie
> die Kalibrier-Schleife der Kastenbreiten (§5). **Am 2026-09-18 als
> erklärte Updates nachgezogen** (Autor-Entscheide zum
> [Admin-Redesign](admin-redesign.md), dort §4.5/§10.2) — Doktrin, noch kein
> Bau: §7.3 eine vorregistrierte Kalibrierung je Hand für die
> Tintentreue-Schwellen; §7.5/§8.1 ein von Hand nachgefahrener Pfad ist
> archivierte Wahrheit UND Trainingsmenge, der Folger ersetzt ihn nie; §9
> berichtigt — die EIGENHAND-Ernte (Phase 5) schreibt nie `word_instances`
> (die Platten-Ernte tut es weiter, das ist ihr Referenzsatz), und die
> Quellen-Frage ist entschieden (`sources.kind='eigenhand'`).
> **Am 2026-09-20 gebaut** (erster PR der Phase 2 des Admin-Redesigns — nicht
> der Phasen dieses Docs; Autor-Entscheide A und B): die **Bahn-Archivkette**
> `pull --pfade → snapshot → sync --from` mit Formatversion und lautem Abbruch
> (§7.5/§8.1). „Repo + Archiv genügen" gilt damit auch für nachgefahrene
> Bahnen, und der erste Kasten darf entstehen. Im zweiten PR derselben Phase
> trägt jede Streifen-Zeile ihre **Format-Marke** selbst
> (`eigenhand_strips.pfade_format`, Migration `0032`, §7.5): erst damit
> können `PFAD_FORMAT` 1 und 2 nebeneinander liegen. **Seit dem Lockstep
> derselben Phase ist Format 2 in Gebrauch:** die API liest und akzeptiert 1
> und 2, `PFAD_FORMAT` steht auf 2, und das Werkzeug schreibt Skip-Einträge,
> die Span-Herkunft je Kasten und zwei zusätzliche Sensoren (§7.5). Ältere
> Zeilen sagen weiter „1" und bleiben darum grau.
> Am Ende derselben Phase steht der **Trainingssatz**
> (§7.5): die von Hand nachgefahrenen Bahnen als lokaler, gitignorter Export
> (`tools/eigenhand/training_set.py`), geteilt in `practice` und ZWEI getrennte
> Rückhaltemengen — Autor-Entscheid vom 2026-09-20, der zugleich FM3 der
> [Freigabe-Maschine](freigabe-maschine.md) beantwortet. Die Ziehung ist ein
> eigener, einmaliger Akt über den eingefrorenen Streifenplan; vorregistriert
> in [`../reference/messjournal.md`](../reference/messjournal.md) §14
> „Trainingssatz `sep20`". **Gezogen ist seit dem 2026-09-21** (berichtigt
> 2026-09-24): Schlüssel `mn-suetterlin-2026-09-21`, über 265 Streifen —
> `practice` 160 · `holdout-follower` 49 · `holdout-release` 56; maßgeblich
> ist die Kartei im Archiv-Schnappschuss
> `own-hand/mn-suetterlin/2026-09-21-0928` (`kurrentschrift-data`, Commit
> `9efe356`). Hier stand bis zum 2026-09-24 „Gezogen ist noch nichts": der
> lokale Datenbestand war veraltet (Kartei vom 2026-09-09, ohne
> `holdout`-Satz), weil die Sitzung vom 2026-09-21 in einem anderen
> gearbeitet hatte. Die Eigenhand-Werkzeuge sehen das Archiv nur, wo
> `--archive` oder `KURRENTSCHRIFT_ARCHIVE` (exportiert oder in der `.env`
> des Checkouts, §11 Phase 4c) es nennt — ohne beides hätte ein lokales
> `--draw` eine ZWEITE Ziehung zugelassen (berichtigt 2026-12-23). Welcher
> Streifen in welcher Menge liegt, steht in keinem Dokument; der Autor
> bleibt dafür blind.
> **Seit dem 2026-09-24 passt der Streifen-Folger seine Eingabe an**
> (Autor-Entscheid, §7.5): die gedruckten Beschriftungen sind vor dem
> Folgen aus der Tinte gelöscht, der Dekoder bleibt der A45-Stand.

## 1 Anlass

Der Autor will seine eigene Hand als Trainingsdaten erfassen — zuerst
Sütterlin, dann Offenbacher und Kurrent, mit echter Feder (für Kurrent
sind Federwinkel und Druck strichdickenrelevant; Tablet-Erfassung dafür
verworfen, §10). Der Stufenplan führt das als **H5 „Die eigene Hand“**
(handmodell-stufenplan.md): eigene `hands`-Zeile → Fits → Aggregate →
„meine Version“ als drittes wählbares Modell, mit dem strukturellen
Vorteil **beliebig viel Nachschub**. Die nie durchgeführten Milestones
M1/M2 (mvp-roadmap.md) lieferten die einzigen konkreten Alt-Zahlen
(≥300 DPI, Soll je Glyph-Position, Sieb-Disziplin) — dieses Proposal löst
beide ab und verzahnt sie (§12).

Vier Anforderungen des Autors formen das System (Sitzung 2026-08-22):

1. **Hilfslinien**, damit die Schrift sauber und gleichmäßig wird.
2. **Kein Ganzseiten-Risiko**: nie ein ganzes Blatt wegen zwei
   misslungener Wörter wiederholen — Annahme/Verwurf je Zeile.
3. Ein **fester, wachsender Wortvorrat aus echten Wörtern** (alt UND
   modern, hauptsächlich Deutsch, Englisch getaggt dazu), der schnell
   alle Buchstaben und Übergänge deckt und danach häufige wie seltene
   Verbindungen gleichmäßig ausbaut — Wörter wiederholen sich dabei so
   wenig wie möglich („irgendwann nahezu alle wichtigen Wörter mal
   geschrieben“); sehr häufige Wörter dürfen sich wiederholen, und
   welche Streifen öfter geschrieben werden sollten, macht die
   Druck-Warteschlange sichtbar (§7).
4. **Abgelegt werden nur die relevanten Streifen** — der Bogen wird als
   Ganzes gescannt, aber nur angenommene Zeilen bekommen Dateien, und
   jeder abgelegte Streifen ist für sich zuordenbar (§6).

## 2 Zielbild: die Schleife

    Wortvorrat ──pool──▶ Streifenplan (committet, append-never)
                              │
                       sheet ─▶ Bogen (PDF + layout.json) ─▶ schreiben
                              │                                │
                       report ◀── Kartei ◀── apply ◀── Siebung ◀── ingest ◀── Scan/Foto
                              │              (misst den Befund)
                       snapshot ─▶ privates Archiv (create-only)

Jedes Werkzeug ist ein eigener CLI-Einstieg unter `tools/eigenhand/`
(humanbench-Muster); Betrieb: `data/samples/own-hand/README.md`. Alles ist
Mess-/Autorenschicht — kein Werkzeug schreibt die Datenbank.

**Und die Schleife schließt sich rückwärts** (Autor-Frage 2026-09-07, §7.3):
auch unfertige Streifen dürfen hoch. Beim Ablegen misst `apply` je Fassung
den **Streifen-Befund**; `report` und die Werkbank zeigen daraus je
Streifen, welche seiner Fassungen die schwächste ist und woran es liegt —

    schreiben ──▶ scannen ──▶ Befund ──▶ Haken ──▶ das Schwächste neu schreiben

— und der Bestand wächst währenddessen weiter, statt auf perfekte Bögen zu
warten. Der Haken auf dem Papier bleibt das Urteil; der Befund schlägt vor,
verwirft nie. Mit dem Rollenentscheid unten wird diese Rückrichtung wichtiger,
nicht unwichtiger: was die Seite später schreibt, ist das, was hier abgelegt
wurde — also muss sichtbar sein, welche Zeile den nächsten Bogen wert ist.

**Wozu der Bestand da ist: die Produktionshand** (Autor-Entscheid
2026-09-07). Dieses Proposal hat den Bestand bis hierher als Datenquelle
beschrieben — Trainingsmaterial für H5, Zubringer zur Statistik. Der
Entscheid vom 2026-09-07 gibt ihm ein zweites, größeres Ziel: **die
Eigenhand wird die ausgelieferte Schreibhand der Seite** (Hero,
Federprobe, Übungsblatt-Vorschrift; das Lese-Quiz bleibt nach dem
Entscheid vom 2026-09-07 vorerst bei den Formen von 1922), sobald ihr Bestand Alphabet und Übergänge
deckt. Die Tafeln bleiben die gemeinfreie Formbasis und der
Schriftkunde-Beleg (der Duktus darüber war immer die eigene Arbeit des
Autors), die Platten-Wörter bleiben Ground Truth und Maßstab — die
Rollenteilung samt Begründung steht in
[`../concepts/vision.md`](../concepts/vision.md) §
„Drei Rollen: Tafel · Platte · Eigenhand“ und ist dort die bindende
Fassung. Für dieses Proposal ändert sich dadurch **kein Werkzeug und
kein Ablauf**; es ändert sich, wofür die Schleife läuft — und damit,
welche Zahl ihres Berichts man liest.

**Was „deckt Alphabet und Übergänge“ operativ heißt.** Beide Hälften
liest der vorhandene Bestand ab, ohne neue Kennzahl — aber auf zwei
verschiedenen Flächen, und das ist beim Nachlesen der Unterschied:

* **Alphabet** — die **Mindestbelegung** je Glyphe. Der Plan garantiert
  ≥ 3 GEPLANTE Belege je Registerglyphe (Phase A2, §4); die
  Auslieferungs-Bedingung liest dieselbe Zahl auf der Ist-Seite: ≥ 3
  ANGENOMMENE Fassungen je Glyphe, weil unterhalb davon ohnehin keine
  Laufform abgeleitet wird (`LAUFFORM_MIN_OCCURRENCES = 3`). Eine Glyphe
  darunter ist eine Lücke, die die Seite als fehlenden Buchstaben zeigen
  müsste. **Die Zahl je Glyphe steht nicht im CLI-Bericht**, sondern in
  der Glyph-Schicht des Bestands (`core/eigenhand/bestand.py`, je
  Schlüssel `belege`/`planned` — die Ansicht `/admin/eigenhand`, §7.1);
  `report.py` gibt die Aggregate aus.
* **Übergänge** — die **übergangsraum-gewichtete Erstbeleg-Quote** (§7).
  Sie ist die ehrliche Kopfzeile, weil der seltene-aber-echte Schwanz sie
  nur nach seiner Textrelevanz drückt; die ungewichtete Quote und die
  größten gewichteten Fehlstellen stehen daneben. Diese Zahl gibt
  `report.py` direkt aus — dieselbe Definition wie die Admin-Ansicht
  (`bestand.quoten`).

**Der Schwellenwert selbst ist nicht gesetzt** — welche gewichtete Quote
genügt, entscheidet der Autor am Bericht, nicht dieses Doc. Der Wechsel
der ausgelieferten Hand ist entsprechend ein **eigener, späterer
Autor-Entscheid**, und er ist kein stiller Schalter: er ist eine
erklärte Re-Baseline der Render-Ausgabe (die Wortprobe der Seite ändert
sich sichtbar), er zieht die öffentlichen Bildunterschriften nach, die
heute die Platte als das benennen, was schreibt (die Liste der
betroffenen Locale-Schlüssel steht in
[`../concepts/vision.md`](../concepts/vision.md) §
„Was am Rollenwechsel hängt“), und er lässt die **Benches unberührt**:
die messen weiter gegen die Platte, und keine Kopfzahl liest je aus dem
Eigenhand-Material, solange dafür keine eigene Teilmenge eingefroren und
vorregistriert ist (§4, „Trainingsdaten, kein Mess-Satz“). Die
didaktische Unterfrage zum **Lese-Quiz** ist am 2026-09-07 entschieden:
es stellt seine Leseaufgaben vorerst weiter in den Formen von 1922
(vision.md, dieselbe Liste).

## 3 Begriffe

Neu geprägt und im Glossar verankert (glossar.md, Abschnitt „Eigenhand“):
**Wortvorrat** (mit dem **Grundwortschatz** und seiner **Alltagswelle**,
§4) · **Streifen** · **Streifenplan** · **Fassung** ·
**Bogen** · **Passmarken** · **Siebung** · **Streifenkartei** ·
**Übergangsraum** · **Bestandsbericht** (mit **Erstbeleg-Quote** und
**Ausbau-Quote**) · **Beleg** · seit 2026-09-07 **Streifen-Befund** (mit
seinem **Vorschlag** `sauber` · `brauchbar` · `neu schreiben`, §7.3).
Bewusst NICHT verwendet: „Abdeckung“
(gehört der Humanbench-Abdeckungsmatrix) und „Ernte“ (gehört dem
automatischen Messlauf).

## 4 Wortvorrat und Übergangsraum

**Nur echte Wörter, keine Fantasiekombinationen.** Kurations-Schichten
in `tools/eigenhand/corpus.py`, per Tag nachvollziehbar: die §9-MVP-Wörter
(`mvp9`), die 63 Abb.-19-Benchwörter (`bench-abb19`, zugleich spätere
H5-Brücke zur historischen Hand), die komplette Quiz-Wortbank (`quizbank`,
mechanisch übernommen samt era/fugen/Glossen) und gezielt gejagte
Selten-Join-Wörter (`rare-join`: Komposita, Lehnwörter, Englisch) plus
zwei Nachschichten aus dem ersten `gaps`-Lauf (`haeufig`:
Funktionswörter, die eine Lese-Quiz-Kuration systematisch
auslässt — du, jetzt, schon, über, hätte, wäre, müssen …; `english`:
Alltags-Englisch für das Zeitungs-Ziel, alles `lang: en` und filterbar;
`zeichen`: Ziffern und Interpunktion im echten Textgebrauch —
Jahreszahlen, ein Datum, ein Preis, Zeichen am Wort — als abgesetzte
Glyphen mit Positions-Soll, ohne Übergänge). Die Plan-Sicht „wie oft ist
jede Glyphe nach N Streifen dran“ liefert
`tools/eigenhand/progression.py` (Checkpoints alle 10 Streifen, `--json`
für Auswertungen).

**Der Übergangsraum ist das Soll-Universum:** alle geformten
glyph_key-Übergänge und Glyph-Positionen, die in echtem Wortschatz
vorkommen, korpusfrequenz-gewichtet. Gerechnet wird IMMER auf geformtem
Material (`core/shaping.py`): `Buch` trägt `u>ch` und kein `c>h`, `Fuß`
keinerlei s-Übergang, Ziffern/Interpunktion (`joins: false`) tragen
nichts. Quelle sind Konsultationskorpora unter
`data/corpora/frequencywords-2018/` (Klasse 2: Bytes gitignored, nur
SOURCE.md + Fetch-Skript committet; Rauschgate `MIN_COUNT` gegen den
Untertitel-Junk-Schwanz). Die Gewichtstabelle wird nie committet
(quiz-wortbank.md §4: Frequenzlisten nie committen); sie liegt lokal
und — seit dem Autor-Entscheid 2026-08-25 — als eine Zeile in der
privaten, geteilten DB (§7.1). Versal-Übergänge
betreten den Raum über die kuratierten Poolwörter, weil die Korpora
kleingeschrieben sind. Messstand 2026-08-22: 1090 Korpus-Items (987
Übergänge); ∪ Pool-Items 1265.

**Warum gezielte Jagd nötig ist:** die 495-Wörter-Quiz-Bank deckt nur
14 der 34 seltenen Abb.-20-Drill-Übergänge — natürliche Wortlisten
verfehlen den seltenen Schwanz systematisch. Drill-Übergänge OHNE echtes
Trägerwort bleiben bewusst außerhalb des Solls (Ziel ist echter Text;
§10 „Fantasiesilben-Drills“).

**Der Streifenplan** (`core/eigenhand/streifen.json`, committet) ist der
deterministisch gebaute, **append-never** Output: `pool.py build` wählt in
Phase A per gewichtetem Set-Cover die Startdeckung (maximale
Abdeckungsgeschwindigkeit — die ersten Bögen tragen fast das ganze
erreichbare Soll), hebt in **Phase A2** jede Glyphe auf die
**Mindestbelegung** (`GLYPH_MIN_PLANNED = 3`, Owner-Regel 2026-08-23:
„sowas wie q nur 1× darf nicht sein“) — eine Garantie, keine Präferenz,
frequenzunabhängig, mit benannter Meldung, falls die Wellenkapazität
nicht reicht —, und baut in Phase B defizitgetrieben gleichmäßig aus,
häufig UND selten; gepackt wird nach geschätzter physischer Breite gegen
das breiteste Preset (Sütterlin), sodass ein Streifen in jede Schrift
passt. **Breite vor Wiederholung:** ein bereits geplantes Wort wird je
bisheriger Einplanung mit `REPEAT_DAMPING = 0.3` gedämpft — es kommt nur
wieder, wenn kein neues Wort vergleichbaren Nutzen bringt; dominante
Hochfrequenz-Wörter setzen sich trotzdem durch. Wachstum in **Wellen**
(`--wave` implizit über den Dateizustand): neue Streifen werden
angehängt, bestehende sind unantastbar (Wächter `verify_immutable`).
Welle 0: 60 Streifen, 253 distinkte Wörter, 726/1265 Items mit geplantem
Erstbeleg. Welle 1 (Streifen 61–120) bringt Ziffern, Zeichen und die
Mindestbelegung: nach 120 geplanten Streifen trägt JEDE Registerglyphe
mindestens drei Belege, 666 verschiedene Übergänge sind geplant.
Welle 2 (Streifen 121–180, 2026-08-29) ist die erste aus dem mit der
Quiz-Bank abgeglichenen Wortvorrat (quiz-wortbank.md §1
„Lückenschluss": 146 neue Bankwörter, darunter die rare-join-Wörter des
Pools und die Trägerwörter des Lückenberichts): 198 Wörter, 189 davon
erstmals geplant, 80 der 146 Neuzugänge auf den Streifen (Xaver,
Cäcilie, Quartier, Mädchen, Küche, Stück, schützen/schätzen, Geburtsort
…), Mindestbelegung weiter erfüllt, 743 verschiedene Übergänge geplant
(Soll-Universum ∪ Pool jetzt 1325 Items, 896 mit Erstbeleg).

**Format 2: der Plan trägt seine Schreibformen selbst.** Seit die
Bestands- und Druckrechnung auch serverseitig läuft (§7.1), führt
`streifen.json` neben `strips` eine Tabelle `forms` — Wort → Fugen-Form,
wo beide auseinanderfallen (`Amtszeit` → `Amts|zeit`). Ohne sie könnte
nur ein Leser mit der Kurationsquelle (`tools/eigenhand/corpus.py`)
richtig formen; mit ihr ist der committete Plan allein vollständig. Die
Tabelle ist append-never wie die Streifen: ein einmal eingetragener Wert
wird nie überschrieben, damit eine spätere Kurationsänderung keine
eingefrorene Zeile umformt.

**Angeheftete Wörter** (Owner, 2026-09-06). Manche Wörter sollen früh
geschrieben sein, weil sie sind, was sie sind — nicht weil die Deckung
sie fordert. „Kurrentschrift" ist der erste Fall: das Wort steht im Hero
der Seite, ein geschriebenes Exemplar wird gebraucht. Der Plan war zu
diesem Zeitpunkt bereits eingefroren (Wellen 0–2), und in einen
bestehenden Streifen kann nichts hineingeschrieben werden. Die
**Anheftung** löst das, ohne die Regel zu beugen: `python -m
tools.eigenhand.pool pin` hängt für jedes Wort aus
`corpus.PINNED_FIRST` (Kurationsschicht `pin`) einen EIGENEN Streifen an
und trägt ihn in den neuen Planblock `pins` ein — und `pins` ist genau
das, was `plan.ordered_strips` der Planreihenfolge voranstellt. Damit
führt der angeheftete Streifen die Druck-Warteschlange, die
Fortschrittssicht und den Bestand gleichermaßen an; die eingefrorenen
Streifen bleiben Byte für Byte, was sie waren (`verify_immutable` läuft
auch hier). Von der Spitze verschwindet eine Anheftung auf dem normalen
Weg: sobald der Streifen `belegt` ist, ist er aus der Warteschlange.

Drei Festlegungen dazu, damit die Anheftung klein bleibt:

* **Der Plan bleibt hand-übergreifend.** EIN Streifenplan bedient
  `mn-suetterlin`, `mn-kurrent` und `mn-offenbacher` (§5); eine
  hand-eigene Pin-Liste bräuchte hand-eigene Pläne. Ein angeheftetes
  Wort wird also in jeder Schrift zuerst geschrieben — für einen
  Projektnamen ist das erwünscht.
* **Ein bereits geplantes Wort wird nicht angeheftet.** Eine Anheftung
  sagt „schreib das früh", nicht „schreib das nochmal".
* **Ein angehefteter Streifen wird nicht mit Quotenwörtern aufgefüllt.**
  Das Auffüllen bräuchte die Übergangsraum-Gewichte (lokal, nie
  committet), und der Kasten-Generator gibt die freie Zeilenbreite
  ohnehin an das eine Wort zurück: „Kurrentschrift" bekommt die vollen
  180 mm. Format 2 bleibt: `pins` ist additiv, ein Plan ohne den Block
  liest sich wie zuvor.

Eine NEUE Welle braucht dafür nichts: `pool build` hängt wie bisher an,
und weil das angeheftete Wort dann schon geplant ist, greift die
Wiederholungs-Dämpfung wie bei jedem anderen Wort. Ein später
hinzukommendes Pin-Wort ist ein weiterer `pool pin`-Lauf — der erste
Bogen muss dafür nicht neu gedruckt werden, solange noch keiner
gedruckt ist; ist bereits einer im Umlauf, betrifft die Anheftung den
nächsten. Stand 2026-09-06: `S0181` = „Kurrentschrift", geschrieben
`Kurrentſchrift` (die Standardregeln geben das lange ſ am Anfang des
zweiten Morphems von selbst, also keine Fugen-Form und ein Label ohne
Hinweiszeichen).

**Die Referenzwörter** (Autor-Entscheid Q17 zum
[Admin-Redesign](admin-redesign.md), 2026-09-18). Die zweite Anheftung
ist kein Einzelfall, sondern eine Brücke: die Wörter, an denen sich das
Vorhaben misst, bekommen früh einen eigenen Streifen. Angeheftet werden
die WÖRTER des eingefrorenen Entwicklungssatzes dev-19
(`tools/tracebench/sets.py::TRACEBENCH_DEV_IDS`; dessen Kennungen tragen
die Vorkommensnummer eines wiederholten Belegs — `und-3` ist kein
eigenes Wort —, die 12 distinkten Worttexte werden daraus abgeleitet,
nicht abgeschrieben) und die drei §9-Wörter aus
[`architektur.md`](../concepts/architektur.md): das Pflicht-Anker-Paar
`lesen` + `das` und, davon getrennt, das Generalisierungs-Wort `denen`
(kein Anker). Für die zwölf dev-Wörter — `das` gehört dazu — ist die
Brücke DREIFACH: Platten-Beleg, eigener Streifen, Systemrendering; erst
damit KANN eine Ansicht bei ein und demselben Wort Tafel · Platte ·
Eigenhand nebeneinander legen, statt die drei nur über Items zu
verbinden. `lesen` und `denen` schreibt die Platte von 1922 nicht (der
Sidecar `data/sources/suetterlin-1922/words.json` führt keines von
beiden; im Test festgehalten) — sie bekommen den Streifen neben ihrem
Systemrendering, also eine zweifache Brücke. Zusammen 14 Referenzwörter; kuratiert sind sie
längst (Schichten `mvp9` und `bench-abb19`), die Anheftung verschiebt
sie nur an die Spitze. Die Abhängigkeit läuft in EINE Richtung: die
Kuration liest den eingefrorenen Satz, nie umgekehrt (§12 Prüfstein 2).

Sieben davon stehen schon im Plan und werden nach der Regel „ein bereits
geplantes Wort wird nicht angeheftet" übersprungen (`das`,
`Galoppieren`, `linken`, `mit`, `muß`, `und`, `zwei`) — ebenso
`Kurrentschrift`, das seinen Streifen seit `S0181` hat. Die anderen
sieben bekommen je einen eigenen Streifen in einer angehängten Welle
(`wave: 4`): `S0182` `lesen` · `S0183` `denen` · `S0184` `Wer` · `S0185`
`die` · `S0186` `laden` · `S0187` `unter` · `S0188` `will`. Der Plan
wächst damit von 181 auf 188 Streifen und von 553 auf 560 distinkte
Wörter; `S0001`–`S0181` bleiben Byte für Byte, was sie waren (als
Prüfsumme im Test festgehalten, nicht als Zusicherung in Prosa).
`laden` wird angeheftet, obwohl `Laden` im Plan steht: Groß- und
Kleinschreibung sind im Wortvorrat absichtlich verschiedene Wörter, weil
der Großbuchstabe anders formt. Und weil es jetzt mehr Pins gibt, als
ein Bogen Zeilen hat, füllen sie den ersten Bogen und laufen auf dem
nächsten weiter — zugesagt ist die Reihenfolge, nicht ein Bogen.

**Der Grundwortschatz** (Autor-Befund, 2026-09-21). Beim Schreiben der
ersten Bögen fiel auf, dass der Plan fast nur lange, schwere Wörter
verlangt. Nachgemessen war es schlimmer als der Eindruck: von den 50
häufigsten deutschen Wörtern standen 28 im Vorrat, 13 waren überhaupt
eingeplant und **genau eines** stand in den ersten 40 Streifen; von den
300 häufigsten fehlten 169 ganz — `ich`, `ist`, `nicht`, `es`, `in`,
`auf`, `war`, `für` —, und 78 weitere lagen im Vorrat, ohne dass 188
Streifen je nach ihnen gefragt hätten. Der erste Streifen ist
`Galoppieren · Schwindsucht`.

**Die Ursache liegt im Bauer, nicht nur in der Kuration.** Phase A misst
ein Wort an den Items, die es neu bringt, und Items wachsen mit der
Wortlänge: `Schwindsucht` trägt elf Übergänge, `ist` trägt zwei. Also
gewinnen systematisch die langen. Phase B rechnet in derselben Form
weiter, deshalb kommt `und` auch später nie dran — seine Übergänge sind
längst gesättigt, sein Nutzen ist null. Die Schicht `haeufig` konnte das
nicht auffangen, weil sie aus einem **Lücken**-Lauf stammt: sie jagte
Übergänge, und ein kurzes häufiges Wort trägt nichts Seltenes.

Drei Teile, die zusammen greifen:

* **Die Schicht `everyday`** — ein Grundwortschatz nach Wortart gruppiert
  (geschlossene Klassen und Hilfsverben · die alltäglichen Vollverben,
  je Verb die Formen, die ein Brief wirklich schreibt, und deshalb
  unterschiedlich viele — kein Paradigma, das wäre der Konjugationsdrill,
  den §10 ausschließt · Alltagsnomen, Adjektive,
  Adverbien · die Satzanfänge mit ihrem Großbuchstaben, weil `Ich` und
  `ich` verschiedene Glyphenfolgen sind). Eigene Kuration, keine
  übernommene Liste: das Konsultationskorpus ist untertitelstämmig, sein
  Kopf voller `okay`, `hey` und Flüchen, und was ein Brief braucht —
  `Brief`, `Woche`, `Grund`, `Antwort` — untergewichtet es. Frequenzlisten
  bleiben uncommittet (quiz-wortbank.md §4), hier steht eigener Ausdruck.
* **Die Alltagswelle** — `pool everyday` hängt die noch ungeplanten Wörter
  als **gepackte** Welle an (nicht ein Wort je Streifen wie eine
  Anheftung: ein Alltagswort verdient seinen Platz dadurch, dass es
  gewöhnlich ist, und vier bis sechs passen in eine Zeile). Sie trägt
  sich in den Planblock `everyday` ein.
* **Der Grundwortschatz-Boden** — jede Wortklasse schuldet dem Plan eine
  Mindestzahl an Einplanungen (`corpus.everyday_floors`), dieselbe Bauform
  wie die Mindestbelegung bei Glyphen. Er läuft als **Phase A0 ZUERST**,
  vor der Deckung: Phase A kann eine ganze Welle allein aufbrauchen, ein
  Boden dahinter verhungerte genau in den Wellen, auf die es ankommt. Und
  er ist gedeckelt (`EVERYDAY_WAVE_SHARE`, ein Drittel der Welle), damit die
  stehende Schuld über mehrere Wellen abgetragen wird, statt den
  gleichmäßigen Ausbau zu verdrängen. Gleiche Schuld entscheidet die
  Wortlänge — der kürzere Rest zuerst.

**Verschränkt, nicht vorangestellt** (Autor-Entscheid, 2026-09-21). Die
Alltagsstreifen führen die Reihenfolge NICHT an, sie wechseln sich mit
den eingefrorenen ab: fünf Alltagszeilen, zwei eingefrorene
(`plan.EVERYDAY_PATTERN`, beide Zahlen müssen positiv sein). Ein Block
vorn hätte die Wand aus Komposita nur
verschoben; so trägt jeder Bogen beides, und die 77 Alltagsstreifen
strecken sich über rund 15 Bögen. Der Block ist additiv wie `pins`, das
Plan-Format bleibt 2. Gemessen am Kopf der Warteschlange (fünf Bögen nach
den Anheftungen): 7,0 → 5,0 Zeichen je Wort, Wörter mit höchstens vier
Buchstaben 13 % → 51 %, Wörter ab acht Buchstaben 38 % → 12 %. Welle 5
(`S0189`–`S0265`, 2026-09-21) bringt 307 Wörter; `S0001`–`S0188` bleiben
Byte für Byte, was sie waren. Das Soll-Universum wächst dabei nur um vier
Items — kurze häufige Wörter tragen fast nichts Neues, und genau deshalb
hat der Deckungs-Bauer sie nie gewollt.

**Trainingsdaten, kein Mess-Satz.** Der Wortvorrat und der Streifenplan
wachsen; KEINE Bench-Kopfzahl liest je aus ihnen. Sollte je eine Messung
über Eigenhand-Material gewünscht sein, wird dafür eine Teilmenge
separat eingefroren und vorregistriert (Frozen-Reference-Doktrin,
qualitaetsmetrik.md).

## 5 Bogen

Ein Bogen ist ein A4-Blatt aus offenen Streifen: Kopf („Sütterlin ·
Bogen 12“ + Maschinen-ID `mn-suetterlin-B0012` + Datum), vier
**Passmarken** (8×8-mm-Quadrate, Zentren 10/200 × 10/287 mm; links oben mit
3-mm-Lochung als Orientierungs-Donut), je Zeile die Streifen-ID und pro
Wort ein **Kasten mit Lineatur** — Bandlinien nur im Kastenbereich, die
Gassen bleiben tintenfrei. Unter dem Schreibband liegt die 5-mm-Zone mit
dem Klartext-Wort, darüber und darunter die Polster des Schnittbands, und
zwischen zwei Streifen exakt `STRIP_GAP_MM` = 5 mm freies Papier — der
Zeilenabstand wird aus Streifenhöhe + Lücke ABGELEITET, nicht gesetzt, und
gilt damit für jede Schrift gleich. Presets aus
`app/src/lib/lineatur.ts` portiert und per Test gepinnt (Sütterlin 1:1:1
bei 6 mm x-Höhe senkrecht; Offenbacher 2:3:2/5 mm/77°; Kurrent
2:1:2/2,5 mm/65° mit Schräglagen-Hilfslinien im Kasten). Sütterlin-Pitch
34 mm → **Default 7 Zeilen** (`--rows` konfigurierbar); die erste Zeile
beginnt bei y = 29 mm, damit die obere Schnittmarke 6,4 mm Abstand zu den
Passmarken hält.

**Der bedruckbare Bereich ist eine Zusage an den Drucker**
(`geometry.py::PRINT_SAFE_MM` = 6 mm, 2026-08-25). Vorher lagen die
Passmarken 3 mm vom Blattrand — enger, als ein Bürolaser drucken kann:
HP-LaserJets verweigern die äußeren 4,23 mm, gängige Geräte liegen
zwischen 3,4 und 5. Der Preis dafür wäre keine Fehlermeldung gewesen,
sondern eine stille Schieflage. Eine beschnittene Passmarke ist immer
noch quadratisch und immer noch massiv, besteht also jeden Formtest des
Detektors; nur ihr Schwerpunkt ist nach innen gewandert. Auf einem HP
kämen die vier 8-mm-Quadrate als 6,77 mm heraus, jeder Schwerpunkt
0,615 mm weiter innen, und die Entzerrung — die genau diese vier
Schwerpunkte auf ihre Soll-Millimeter abbildet — streckt das Blatt dann
um +0,63 % in x und +0,44 % in y. Anisotrop, systematisch und unsichtbar:
jede Strichbreite, jede x-Höhe und jede Schräglage aus so einem Scan
trüge das mit, die ganze Kampagne lang.

Deshalb sitzt jetzt **nichts Gedrucktes näher als 6 mm am Blattrand** (ein
Test prüft das am fertig komponierten Bogen, nicht an den Konstanten).
Die Marken gehen so weit nach außen, wie das erlaubt — Zentren bei
`PRINT_SAFE_MM + 4` = 10 mm —, denn ein größeres registriertes Viereck
heißt weniger Winkelfehler je Pixel Schwerpunktrauschen; die Spannweite
sinkt dabei von 196 × 283 auf 190 × 277 mm. Zwei Dinge folgen mit: Kopf,
Fußzeile und Legende hängen nicht mehr am Schreibrand, sondern an
`META_MARGIN_MM` = 18 mm (bei 15 mm hätten sie 1 mm neben der neuen Marke
gestanden statt der 4 mm, die sie neben der alten hatten), und
`TOP_MARGIN_MM` folgt den Marken um dieselben 3 mm nach unten, damit die
obere Schnittmarke ihren Abstand behält. Sieben Zeilen passen weiter, die
Schreibbreite bleibt 180 mm, und der Stiftkasten rückt auf x = 198,5 mm —
in dieselbe Spalte wie die rechten Schnittmarken, die er nie trifft, weil
sie an den ECKEN des Schnittbands sitzen und er in dessen Mitte (11–13 mm
Abstand).

**Was der Bogen selbst nicht sehen kann.** Ein gleichmäßig skalierter
Druck („An Seite anpassen") schrumpft Marken UND Abstände zusammen; das
Verhältnis bleibt, die Entzerrung rechnet es weg, und keine Kennzahl im
Scan verrät es. Dagegen hilft nur das Lineal auf dem Papier — 190,0 mm
zwischen den Markenzentren waagerecht, 277,0 mm senkrecht. Ein
BESCHNITTENER Druck dagegen ist messbar, weil Markengröße und
Markenabstand vom selben Gerät kommen: `fiducial.check_mark_size` liest
die Größe, die der gemessene Abstand impliziert, und meldet jede Marke,
die deutlich darunter bleibt.

**Kastenbreite mit Puffer überall** (Owner, 2026-08-23: „ich will nicht
das Wort ruinieren, weil ich am Ende nicht mehr hingekommen bin").
Grundbreite = 10 mm Vorlauf + Σ advance(glyph_key) in x-Höhen
(`geometry.py::ADVANCE_XH`, Startwerte; **Kalibrier-Schleife**: nach dem
ersten beschriebenen Blatt werden die Konstanten gegen die gemessenen
Tintenbreiten nachgezogen). Zwei Reserven darüber:

* Die **Packung** hält `PACK_SLACK_MM` = 15 mm der Zeile frei. Der erste
  Plan packte bis 180,0 von 180 mm — bei einer Schätzung, die noch keine
  echte Tinte gesehen hat, ist das keine Reserve, sondern keine.
* `boxes_for_row` gibt diesen Rest an die **Kästen zurück**, verteilt
  proportional zur Wortlänge. Jedes Wort bekommt also Luft (10–44 % über
  der Schätzung), nicht nur das letzte der Zeile; das lange Wort, bei dem
  die Schätzung am meisten danebenliegen kann, bekommt den größten Anteil.

Die Advance-Startwerte wurden am 2026-08-23 angehoben (Standard-Kleinbuchstabe
0,85 → 1,00 x-Höhe): bei 6 mm x-Höhe misst ein rundes senkrechtes `n` mit
Auslauf eher 6 mm als 5,1 — und eine ungeübte Hand schreibt größer, nicht
kleiner. Zu breit kostet ein Wort je Zeile, zu schmal kostet die Zeile.

**Schnittband und Schnittmarken (Owner, 2026-08-23):** jede Zeile hat ein
**Schnittband** — das Rechteck, zu dem der Streifen geschnitten wird.
Feste Spalten (x = 12 … 197 mm) und feste Polster (4 mm über der
Oberlinie, 3 mm unter der Klartext-Zeile), also **für jede Zeile eines
Stils dieselbe Höhe und dieselbe Breite** (Sütterlin 185 × 29 mm, Kurrent
und Offenbacher 185 × 28 mm — `CUT_MIN_HEIGHT_MM` gibt ihren flacheren
Zeilen 6–7 mm Polster statt 4,5/1,5),
unabhängig davon, wie viele Wörter die Zeile trägt. Zwischen zwei
Schnittbändern bleiben 5 mm freies Papier: ein Schnitt, der 2 mm
wandert, verfehlt beide Streifen immer noch.

Markiert wird an den **Rändern**, nie auf dem Streifen — Tinte innerhalb
des Schnittbands landete sonst in den Trainingsdaten. Je Zeile vier
2,5-mm-Striche links und rechts auf Höhe der beiden Querschnitte; die
beiden Längsschnitte sind für alle Zeilen dieselben und werden deshalb
in den Lücken ZWISCHEN den Streifen markiert (nicht am Blattkopf: eine
Haarlinie, die auf dem Scan in eine Passmarke verläuft, zöge deren
Schwerpunkt mit — und damit jeden Millimeter, den der Import rechnet;
aus demselben Grund beginnt die erste Zeile bei y = 29 mm). Die
Streifen-ID steht im oberen Polster INNERHALB des Schnittbands, damit
ein geschnittener Streifen für sich zuordenbar bleibt (§7); die
Stiftmarke steht bewusst außerhalb.

**Der Streifen sagt, woher er stammt** (Autor-Entscheid 2026-08-25). Die
ID allein leistete das nicht: EIN Plan bedient alle drei Stile, `S0001`
existiert also für `mn-suetterlin`, `mn-kurrent` und `mn-offenbacher`
gleichermaßen, und ein Redo druckt sie auf einem späteren Bogen erneut —
der Versuchszähler `(1/3)` zählt nur innerhalb EINES Bogens. Eine
Schublade voller geschnittener Streifen enthielte damit Dutzende optisch
gleich beschrifteter Zettel, deren Zuordnung zu Bogen, Sitzung und
Fassung ausschließlich in der lokalen Kartei und in der DB steht — genau
den beiden Dingen, die der Schubladenfall nicht mehr hat. Deshalb trägt
dieselbe Zeile am ANDEREN Ende, rechtsbündig im Schnittband, Hand, Bogen
und Druckdatum. Zwei kurze Läufe an den Enden statt eines langen: die
Mitte des Polsters bleibt frei, wo eine überschießende Oberlänge sonst
auf 40 mm gedruckten Text im Trainingsbild träfe. Kostenlos für den
Import — `_printed_mask` stellt alles oberhalb der Oberlinie ohnehin
frei, und dort steht die Zeile bereits.

Der Import schneidet digital genau am Schnittband (`layout.json`-Feld
`cut_mm`): Papierstreifen und `streifen.png` sind damit dasselbe
Rechteck, und jede abgelegte Fassung eines Stils hat identische
Pixelmaße.

**Stiftmarke je Zeile:** rechts neben dem Schreibfeld trägt jede Zeile
EIN 5-mm-Kästchen (Spalte ab x = 198,5 mm, jenseits des Schnittbands,
einmalig im Kopf mit „ok“ beschriftet). Dort ist die Hand am Zeilenende
ohnehin, und die Passmarken
belegen nur die Seitenecken — die Spalte kostet also keine Schreibbreite
(die eingefrorenen Streifen füllen die 180 mm voll aus). Die Regel ist
bewusst binär (Owner, 2026-08-23): **Kreuz oder Haken drin = ok, leer =
nicht ok.** Ein Kästchen statt zweier hält den Bogen bei einer einzigen
Stiftbewegung; der Preis ist, dass eine vergessene Marke als „nicht ok“
liest — die harmlose Richtung, denn der Streifen wandert dann nur zurück
in die Druck-Warteschlange, statt ungeprüft abgelegt zu werden.

**Sehr schwache Lineatur** (Owner, 2026-08-23): der Bogen druckt nicht
das `druck`-Thema der App, sondern ein eigenes Erfassungs-Thema
(`geometry.py::CAPTURE_STYLES`) — Grundlinie hellgrau statt fast schwarz,
Ober-/Unterlinie noch heller, das Schräglagengitter fast Papier. Jeder
Linienwert liegt deutlich über der Tintenschwelle des Imports
(`ingest.INK_THRESHOLD`), eine gedruckte Linie kann also nie als Tinte
gezählt werden — auch dann nicht, wenn die Maskierung sie verfehlt. Dunkel
bleibt nur, was der SCHREIBER lesen muss: Labels, Streifen-ID, Kopf,
Stiftkästchen und Schnittmarken; alle liegen außerhalb des Schreibbands
oder werden maskiert.

**Und noch eine Stufe dünner** (Owner, 2026-09-06: „solange es schwach im
Druck zu erkennen ist, ist es stark genug"). Die Grundlinie bekommt die
Stärke, die bis dahin die Hilfslinien hatten, und die Hilfslinien gehen
darunter — jede Rolle rückt um eine Stufe:

| Rolle | vorher | jetzt |
|---|---|---|
| Grundlinie | 0,22 mm | **0,12 mm** |
| Mittellinie | 0,15 mm | **0,10 mm** |
| Ober-/Unterlinie (gestrichelt) | 0,12 mm | **0,08 mm** |
| Schräglagengitter (gestrichelt) | 0,10 mm | **0,06 mm** |
| Kastenkante + Stiftkästchen | 0,12 mm | 0,12 mm (unverändert) |

Die Reihenfolge bleibt Grundlinie > Mittellinie > Ober-/Unterlinie >
Gitter, die Zeile liest sich also weiter auf einen Blick. Gedruckt wird
das noch: 0,06 mm sind bei 600 dpi 1,4 Punktbreiten, das Gerät zieht
seine dünnste Linie statt keiner. Der Gewinn liegt stromabwärts — jeder
Millimeter Cyan, der gar nicht erst auf dem Papier steht, ist einer, den
der Import nicht für Tinte halten, nicht aus dem Blau-Kanal heben und
nicht in einen gemessenen Strich verschmieren kann; das Ausblenden
entfernt, was da ist, und weniger davon ist weniger zu entfernen. Die
Kastenkante bleibt, wo sie war, weil dieselbe Rolle das **Stiftkästchen**
zeichnet: das muss der Schreiber finden und ankreuzen, sonst zählt die
Zeile nicht (§6). Positionen, Passmarken und Prüfmaße sind unberührt —
nur Strichstärken haben sich bewegt, der `cfg`-Stempel eines Bogens
bleibt deshalb derselbe (er hasht das Layout, und Farben und Stärken
stehen dort nicht, siehe unten). Auf Papier ist noch nichts gedruckt
worden, die Änderung kostet also keinen Bogen; die Druckanweisung
(Farbdrucker, A4, 100 %, Lineal an 190,0 / 277,0 mm) gilt unverändert.

**Die Lineatur wird in hellem CYAN gedruckt** (Owner, 2026-08-23). Vorher
lag sie im `druck`-Grau der App bei Luminanz 0,10 (Grundlinie) und 0,41
(Mittellinie) — beide UNTER `INK_THRESHOLD` = 0,55, wären also als Tinte
gezählt worden. Ein hellgraues Ersatz-Thema hätte das behoben, aber nur
knapp (+0,10 auf der Grundlinie, die sichtbar bleiben muss); ein Scanner
mit Auto-Kontrast oder ein Foto im Schatten frisst so einen Abstand.

Cyan löst es strukturell statt knapp: der Blau-Anteil einer cyanfarbenen
Linie liegt bei Papierniveau, ein **Farbscan durch den Blau-Kanal gelesen**
verliert die Linien also vollständig — nicht „unter einer Schwelle",
sondern weg. `ingest --channel auto` nimmt bei einer Farbaufnahme den
Blau-Kanal und fällt bei einer Graustufenaufnahme auf Luminanz zurück;
welcher Kanal genommen wurde, steht in `payload.json` unter `scan.channel`.

Gemessen (Rolle: Blau-Kanal / Graustufe): Grundlinie **0,91 / 0,75**,
Mittellinie 0,94 / 0,81, Ober-/Unterlinie 0,96 / 0,86, Schräglagengitter
0,97 / 0,91. Cyan ist damit in BEIDEN Aufnahmearten besser als das Grau —
keine Wette auf den Farbscan.

**Der Streifen behält seine Farbe** (Autor-Entscheid 2026-08-27: „wenn wir
schon Farben haben, sollten wir die auch mitnehmen"). Bis dahin wählte
`ingest` EINEN Kanal und legte nur den ab — die Methode war damit zum
Aufnahmezeitpunkt festgelegt und zwei Drittel der Evidenz weg. Der erste
echte Durchlauf (Handyfoto, 2026-08-26) zeigte den Preis: im gespeicherten
Blau-Kanal standen die Linien bei **0,72** gegen 0,90 Papier, also da,
nur blasser; im Foto selbst war die Lineatur fast farblos (Blau minus Rot
0,06–0,10, Papier 0,00, Helligkeit ≈ 0,6 — ein Schwarzweißdruck druckt
Cyan als Grau), und trotzdem trennte die **Farbdifferenz** noch, was der
einzelne Kanal nicht mehr trennte (schwarze Tinte: Blau minus Rot −0,004,
nur 4 % ihrer Pixel über 0,06). Seither gilt: eine Farbaufnahme ergibt
einen **RGB-Streifen** (`streifen.png`, verlustfrei, ~3× Bytes; `scan.mode`
in Payload und Meta sagt `rgb` oder `grau`), der Blau-Kanal bleibt die
**Arbeitsebene** für Passmarken, QC und Vorschau (`scan.channel`), und das
Ausblenden der Lineatur ist eine **abgeleitete Ansicht**, die der Server
auf Verlangen rechnet (`core/eigenhand/crop.py::without_rulings`:
Blau-Kanal, jedes noch erkennbar cyanfarbene Pixel — blauer als rot um
≥ 0,05 und heller als Tinte — auf Papierniveau gehoben;
`GET …/strips/{hand}/{strip}/{fassung}?lineatur=ohne`, §7.2). Das
gespeicherte Bild wird nie angefasst — dieselbe Zwei-Kanal-Doktrin, die
schon die Binarisierung stromabwärts hält. Ein Graustufen-Scan liefert
weiter Graustufen, und die Ansicht gibt ihn unverändert zurück: da ist
keine Farbe, an der sich etwas trennen ließe.

Die Tinte übersteht den Kanalgriff: Schwarz 0,10 und Eisengallus-Braun
0,14 im Blau-Kanal. **Blaue Tinte liegt mit 0,55 genau auf der Schwelle**
und ist deshalb ausgeschlossen — der Bogen wird mit schwarzer oder brauner
Tinte geschrieben (README „Regeln").

**Was am Fuß des Bogens steht — und warum** (überarbeitet 2026-08-25, nach
dem ersten Probedruck). Die Fußzeile trug bis dahin drei Felder, von denen
zwei nichts leisteten: die Maschinen-ID ein zweites Mal wörtlich (gelesen
wird nur die im KOPF — `ingest` schneidet die oberen 14 mm als
Fehlablage-Wächter) und einen Commit, der auf jedem über die deployte API
gedruckten Bogen leer ist (`.git` steht in `.dockerignore`, `git` ist im
Image nicht installiert). Gleichzeitig stand von den Regeln, die der
Schreiber UNWIEDERBRINGLICH verletzen kann, keine einzige auf dem Papier —
sie standen in `data/samples/own-hand/README.md`, also in einer Datei, die
beim Eintauchen der Feder niemand offen hat. Jetzt drucken zwei Zeilen über
der Legende genau diese drei:

- **Tinte schwarz oder braun, nie blau** — Blau liegt mit 0,55 exakt auf
  `INK_THRESHOLD`; ein blauer Haken liest als leeres Kästchen, die Zeile
  zählte dann nicht.
- **In Farbe scannen, mind. 300 dpi** — sonst greift der Kanaltrick nicht.
- **Erst scannen, dann schneiden** — ein geschnittener Streifen trägt keine
  Passmarke mehr, also ist danach KEIN Import mehr möglich, und der Bogen
  lässt sich nicht neu drucken (neue ID, Streifen aus der Warteschlange).
- dazu die Verdikt-Regel: **Kästchen rechts ankreuzen — ohne Haken zählt
  die Zeile nicht** (Autor-Entscheid 2026-08-26, siehe §6).

Rechts unten steht seither die **Lineal-Probe** („Markenmitten 190,0 ×
277,0 mm — ohne Skalierung drucken"), aus `FIDUCIAL_CENTERS` abgeleitet
statt ausgeschrieben: die einzige Abwehr gegen den skalierten Druck gehört
auf das Blatt, das der Mensch mit dem Lineal in der Hand hält.

**Der `cfg`-Stempel ist jetzt der Geometrie-Fingerabdruck des Blattes.** Er
war vorher ein Hash über eine handgepflegte Konstantenliste unter einem
Kommentar, der versprach, „JEDE Konstante, die einen gedruckten Kasten
bewegt" zu erfassen. Das tat er nicht, und er scheiterte so, wie solche
Listen immer scheitern: der Umzug in den bedruckbaren Bereich verschob alle
vier Passmarken um 3 mm, jede Zeile um 3 mm nach unten und die
Stiftkasten-Spalte — und der gedruckte Stempel blieb durchweg
`aa9f6a5566`. Zwei Bögen, deren Bezugsrahmen sich um 3 mm unterscheidet,
waren an genau der Marke nicht unterscheidbar, die dafür da ist. Gehasht
wird deshalb jetzt das `layout` selbst ohne seinen `provenance`-Block: es
trägt die Passmarken-Zentren, jedes `cut_mm`, `band_mm`, `mark_mm` und jede
Kastenkante, kann also konstruktiv nichts vergessen — und reagiert nicht
mehr auf Dinge, die dieses Blatt gar nicht druckt (eine geänderte Advance
für eine Glyphe, die nicht darauf steht, bewegte vorher den Stempel jedes
Bogens). Kein voller Reproduktionsschlüssel: Farben, Schriftgrößen und der
Legendenwortlaut liegen in Modulkonstanten und stehen nicht im Layout.

Klartext-Labels stehen in normaler Latin-Type unter den Kästen
(Leitsatz Lesbarkeit; WinAnsi hat ohnehin kein ſ). Als Schreib-Hinweis
zeigt das Label die Fugen-Form, wo eine existiert (`Donners*|tag`: `|` =
Wortfuge, `*` = rundes Schluss-s statt langem ſ) — der eine Fall, in dem
das Shaping von den einmal gelernten Standardregeln abweicht;
`--no-hints` schaltet ab. Die beiden Zeichen stehen als **Legende in der
Fußzeile** jedes Bogens, der sie verwendet (Owner fragte 2026-08-23, was
`Donners*|tag` bedeutet — was erklärt werden muss, gehört gedruckt).

**Mehrfach-Zeilen (Versuche):** derselbe Streifen darf mehrfach auf einem
Bogen stehen (`--repeat N` oder explizit `--strips S0037 S0037 …`);
Zeilenbeschriftung dann `S0037 (1/3)`. Bei der Siebung ist jede Teilmenge
annehmbar — best-of ist ausdrücklich erlaubt (§6).

Der PDF-Writer (`pdfgen.py`) ist der dependency-freie Python-Zwilling von
`app/src/lib/pdf.ts` (+ gefüllte Rechtecke für die Passmarken),
deterministisch (Golden-File-Test). Jeder Bogen schreibt neben das PDF
seine **`layout.json`** — den einzigen Geometrie-Vertrag des Importers:
Registrierung statt Erkennung, weil das Blatt seine Geometrie selbst
gedruckt hat. Das §15-Reservat der Architektur (`POST /worksheet`,
WeasyPrint) bleibt unberührt: der Bogen ist ein privates
Autoren-Instrument, nicht das öffentliche Ziel-2-Übungsblatt.

## 6 Einlesen und Siebung

`ingest.py` nimmt Scan ODER Handyfoto (Owner-Entscheidung: beides;
HEIC vorher als JPEG): Passmarken-Detektion rein mit scikit-image
(Otsu + Regionen, Quadranten-Scoring; OpenCV bleibt bewusst draußen,
styleanalyse.md), Orientierung über den Donut (180°-Scan und gedrehtes
Foto landen richtig), Homographie gegen die layout.json-Zentren, Warp in
den mm-Raum bei **300 DPI Arbeitsauflösung** (6 mm x-Höhe ≈ 71 px, der
M1-Boden; Warnung unter ~250 DPI effektiv). Unter vier sicheren Marken:
lauter Abbruch. Danach schneidet der Import jede Zeile aus dem
entzerrten Bild — **digital, millimetergenau, ohne das Blatt zu
zerschneiden**.

Die **Stiftmarke** wird dabei aus den bekannten Kästchen-mm gelesen
(Tintenanteil in der Innenfläche, gedruckter Rahmen ausgespart): Haken
oder Kreuz → `angenommen`; ein leeres Kästchen sagt NICHTS — die Zeile
wird nicht beurteilt, der Streifen bleibt offen und kommt auf dem
nächsten Bogen wieder (Autor-Entscheid 2026-08-26 nach dem ersten
echten Foto: „ohne Haken einfach weglassen", statt jede unbehakte Zeile
als `verworfen` zu verbuchen). `verworfen` mit Grund bleibt eine
ausdrückliche Wahl auf der Siebungsseite, wenn ein Fehler festgehalten
werden soll; für den Normalfall reicht `apply --haken`, das die Haken
direkt aus dem Import verbucht und die Siebungsseite überspringt. Ein
Fleck bleibt unter der Schwelle und zählt nicht als Marke; ein Bogen
ohne Kästchen-mm (vor Einführung gedruckt) liest ebenfalls nichts. Sie
ist der EINZIGE Eingang, der die Siebung
vorbelegen darf — weil sie ein Menschenurteil im besten Moment ist
(direkt nach dem Schreiben), nicht eine Maschinenvermutung; die
Review-Seite zeigt sie als Chip „Stift auf dem Blatt“ und lässt sie
jederzeit überschreiben. QC-Flags (`leer` · `beschnitten` · `blass`,
gedruckte Geometrie ±0,4 mm maskiert) sind dagegen WARNUNGEN, nie
Auto-Verdikte. Die **Siebung** läuft auf
EINER selbstständigen HTML-Seite (`page.py`, humanbench-Muster: Crops als
data-URIs, offline, Resume nach jedem Klick, uid-verschlüsseltes
Ergebnis, nie über Reihenfolge gejoint); der Kopf-Crop wird gegen die
erwartete Bogen-ID bestätigt (Fehlablage-Wächter). Auf der Seite steht
die **Sieb-Disziplin** (aus M2 übernommen): verworfen wird nur nach
Schreibqualität (verschrieben, verrutscht) — nie, weil Buchstaben eng am
Nachbarn sitzen; enge Verbindung ist Signal, nicht Müll; Ausfälle müssen
zufällig sein, nicht selektiv. Best-of über Mehrfach-Versuche desselben
Streifens ist davon ausdrücklich unberührt (Auswahl nach Schreibqualität
ist der Zweck der Versuche).

`apply.py` legt aus dem Ergebnis die **Fassungen** an — und zwar nur für
angenommene Zeilen („abgelegt werden nur die relevanten Streifen“):
`fassungen/S0037/F02/{streifen.png, meta.json}`. Der Streifen-PNG ist der
unveränderte Crop — in Farbe, wenn die Aufnahme Farbe hat, sonst
Graustufen (Zwei-Kanal-Doktrin: Binarisierung wie Linienentfernung sind
nachgelagerte Ableitung, §6) — und **selbst-zuordenbar**: gedruckte
Streifen-ID und Wortlabels stehen mit im Ausschnitt, die `meta.json`
daneben trägt Wörter, Kasten-Geometrie, Urteil, QC, Schreibsitzung
(Datum · Feder · Tinte · Papier · Gerät), Prüfsummen und Provenienz.
Verworfene Zeilen werden pixelfrei in der Kartei protokolliert (Urteil +
Grund — der Bias-Audit bleibt zählbar); der Ganzseiten-Scan wird nur mit
`--keep-scan` übernommen. `apply` ist idempotent, verweigert
Überschreiben und widersprüchliche Nachurteile.

## 7 Kartei und Bestandsbericht

Die **Streifenkartei** (`kartei.json`, lokal, atomar, nie committet) ist
die einzige Zustandsquelle: Bögen, Fassungen, Sitzungen, Redo-Liste.
Streifen-Zustände werden ABGELEITET, nie gespeichert: `belegt` (≥1
angenommene, nicht zurückgezogene Fassung) · `unterwegs` (öfter gedruckt
als beurteilt) · `geplant` (sonst — auch nach reinem Verwurf).
`unterwegs` ist ein Anzeige-Zustand, KEIN Kriterium der Warteschlange
(Autor-Entscheid 2026-08-26): ein Druckauftrag beginnt immer vorn im
Plan, minus die belegten Streifen — ein gedruckter, aber nie
geschriebener Bogen hält nichts zurück, denn ein neuer Druck wird
gerade deshalb verlangt, weil der alte weg ist; „Bögen im Umlauf" zu
zählen ließe die Warteschlange nur vom Plan wegdriften. Innerhalb EINES
Auftrags setzen die Seiten die Warteschlange fort (kein Streifen auf
zwei Bögen desselben Stapels), und der Stapel kommt als EIN PDF mit
einer Seite je Bogen heraus (`core/eigenhand/bogen.py::compose_stack`).

**Neuaufnahme ergänzt** (Owner-Entscheidung): `redo.py S0037 S0055`
stellt Streifen wieder in die Warteschlange; alte angenommene Fassungen
bleiben Trainingsmaterial, sofern nicht ausdrücklich `--retire`
(Status `zurueckgezogen` — ASCII wie alle Statuswerte, Datei bleibt,
zählt nicht mehr). Ein Redo-Eintrag erlischt mit der nächsten
angenommenen Fassung. `--retire` greift nur an ANGENOMMENE Fassungen:
eine irrtümlich verworfene Zeile lässt sich nicht nachträglich annehmen,
der Streifen muss neu gedruckt und neu geschrieben werden.

Der **Bestandsbericht** (`report.py`) stellt Soll/Ist je Item:
**Erstbeleg-Quote** (Anteil Items mit ≥1 Beleg) und **Ausbau-Quote**
(Σ min(Ist, Soll)/Σ Soll), jeweils ungewichtet UND
übergangsraum-gewichtet — die gewichtete Zahl ist die ehrliche
Kopfzeile, weil der seltene-aber-echte Schwanz sie nur gemäß seiner
Textrelevanz drücken kann. Dazu die größten gewichteten Fehlstellen und
der **Druckvorschlag**: dieselbe Warteschlange, die `sheet.py --next`
druckt — Redo zuerst, dann nie Belegtes in Planreihenfolge, dann
Wiederholungs-Kandidaten **nach gewichtetem Soll-Gewinn einer weiteren
Fassung** (Owner-Wunsch: sichtbar, welche Streifen wegen häufiger
Wörter öfter geschrieben werden sollten). Zweistufiges Soll je Item: die
Erstbeleg-Stufe (≥1 Beleg — sie misst die Erstbeleg-Quote und treibt
Phase A) und das Aufbauziel `clamp(3 + 17·√(w/wmax), 3, 20)`
(`coverage.target_for_weight`, Untergrenze 3 — es misst die
Ausbau-Quote) — Spiegel von M1 („Kern ≥10, Rest ≥3”) und der
Vorkommensschranke (`LAUFFORM_MIN_OCCURRENCES = 3`). Quer dazu steht die
**Mindestbelegung** je GLYPHE (Phase A2, §4): kein Buchstabe, keine
Ziffer, kein Zeichen darf mit weniger als drei geplanten Belegen
dastehen, egal wie selten das Item im Text ist —
`tools.eigenhand.progression` schließt jeden Lauf mit der Zeile, ob sie
erfüllt ist, und nennt sonst die betroffenen Glyphen.

Rauchtest der ganzen Schleife (synthetisch beschriebener Bogen,
perspektivisch verzerrt + 180° gedreht): nach 6 angenommenen Fassungen
lag die gewichtete Erstbeleg-Quote bei 67,8 % — die gewünschte
Abdeckungsgeschwindigkeit der Phase A.

### 7.1 Zweite Persistenz: die Buchführung in der DB

**Owner-Entscheidung 2026-08-23:** „der weg über die db ist doch gut, da
darf drin stehen welche streifen bereits wie oft vorhanden sind … damit
weisst du ja die wörter … und kann auch neue pdf vorlagen generieren zum
ausdrucken, den crop braucht man da ja erstmal garnicht.“ Damit
bekommt die Kartei eine zweite Persistenz — und der Admin-Bereich eine
Ansicht, die auf der deployten Seite echte Zahlen zeigt statt einer
leeren Seite.

Was in die geteilte DB geht (Migration `0024`, zwei Tabellen):

- `eigenhand_sheets` — je gedrucktem Bogen: Hand, Stil, Bogen-ID,
  Druckdatum, die Streifen-Zeilen und das **Layout** (der
  Geometrie-Vertrag). Gespeichert wird das Layout, nicht das PDF: die
  Bytes folgen aus der Geometrie, die Geometrie nicht aus den Bytes.
- `eigenhand_fassungen` — je beurteilter Zeile: Streifen, Fassung, Bogen,
  Zeilenindex, Verdikt, Grund, SHA256 der lokalen Datei. Zwei
  Unique-Constraints tragen die Regeln: eine Fassungs-ID je Streifen, ein
  Verdikt je gedruckter Zeile (dieselbe Idempotenz wie `apply.py`).

Was NICHT hineingeht: Scans, Crops, Streifenbilder. Der reservierte
Datensatz (§8) bleibt lokal; `png_sha256` benennt die Datei, ohne sie zu
enthalten. Aus Streifen-ID plus committetem Plan folgen die Wörter — für
die Statistik braucht es kein einziges Pixel.

**Eine Rechenschicht, zwei Persistenzen.** Der Nahtpunkt ist die
Kartei-FORM: `tools/eigenhand` liest sie als `kartei.json`, die API baut
denselben Dict aus den beiden Tabellen (`EigenhandRepository.kartei`).
Alles dahinter — Druck-Warteschlange, Layout, PDF, Bestand — liegt in
`core/eigenhand` und kann die beiden nicht unterscheiden. Deshalb sind
Terminal und Werkbank per Konstruktion einig über dieselbe Hand.

Auch das Soll ist seit dem **Autor-Entscheid vom 2026-08-25** auf beiden
Seiten dasselbe: die **Übergangsraum-Gewichte** liegen als EINE Zeile
in der geteilten DB (`eigenhand_uebergangsraum`, Migration `0026`) —
die ABGELEITETE Tabelle Item → Summengewicht mit Provenienz (Listen-
Prüfsummen, `en_weight`, Filterkonstanten, Prüfsumme des Pools), nie
die Korpus-Bytes, die gitignored bleiben (§4, quiz-wortbank.md §4).
Hochgeschoben wird sie mit `tools.eigenhand.universe --push`
(`PUT /eigenhand/uebergangsraum`): gespeichert wird das VOLLSTÄNDIGE
Soll-Universum, also Korpus-Items ∪ Pool-Items zu Gewicht 0 — genau die
Menge, über die `pool.soll_model` lokal rechnet —, damit der Server
ohne den Wortvorrat (der in `tools/` liegt, das die API nie importiert)
dieselben Ziele ableitet (`coverage.soll_from_weights`, die EINE
Ableitung für beide Seiten). Der Push ist über eine Inhalts-Prüfsumme
idempotent; ein anderer Bau ERSETZT die Zeile ganz — die einzige
eigenhand-Schreibung, die überschreibt, weil die Tabelle ein unteilbarer
Bau ist (jedes Ziel skaliert gegen ihr Maximum) und der alte Bau aus
Korpus + Pool reproduzierbar und im DB-Snapshot davor archiviert ist.
Damit zeigt die Werkbank Erstbeleg- und Ausbau-Quote wie das Terminal
und ordnet Wiederholungs-Kandidaten nach gewichtetem Soll-Gewinn —
Bestand UND Bogendruck lesen dieselbe Zeile. Ohne die Zeile (frische
DB) fehlt nur die Quoten-Tafel, und die Ansicht sagt es.

**Die Schleife mit Admin-Druck.** Werkbank → `Bögen erzeugen` (Auswahl
und Layout wie im Terminal; ein Stapel wird in EINEM Zug ausgewählt,
jeder Bogen als eigene Zeile verbucht und alle zusammen als ein
mehrseitiges PDF ausgegeben, §7) → PDF öffnen und drucken → schreiben → lokal
`tools.eigenhand.pull --sheet B0007` holt Layout und PDF auf die eigene
Platte → `ingest` → Siebung → `apply` → `tools.eigenhand.sync` schiebt
Bögen und Verdikte zurück. Wer im Terminal druckt, schiebt seine Bögen
mit demselben `sync` hoch: beide Seiten münzen ihre IDs aus derselben
Kartei-Sicht, und ein registrierter Bogen nimmt seine ID aus dem
Verkehr. Ein bereits registriertes Layout wird nie überschrieben — ein
abweichendes unter derselben ID ist ein Konflikt (409), weil ein Scan
dagegen registriert sein kann. „Abweichend" heißt: andere Geometrie,
verglichen über die KANONISCHE Form (`bogen.layout_digest`, Schlüssel
sortiert) des gespeicherten wie des hochgeschobenen Layouts — nicht über
die Reihenfolge der Schlüssel, die JSONB beim Zurückgeben ohnehin
umsortiert. Genau daran scheiterte der erste echte Durchlauf am
2026-08-26: `pull` holte das Server-Layout, `sync` hashte es in der
zurückgegebenen Reihenfolge, und der Server hielt denselben Bogen für
einen anderen.

**Wo die Schleife die Maschine wechselt, sagt es die Werkbank.** Seit dem
Admin-Redesign (Plan §5.1 Idee 11, §9.2) stehen die lokalen Schritte
nicht mehr als feste Hinweise unter den Panels, sondern als
**Übergabekarten** im Bestand: Titel, Grund, Befehl mit den echten Ids,
„Danach hier" und Reihenfolge — und nur so lange, wie der Schritt offen
ist. Fällig ist, was der SERVER sieht; ein Schnappschuss oder ein
eingelesenes Blatt hinterlässt in der DB keine Spur und kann darum nie
bestätigt werden. Entschieden wird das einmal in
`core/eigenhand/faellig.py` (Phase 1: Ausrüstung holen · Gewichte
hochschieben · ältester offener Bogen, die weiteren namentlich daneben ·
Bilder ohne `sync`), und weil die Zwischenablage nicht vom Tablet zum
Rechner reicht, druckt `tools.eigenhand.report --faellig` dieselbe Liste
dort — der einzige Modus dieses Werkzeugs, der die API liest. Ein
Kopierknopf reicht keinen Befehl weiter, der einen vorhandenen Bau
ersetzt: `universe --push` trägt den Schnappschuss im
Reihenfolge-Hinweis, und die Bahn-Karte kopiert den Trockenlauf, nicht
`--apply`.

**Was die Schnittstelle nachrechnet, statt es zu glauben** (Copilot-Review
zu PR #407, beides echte Lücken): Ein hochgeschobenes Layout muss DIESEN
Bogen benennen — Hand, Bogen-ID und Stil müssen zur Route passen, die
Zeilen zur Streifenliste —, denn aus ihm wird später das PDF gerendert und
gegen es ein Scan registriert; dieselbe Prüfung macht `apply.py` lokal,
bevor es eine Zeile in eine Hand einsortiert. Und der Layout-Hash wird
serverseitig gebildet, nicht übernommen: an ihm hängen Idempotenz und
Konflikt, ein selbstdeklarierter Wert könnte zwei verschiedene Layouts für
identisch erklären. Ebenso muss jedes Verdikt eine tatsächlich GEDRUCKTE
Zeile benennen (Bogen registriert, Zeilenindex vorhanden, Streifen der
dieser Zeile) — eine Fassung IST ein Beleg, sie macht einen Streifen
`belegt`; ein Verdikt auf einen nie gedruckten Bogen erfände
Trainingsdaten. `sync.py` hält darum die Verdikte eines Bogens zurück, den
es (mangels `layout.json`) nicht registrieren konnte.

### 7.2 Die Streifen selbst — Bilder in der DB

**Owner-Entscheidung 2026-08-24:** „ich glaube auch, dass ich die
Streifen gerne in der Datenbank hätte, damit der Admin-Bereich wie jetzt
bei Sütterlin auch den Crop anzeigen kann, ohne dass sie im Repository
landen.“ Das kehrt den engeren Satz aus §7.1 („was hochgeht, sind Zahlen
— nie ein Streifenbild“) für genau einen Weg um: die DB, nicht das Repo.
Migration `0025` bringt dafür drei Dinge.

- **`eigenhand_hands`** — das STEHENDE Setup einer Hand: Feder, Tinte,
  Papier, Aufnahmegerät. Diese drei sind photometrische Parameter einer
  ganzen Kampagne, keine Detailangabe eines Imports: wechseln sie
  mittendrin, zerfällt das Korpus in Kohorten, die man auf Breite und
  Schwärzung nicht mehr vergleichen kann. Einmal getippt
  (`tools.eigenhand.setup`), lokal zwischengespeichert (`setup.json`),
  von `ingest` als Vorgabe gelesen.
- **Sitzungsspalten auf `eigenhand_fassungen`** — die EFFEKTIVEN Werte je
  Zeile. Bewusst denormalisiert: eine Fassung muss aus sich heraus sagen,
  womit sie geschrieben wurde — ohne Join und ohne die stille Regel „NULL
  heißt wie die Hand“, die genau an dem Tag falsch wird, an dem die Hand
  wechselt. Der Bruch soll in den Daten sichtbar sein, nicht
  rekonstruiert werden müssen.
- **`eigenhand_strips`** — das Streifenbild. Eigene Tabelle, PNG-Spalte
  überall deferred (`defer(EigenhandStrip.png)`), damit kein
  Bestands-Query je ~350 KB pro Fassung mitschleppt — dasselbe Motiv wie
  beim deferred `templates.raw_path` im Render-Pfad.

Das Chart-Vorbild trägt hier nicht: `sources.chart_path` zeigt auf
committete Bytes auf der Platte, was für Loth 1866 (gemeinfrei) geht. Der
reservierte Eigenhand-Datensatz kann das nie sein, also müssen die Bytes
den anderen Weg nehmen — in die DB, admin-gesichert, `private, no-store`,
nie öffentlich. Das ist keine Aufweichung von §8: das REPO bleibt frei von
Streifen, und das Archiv bleibt der Master (§8.1).

**Wort-Crops brauchen keinen eigenen Speicher.** Die Streifenzeile merkt
sich, wo ihr Crop in Millimetern begann (`crop_origin_mm`), das Layout des
Bogens sagt, wo jede Wortkiste sitzt, und `width_px` über der Breite des
Schnittbands liefert den Maßstab. Damit schneidet `core/eigenhand/crop.py`
jedes Wort aus jeder Fassung heraus — dieselbe Überlegung, mit der der
Chart-Endpunkt Glyph-Crops aus einem Tafelbild bedient, nur in mm statt in
Tafelpixeln. Senkrecht bleibt der Crop auf voller Streifenhöhe: das
Interessante an einem Wort ist, wie weit es über die Mittellinie reicht
und unter die Grundlinie.

**Was die Schnittstelle auch hier nachrechnet:** Jedes gespeicherte Bild
muss zu einer Fassung gehören, die auf einer gedruckten Zeile beurteilt
wurde — dieselbe „keine Geisterzeilen“-Regel wie bei den Verdikten, einen
Schritt weiter, denn Pixel ohne Verdikt wären ein Bild, das im Bestand
nirgends vorkommt. Der SHA256 wird gegen die Bytes geprüft statt geglaubt
(er ist die Identität der Datei im Archiv), die deklarierten Maße gegen
das Bild (sie SIND der Maßstab des Crops), und wo die Fassung bereits
einen Hash trägt, müssen beide dieselbe Datei benennen. Dieselben Bytes
noch einmal sind ein No-op, andere Bytes unter derselben ID ein Konflikt —
überschrieben wird nie.

Hochgeschoben wird nur auf Verlangen: `sync --mit-streifen`. Die Bilder
sind der reservierte Datensatz, und der Master bleibt das Archiv.

**Vom Bestand zum Beleg (Autor-Wunsch 2026-08-26).** Die Ansicht führt in
beide Richtungen: eine **Wortsuche** (Teilwort, Groß/Klein egal) über die
gespeicherten Streifen, und die **Zeichen-Tafel selbst als Einstieg** — eine
belegte Zelle oder ein belegter Übergangs-Chip ist anklickbar und stellt
die Streifentafel auf genau dieses Item um. Dann zeigt sie statt Kacheln
eine **Galerie der geschriebenen Wörter**, die das Item tragen, jedes als
Wort-Crop (in 24er-Seiten nachgeladen). Dafür trägt das Listing
(`GET /eigenhand/strips/{hand}?wort=…&item=…`) je Wortkiste die
Abdeckungs-Items — dieselben `coverage.word_items`, die der Bestand zählt,
darum stimmen „belegt" in der Tafel und „hier zu sehen" in der Galerie
überein. `item` nimmt einen Join (`a>b`), eine positionierte Glyphe
(`a@medial`) oder den **nackten Glyph-Schlüssel** der Tafel-Zelle, der für
jede Position steht (`coverage.matches_item`; ein nackter Schlüssel trifft
nie einen Join — der hat seine eigene Zelle). Der Server filtert auf
Streifen-Ebene, welche Kisten treffen entscheidet die Ansicht, die alle
Items kennt. Die Crops sind **Wort-Crops**: das Zeichen sitzt darin, die
Zerlegung in einzelne Buchstaben ist Aufgabe des Tintenfolgers (§9), nicht
der Kartei. Jedes Bild nimmt eine gemeinsame Vergrößerung (¼ · ½ · 1:1 ·
2× je gespeichertem Pixel) und öffnet per Klick eine **Lupe** mit
stufenlosem Maßstab — dieselben Bytes, nur größer, kein zweiter Abruf.
Die Galerie zeigt naturgemäß nur, was hochgeschoben ist; die Tafel zählt
alle angenommenen Fassungen, und die Leermeldung nennt den Unterschied.

**Lineatur ausblenden** (Autor-Entscheid 2026-08-27, §6): jedes Bild der
Tafel und der Galerie kommt auf Wunsch als abgeleitete Ansicht ohne die
gedruckten Linien — `?lineatur=ohne` auf der Bildroute, in der Ansicht ein
Schalter, standardmäßig an, denn anschauen will man die Hand, nicht den
Druck. Gerechnet wird beim Abruf aus dem RGB-Streifen; ein Graustufen-
Streifen (die vor dem Entscheid eingelesenen, oder ein Graustufen-Scan)
bleibt, wie er ist. Gespeichert und archiviert ist immer das Rohbild.

### 7.3 Der Streifen-Befund — was eine Fassung über sich sagt

**Autor-Frage 2026-09-07:** „Ist es gut oder schlecht, wenn ich auch nicht
perfekte Buchstabenstreifen hochlade und wir mit unseren Tools eine
Sauberkeits-Analyse haben, und dann nach und nach Streifen durch sauberere
ersetzt werden?" — **Gut, mit definierter Schleife.** Ein nicht perfekter
Streifen ist kein Schaden: eine Hand, die nur ihre besten Zeilen abgibt,
liefert eine Hand, die es so nicht gibt, und der Bestand käme nie voran.
Was fehlt, ist nicht Strenge beim Hochladen, sondern **Sichtbarkeit
danach** — welche der geschriebenen Fassungen die schwächste ist und
woran es liegt. Genau das ist der Befund:

    schreiben ──▶ scannen ──▶ Befund ──▶ Haken ──▶ das Schwächste neu schreiben
                                 │                            │
                                 └── Rang je Streifen ────────┘

Drei Regeln tragen ihn, und sie sind im Modul (`core/eigenhand/befund.py`)
wörtlich wiederholt, damit sie nicht auseinanderlaufen:

1. **Nichts verwirft automatisch. Der Haken bleibt das Urteil.** Der Befund
   liefert einen **Vorschlag** (`sauber` · `brauchbar` · `neu schreiben`)
   und den EINEN Grund, der ihn dominiert — kein Code hier schreibt je
   einen `status`, und kein `status` wird je aus einer Zahl gelesen (§6,
   Autor-Entscheid 2026-08-26). Auch „ersetzt durch F0n" nimmt nichts weg:
   der Bestand zählt jede angenommene Fassung weiter als Beleg (§7 — die
   Ausbau-Quote lebt von Wiederholungen), und aus den Trainingsdaten nimmt
   eine Fassung nur der ausdrückliche `redo --retire`.
2. **Sauberkeit wird so beurteilt, wie das Auge sie beurteilt.** Nicht als
   Abstand zu einer Vorlage — die eigene Hand IST das Ziel —, sondern als
   Stetigkeit zwischen den Duktus-Landmarken (die eingefrorene
   #558-Arithmetik, jetzt `core/continuity.py`), als Frage, ob die
   Kringel offen sind, die die Schrift offen hält, und ob die Tinte EIN
   Zug ist, wo die Schrift verbindet.
3. **Duktus-Treue schlägt Glätte.** Was der Tintenfolger (Phase 5) zuerst
   braucht, ist die richtige Topologie. Ein glattes Wort mit zugelaufenem
   `e` ist schlechteres Trainingsmaterial als ein leicht wackliges mit
   offener Schleife — die Dominanzordnung der Gründe sagt das aus.

**Woran gemessen wird.** Ein Traced-Mittelstrich existiert noch nicht (der
Fit-Anschluss ist Phase 5, §9), also liest der Befund die **Tinte**: die
binarisierte Schrift EINER Wortkiste, ihre Mittellinie und die Löcher, die
die Tinte einschließt. Drei Schritte machen eine Richtung überhaupt lesbar
und stehen mit ihrer Begründung an den Konstanten: die Maske wird auf ein
Achtel der Strichbreite geglättet (die rohe Ausdünnung eines sauberen
Bogens ergab 111 Graphkanten und eine Feder von 4,1 px statt 6,9 — die
Härchen sitzen am Rand und ziehen den Median), die Sporen werden gekappt
und die Reste durch die frei gewordenen Knoten wieder zusammengesetzt, und
die Punkte werden **subpixelgenau auf der Graustufe nachzentriert**. Der
letzte Schritt ist der entscheidende und ist die Zwei-Kanal-Doktrin, die
sich auszahlt: auf Distanzfeld-Referenzen bei 300 dpi las die reine
Glättung einen sauberen Bogen mit 15° „Knick" (zwei Falschmeldungen) und
eine echte 53°-Ecke mit 9° — unter der Schwelle, der zuerst genannte
Defekt wäre also durchgerutscht. Mit Nachzentrierung: 2,9° / 3,5° / 0,6°
auf Bogen, Kreis und Gerade (keine Meldung) und 36° auf der Ecke (eine).

**Die sechs Felder.**

| Feld | Was gemessen wird | Grund, den es stellen kann |
|---|---|---|
| `nib` | Median-Halbbreite auf der Mittellinie, in x-Höhen; gegen die Tafelfeder (0,0968) UND gegen den eigenen Median der Hand | „Feder zu dünn" · „Feder zu dick" |
| `unstetigkeit` | Knick (max, Anzahl), Wackler, Bogen, Krümmungsverlust — die #558-Definitionen je Schreibzug | „Knick im Übergang" · „wackelig" |
| `kringel` | die eingeschlossenen Löcher gegen die Kringel-Erwartung je Buchstabe (#556): `offen` zugelaufen ist ein Verlust, `wechselnd` ist Variation, `punkt` nie | „Kringel zu" |
| `duktus` | Körper-Züge der Tinte gegen die Zahl, in die die Schrift das Wort verbindet, plus fehlende/zusätzliche Kringel | „Strichfolge weicht ab" |
| `deckung` | Tinte im Band, über und unter der Lineatur, mittlere Schwärzung (die `blass`-Achse des Imports) | „läuft aus der Zeile" · „zu blass" |
| `lesbarkeit` | die §5-FÖRMIGE Zusammenfassung `100 · G^0,5 · N` — das Tor muss passen, dann ordnet die Natürlichkeit | (ordnet nur, stellt keinen Grund) |

Zwei Abweichungen stehen ausdrücklich da, statt versteckt zu sein.
**Erstens** misst `qualitaetsmetrik.md` §5 einen RENDER gegen Tinte; hier
gibt es keinen Render, also misst der Befund die Tinte gegen die Lineatur
und gegen sich selbst — dieselbe ROLLE (Tor, dann Natürlichkeit), andere
Bezugsgröße. **Zweitens** fehlen Kreuzungen und Retrace-Zonen im
`duktus`-Feld, und das ist kein Versehen: ein Retrace hinterlässt EINEN
Strich Tinte, ein Bild kann ihn nicht zeigen, und eine Kreuzungszahl aus
einem Scan-Skelett ist von Ausdünnungs-Artefakten beherrscht. Beides wird
messbar, sobald der Tintenfolger einen Streifen nachfährt (Phase 5) — das
ist der Rettungsweg des Feldes, nicht eine übertünchte Lücke.
Die Kringel-Erwartung stammt zudem von der **1922er Tafel**, nicht von
dieser Hand (gleiche Schrift, anderer Schreiber); sie wird nur bei
passendem Stil angelegt und reist immer mit ihrer Quelle
(`kringel.quelle`), damit eine fremde Erwartung nie unbeschriftet auftritt.

**Schwellen, vorregistriert.** Alle aus der physischen Skala oder aus
bereits kalibrierten Konstanten des Repos, keine an den Streifen des
Autors angepasst — als sie geschrieben wurden, gab es keine: Knick
**11,537°** (arcsin 0,2, eingefroren aus #558: ein Zehntel der
Strichbreite über ein Lesefenster), ab 3 Ereignissen oder dem doppelten
Winkel schwer; Wackler ab einem halben Knick auffällig, ab einem ganzen
schwer; Krümmungsverlust ab einer halben Strichbreite auffällig, ab einer
ganzen schwer; Feder ab 20 % Abweichung vom eigenen Median auffällig
(die Hälfte der kleinsten Stufe, die die Federleiter erzeugt: 0,5 → 0,7 mm
sind +40 %), ab 40 % schwer; ein zugelaufener `offen`-Kringel auffällig,
zwei schwer; Tinte außerhalb des Bandes ab 15 % / 30 %; `blass` bei
mittlerer Schwärzung 0,45 — genau der Schwellwert, an dem der Import
seine QC-Flagge setzt, und er landet in der Zusammenfassung exakt auf dem
Faktor 1/e.

**Erklärtes Update 2026-09-18 — eine Kalibrierung je Hand** (Autor-Entscheid
Q10 b in [`admin-redesign.md`](admin-redesign.md) §12.2). Der Satz „keine an
den Streifen des Autors angepasst" gilt für die Befund-Schwellen dieses
Abschnitts unverändert. Für die geplante **Tintentreue** — die Ampel „folgt
der Pfad der Tinte?" je Wortkasten (admin-redesign.md §6.3) — gilt er nicht
mehr absolut: ihre Schwellen starten mit den Platten- und dev-19-Werten
unter dem Etikett „vorläufig" und werden dann in EINEM vorregistrierten
Verfahren an dieser Hand kalibriert — 30 Kästen blind beurteilt nach dem
humanbench-Muster ([`../reference/menschliche-bewertung.md`](../reference/menschliche-bewertung.md)),
die Schwellen einmal justiert, datiert eingefroren, mit §14-Eintrag im
Messjournal vor der ersten Zahl; Konstanten je Hand mit Datum, für jede
weitere Hand neu vorzuregistrieren. Der Grund: die Startwerte sind an der
Platte bei 30–35 px x-Höhe kalibriert, die Streifen liegen bei 300 dpi —
uneingestellt wäre die Nachfahr-Liste leer oder endlos. Was bleibt, wie es
ist: nie ein Regler in der Oberfläche, Schwellen sind Mess-Provenienz; und
die Kalibriermenge zählt Fassungen, nicht Wochen, weil der Schreibtakt
schwankt.

**Gemessen wird gespeichert, beurteilt wird abgeleitet.** In der
`meta.json`, in der Kartei und in der DB (`eigenhand_fassungen.befund`,
Migration `0029`) liegen NUR die Zahlen. Vorschlag, Grund, Güte und der
**Rang** einer Fassung unter den Fassungen ihres Streifens entstehen beim
Lesen (`befund`, `befunde_of_strip`, `befund_index`) — dieselbe Doktrin wie
bei `kartei.strip_state`: ein Rang ändert sich in dem Moment, in dem eine
bessere Fassung ankommt, ein gespeicherter wäre ab da falsch. Und die
Feder, gegen die „zu dünn" gilt, ist der Median DIESER Hand über alle
gemessenen Fassungen — eine Zahl, die eine einzelne Zeile über sich nicht
wissen kann.

**Wo er auftaucht.** `apply` misst beim Ablegen (dort sind die Pixel) und
schreibt ihn in `meta.json` und Kartei; `sync` schiebt ihn mit der Fassung
hoch; `report` druckt ihn je Fassung samt Rang und schließt mit der
Liste „neu schreiben, schwächste zuerst" (`--befund` zeigt nur diese);
die Werkbank zeigt je Fassung die Chips (Vorschlag · Grund · Rang ·
„ersetzt durch F0n") und sortiert auf Wunsch nach ihnen. Eine Fassung ohne
Messung sagt „kein Befund" — eine fehlende Messung ist keine schlechte
Fassung und darf nicht wie eine aussehen.

**Keine Bench-Zahl liest daraus** (Prüfstein 2, §12): der Befund ordnet die
Fassungen EINER Hand gegeneinander und sagt, welche neu zu schreiben ist.
Die beiden Skript-Metriken (`core/quality.py`, `core/quality_suetterlin.py`)
sind unberührt.

### 7.4 Die Fleckenmaske — Druckerpunkte als Daten entfernt

**Autor-Meldung 2026-09-07:** „Mein Laserdrucker macht leider im rechten
Bereich unkontrolliert schwarze Punkte, Reinigen hilft nichts … vielleicht
erkennst du sie und löscht sie raus, oder es gibt dann beim Einlesen
vielleicht direkt im Admin-Bereich, dass ich mit einem kleinen runden
Pinsel die Punkte löschen kann." Beide Hälften — Erkennung UND Radierer —
sind hier EIN Mechanismus.

Zwei Stellen tun weh. Ein Punkt im Schnittband einer Zeile landet IM
abgelegten Streifen als fremde Tinte: er zählt im Befund als Körperlauf,
zieht die Federbreite und kostet der Fassung einen Rang, den sie nie
verloren hat. Und ein Punkt im Verdikt-Kästchen kann einen **Haken
vortäuschen** — drei Punkte kamen vor dieser Runde über die 4 % Fläche,
die `read_pen_mark` als Haken liest, und ein Druckerfehler hätte damit eine
Zeile abgelegt, die der Autor nie angenommen hat.

**Was gespeichert wird, ist eine MASKE, nie ein verändertes Bild.** Das ist
die Zwei-Kanal-Doktrin (Autor 2026-08-27), an der schon
`crop.without_rulings` hängt: abgelegt ist, was aufgenommen wurde, und jede
Reinigung ist eine abgeleitete Ansicht beim Abruf. Der Streifen ist der
primäre Beleg des reservierten Datensatzes — ein hineingerechnetes Papier
wäre unumkehrbar und nie mehr prüfbar. Die Maske ist deshalb eine Liste von
**Kreisen in den Millimetern des Streifen-Crops**
(`[{x_mm, y_mm, r_mm, quelle}]`, `core/eigenhand/flecken.py`), und
`crop.without_flecken` füllt sie beim Abruf mit der LOKALEN Papierfarbe —
gelesen aus einem Ring um den Kreis, nicht mit Weiß, denn ein Scan-Papier
ist weder weiß noch gleichmäßig und eine weiße Scheibe darauf liest sich
als Loch. Maske löschen heißt: Rohbild zurück, Byte für Byte.

Millimeter des Crops, nicht der Seite: derselbe Zahlensatz platziert den
Kreis im abgelegten PNG, in der DB-Kopie und in der Werkbank, ohne dass
irgendwo ein Seitenursprung mitgeführt werden muss.

**Die automatische Hälfte ist bewusst schüchtern.** Ein übersehener Punkt
kostet einen Pinselklick, ein wegradierter i-Punkt zerstört Grundwahrheit.
Also fasst der Detektor nur an, was ALLE Regeln passiert (die Konstanten
stehen im Modul, mit ihrer Begründung daneben):

| Regel | Konstante | Warum |
|---|---|---|
| klein genug | `SPECK_MAX_EXTENT_MM` 1,2 · `SPECK_MAX_AREA_MM2` 0,6 | kalibriert am ersten echten Bogen (B0001, 2026-09-07, 600 dpi): die Tonerpartikel messen 0,25–1,0 mm und 0,02–0,41 mm², die i-Punkte und u-Bögen der Hand mit M-Feder 1,0–2,5 mm² — die Grenze liegt dazwischen, und ein Schmierer darüber (1,8 mm²) bleibt dem Pinsel, weil eine Grenze, die ihn fängt, schon in der Klasse der i-Punkte läge |
| berührt keine Schrift | `WRITING_MIN_AREA_MM2` 1,0 | ein `e` bei 6 mm x-Höhe zieht ~6 mm² Tinte; die Untergrenze liegt am kleinsten abgesetzten Tintenteil der Hand — die i-Punkte der M-Feder messen auf B0001 1,0–1,4 mm² und fallen damit auf die Schrift-Seite der Regel (ein leichterer Punkt darunter bleibt an Abstand und Position hängen); ein Fleck AN einem Buchstaben ist mit ihm EINE Komponente und wird nie geteilt |
| steht frei | `SPECK_CLEARANCE_MM` 2,5 | Komma, Punkt, i-Punkt und eigene Kleckse leben innerhalb dieses Radius |
| ist kein Punkt über einem Buchstaben | `DOT_X_SLACK_MM` 0,8 · `DOT_MAX_RISE_MM` 5,0 | geometrisch statt metrisch, damit auch eine Hand mit hoch gesetzten i-Punkten sicher ist |
| liegt im Schreibfenster | `writing_window` | Streifen-ID im oberen Pad und Klartext-Label unten sind Druck, nicht Tinte des Schreibers — Druck wird nie übermalt |

Das Verdikt-Kästchen liest `flecken.read_mark`: isolierte punktgroße
Komponenten fallen aus der Zählung, und was übrig bleibt, muss zusätzlich
`MARK_MIN_STROKE_MM` weit reichen. **Ein Haken ist ein Strich, ein Fleck
ist ein Punkt** — keine Ansammlung von Punkten wird zum Haken.

**Wo sie auftaucht.** `ingest` misst sie auf dem Streifen-Rechteck und legt
sie in die Zeile der `payload.json`, mit QC-Flag `flecken:<n>` (Warnung wie
`leer`/`blass`, nie ein Urteil); die Siebung-Seite zeichnet die Kreise über
den Crop; `apply` schreibt sie in `meta.json` und Kartei und **misst den
Befund auf der maskierten Ebene**; `sync` schiebt sie hoch; die Werkbank
zeigt sie als Chip und lässt sie mit dem runden Pinsel bearbeiten
(`PATCH /eigenhand/strips/{hand}/{strip}/{fassung}/flecken`, Vollersatz der
Liste, 422 bei einem Kreis außerhalb seines Streifens). Die Bildroute
liefert **standardmäßig ohne Flecken**; `?flecken=mit` zeigt die abgelegten
Bytes, in der Ansicht der Schalter „roh".

**Der Befund wird neu gemessen, wo die Pixel liegen.** Eine Handkorrektur
ändert die Tinte, die der Befund liest — ein nachgetragener Fleck nimmt
einen Körperlauf weg, ein zurückgenommener Kreis bringt einen hinein —,
und die Werkbank ordnet die Fassungen genau nach dieser Messung. Ein
gespeicherter Befund wäre also in dem Moment falsch, in dem der Pinsel
benutzt wird. Darum misst die Masken-Route ihn neu, sobald der Streifen
als Bild vorliegt: dieselbe Messung wie in `apply`, durch denselben
Eingang (`befund.measure_plane`) auf derselben Ebene
(`crop.working_plane`), damit die Zahl nicht davon abhängt, wer sie
gelesen hat. Eine Messung, die nicht gelingt, kostet das Feld und nie den
Schreibvorgang — gespeichert werden wollte die Maske.

**Eine Richtung, und nur eine.** Gefunden wird lokal, radiert wird oben —
also ist der SERVER der Master, sobald eine Maske existiert. `sync` füllt
eine Zeile, die keine hat (`flecken_filled` im Ergebnis), und überschreibt
nie eine vorhandene. Die beiden leeren Zustände sind dabei **nicht
dasselbe**: NULL heißt „noch niemand hat hingesehen" und darf gefüllt
werden, `[]` heißt „hingesehen, nichts zu tilgen" und ist bereits eine
Lesung — genau der Stand, den `pull --flecken` schreibt, wenn der Autor
jeden Kreis wieder entfernt hat. Wer `[]` zu NULL einebnete, machte die
geleerte Maske wieder überschreibbar. Die Maske trägt darum auch ihr
Format (`FLECKEN_FORMAT`) mit hoch, wie der Befund: ein neueres Werkzeug
gegen eine ältere API bekommt 409 statt einer stillen Umdeutung. Und
**geprüft wird auf beiden Schreibwegen gleich** — Pinsel wie Push gehen
durch `check_circles` gegen das gedruckte Schnittband der Zeile, sonst
käme eine kaputte lokale Liste durch die andere Tür herein.

Zurück nach unten kommt die Maske mit `tools.eigenhand.pull --flecken`,
das Kartei und `meta.json` nachzieht. Für das Archiv ist die **Kartei**
der Träger: `snapshot.py` legt `kartei.json` bei jedem Lauf vollständig
neu ab, während ein bereits archiviertes Fassungs-Verzeichnis nie wieder
beschrieben wird (§8) — die `meta.json` im Archiv hält also den Stand beim
Ablegen, und die Wiederherstellung (`sync --from`, die die Kartei liest)
trägt die hand-korrigierte Maske.

**Verworfen:** die Punkte beim Einlesen aus dem Crop herausrechnen. Das
wäre eine unumkehrbare Änderung am primären Beleg und würde die
Zwei-Kanal-Doktrin genau dort brechen, wo sie am meisten wert ist. Ebenso
verworfen: den Detektor scharf stellen und den Pinsel sparen — die Fälle,
die er sicher NICHT trennen kann (Komma, i-Punkt, eigener Klecks), sind
genau die, in denen ein Fehler nicht auffällt und nicht rückgängig zu
machen wäre.

### 7.5 Der Streifen-Pfad — die gefolgte Federbahn als Daten

**Autor-Wunsch 2026-09-12:** „bitte auch im admin integrieren das ich bei
den handstreifen und den wörtern generell den pfad auch sehen kann."

Zwei sehr ungleiche Hälften. Bei den **Wörtern** liegt der Pfad längst da
(`word_instances.strokes`, eine Bahn je Federabsatz) — gezeichnet wurde er
nur flach und einfarbig, also sagte das Bild, WO die Tinte ist, und nie, in
welcher REIHENFOLGE die Feder sie gelegt hat. Bei den **Streifen** gab es
gar nichts: eine Fassung trug ein Bild, ein Verdikt, einen Befund und eine
Fleckenmaske, aber keinen Duktus.

**Gerechnet wird außerhalb, gezeigt wird drinnen.** Der Server kann einen
Pfad nie selbst folgen — das API-Abbild liefert `tools/` nicht aus, und der
Tintenfolger lebt dort. Also folgt `tools.eigenhand.pfad` der Tinte lokal
(über `tools.pairlab.tintenpfad`) und schiebt das Ergebnis durch den
admin-gesicherten Schreibweg; der Admin ZEIGT nur gespeicherte Pfade. Das
ist dieselbe Richtung wie beim Übergangsraum: eine Ableitung wird oben
abgelegt, nicht oben erzeugt.

**Wo er hängt.** Auf dem STREIFEN (`eigenhand_strips.pfade`, Migration
`0031`), nicht auf der Fassung. Befund und Fleckenmaske hängen an der
Fassung, weil beide entstehen können, bevor die Pixel oben sind; ein Pfad
ist das Gegenteil — er lässt sich nur folgen, wo die Tinte liegt. Die Spalte
ist **verzögert wie das PNG** (`_STRIP_META_ONLY`): eine Bestandsabfrage
darf nie jeden Pfad jeder Fassung mitschleppen, und genau das ist der
wahrscheinlichste stille Fehler an dieser Stelle.

**Nicht `word_instances`.** Deren Identität ist `(source_id, kind,
specimen_id)` — ein Streifen-Pfad könnte dort also nur die `traced`-Zeile
der Ernte VERDRÄNGEN, und die Zeilen sind in `word_instances.json`
eingefroren, das `tools/tracebench/reference.py` als Referenzsatz festhält.
Er zöge außerdem reserviertes Eigenhand-Material in die Bench-Sätze, gegen
§12.2, und bräuchte eine `sources`-Zeile mit repo-relativem `chart_path` —
genau die offene Frage, die §9 parkt. Der Streifen-Pfad öffnet Phase 5
deshalb **nicht**; er ist eine Ansicht auf den eigenen Bestand.

**Der Rahmen.** Die `strokes` stehen in den Einheiten des Wortes
(Grundlinie 0, Mittelband 1, x ab dem Wortursprung) — derselbe Vertrag wie
`word_instances.strokes`, und nur deshalb zeichnet EIN Overlay beide
Flächen. Die `registration_px` bildet sie in die Pixel des STREIFENS ab,
nicht in die des Wort-Crops: der Streifen ist das Bild, das immer existiert,
und der Rahmen eines Crops folgt daraus durch Abzug seines Kastens
(`boxes[].rect_px`, seit dieser Runde in der Streifen-Liste). Andersherum
müsste die Polsterung des Crops mit dem Pfad mitgeführt werden.

**Saat, nicht Messung.** `core/eigenhand/pfad.py::frame_for_box` leitet
Kasten und Lineatur aus dem gespeicherten Bogen-Layout ab — das ist die
GEDRUCKTE Linie, also wo geschrieben werden SOLLTE, nicht wo die Hand
geschrieben HAT. Als Saat für den Folger ist das richtig, als Messung wäre
es falsch; gespeichert wird darum die Registrierung, die der Fit selbst
ausrechnet, und die Werkbank schreibt „Saat: Tafel-Duktus" daneben. Denn
auch Reihenfolge und Richtung kommen aus dem Duktus der Grundvorlage und
nicht aus dieser Hand — legitim (der Tintenpfad nimmt die Saat nur als
Vorschlag, die Bahn liegt auf der Tinte), aber es muss dastehen, sonst liest
sich der Pfad wie eine Behauptung über den Schreiber.

**Die Saat kommt LIVE.** Die Vorlagen liest der Folger über die Admin-API
derselben Quelle und nicht aus den eingefrorenen Wort-Fixtures: ein
Bench-Wort wird gegen die eingefrorene Referenz GEMESSEN und muss deshalb
aus demselben eingefrorenen Stand komponieren, ein Streifen wird nie gegen
sie gemessen — er erbte bis dahin nur die Bench-Auswahl von 34 Glyphen und
fiel an einem `y` aus, das diese Hand längst trägt (13.09.); aus der
Fixture-Wurzel kommen weiterhin die Stil-Konstanten des Manifests
(`style_ratio`, `width_resolver`, `constant_nib_units`), und die Bench-Pfade
lesen die Wurzel unverändert weiter. Eine Ligatur ohne eigene Vorlage
zerfällt dabei in ihre Buchstaben wie überall sonst im Stapel — `ch` ist
nirgends autoriert, weil die Kombination nur dort ein Bibliothekseintrag
ist, wo sie wirklich anders aussieht (`St`), und ohne den Zerfall wies der
Folger das eigene Wort `Kurrentschrift` als „unautoriert" ab.

**Was geprüft wird**, bevor etwas abgelegt wird (`check_paths`, 422): ein
Pfad je Kasten und kein Kasten doppelt, ein Kasten, den die gedruckte Zeile
wirklich hat, ein Wort, das mit dem gedruckten Kasten UND dem eingefrorenen
Plan übereinstimmt, Züge in Template-Einheiten, eine x-Höhe, die die
gedruckte Lineatur hergeben kann, und eine Registrierung, die auf DIESEM
Streifen liegt. Das `format` gehört nicht zum Eintrag, sondern zum
gesendeten Dokument, und wird eine Ebene höher geprüft (`write_pfade`, 409).
Seit dem 2026-09-20 trägt die ZEILE es zusätzlich selbst
(`eigenhand_strips.pfade_format`, Migration `0032`, NOT NULL, Bestand = 1),
und der Read antwortet damit statt mit der Konstante: `PFAD_FORMAT` ist eine
bewegliche Zahl, also läse sich mit ihrem Sprung auf 2 jede unter 1 gefolgte
Bahn als 2, und Format 1 und 2 könnten nie nebeneinander liegen. Eine Spalte
statt eines Umschlags in der JSON-Zelle — so bleibt die verzögerte Zelle
unangetastet und jeder heutige Leser unverändert — und anders als `pfade`
selbst ist sie NICHT verzögert: sie ist eine kleine Zahl, und „welche
Fassungen stehen noch auf dem alten Format" ist eine Listenfrage (das
Prädikat dazu ist `pfade_format < PFAD_FORMAT AND pfade IS NOT NULL` — die
Spalte ist überall NOT NULL, eine ungefolgte Fassung trägt also auch eine 1
und ist keine Altformat-Arbeit).

**Format 2 ist seit dem 2026-09-20 in Gebrauch** (dieser Abschnitt sagte bis
dahin „geschrieben wird weiterhin nur Format 1"). Der Wechsel lief als
LOCKSTEP über zwei Releases, damit Werkzeug und API nie in derselben Minute
landen müssen: zuerst liest und akzeptiert die API 1 UND 2
(`SUPPORTED_FORMATS`), während `PFAD_FORMAT` — die Zahl, die GESCHRIEBEN
wird — noch 1 blieb; im zweiten Release steht `PFAD_FORMAT` auf 2. Der 409
fällt nur noch auf eine Zahl, die dieses Abbild nicht kennt. Was Format 2
wirklich trägt, sind **drei** Schema-Änderungen — die zwei zusätzlichen
Sensoren gehören NICHT dazu, denn `meta` ist ein freier, nie geprüfter Dict
und zwei Zahlen darin sind additiv:

1. **Der Skip-Eintrag** (Autor-Entscheid C vom 2026-09-20): ein Eintrag
   DERSELBEN Liste mit `status: "skipped"`, einem `grund` aus geschlossenem
   Vokabular (`not_selected` · `no_geometry` · `unauthored` · `gave_up` ·
   `other`), optionalem `detail`, ohne Züge, Registrierung und x-Höhe
   optional. Vorher sahen vier ganz verschiedene Lagen in der DB gleich aus:
   kein Eintrag. Eine Liste statt zweier, weil ein Kasten genau einen Zustand
   hat.
2. **Die Span-Herkunft:** `letter_spans` zieht aus dem freien `meta` in ein
   GEPRÜFTES Feld, jede Spanne mit `herkunft` (`auto` oder `authored`), und die
   Indizes werden gegen den Zug gehalten, in den sie zeigen — eine
   entkoppelte Spanne ist in jeder einzelnen Zahl wohlgeformt, also nennt die
   Abweisung Spanne UND Zug.
3. **Der Feld-Schutz:** `displaced_authored` vergleicht nicht mehr nur
   `verfahren` und `box_index`, sondern je FELD. Ein Push, der das
   `verfahren` behält und die von Hand korrigierten Grenzen still fallen
   lässt, wird damit benannt abgewiesen — und umgekehrt ist ein
   grenzkorrigierter Kasten nicht mehr gegen ein gewöhnliches Neu-Folgen
   gesperrt: die Grenzen müssen bloß mitkommen, was `tools.eigenhand.pfad`
   von sich aus tut.

Das deklarierte Format wird in BEIDE Richtungen als Inhaltsregel
durchgesetzt: ein Format-2-Feld unter Format 1 wird abgewiesen, und ebenso
eine Kopie von `letter_spans` im freien `meta` unter Format 2. `format` ist
auf dem Schreibweg seit demselben Tag PFLICHT — solange nur ein Format
zugelassen war, konnte ein formatloser Push nicht lügen; sobald zwei
zugelassen sind, beanspruchte er die neuere Zahl und die Zeile bekäme sie
aufgestempelt.
Der vorletzte Punkt trägt den letzten: der Schlupf der Registrierung misst
sich in x-Höhen des Pfades, also kaufte sich eine aufgeblasene `xh_px` jede
Toleranz, die sie wollte — deshalb hängt die x-Höhe an der gedruckten Zeile
(halbe bis doppelte Soll-x-Höhe; ohne Lineatur ersatzweise an der
Streifenhöhe). Denn die Registrierung ist der teuerste Fehler, den es hier
gibt: eine aus einem anderen Bild ist in sich vollkommen wohlgeformt und
zöge eine plausible Bahn über die falsche Tinte — still, und für immer.

**Die Konfiguration fährt mit.** Gefolgt wird mit den Armen, die die
Kampagne für die Umkehr-Ecken festgezurrt hat (Messjournal §14, Runden
10.–11. September): `tip_read` · `rail=tentfit` · `edt_upsample=4` ·
`ink_bridge_xh=1.0` · `hairpin_tip` · `ride_back` · `tip_grey_stop` ·
`self_jump`. Sie steht mit `verfahren` und `erzeugt_am` in der Zeile, damit
ein Pfad aus sich selbst sagt, was ihn erzeugt hat.

**`flecken_n` ist der Stolperdraht.** Ein Pfad, der vor einer
Pinselkorrektur gefolgt wurde, hat andere Tinte gelesen, als das Bild jetzt
zeigt. Die Zeile merkt sich deshalb, wie groß die Maske beim Folgen war; die
Werkbank zeigt „Maske geändert", statt eine veraltete Bahn kommentarlos über
korrigierte Pixel zu legen.

**Was der Admin zeigt.** Eine Ebene, zwei Flächen. In den Wörtern steht
„Bewegung" als dritter Ebenen-Knopf neben „Bahn" und „Engine" und bringt
die Bahn mit (die Bewegung schmückt sie ja); in der Eigenhand-Ansicht
schaltet „Bahn zeigen" die Bahn über Streifen und Wort-Crops. Beide Knöpfe
zeigen dieselbe Linie, deshalb heißt der zweite nach dem, was er hinzufügt
— seit dem Autor-Entscheid 2026-09-18 (Q8 b) trägt die Linie in jeder
deutschen Admin-Zeichenkette den einen Namen „Bahn", während
„Streifen-Pfad" der Glossar-Name des Felds bleibt. Gezeichnet wird in
beiden Fällen von `PathOverlay`: Farbverlauf in Schreibreihenfolge (erster
Zug grün, letzter blau), gefüllter Punkt am Ansatz, Pfeilspitze an jedem
Zugende, **gestrichelte Verbinder für die Absetzer** — das ist das Stück,
das eine einfarbige Linie vollständig verbirgt, weil ein Absetzer dort
aussieht wie eine Ecke. Dazu Datum und Wortzahl als Bildunterschrift; bei
den Wörtern liefert die `updated_at` der Zeile das Datum, das bisher gar
nicht auf der Leitung lag. Die HERKUNFT steht daneben als eigener Chip,
und nur auf dem Streifen darf sie den Folger nennen — „automatisch
(Tintenpfad)" oder „von Hand" —, weil die Pfadzeile ihr `verfahren` selbst
führt; auf der Platte bleibt es bei „automatisch", denn `word_instances`
notiert keinen Folger, und vor A45 geerntete Zeilen können von der Kette
stammen. Ein unbekanntes `verfahren` wird roh gezeigt statt umbenannt, und
der Chip entfällt allein dann, wenn die VERFAHREN einer Fassung
auseinandergehen: verschiedene Tage machen die Fassung gemischt, sagen
aber nichts darüber, WIE gefolgt wurde, und stehen darum in der
Bildunterschrift. Seit Phase 0 des Admin-Redesigns steht in der
Eigenhand-Ansicht unter der Bildunterschrift je Kasten der
**Rohzahlen-Chip** — Tinte ohne Bahn, Absetzer, Sprünge, Haken aus
`meta.tintenpfad`, farblos und mit dem Etikett „Zahl, kein Urteil", eine
einzelne fehlende Zahl als Strich und eine Bahn ohne Sensoren als „nicht
gemessen", nie als Null; die Tintentreue-Ampel kommt später an dieselbe
Stelle (§7.3).

**Geladen wird auf Abruf**, je Fassung, und nur für sichtbare Bilder —
dieselbe Politik wie bei den Pixeln, sonst feuerte eine Galerieseite mit 24
Kacheln 24 Pfadabfragen. Die Antwort ist `private, no-store` und
admin-gesichert wie das Bild: ein Pfad ist aus reservierten Pixeln
ABGELEITET und bleibt hinter derselben Tür.

**Ein NACHGEFAHRENER Pfad ist Wahrheit, keine Ableitung** (erklärtes Update
2026-09-18; Autor-Entscheid Q4 a mit Unterpunkt (i) in
[`admin-redesign.md`](admin-redesign.md) §12.1). Alles in diesem Abschnitt
beschreibt den GEFOLGTEN Pfad (`verfahren: tintenpfad`). Fährt der Autor
einen Kasten von Hand nach (`verfahren: authored` — **seit dem 2026-09-20
gibt es die Fläche dafür:** der Streifen-Editor der Phase 2, ein zweiter,
schlanker Editor neben dem Platten-Dialog, der über `PATCH
…/pfade/{box}` je Kasten speichert), gelten vier Sätze. Er ist **nicht ableitbar** — kein Werkzeug stellt eine
Stifthand wieder her — und wird darum **archiviert wie Bild, Verdikt und
Maske, aber auf dem umgekehrten Weg** (`pull --pfade → snapshot →
sync --from`, §8.1; gebaut 2026-09-20 als erster PR der Phase 2, VOR dem
ersten nachgefahrenen Kasten). Der Unterschied ist kein Detail: Scan,
Verdikt und Maske entstehen am Rechner des Autors und werden
hochgeschoben, das Archiv greift also einfach die Arbeitskopie ab. Eine
nachgefahrene Bahn entsteht im Browser und lebt ausschließlich in der
Datenbank — sie muss erst HERUNTERgeholt werden, ehe ein Archivlauf sie
überhaupt sehen kann. **Der Folger ersetzt ihn nie;**
überschrieben wird er nur mit einem ausdrücklichen Terminal-Flag, nie aus
der Oberfläche (`force` bleibt bei drei Flächen,
[`optimierungs-werkbank.md`](optimierungs-werkbank.md) §6). **Die Ernte
liest ihn vor `tintenpfad`** (Phase 5, §9). Und er bleibt in
`eigenhand_strips.pfade` — der Verwurf „in `word_instances` schreiben" unten
gilt unverändert. Dasselbe gilt für von Hand KORRIGIERTE Buchstabengrenzen
(Q15): das Werkzeug setzt die `letter_spans` automatisch, eine Korrektur des
Autors trägt ihre eigene Herkunft, wird vom Werkzeug nie ersetzt und wird
mitarchiviert.

**Und er ist Trainingsmenge.** Der Autor am 2026-09-18, wörtlich: „die hand
nachgefahrenen linien dienen auch als trainingsmenge um den folger
nachhaltig immer besser zu machen". Nachgefahrene Bahnen — und korrigierte
Buchstabengrenzen — sind also ZWEITENS das Material, an dem der Folger und
der Span-Zuordner besser werden: als lokaler, gitignorter Export unter
`tools/`, nie als Repo-Inhalt. Das ist Prüfstein 2 (§12), nicht seine
Ausnahme: die dev-19-Kopfzahl liest diese Menge NIE, und gemessen wird auf
ihr nur mit einer separat eingefrorenen, vorregistrierten Rückhaltemenge —
Eintrag im Messjournal §14 vor der ersten Zahl.

**Es sind ZWEI Rückhaltemengen, nicht eine** (Autor-Entscheid 2026-09-20,
gegen die Empfehlung des Phase-2-Plans und zugleich die Antwort auf FM3 der
[Freigabe-Maschine](freigabe-maschine.md)): eine für die Verbesserung des
Folgers, eine für die Freigabe-Prüfung einer Hand. Der Satz oben bleibt
sonst Wort für Wort gültig, nur „einer Rückhaltemenge" heißt jetzt
`holdout-follower` **und** `holdout-release`, disjunkt, der Rest ist
`practice`. **Gebaut ist der Export seit dem 2026-09-20**
(`tools/eigenhand/training_set.py`, Wurzel
`tools/eigenhand/training-sets/`, gitignored): er schneidet jeden Kasten
mit Handarbeit so heraus, wie der Folger ihn liest, filtert über den
Archiv-Read auf `angenommen` und ist ausdrücklich keine Bench-Wurzel — das
Manifest trägt darum nicht den Namen, nach dem die Lab-Lader suchen, und ein
Test pinnt die Trennung. Die ZIEHUNG ist ein eigener, einmaliger Akt mit
Schlüssel: gezogen wird über die STREIFEN des eingefrorenen Plans, also ohne
Netz und ohne eine einzige Bahn — am besten vor der ersten —, die
Zugehörigkeit ist eine reine Funktion aus Schlüssel, Hand und Streifen-ID,
ein später angehängter Streifen fällt darum dorthin, wo derselbe Schlüssel
ihn immer hingelegt hätte, und ein zweites Ziehen wird verweigert. Der Satz
wohnt in der `kartei.json` (Entscheid A — sie ist das Einzige, was jeder
Schnappschuss voll kopiert); die Vorregistrierung steht im Messjournal §14
„Trainingssatz `sep20`".

**Gebaut ist davon die Schutzregel** (Phase 0 des Admin-Redesigns,
2026-09-18; Q4 mit Unterpunkt (i)). Trägt ein gespeicherter Kasten
`verfahren: "authored"`, hat der Autor ihn selbst gezeichnet — eine
Folger-Bahn ist eine Ableitung und ersetzt ihn nie. Weil der Schreibweg eine
VOLLE Ersetzung ist, nimmt ein Push sie auf zwei Wegen weg (überschreiben
oder den Kasten weglassen); beide weist der Server als GANZES ab (409,
`core/eigenhand/pfad.py::displaced_authored` vor `check_paths`, also bevor
irgendetwas committet ist). Ganz und nicht je Kasten, anders als beim
Platten-Zwilling `put_word_instances`: diese Antwort hat keinen
`skipped`-Kanal, und ein stilles Überspringen ließe den Bedienenden
glauben, der Lauf sei als gefolgt abgelegt. `tools.eigenhand.pfad` mischt
von sich aus um solche Kästen herum und provoziert die Abweisung gar nicht
erst; der einzige Weg daran vorbei ist `?replace_authored=true`, gesetzt
vom Terminal-Flag `--replace-authored` — bewusst keine vierte
`force`-Fläche in der Werkbank, denn kein Browser-Code sendet den
Parameter. `authored` über `authored` geht durch: das ist der Autor, der
seine eigene Nachfahrung korrigiert, und genau das hält die spätere
Zeichenfläche in der Werkbank offen. **Den eigenen Schutz der korrigierten
Buchstabengrenzen aus Q15 gibt es seit dem 2026-09-20** (dieser Absatz
sagte bis dahin „bekommen einen Schutz, sobald PFAD_FORMAT 2 ihre Herkunft
trägt"): `displaced_authored` vergleicht je FELD, gelesen an derselben
Stelle (`is_authored`) — so geht ein gewöhnliches Neu-Folgen eines
grenzkorrigierten Kastens durch, solange die Grenzen mitkommen, und ein
Push, der sie still fallen lässt, wird namentlich abgewiesen. Auf dem
Kasten-Schreibweg gilt die Regel ausdrücklich NICHT: dort ist jeder
Eintrag serverseitig `authored`, und die Regel lässt eine Antwort von Hand
ohnehin für beide Felder durch — geschützt wird dieser Weg durch die
Bahn-Marke (`If-Match`) und den Stempel.

**Gebaut ist seit dem 2026-09-20 auch die Archiv-Hälfte von Q4** — die
Kette, ohne die kein nachgefahrener Kasten entstehen darf. Drei Glieder:

1. **`pull --pfade` zieht** die `authored`-Einträge einer Hand aus der DB
   in den lokalen Streifen-Speicher (ein Lesen je gespeicherter Fassung).
   Nur `authored`: ein GEFOLGTER Pfad ist eine Ableitung und würde als
   Archivfeld eine zweite Wahrheit neben die stellen, die ihn erzeugt.
2. **`snapshot` trägt sie mit** — ohne eine einzige Änderung am Archivlauf.
   Sie liegen als Satz in der zentralen `kartei.json`
   (**Autor-Entscheid A vom 2026-09-20**), und die Kartei wird bei jedem
   Lauf VOLL kopiert, während ein abgelegtes Fassungs-Verzeichnis eine
   unveränderliche Kopiereinheit ist, die der Lauf am relativen Pfad
   überspringt. Eine Datei, die man nachträglich dort hineinlegte, käme nie
   ins Archiv — und der Lauf meldete trotzdem Erfolg. Die Fleckenmaske geht
   denselben Weg aus demselben Grund; der Test
   `tests/test_eigenhand_sync.py::TestHandDrawnBahnChain` nagelt genau das
   an einer BEREITS archivierten Fassung fest.
3. **`sync --from` stellt sie wieder her**, und zwar nur dort: ein
   gewöhnlicher `sync` schiebt keine Bahn hoch, sonst stünde eine bewusst
   aufgegebene Zeichnung beim nächsten Lauf wieder da. Der Push mischt je
   Fassung um die Kästen herum, die der Server schon trägt (die Schreibung
   ist eine VOLLE Ersetzung), und der Lauf endet **laut**: er nennt, wie
   viele nachgefahrene Bahnen NICHT wiederhergestellt sind, und bricht
   dann ab. Ein stiller Teil-Restore ist der Fehler, gegen den diese Kette
   gebaut ist.

Das abgelegte Artefakt trägt **zwei** Versionen: `format`
(`PFAD_ARCHIVE_FORMAT`, die Form der Kartei-Zeile) und `pfad_format` (das
Streifen-Pfad-Format, unter dem die ZEILE geantwortet wurde —
`eigenhand_strips.pfade_format` seit `0032`, nicht die Konstante des
laufenden Abbilds, zwei Fassungen einer Hand dürfen also verschieden
sein) — die erste sagt, wie die
Datei zu LESEN ist, die zweite, was die Einträge darin bedeuten, und nur
mit der zweiten kann ein Restore sie korrekt deklarieren. Ein Satz in einer
unbekannten Form wird verweigert, nie als „keine Bahn" gelesen — unbekannt
heißt dabei NEUER, nie älter: eine archivierte Kartei wird nie umgeschrieben
(`snapshot.py` legt nur an), also gibt es keinen Ort, an dem ein alter Satz
nachgezogen werden könnte, und eine Verweigerung machte jeden früheren
Schnappschuss unlesbar.
`EigenhandArchiveOut` bleibt unverändert ohne Pfade: Master ist der
own-hand-Baum, nicht die Archiv-Antwort. Der DB-Snapshot führt die Lücke
seit demselben Tag ausdrücklich in seinen `known_gaps` und nennt dort, wo
der Master liegt.

**Und `--replace-authored` verweigert, solange der Kasten nicht archiviert
ist** (**Autor-Entscheid B vom 2026-09-20**). Es ist die einzige Tür, durch
die eine Zeichnung verschwinden kann; bis dahin warnte das Werkzeug nur.
Geprüft wird nicht „gibt es einen Satz", sondern „ist es DIESE Zeichnung":
eine vor der letzten Korrektur gezogene Kopie zählt nicht. Die Verweigerung
nennt den einen Befehl, der sie auflöst (`pull --pfade`) — ein zweites
„ich weiß, was ich tue"-Flag gibt es bewusst nicht.

**Wiederherstellung: der GEFOLGTE Pfad ist ableitbar** (Entscheidung der
Runde vom 2026-09-12; seit dem 2026-09-18 auf gefolgte Pfade begrenzt —
siehe die drei Absätze davor).
Weder `snapshot.py` noch `sync --from` tragen ihn, und die Prüfung aus §8.1
verlangt ihn nicht — Streifen, Layout und Werkzeug sind da, also lässt er
sich jederzeit neu folgen, und ein Archivfeld für eine reproduzierbare
Ableitung wäre genau die zweite Wahrheit, die das Archiv nicht haben will.
Was NICHT ableitbar ist, bleibt weiterhin dort: Bild, Verdikt, Maske — und
seit dem 2026-09-20 die nachgefahrene Bahn.

**Der Folger darf seine EINGABE anpassen, nie seinen Dekoder**
(**Autor-Entscheid vom 2026-09-24**, nach der Leiter §14
„Folger-Eingabe-Leiter `sep24`" in
[`../reference/messjournal.md`](../reference/messjournal.md)). Der Dekoder
des Streifen-Folgers bleibt der A45-Stand der Platte. Was er auf einem
Streifen BEKOMMT, darf sich ändern: Beschriftungszonen, Plattenmaßstab,
Saat-Registrierung (`core/eigenhand/follower_input.py`, Glossar
„Eingabestufen"). Dafür gelten drei Regeln:

- **Jede Stufe ist platten-neutral.** Sie lässt die dev-19-Folgerausgabe
  der Platte Byte für Byte stehen: per Konstruktion, am Commit bewiesen
  (19 von 19 Wörtern Folger-JSON gleich, 63 von 63 Fällen Array-gleich).
  Eine Stufe, die das nur über ein Tor erreicht, weil sie nie auf einem
  Plattenwort läuft, sagt das dazu und berichtet ihre Plattenwirkung
  trotzdem.
- **Die Beschriftungszonen sind seit diesem Tag die Vorgabe.**
  `--no-mask-labels` schaltet sie ab. Die Leiter hat sie nicht als Gewinn
  gebucht, eine Maske kann keine Tinte zum Decken hinzufügen. Sie nimmt
  fremde weg: die gedruckte Streifen-ID, die eine Bahn als ersten Zug
  gefahren war, und den Zug der Beschriftung an der Saat-Registrierung.
  Plattenmaßstab und Saat-Registrierung bleiben aus, bis eine
  vorregistrierte Runde sie trägt.
- **Ableitbar bleibt der gefolgte Pfad trotzdem.** Die gespeicherte Zeile
  nennt ihre Stufen (`konfiguration.input`), und eine Zeile ohne diesen
  Eintrag folgt `--no-mask-labels` Byte für Byte nach. Eine von Hand
  gezeichnete Bahn berührt keine Stufe.

**Nach dem Folger darf eine Regel den Weg ändern, wenn sie ihren Test besteht**
(**Autor-Entscheid vom 2027-01-02**, [`admin-redesign.md`](admin-redesign.md)
§4.8). Der Satz darüber bleibt für den Dekoder wörtlich stehen: Er
entscheidet Reihenfolge, Richtung und Absetzer, und daran ändert die Regel
nichts. Neu erlaubt ist eine Stufe DANACH, die die Linie an Spitzen und
Kreuzungen neu legt, weil die Mittelachse der Tinte dort nicht der Weg der
Feder ist: die **Spitzenregel** (`tools/pairlab/tip_rule.py`, Glossar). Auf der
Platte hat sie ihren Test am selben Tag bestanden, an fünf Wörtern, an denen sie
nicht entstanden ist (Messjournal §14, „Spitzenregel `jan02`, Ergebnis"). Auf
der eigenen Hand ist sie weder geprüft noch eingeschaltet. Die Bahn
vor der Regel bleibt neben der neuen gespeichert, sobald die Regel auf Streifen
läuft, und eine von Hand gezeichnete oder bestätigte Bahn fasst sie nie an.

**Verworfen:** den Pfad serverseitig rechnen (das Abbild hat den Folger
nicht, und `api`↛`tools` ist per Test festgehalten); ihn in
`word_instances` schreiben (eingefrorener Referenzsatz, siehe oben); ihn in
die Streifen-Liste einbetten (dann zahlt jede Bestandsabfrage für Bahnen,
die niemand sehen will).

## 8 Ablage und Archiv

`data/samples/own-hand/` ist komplett gitignored bis auf `SOURCE.md` +
`README.md` — eine **bewusste Abweichung** von datenablage.md §1/§4
(„eigene Hand committierbar“): der Scan-Strom ist unbegrenzt und die
eigene Hand gehört zum reservierten Datensatz (Open-Core,
quellen-und-rechte.md §5). Präzedenz ist der Selektiv-Commit von
`data/humanbench/` und die Korpora-Klasse 2. Die Begründung steht als
License-Rationale in der `SOURCE.md`; `DATA_PROVENANCE.md` führt die
Zeile.

Gesichert wird ins **private Archiv-Repository** — dieselbe Clone
außerhalb des Arbeitsbaums, die die DB-Snapshots hält
(`KURRENTSCHRIFT_ARCHIVE`): `snapshot.py` legt je Lauf ein neues
zeitgestempeltes Verzeichnis an (create-only, nie löschen/umbenennen),
kopiert `kartei.json` + Streifenplan voll und Fassungs-/Bogen-
Verzeichnisse **inkrementell** (Pfad- und SHA256-Abgleich — keine
Duplikate), verifiziert vorher jede Prüfsumme gegen die Kartei und
verweigert schrumpfende Läufe. Damit liegen DB-Snapshots (inkl. der
authored Wort-Traces) und Eigenhand-Streifen im SELBEN Reservat — der
gesamte gelernte Datensatz an einem Ort. Regel: **Snapshot nach jeder
Import-Sitzung** (bis dahin sind die Streifen die einzige Kopie) — und
**`pull --pfade` VOR dem Schnappschuss**, sobald in der Werkbank eine Bahn
nachgefahren wurde, denn bis dahin ist die geteilte DB deren einzige Kopie
(§7.5).

### 8.1 Wiederherstellung: Repo + Archiv genügen

**Owner-Vorgabe 2026-08-24:** „wenn die DB weg ist, muss man mit normalem
Repo plus Archiv-Repo die wichtigen Tabelleninhalte sowie die Streifen als
Bilder wieder voll herstellen können.“ Seit §7.2 liegen Streifenbilder in
der DB — also muss diese Zusage nachprüfbar sein und nicht bloß plausibel.

Die Arbeitsteilung dafür ist eindeutig:

- Das **Archiv ist der Master** — und zwar der Archiv-BAUM, nicht ein
  einzelner Schnappschuss. `own-hand/<hand>/<stempel>/` enthält
  `kartei.json` (Bögen, Fassungen, Verdikte, Sitzungen, die Fleckenmasken
  und — seit dem 2026-09-20 — die nachgefahrenen Bahnen), `setup.json`
  (das stehende Setup, `eigenhand_hands`), je Bogen `layout.json` (den
  Geometrie-Vertrag) und je Fassung `streifen.png` + `meta.json`.
  Zusammen ist das alles, was die vier `eigenhand_*`-Tabellen ausmachen.
  **Wichtig für jeden Leser:** `snapshot.py` legt INKREMENTELL ab — was
  in einem früheren Schnappschuss schon liegt, wird übersprungen. Nur der
  erste ist also vollständig; jeder spätere trägt eine komplette Kartei
  neben bloß seinem Zuwachs. Ein Wiederherstellungsweg, der ein
  Verzeichnis liest, bringt genau diesen Zuwachs zurück und meldet Erfolg
  (in der Review zu PR #410 gefunden). Deshalb liest `--from` die
  Schnappschüsse als EINEN geschichteten Baum, neuester zuerst.
- Das **Repo** liefert den Rest: Streifenplan, Geometrie, Migrationen,
  Werkzeuge.
- Der **DB-Snapshot** (`tools/dbsnapshot`) nimmt die Eigenhand-Tabellen
  ohne die PNG-Spalte mit und schreibt ein `strip_hashes`-Manifest. Er ist
  hier nicht die Quelle, sondern die PRÜFUNG: an ihm sieht man, ob DB und
  Archiv auseinandergelaufen sind, bevor der Tag kommt, an dem es zählt.

**Erklärtes Update 2026-09-18 — nachgefahrene Pfade gehören ins Archiv**
(Autor-Entscheid Q4 a, [`admin-redesign.md`](admin-redesign.md) §12.1; die
Regel steht in §7.5). Im Archiv liegt, was sich nicht ableiten lässt: Bild,
Verdikt, Maske. Seit diesem Entscheid zählt dazu auch jeder von Hand
nachgefahrene Streifen-Pfad (`verfahren: authored`) samt von Hand
korrigierten Buchstabengrenzen; der GEFOLGTE Pfad bleibt draußen, er ist
reproduzierbar. **Gebaut am 2026-09-20** als erster PR der Phase 2, VOR dem
ersten nachgefahrenen Kasten: die Kette `pull --pfade → snapshot →
sync --from` samt Formatversion des Artefakts (§7.5 beschreibt die drei
Glieder und die beiden Versionen), und die Prüfung dieses Abschnitts
verlangt seither auch einen authored-Pfad — `tests/
test_eigenhand_restore.py::TestHandDrawnBahn` fährt die ganze Kette gegen
die echte API, inklusive ihrer Abweisungen. Die Zusage „Repo + Archiv
genügen" gilt damit auch für nachgefahrene Bahnen.

Drei Sätze, die dabei bindend sind:

- **Der Restore ist die einzige Richtung.** Ein gewöhnlicher `sync` schiebt
  keine Bahn hoch; sonst stünde eine mit `--replace-authored` bewusst
  aufgegebene Zeichnung beim nächsten Lauf wieder da.
- **Er füllt nur Leeres.** Ein Kasten, für den der Server schon einen Pfad
  hat, bleibt unangetastet, auch wenn dieser ein anderer ist; gezählt und
  benannt wird er trotzdem. Das Archiv ist Herr über das Fehlende, nie über
  das Lebende — dieselbe Regel, nach der das stehende Setup nur gesetzt wird,
  wenn der Server keines hat. Sonst drehte jeder spätere Restore eine in der
  Werkbank korrigierte Zeichnung oder einen bewusst übergebenen Kasten still
  zurück. Die Kartei löscht nie, also lebt die alte Kopie dort weiter.
- **Er endet laut oder gar nicht.** Fehlt zu einer archivierten Bahn das
  Streifenbild oben (also ohne `--mit-streifen`), nennt der Lauf die Zahl
  der NICHT wiederhergestellten Bahnen und bricht ab — genau wie bei einem
  fehlenden Bogen-Layout. Gezählt wird, was die ANTWORT des Servers
  zurückgibt, nicht was der Lauf geschickt hat. Nichts kann eine Zeichnung
  neu folgen, also schließt sich diese Lücke nicht von selbst.
- **Der DB-Snapshot bleibt die Prüfung, nicht die Quelle.** Er trägt die
  Spalte `eigenhand_strips.pfade` nach wie vor nicht und sagt das seit dem
  2026-09-20 in seinen `known_gaps`, mitsamt dem Ort des Masters.

Das Rezept — dasselbe `sync`, nur mit anderer Quelle, damit der
Wiederherstellungsweg keine zweite, ungeprüfte Implementierung ist:

```bash
uv run alembic upgrade head                       # leere DB, aktuelles Schema
ADMIN_TOKEN=… uv run python -m tools.eigenhand.sync \
    --hand mn-suetterlin \
    --from $KURRENTSCHRIFT_ARCHIVE/own-hand/mn-suetterlin/<stempel> \
    --mit-streifen
```

Die fünfte Tabelle, `eigenhand_uebergangsraum` (§7.1), kommt nicht aus
dem Eigenhand-Archiv, sondern aus ihrer eigenen Quelle zurück: Korpora
holen, `tools.eigenhand.universe --push` — der DB-Snapshot trägt sie als
`eigenhand/uebergangsraum.json` nur als Prüfung mit.

`--from` nimmt IRGENDEINEN Schnappschuss der Hand: die Geschwister im
selben Archivverzeichnis kommen automatisch dazu (neuester gewinnt), damit
die Inkrementalität oben keine Lücke reißt. Die **Kartei** kommt dabei immer
aus dem neuesten Schnappschuss der Hand, gleich welcher genannt wurde, und
der Lauf sagt, aus welchem — jeder Schnappschuss trägt eine vollständige
Kartei, ein älterer also einen vollständigen FRÜHEREN Stand, und eine Bahn
wohnt seit Entscheid A nur noch dort. Gelesen werden Kartei, Setup,
Layouts und Fassungen daraus statt aus der Arbeitskopie; alles danach ist
der normale Push (Bögen zuerst, dann Verdikte, dann das Setup, dann die
Bilder). Die Wiederholung ist gefahrlos: gleiche Layouts, gleiche Verdikte
und gleiche Bytes sind No-ops.

Und der Lauf meldet Erfolg nur, wenn er einer ist: fehlt zu einer
angenommenen Fassung die Datei oder zu einem Bogen der Kartei sein
`layout.json`, wird erst alles Vorhandene hochgeschoben und dann mit Namen
abgebrochen. Das stehende Setup wird nur gesetzt, wenn der Server KEINES
hat — eine Wiederherstellung darf eine Feder, die anderswo gewechselt
wurde, nicht mit einer alten Kopie überschreiben.

**Drill 2026-08-25**, gegen ein Wegwerf-PostgreSQL, die Arbeitskopie
zwischendurch gelöscht: 1 Bogen, 3 Fassungen, 3 Streifen wiederhergestellt;
die drei SHA256 stimmen mit den Archivdateien überein, `octet_length(png)
= bytes`; ein Wort-Crop („Galoppieren“, 1016×342 aus 2185×342) ließ sich
aus einem wiederhergestellten Streifen schneiden; der zweite Lauf schrieb
nichts. Ein Befund aus dem Drill: Feder/Tinte/Papier bleiben auf den
Fassungen leer, wenn das stehende Setup ERST NACH dem `ingest` erklärt
wurde — die Reihenfolge ist `setup` vor der ersten Sitzung. Was der Drill
NICHT zeigte, weil er den ersten Schnappschuss benutzte: die
Inkrementalitäts-Lücke oben; sie kam aus der anschließenden Review und ist
seither ein eigener Test. Der Weg ist
zusätzlich als Test festgenagelt (`tests/test_eigenhand_restore.py`, ganze
Kette gegen die echte API).

## 9 Anschluss an die Ernte (Phase 5, aufgeschoben)

Die eigene Hand braucht **kein eigenes Chart**: der Duktus-Prior bleibt
die Stil-Tafel (Stufenplan §5), die Streifen liefern Wort-Vorkommen.
Der spätere Weg ist der bestehende: Fits gegen die Stil-Templates,
automatischer Tintenfolger zuerst (`traced`), manuelles Nachfahren im
Wort-Editor, wo er nicht reicht (`authored`, nie überschrieben) →
`instances`/`pair_instances` über die Admin-API → `hands`-Zeile
`mn-suetterlin` → Aggregate → „meine Version“. **Berichtigt am 2026-09-18**
(Autor-Entscheid Q21 a, [`admin-redesign.md`](admin-redesign.md) §12.3): bis
dahin stand hier „`instances`/`word_instances`" — im Widerspruch zu §7.5, das
den Streifen-Pfad in `word_instances` verwirft. Es gilt §7.5: die Ernte
LIEST die Bahnen aus `eigenhand_strips.pfade`, `authored` vor `tintenpfad`,
und schreibt nur `instances` und `pair_instances`; `word_instances` bleibt
der eingefrorene Referenzsatz der Platte. **Die offene Frage dieses
Abschnitts ist seit demselben Tag entschieden** (Q20 a): `sources.chart_path`
ist repo-relativ — gitignorte Streifen kann die deployte API nie
ausliefern —, darum bekommt die Ernte eine eigene Quelle
`sources.kind='eigenhand'`, ausdrücklich KEINE Tafel (kein Chart, keine
Templates, nie in der Vorlagen-Auswahl), gebaut mit einer echten Art-Spalte
samt CHECK statt eines Schein-Pfads, wo machbar; die Streifen bleiben, wo
sie sind (`eigenhand_strips`), und der Satz oben — die eigene Hand braucht
kein eigenes Chart — gilt weiter. Lokale Quelle, private Ablage und
Selektiv-Commit sind damit nicht gewählt. Gebaut ist davon nichts; die
Reihenfolge steht in admin-redesign.md §15.3. Ebenfalls Phase 5:
Offenbacher/Kurrent sind reine Preset-Konfiguration, aber
Kurrent-Schwellzug-Haarlinien brauchen ≥600 DPI und die
Zwei-Kanal-Behandlung; optional ein maschinenlesbarer Bogen-Code, falls
die menschliche Kopf-Bestätigung je fehleranfällig wird.

## 10 Verworfen

- **Tablet-/S-Pen-Erfassung als Primärweg** (Owner, 2026-08-22): bei
  Kurrent bestimmen Federwinkel und Druck die Strichdicke — das liefert
  nur die echte Feder auf Papier. Die S-Pen-Erfassung bleibt, was sie
  heute ist: Nachfahr-Werkzeug über Crops (W3), nicht Schreib-Ersatz.
- **Admin-SPA/API-Import** (Owner, 2026-08-22) — **teilweise überholt am
  2026-08-23** (§7.1): Der SCAN-Upload bleibt verworfen (ingest braucht
  die Datei auf der Platte, die Siebung ist bereits eine lokale
  HTML-Seite, und die Streifen bleiben im Reservat). Verworfen war
  ursprünglich auch die Ansicht selbst; der Owner hat das umgedreht: die
  BUCHFÜHRUNG (welche Streifen wie oft, welche Bögen gedruckt) liegt in
  der DB, und die Werkbank zeigt den Bestand und erzeugt die Druck-PDFs.
  Was rein muss, damit das ohne Pixel geht, steht in §7.1.
- **Streifen-Scans ins Repo committen** (Owner, 2026-08-22): siehe §8 —
  Open-Core-Reservat statt Klasse-1-Commit. Gilt unverändert; die
  Streifen liegen seit 2026-08-24 in der DB (§7.2) und im Archiv, nie im
  Repo.
- **Ganzseiten-Scans in die DB**: hochgeschoben wird der Streifen, nicht
  die Seite. Der Scan ist Zwischenmaterial (`--keep-scan` legt ihn lokal
  ab), der Streifen ist das Belegstück.
- **Fantasiesilben-Drills im Wortvorrat**: nur echte Wörter; Übergänge
  ohne echtes Trägerwort sind für echten Text irrelevant. (Die
  historischen Abb.-20-Drills bleiben, was sie sind: Mess-Specimen der
  1922-Vorlage, kein Schreibprogramm.)
- **Barcode/QR als Bogen-Identität in v1**: gedruckte Klartext-ID +
  menschliche Bestätigung des Kopf-Crops reicht und braucht keine neue
  Abhängigkeit; maschinenlesbarer Code bleibt Phase-5-Option.
- **Ganzseiten-Scans verpflichtend archivieren**: abgelegt werden nur
  die relevanten Streifen (Owner, 2026-08-22); `--keep-scan` bleibt als
  Option.
- **`POST /worksheet` für die Bögen besetzen**: das §15-Reservat
  (WeasyPrint, öffentliches inhaltsbewusstes Übungsblatt) bleibt
  unangetastet.

## 11 Phasen und Umsetzungsstand

| Phase | Inhalt | Stand 2026-08-27 |
|---|---|---|
| 1 | Wortvorrat, Übergangsraum, Streifenplan (`corpus` · `coverage` · `universe` · `gaps` · `pool`) | umgesetzt; Wave 0–2 committet (Welle 2 aus dem mit der Quiz-Bank abgeglichenen Vorrat, 2026-08-29), Plan-Format 2; Alltagswelle + Grundwortschatz-Boden 2026-09-21 (§4) |
| 2 | Blattgenerator (`geometry` · `pdfgen` · `bogen` · `sheet` · `rasterize`) | umgesetzt; Beispiel-Bogen erzeugt |
| 3 | Einlesen + Siebung (`fiducial` · `ingest` · `page` · `apply` · `kartei`) | umgesetzt; synthetischer E2E-Rauchtest grün |
| 4 | Bericht, Redo, Archiv (`report` · `redo` · `snapshot`) + Ablage-Skelett | umgesetzt |
| 4a | DB-Buchführung + Werkbank-Ansicht (`0024` · `/eigenhand/*` · `sync` · `pull`) | umgesetzt (§7.1) |
| 4b | Streifen + stehendes Setup in der DB, Wort-Crops, Wiederherstellungsweg (`0025` · `crop` · `setup` · `sync --mit-streifen`/`--from`) | umgesetzt (§7.2, §8.1); Drill 2026-08-25 grün |
| 4c | Die drei Blocker der ersten echten Sitzung (`apiclient`-Kennung · `.env` · `core`↛`tools`) + der bedruckbare Bereich (§5) | umgesetzt 2026-08-25 (siehe unten) |
| 4d | Übergangsraum-Gewichte in der DB (`0026` · `GET|PUT /eigenhand/uebergangsraum` · `universe --push`): Quoten und gewichtete Warteschlange auf beiden Seiten (§7.1) | umgesetzt 2026-08-26 (Autor-Entscheid 2026-08-25) |
| 4e | Vom Bestand zum Beleg: Wortsuche, Tafel-Zellen und Übergangs-Chips als Einstieg in die Wort-Crop-Galerie, Vergrößerung + Lupe (`strips?wort=&item=`, `coverage.matches_item`) | umgesetzt 2026-08-26 (§7.2) |
| 4f | Farb-Streifen: RGB-Ablage bei Farb-Scans (`scan.mode: rgb`), blaue Arbeitsebene für Passmarken/QC, `?lineatur=ohne` als abgeleitete Ansicht | umgesetzt 2026-08-27 (Autor-Entscheid 2026-08-27, §6/§7.2) |
| 4g | Streifen-Befund je Fassung (`0029` · `core/eigenhand/befund.py` · `apply`/`sync`/`report --befund` · Chips und Sortierung in der Werkbank) | umgesetzt 2026-09-07 (Autor-Frage 2026-09-07, §7.3) |
| 4h | Streifen-Pfad je Fassung (`0031` · `core/eigenhand/pfad.py` · `GET|PUT /eigenhand/strips/…/pfade` · `tools.eigenhand.pfad` · `PathOverlay` in Wörter- und Eigenhand-Ansicht) | umgesetzt 2026-09-12 (Autor-Wunsch 2026-09-12, §7.5); Pfade folgen und hochschieben bleibt ein Autor-Schritt (`--apply`, Snapshot davor) |
| 5 | Ernte-Anschluss, Kurrent/Offenbacher-Betrieb, optionaler Bogen-Code | aufgeschoben (§9) — der Streifen-Pfad (§7.5) öffnet sie NICHT: er bleibt in `eigenhand_strips`, `word_instances` bleibt unberührt |

Dazu je Schreibsitzung wiederkehrend: Kalibrier-Schleife der
advance-Tabelle, `gaps`-Kuration neuer Selten-Join-Wörter, neue Wellen.

**Phase 4c — was der erste Anlauf zum echten Bogen zutage förderte.** Alle
drei Fehler waren im synthetischen Rauchtest unsichtbar, weil dieser weder
über Cloudflare geht noch im Deploy-Abbild läuft:

1. **`tools/eigenhand/apiclient.py` schickte keine `User-Agent`-Kennung.**
   urllibs Vorgabe `Python-urllib/3.x` beantwortet Cloudflare vor der API
   mit 403 (Fehler 1010) — `setup`, `sync` und `pull` konnten die
   Produktion also nie erreichen. Der Archiv-Client
   (`tools/wordbench/fetch_fixtures.py`) trägt seit jeher eine Kennung;
   dieser hier hatte keine geerbt. Gemessen: identische Anfrage, nur die
   Kennung getauscht → 403 gegen 401.
2. **Die Werkzeugfamilie las `.env` nicht.** `ADMIN_TOKEN` und
   `KURRENTSCHRIFT_ARCHIVE` stehen dort, aber kein Modul rief
   `load_dotenv` — also brach der Snapshot mit „no archive" ab und die
   API-Aufrufe mit „no admin token", solange die Umgebung nicht von Hand
   gesourct war. Eine Sicherung, die nur nach einem gemerkten Vorspann
   läuft, ist eine Sicherung, die ausfällt. Jetzt lädt jedes der beiden
   Pakete (`tools/eigenhand`, `tools/dbsnapshot`) die Datei beim Import;
   eine gesetzte Variable gewinnt weiterhin.
3. **`core/eigenhand/geometry.py` importierte `tools`** — die
   Fugen-Formen-Tabelle, verzögert innerhalb der Breitenschätzung. Das
   API-Abbild enthält `core/`, aber nicht `tools/`: jeder im Admin
   gedruckte Bogen endete in `ModuleNotFoundError` → 500, und `_guard`
   fängt nur `SystemExit`. Die Tabelle steht ohnehin schon im
   committeten Plan (`forms`, §4 — genau dafür eingeführt), sie wird jetzt
   von dort durchgereicht; `core` greift nicht mehr nach `tools`, und ein
   Test über `core/`, `api/` und `alembic/` hält das fest. Die Geometrie
   ändert sich nicht: über alle 120 Streifen (13 mit Fugen-Wort) sind die
   Kästen bytegleich.

## 12 Prüfsteine

1. **Statistik bleibt je Hand** — Hand-IDs `mn-<stil>`; nie über Hände
   mitteln (Stufenplan §5).
2. **Trainingsdaten, kein Mess-Satz** — keine Bench-Kopfzahl liest aus
   Wortvorrat/Streifenplan; Messungen über Eigenhand-Material nur mit
   separat eingefrorener, vorregistrierter Teilmenge.
3. **Sieb-Disziplin** — Verwurf nur nach Schreibqualität, nie nach
   Verbindungsenge; Ausfälle zufällig, nicht selektiv; best-of über
   Versuche desselben Streifens ist erlaubt.
4. **Append-never** — Streifen werden nie umnummeriert oder umgeschrieben;
   Wellen hängen an.
5. **Kein DB-Schreibpfad** in der ganzen Werkzeugkette: `sync.py` schiebt
   die Buchführung über die admin-gesicherte HTTP-Schnittstelle hoch, nie
   über eine Verbindung zur Datenbank; die Ernte (Phase 5) läuft ebenso.
   Seit §7.2 gehen auch Streifenbilder diesen Weg — aber nur auf
   ausdrückliches `--mit-streifen`, nur admin-gesichert und nie
   öffentlich; das Repo bleibt frei von ihnen, das Archiv bleibt Master.
6. **Archiv create-only** — Snapshots nach jeder Sitzung, nie aufräumen,
   Schrumpfung ist ein Fehler.
7. **Duktus-Prior bleibt die Tafel** — die eigene Hand liefert Vorkommen
   und Statistik, nie eine neue Strichreihenfolge per Bild.

## 13 Offene Fragen

- ~~Ausliefer-/Ablageweg der Streifen für die Ernte-Integration
  (chart_path-Frage, §9) — Entscheidung vor Phase 5.~~ Entschieden am
  2026-09-18 (Q20 a): eine eigene Quelle `sources.kind='eigenhand'`, keine
  Tafel — §9.
- Englisch in Sütterlin ist ahistorisch (Fremdwörter schrieb man
  lateinisch); für das Zeitungs-Ziel bewusst in Kauf genommen,
  `lang: en` bleibt filterbar, falls die Hand es später trennen soll.
- Hinweis-Notation der Labels (`Amts*|zeit`): Geschmackssache,
  `--no-hints` existiert; nach den ersten echten Bögen bewerten.
