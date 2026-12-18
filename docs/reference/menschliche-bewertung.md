# Menschliche Bewertung — der blinde Urteilsdurchgang über die Fits

> **Status (2026-12-10): lebend.** Beschreibt das Instrument
> ([`tools/humanbench`](../../tools/humanbench)) und das Verfahren eines
> Bewertungsdurchgangs — **die Methode, nicht die Ergebnisse**. Zahlen und
> Verdikte einer Runde wohnen in [`messjournal.md`](messjournal.md) §14.
>
> **Was gilt.** Vier Modi: der Einzelbuchstaben-Durchgang, der **paarige
> Vorher/Nachher-Durchgang** ([§8](#8-der-paarige-folgedurchgang)), seit
> 2026-09-02 der **Wortmodus auf der Echtheitsfrage**
> ([§8a](#8a-der-wortmodus--die-echtheitsfrage)), dessen Arm seit `sep07` auch
> eine gefolgte [BAHN](#ein-arm-kann-auch-eine-bahn-sein--dann-ist-die-frage-wieder-die-genauigkeit)
> sein darf — dann Genauigkeitsfrage, seit `sep09` wahlweise im
> [AUSSCHNITT](#34a-die-ausschnitt-anzeige-den-ort-zeigen-statt-ihn-im-wort-verstecken) —,
> und seit 2026-09-20 der **Streifen-Modus**, der Kalibrier-Durchgang über die
> eigenen Wortkästen — eigene Frage, eigener Kategoriensatz, Abbildung auf die
> drei Ampelstufen ([§8b](#8b-der-streifen-modus--die-kalibrierfrage-der-tintentreue)).
> Geurteilt wird **blind**, im Einzelbuchstaben-Durchgang gegen die sechsteilige
> Fehler-Taxonomie ([§2](#2-die-fehler-taxonomie)); die Konstruktionsregeln stehen
> neben ihrem Fehlerfall ([§3](#3-die-konstruktionsregeln-des-instruments)), der
> Auswerteplan wird vor den Labels festgeschrieben ([§4](#4-die-vorregistrierung)),
> aufbewahrt wird nur, was §6 nennt. Seit 2026-09-06 gilt der **Leitsatz des
> Autors** ([§9a](#9a-der-leitsatz-das-auge-misst-stetigkeit-die-lineale-messen-abstand)):
> das Auge liest Stetigkeit, die Lineale lesen Abstand — der Grund, warum
> zwei Wortrunden gegen die Zahlen ausgehen konnten.
>
> **Was seither passiert ist.** Die erste Wortrunde (`sep02`) hat dem Dokument
> §3.6b eingetragen; die Runden 5 (J4) und 6 (J5) haben §9a ausgelöst; Runde 7
> (J6) hat die **Sichtbarkeitsschwelle** beziffert, die erste BAHN-Runde 9 (K-E,
> `sep09`) sie relativiert (beides §8a). Seit #649 keine Änderung, keine Runde.
>
> **Was offen ist.** Gebaut, aber nie geurteilt: der AUSSCHNITT (nur in Runde 11,
> K-G, die ungeurteilt blieb) und der Streifen-Modus, dessen Runde aussteht — sie
> braucht 30 unter Format 2 gemessene Kästen, `SCHWELLEN_JE_HAND` ist leer; ob eine
> gezeichnete Bahn hineingehört, ist Frage 34 in `admin-redesign.md` §15.7. Was ein
> blinder Durchgang grundsätzlich nicht entscheidet, steht in [§9](#9-bekannte-grenzen);
> eine Runde, deren Aufbau vom Beschriebenen abweicht, gehört vorher hierhin.
>
> **Nachzieh-Anlass.** Jede Änderung am Instrument (Kategorien in `page.py`
> — `CATEGORIES`/`STRIP_CATEGORIES` —, Stichproben- und Wiederholungsregeln
> in `build.py` bzw. `tools/eigenhand/tintentreue_calibration.py`, Darstellung,
> neue Modi, CLI) und jede Runde, deren Aufbau vom hier beschriebenen abweicht.

Diese Datei existiert, damit eine Wiederholung ein **Nachbau** ist und keine
Neuplanung. Jede Regel hier hat eine Runde gekostet; sie steht mit ihrer
Begründung da, weil eine Regel ohne ihren Fehlerfall das Erste ist, was eine
spätere Überarbeitung als Ballast entfernt.

Die **Befunde** eines Durchgangs gehören nicht hierher, sondern in
[`messjournal.md`](messjournal.md) §14; die der Kategorien-Runden 01/02 stehen
in [`qualitaetsmetrik.md`](qualitaetsmetrik.md) §9–§10, neben den Metriken,
gegen die die Urteile gehalten werden. Hier steht nur, wie die Urteile
zustande kommen.

---

## 1. Wozu ein Mensch urteilt

Alle Kennzahlen des Projekts messen **Geometrie**: `geo_rmse` und
`cov_rmse_local` messen Abstände zwischen Kurven, `anchor_spike_ratio` misst
einen Schritt gegen seine Nachbarn, `gen_chamfer` misst eine Punktwolke gegen
eine andere. Keine davon misst **Wahrnehmung**. Ob eine Abweichung stört, ob
sie als Fehler gelesen wird oder als Eigenart der Hand, ist eine Frage, die
nur ein Mensch beantworten kann.

Der Durchgang beantwortet deshalb genau eine Frage:

> **Welche Fehlerart sieht welche Kennzahl überhaupt?**

Ausgabe ist eine **Abdeckungsmatrix**: je Kategorie × je Kennzahl eine AUC
gegen „Kategorie gesetzt / nicht gesetzt“ (AUC = die Wahrscheinlichkeit, dass
die Kennzahl ein zufälliges Vorkommen *mit* der Fehlerart höher bewertet als
eines *ohne*; 0,5 = blind, 1,0 = perfekte Trennung), und daneben, in derselben
Zeile, die Schranke, die die Verlässlichkeit des Labels selbst setzt (§3).

Ein zweiter Ertrag fällt kostenlos an und ist oft der
entscheidungsrelevanteste: die **Validierung eines bereits ausgelieferten
Gates** gegen die menschlichen Urteile — wirft es Vorkommen weg, die ein
Mensch behalten würde, oder behält es welche, die er verworfen hätte?

Die paarigen Modi (§8, §8a) stellen eine **andere** Frage — nicht „was sieht
welche Kennzahl?“, sondern „welche von zwei Rechnungen ist besser?“ bzw.
„welche sieht echter geschrieben aus?“. Sie liefern deshalb weder
Abdeckungsmatrix noch Prävalenz, sondern eine Richtung; ihre Runden sind mit
denen dieses Abschnitts nicht vergleichbar.

### Was er ausdrücklich NICHT liefert

* **Keine Schwellwerte.** Bei 10–15 Positiven je Kategorie liegt der
  Standardfehler einer AUC bei ≈ 0,09. Zwei Kennzahlen, die sich um 0,04
  unterscheiden, sind auf diesen Daten nicht unterscheidbar; die Frage lautet
  „sichtbar überhaupt?“ (deutlich über ~0,7), nicht „welcher Schnitt ist
  optimal?“.
* **Keinen Trainingsdatensatz.** Ein auf 150 Bildern gebauter Detektor wäre
  auf genau den Labels bestätigt, aus denen er stammt. Dagegen steht die
  Rückhaltemenge (§3), und selbst mit ihr bleibt die Stichprobe klein.
* **Keine Skala „wie gut sind die Fits“.** Gemessen wird die *Sichtbarkeit von
  Fehlerarten*, nicht eine Gesamtnote. Prävalenzen aus einer Runde gelten für
  den Satz, aus dem sie gezogen wurden (§9).

---

## 2. Die Fehler-Taxonomie

Die sechs Kategorien plus ein Modifikator. Sie haben drei Runden Nachschärfen
gekostet und sind das haltbarste Ergebnis des Verfahrens: Sie sind die
Schnittstelle zwischen Auge und Zahl, und jede spätere Kennzahl wird gegen sie
gebaut. Im Code liegen sie in `tools/humanbench/page.py::CATEGORIES`
(Kürzel, Taste, Beschriftung, Art).

Drei Arten bestimmen das Verhalten: `solo` beantwortet die Frage allein
(eine Auswahl löscht die Fehlerarten), `finding` **addiert sich** (mehrere
Fehlerarten pro Bild sind erlaubt und häufig), `modifier` kombiniert mit
allem, auch mit einer Solo-Wahl.

**Was beurteilt wird:** die gezeichnete **Mittellinie** gegen die Tinte
**ihres eigenen** Buchstabens. Nachbartinte im Fenster ist normal und wird
ignoriert. Die Strichbreite (Schwellzug, `half_widths`) wird nicht dargestellt
und daher nicht beurteilt (§9).

| Kürzel | Taste | Beschriftung | Art |
|---|---|---|---|
| `G` | 1 | Gut | solo |
| `A` | 2 | Einzelner Ausreißer | finding |
| `W` | 3 | Gewackel | finding |
| `B` | 4 | Bereich daneben | finding |
| `E` | 5 | Knick nur am Rand | finding |
| `K` | 6 | Komplett daneben — nicht bewertbar | solo |
| `U` | 7 | Unsicher | modifier |

### `G` — Gut

**Definition:** Die Linie folgt der Tinte über die ganze Kette; es gibt keine
Stelle, die man markieren würde.
**Erkennungsmerkmal:** Kein Abschnitt der Linie liegt sichtbar neben dem
Strich, auf dem er liegen soll.
**Abgrenzung:** `G` ist solo — sobald eine Fehlerart zutrifft, ist `G` falsch.
Wer zögert, setzt die Fehlerart **plus `U`**, nicht `G`. Daraus folgt die
billigste Probe darauf, dass die Regel verstanden wurde: In der Auswertung
darf `G` **nie** gemeinsam mit einer Fehlerart auftauchen.

**Wo die Messlatte liegt — und wo nicht** (Kalibrierung des Autors, 2026-08-09):
`G` heißt **„der Buchstabe ist sauber zu erkennen"**, nicht „schreibperfekt".
Das ist die Latte der aktuellen Stufe: erst muss ALLES auf dieses Niveau, als
Basis. Eine `G`-Quote ist deshalb eine Aussage über *Lesbarkeit*, nicht über
Schreibqualität — „47 % gut" bedeutet „47 % sauber erkennbar" und darf nie als
„47 % fertig" zitiert werden.

Ein Versuch, diese Einschränkung als Modifikator festhaltbar zu machen
(erst „ginge besser", dann „nicht als Laufform-Vorlage"), ist **verworfen**:
Bei jedem Bild mit einem Mangel ist die Antwort ohnehin gesetzt — die Ernte
hält solche Fits längst heraus —, das Merkmal trägt also nur auf den
`G`-Bildern etwas und bedeutet je nach Begleitkategorie etwas anderes. Ein
zweideutig gesetztes Label kostet mehr, als eine fehlende Spalte einbringt.
Die Deckenfrage bleibt damit dort, wo sie hingehört: beim paarigen Vergleich
(§8), wo es einen Bezugspunkt gibt.

### `A` — Einzelner Ausreißer

**Definition:** Genau eine Stelle springt aus der Kette heraus. Ein Anker
(oder zwei, drei) steht neben der Tinte, während seine unmittelbaren Nachbarn
korrekt sitzen; die Linie macht dort eine Zacke, einen Haken oder eine kleine
Schlaufe.
**Erkennungsmerkmal:** Der Fehler ist ein **Punkt**. Deckt man ihn mit dem
Daumen ab, ist der Buchstabe in Ordnung.
**Abgrenzung:** gegen `W` die **Anzahl** (eine Stelle vs. durchgehende
Unruhe), gegen `B` die **Ausdehnung** (Punkt vs. ganzer Abschnitt), gegen `E`
der **Ort** (mitten im Strich vs. im allerersten/letzten Stück).

### `W` — Gewackel

**Definition:** Die Linie folgt der Tinte im Groben, zittert aber um ihren
Sollverlauf — mehrere kleine Ausschläge nach beiden Seiten über eine längere
Strecke; oder eine Rundung läuft als Vieleck statt als Bogen.
**Erkennungsmerkmal:** Kein einzelner Übeltäter, sondern **Unruhe**; die Linie
ist „haarig“ statt glatt.
**Abgrenzung:** gegen `A` (dort *eine* Stelle), gegen `B` (dort ein Abschnitt,
der für sich glatt ist und nur am falschen Ort sitzt).
**Bekannte Unschärfe:** `W` trug im ersten Durchgang zwei verschiedene Dinge —
das Zittern und die **eckig gelaufene kleine Schleife** („der Kringel ist eher
ein Quadrat als ein Kreis“). Beide gehören getrennt, weil sie verschiedene
Ursachen haben; dafür ist eine eigene Kategorie `R` („rund → eckig“)
vorgesehen. Solange sie nicht existiert, gehört die eckige Schleife nach `W`.

### `B` — Bereich daneben

**Definition:** Ein **zusammenhängendes Stück** der Kette liegt neben seiner
Tinte: ein Bogen ist abgeschnitten, ein Abstrich läuft parallel neben dem
Strich, eine Schleife sitzt zu hoch. Die Form dieses Stücks ist für sich
plausibel, sie sitzt nur am falschen Ort.
**Erkennungsmerkmal:** Über mehrere Anker hinweg bleibt ein Stück Tinte
unbedeckt **und** liegt ein Stück Linie auf leerem Papier.
**Abgrenzung:** gegen `A` die Ausdehnung, gegen `W` die **Glätte** (`B`
wackelt nicht, es sitzt daneben), gegen `K` der **Rest** (bei `B` stimmt der
übrige Buchstabe).

### `E` — Knick nur am Rand

**Definition:** Die Beanstandung sitzt **ausschließlich** im allerersten oder
allerletzten Stück der Ankerkette; dazwischen ist nichts zu bemängeln.
**Erkennungsmerkmal:** Der Fehler **berührt ein Kettenende**. Typisch: der Fit
beginnt zu spät oder endet zu früh, das erste bzw. letzte Stück Tinte bleibt
unbedeckt, und ein kurzer Knick ist der sichtbare Rest davon.
**Abgrenzung:** Definierend ist der **Ort, nicht die Form** — ein gleich
aussehender Knick mitten im Strich ist `A` oder `W`, nie `E`.
**Warum eine eigene Kategorie:** Am Kettenende läuft die Vorlage über die
Tinte hinaus (oder die Tinte über die Vorlage), es ist also womöglich gar
nichts mehr da, woran zu fitten wäre. Das ist eine andere Ursache als ein
Ausreißer mittendrin, wo Tinte existiert und der Fit sie trotzdem verlässt.
Wären beide eine Kategorie, mittelte die Auswertung zwei Krankheiten zu einer
Zahl.

### `K` — Komplett daneben, nicht bewertbar

**Definition:** Der Fit gehört nicht zu diesem Buchstaben — als Ganzes
verschoben, auf dem Nachbarn gelandet, oder so entstellt, dass sich die Frage
nach der Fehlerart nicht mehr stellt.
**Erkennungsmerkmal:** Es gibt nichts zu markieren, weil nichts stimmt.
**Abgrenzung:** gegen `B` — dort stimmt der Rest des Buchstabens.
**Sonderstellung:** `K` ist **kein Schweregrad, sondern ein Ausschluss**.
Solche Vorkommen fliegen aus der Bewertung aller anderen Kategorien: Ein
Totalausfall wäre sonst in jeder Kategorie ein Positiv und höbe jede AUC,
ohne dass irgendeine Kennzahl irgendetwas Spezifisches gesehen hätte.

### `U` — Unsicher (Modifikator)

**Definition:** Das Urteil steht, aber der Beurteiler steht nicht dafür ein.
Kombinierbar mit jeder Wahl, auch mit `G` und `K`.
**Zweck:** Das Zögern soll nicht als Kategorie-Rauschen enden. In der
Auswertung wird **zweimal gerechnet**, einmal mit und einmal ohne die
`U`-Urteile; weichen die Zahlen auseinander, ist das ein Befund über die
Kategorie, nicht über die Kennzahl.

### Der Marker

Zusätzlich zur Kategorie markiert der Beurteiler **eine** Stelle im Bild — die
auffälligste, nicht alle. Ein Klick woanders verschiebt sie, ein Klick auf sie
löscht sie. Die Auswerteregeln dazu stehen in §3, weil sie
Konstruktionsentscheidungen sind und keine Kategorienfrage.

---

## 3. Die Konstruktionsregeln des Instruments

Jede Regel mit ihrer Begründung. Wer eine davon fallen lässt, misst etwas
anderes als die vorige Runde — dann ist der Vergleich hin, auch wenn die
Zahlen weiter vergleichbar aussehen.

### 3.1 Geschichtete Stichprobe — **mit Mischen innerhalb der Bänder**

Die Vorkommen werden nach Schwere sortiert (Abstand des Fits zur eigenen
Tinte), in `--bands` Bänder geschnitten und **reihum** aus den Bändern
ausgeteilt (`build.py::stratify`). Damit deckt **jeder Präfix** der Sequenz
die ganze Bandbreite ab — nötig, weil ein Beurteiler, der vorzeitig abbricht,
trotzdem eine repräsentative Stichprobe hinterlassen muss.

Reihum allein reicht **nicht**. Im ersten Entwurf blieb die Reihenfolge
*innerhalb* eines Bandes nach Schwere sortiert, und ein 150er-Präfix erreichte
die Ränge 0–215 von 245: die saubersten Fälle waren **unerreichbar**. Genau
dort leben aber die Fehlalarme jeder Kennzahl — ohne sie kann man einen
Detektor nicht von einem unterscheiden, der alles für einen Fehler hält. Das
Mischen innerhalb des Bandes ist gesät (`--seed`), die Runde bleibt also exakt
reproduzierbar.

Der Builder druckt die Gegenprobe („prefix check — first 100 span ranks …“);
sie ist zu lesen, **bevor** eine Seite gebaut wird.

### 3.2 Blinde Wiederholungen als Verlässlichkeitsschranke

Ein Teil der Bildschirme zeigt ein bereits gezeigtes Vorkommen ein zweites Mal
(`build.py::pick_repeats`). Ohne sie ist eine niedrige AUC nicht von
**Labelrauschen** zu unterscheiden: Stimmt der Beurteiler mit sich selbst in
einer Kategorie nur in 6 von 12 Fällen überein, kommt auch ein *perfekter*
Detektor für sie nicht wesentlich darüber hinaus — und die Aussage „unsere
Kennzahl ist blind für X“ wäre **unfalsifizierbar**. Deshalb wird jede AUC mit
dieser Schranke berichtet, und unterhalb einer vorher festgelegten
Übereinstimmung wird für die Kategorie *keine* Blindheit behauptet.

Drei Bedingungen, jede damit die Wiederholung **neu beurteilt** und nicht
erinnert wird:

* nur aus Glyphen mit mindestens `REPEAT_MIN_GLYPH_COUNT` Vorkommen — ein
  Buchstabe, der nur einmal auftaucht, ist für sich einprägsam;
* nie aus `--repeat-exclude` (voreingestellt das große `S`, der bekannt
  kaputte Buchstabe des Projekts: ihn zu wiederholen misst Erinnerung, nicht
  Urteil);
* mindestens `--min-repeat-gap` Bildschirme später, plus Zufallsversatz
  (`REPEAT_JITTER`), damit die Wiederholungen kein Rhythmus sind, den man zu
  antizipieren beginnt.

Die tatsächlich erreichten Abstände werden berichtet, und wenn zu wenige
Wiederholungen platziert werden konnten, warnt der Builder laut — eine Runde,
die still ohne sie läuft, liefert Zahlen ohne Schranke, und genau so wird aus
einem Rauschartefakt ein „Befund“.

**Lehre aus der ersten Runde:** Zufällig gezogene Wiederholungen messen die
Verlässlichkeit **seltener** Kategorien nicht. Bei 10 % Prävalenz enthalten 12
Paare je etwa ein Ja; die Übereinstimmung kommt dann fast ganz aus Einigkeit
über die Neins und sagt über die Kategorie nichts. Wiederholungen sind deshalb
**nach Kategorie zu schichten** (mindestens drei positive Paare je Kategorie,
gezielt aus den bekannten Fällen der Vorrunde), was mehr Wiederholungen
braucht als die voreingestellten 12.

> **Offen für den Kategorien-Modus — im Wortmodus umgesetzt.**
> `build.py::pick_repeats` zieht nach Häufigkeit und Band, nicht nach
> Kategorie; die Labels der Vorrunde gehen gar nicht erst hinein. Die
> Auswertung *überwacht* die Regel bereits
> (`analyse.py::MIN_REPEAT_POSITIVES` = 3 warnt je Kategorie, deren
> Wiederholungspaare sie nie getragen haben) — sie greift also erst, wenn die
> Stunden schon ausgegeben sind. Wer den nächsten **Kategorien**-Durchgang
> fährt, baut die Schichtung vorher ein (Vorrunden-Urteile + schmaler
> Schlüssel als Eingabe, Auswahl deckend über die Kategorien), sonst
> wiederholt die Runde exakt die Messung, die beim ersten Mal nichts ergeben
> hat. Für den **paarigen** Durchgang (§8) ist das nicht nötig: dort misst
> die Wiederholung die Seitenneigung, nicht eine Kategorie.
>
> Der **Wortmodus** (§8a) teilt seine Wiederholungen trotzdem über Klassen
> aus (`build.py::pick_word_repeats`) — aus einem anderen Grund als dem hier
> genannten: nach Häufigkeit ließe sich dort ohnehin nichts ziehen (jedes
> Wort kommt einmal vor), und die Klassen sorgen dafür, dass die gemessene
> Seitenneigung über die ganze Runde streut statt in einer Wortsorte zu
> sitzen. Für die **Verlässlichkeit je Klasse** heißt das dasselbe wie oben:
> ohne deklarierte Klassen (`--strata`) hat die klassenweise Lesart des
> Verdikts keine Wiederholungen unter sich, und der Builder sagt das laut.

### 3.3 Rückhaltemenge

`--n-label` bestimmt, wie viele Vorkommen beurteilt werden; der Rest wandert
als **Reserve** nach `reserve.json` und wird **nicht gelabelt**. Sie ist durch
die Austeilung bandbalanciert und damit ein brauchbarer Bestätigungssatz.

Grund: Eine Kennzahl, die gebaut wird, um zu sehen, was dieser Durchgang
gefunden hat, wäre sonst auf denselben Labels abgestimmt **und** bestätigt —
also gar nicht bestätigt. Regel: **entwickeln auf dem gelabelten Satz,
bestätigen auf der Reserve.** Ohne diesen zweiten Durchgang gilt eine neue
Kennzahl als unbestätigt und darf keine Entscheidung tragen.

Der Bestätigungsdurchgang wird nicht neu gewürfelt, sondern **auf genau diese
Vorkommen eingeschränkt**: `--only <reserve.json>` (auch der schmale
Schlüssel einer Runde tut es) beschränkt die Grundgesamtheit auf die dort
genannten Identitäten, und zwar **vor** der Schwere-Sortierung — die Bänder
werden also über den Satz geschnitten, der wirklich beurteilt wird, statt über
einen mit Löchern in den Rängen. Ohne dieses Flag zieht ein zweiter Bau mit
neuer Saat eine frische Mischung aus gelabelten **und** zurückgehaltenen
Vorkommen, und die Rückhaltemenge ist als Bestätigungssatz verbraucht.

### 3.4 Proportionaler Rand um den Ausschnitt

Der Ausschnitt folgt der gezeichneten Linie und wird um einen Anteil der
**x-Höhe** gepolstert (`--pad-xh`, `build.py::crop_window`), nicht um eine
feste Pixelzahl. Ein fester Rand (im ersten Entwurf 8 px) versteckt den Beleg
genau dort, wo er gebraucht wird: Die schlimmsten Abweichungen reichen an eine
Drittel-x-Höhe, die Tinte, auf der die Linie hätte liegen sollen, kann also
außerhalb des Bildes liegen. Der Beurteiler würde dann gefragt, was der Fit
verfehlt hat, und bekäme weder den Fehlgriff noch das Ziel zu sehen.

Nebenwirkung, die deshalb im Kopftext der Seite steht: Bei völlig
danebenliegenden Fits folgt der Ausschnitt dem **Fit** — der Buchstabe kann
angeschnitten sein.

### 3.4a Die Ausschnitt-Anzeige: den Ort zeigen statt ihn im Wort verstecken

**Angelegt 2026-09-09 aus dem Befund der Runde 9** (`messjournal.md` §14
„Kette K-E `sep09`", Rettungsweg 3). Eine Wortrunde zeigt das ganze Wort;
bei Zoom 2× ist eine 0,05-xh-Nadel dort wenige Bildschirmpunkte groß. Runde 9
hat auf dieser Anzeige **44 von 44** Bildschirmen unentschieden beantwortet,
obwohl fünf Wörter einen Arm-Abstand über 0,17 xh trugen — die Runde hat den
Beurteiler nach etwas gefragt, was die Anzeige kaum trägt.

Die Regel, und sie ist ein **Schalter, kein neuer Default**
(`--window-xh N`, `build.py::window_around`): auf Wunsch wird statt des
ganzen Wortes ein quadratischer Ausschnitt von ±N x-Höhen um den Punkt
gezeigt, an dem die beiden Arme am weitesten auseinanderlaufen
(`arm_gap_site`, der **Mittelpunkt** des schlimmsten Paares). Vier
Eigenschaften halten die Blindheit von §8:

1. **Beide Tafeln teilen sich EINEN Ausschnitt** — wie beim ganzen Wort. Zwei
   Fenster wären zwei Bildmaße und damit das Erkennungszeichen, das §8
   ausschließt.
2. **Der Mittelpunkt statt des Punktes auf dem schlechteren Arm.** Ein
   einseitig gewählter Punkt wäre bei symmetrischer Trennung von der
   Argument-Reihenfolge abhängig — die gespiegelte Wiederholung bekäme einen
   anderen Rahmen als ihr Original.
3. **Beide Arme werden vollständig gezeichnet**; was außerhalb liegt,
   beschneidet die Tafel selbst. Es wird nichts weggelassen, nur weniger
   gezeigt.
4. **Der Stempel trägt `window_xh`** — auch wenn er `null` ist. Eine
   Ausschnitt-Runde und eine Wortrunde beantworten dieselbe Frage auf
   verschiedenen Anzeigen; **ihre Zahlen dürfen nie zusammengeworfen werden**,
   und das muss aus der Datei ablesbar sein, nicht aus der Erinnerung.

Der Preis ist benannt und nicht kleingeredet: der Ausschnitt tauscht
**Zusammenhang gegen Auflösung**. Wer nur die Zickzack-Zone sieht, kann nicht
mehr beurteilen, ob das Wort als Ganzes besser läuft — deshalb der Schalter.

### 3.5 Kartografisches Casing

Linie und Marker bekommen einen hellen Saum (die kartografische Technik, eine
Signatur mit Kontrastsaum auf jedem Untergrund lesbar zu halten). In fast
schwarzer Tinte ist eine dunkle Linie unsichtbar; ohne Saum sähe man nur die
Stellen, an denen die Linie die Tinte **verlässt**, und jedes Wackel-Urteil
wäre heimlich ein Urteil über das Verlassen der Tinte.

### 3.6 Absetzer werden als Absetzer gezeichnet

Die Polylinie wird an jedem Federheber getrennt
(`build.py::polyline_strokes`). Ein Absetzen ist keine Linie: überbrückt
gezeichnet, zeigt die Seite einen Strich, den die Hand nie gemacht hat. Der
Beurteiler meldete dann völlig zu Recht einen Fehler, den der Fit gar nicht
hat — das Instrument produzierte seine eigenen Befunde.

Die Absetz-Indizes kommen aus den Vorlagen, und deren Einzelabruf ist
**admin-gegatet**: ohne `ADMIN_TOKEN` löst der Bau *keinen einzigen* auf und
zeichnet jeden mehrstrichigen Buchstaben überbrückt — lautlos, denn eine
einstrichige Glyphe sieht genauso aus. Der Builder zählt deshalb die Glyphen
ohne Absetz-Angabe und **warnt namentlich**; diese Warnung ist ein Abbruch
und keine Randnotiz.

### 3.6a Der Buchstabe wird IN seinem Federweg gezeigt

Die teuerste Regel des Dokuments, weil sie erst nach Runde 1 dazukam und deren
Hauptbefund gekostet hat.

Die Ernte fittet ein ganzes Wort als **eine Kette**
(`harvest.py::_harvest_case_chain`, „one solve per run of joined slots"); die
Verbindungsstücke gehören zu deren Connector-Segmenten und stehen **nicht** in
den Ankern eines Buchstabens. Runde 1 zeichnete nur diese Anker. Jeder
verbundene Buchstabe endete dadurch auf dem Bildschirm in der Luft, obwohl der
Fit weiterlief — und der Beurteiler meldete, korrekt für das Gezeigte, bei 23 %
der Bilder einen fehlenden Anstrich. Nachgemessen liegt die Tinte jenseits des
Buchstabens 0,25 xh von der gezeichneten Linie, aber 0,02 xh vom gespeicherten
Federweg.

`build.py::word_trace_context` holt deshalb die Wort-Traces und
`context_strokes` legt sie **unter** die Urteilslinie: dünn, grau, gestrichelt,
ohne Casing — sichtbar als Zusammenhang, niemals verwechselbar mit der Linie,
über die geurteilt wird. Fehlen die Traces, warnt der Bau ausdrücklich.

Die Lehre ist allgemeiner als der Fall: **was gezeigt wird, muss deckungsgleich
sein mit dem, worüber geurteilt werden soll.** Zeigt das Blatt weniger als der
Fit enthält, erzeugt der Durchgang Befunde über die Zeichnung und nennt sie
Befunde über das Modell.

Und die Gegenprobe gehört dazu: die naheliegende Folgerung „dann waren die
Meldungen ein Artefakt" ist ihrerseits falsch. Dieselbe ungezeichnete Tinte
liegt auf den als **gut** gelabelten Bildern, dort sogar weiter weg. Was die
Meldungen wirklich trafen, war die **Naht** zwischen Buchstabe und Verbindung.
Eine These, die einen Befund wegerklärt, muss auch erklären, warum sie die
Nicht-Befunde nicht wegerklärt.

### 3.6b Ein Federzug ist EIN Pfad — Binnenflächen bleiben offen

Die zweite Regel, die nicht aus dem Nachdenken kam, sondern aus dem
Ernstfall: gefunden bei der VORBEREITUNG der ersten Wortrunde, auf der
ersten Seite, die der Autor öffnete (PR #492). Ob sie außerdem Urteile
erwischt hat, ist ungeklärt — siehe unten.

Die Silhouette eines Federzugs ist ein Außenring **plus** die Ringe
seiner Binnenflächen — die Innenfläche einer Schleife, das Auge eines
`e`, der Bauch eines `o`. Die Wort-Seite der ersten LF11-Runde füllte
jeden dieser Ringe **einzeln**. Das Ergebnis: jede Schleife lief voll,
das `Z` von „Zorn" stand als massiver Tropfen auf dem Blatt. Behoben in
PR #492, indem die Ringe einer Silhouette als EINE Pfadgruppe mit
`fill-rule: evenodd` gezeichnet werden — dann schneidet der innere Ring
den äußeren aus, statt ihn zuzumalen.

Seit `sep06` ist diese Binnenfläche auch eine gemessene Landmarke: der
**Kringel-Katalog** hält je Buchstabe und je Schleife fest, wie weit die
Platte sie offen hält und ob sie überhaupt offen sein MUSS
(`offen` · `wechselnd` · Punktkringel, messjournal.md §14
„Kringel-Landmarke `sep06`"). Wer eine Runde baut, kann damit vorher
sagen, an welchen Stellen des Blattes die Öffnung eine Aussage trägt —
und an welchen die Platte selbst schwankt und ein Urteil darüber nichts
misst.

Der Schaden war nicht kosmetisch. Der Defekt trifft **genau die
Merkmale, über die geurteilt werden soll**: Schleifenweite,
Binnenraum, die Rundung eines Bogens — bei zugefüllten Ringen sehen
beide Arme an der entscheidenden Stelle gleich aus, und der Beurteiler
antwortet ehrlich „kein Unterschied". Der Mechanismus sagt eine Richtung vorher: **kein Rauschen in beide
Richtungen, sondern ein Zug zur Mitte** — ein echter Unterschied
erscheint als Unentschieden, und das redet jeden Kandidaten klein.

Wie groß der Effekt ist, sagt die LF11-Runde allerdings NICHT. Dort
lagen die Unentschieden-Anteile bei 50,0 % in der ersten und 25,6 % in
der zweiten Hälfte der Urteilsreihenfolge (§14 „Laufform LF11 —
humanbench-Wortrunde") — das passt zur Vorhersage, ist aber **kein
Beweis**: die beiden Hälften sind verschiedene Bildschirme in
verschiedener Reihenfolge, also erklären Wortmischung, Position im
Durchgang und Ermüdung einen Teil des Unterschieds mit; und ob dort
überhaupt eine Hälfte auf der defekten Seite lief, ist zwischen
Sitzungsprotokoll und Bestand ungeklärt. Eine Beobachtung, die zum
Mechanismus passt — mehr trägt sie nicht. Sauber messen ließe sich der
Effekt nur an DENSELBEN Bildern unter beiden Fassungen.

Zwei Regeln folgen daraus:

1. **Vor der ersten Runde eine Form mit Binnenfläche gegenprüfen** —
   ein `Z`, ein `e`, ein `o`, im Zweifel als PNG neben die Vorlage
   gelegt. Das ist derselbe Satz wie in 3.6a, eine Ebene tiefer: was
   gezeigt wird, muss deckungsgleich sein mit dem, worüber geurteilt
   werden soll.
2. **Ein Anzeigefehler, der mitten in einer Runde behoben wird, teilt
   die Runde — aber eine geteilte Runde ist eine SCHWÄCHERE Runde, und
   der Auswerteplan gilt für die Teilmenge unverändert.** Die Grenze
   liegt im Zeitstempel der Urteile, nicht in ihrem Inhalt; sie ist
   damit unabhängig vom Ergebnis feststellbar, und nur deshalb ist der
   Ausschluss der defekten Hälfte kein Rosinenpicken. Drei Dinge sind
   trotzdem bindend:

   - **Die bereinigte Menge wird nach demselben Plan ausgezählt.**
     Gespiegelte Wiederholungen messen die Verlässlichkeit und stimmen
     NIE mit; wer die Bildschirme einer Hälfte einfach addiert, zählt
     sie mit und bekommt eine Zahl, die es nicht gibt. Genau das ist bei
     der ersten LF11-Auswertung passiert (36 : 1 aus „48 Bildschirmen"
     statt 28 : 1 aus 39 Verdikt-Bildschirmen).
   - **Ein Schnitt zerlegt auch die Wiederholungspaare.** Bleiben in der
     bereinigten Menge weniger als `MIN_PAIRED_REPEATS` = 6
     vollständige Paare, **trägt sie keinen Adoptionsanspruch** — sie
     ist diagnostisch. Die Verlässlichkeit der GANZEN Runde ersetzt das
     nicht: sie ist über beide Anzeige-Fassungen gemessen, die
     bereinigte Menge aber nur über eine.
   - **Berichtet werden beide Lesarten** — die Runde als Ganzes UND die
     bereinigte Menge, in einer Tabelle nebeneinander. Wer nur die
     günstigere Hälfte zeigt, hat die Regel nicht befolgt.

   Reicht die bereinigte Menge nicht, ist der Weg zu einem echten
   Verdikt eine **Wiederholungsrunde vollständig auf der reparierten
   Seite** — nicht ein weicheres Kriterium. Eine Freigabe kann der Autor
   trotzdem erteilen; sie heißt dann Autor-Entscheid und nicht
   Instrument-Verdikt, und die Unterscheidung gehört in den
   §14-Eintrag.

### 3.7 Ein Marker je Bild — und ein fehlender Marker ist kein Datum

Der Marker ist der einzige Teil des Urteils, der **unabhängig von der eigenen
Rechnung** ist: Eine Ortsaussage, die aus dem selbst berechneten Maximum
stammt, ist zirkulär und belegt nichts. Gerade deshalb ist er streng
auszuwerten. Zwei Regeln, vorab festgelegt:

* **Nicht markiert heißt „nicht markiert“** — nie „dort ist kein Fehler“.
  Ungesetzte Marker werden weggelassen, nie als Negativbeleg gezählt. Die
  **Markerquote wird mitberichtet**: sinkt sie über die Sequenz, ist das
  Ermüdung des Beurteilers und keine Aussage über die Bilder.
* **Bei mehreren gesetzten Kategorien** ist nicht entscheidbar, welcher von
  ihnen der eine Punkt gilt. Solche Bilder zählen nur in die Gesamtfrage
  („liegt der Punkt an einer Strichgrenze?“), nie in die Ortsprüfung *je
  Kategorie* — und deren Fallzahl gehört vor das Ergebnis, denn sie kann zu
  klein sein. (Ein Tastendruck, der den Marker einer Kategorie zuordnet,
  rettet diese Bilder; er ist für die nächste Runde vorgesehen.)

Die Koordinaten stehen im Panel-Pixelrahmen (gezoomte Crop-Pixel) und werden
in der Auswertung über den Schlüssel auf Ankerindex bzw. Strichgrenze
zurückgerechnet.

### 3.8 Nichts Identifizierendes im Payload

Glyph, Vorlagenwort, Slot, Schweregrad, Schnappschuss stehen im `key.json` —
**nie** im Payload. Die Seite zeichnet Geometrie und sonst nichts, also kann
sie die Antwort auch im Quelltext nicht verraten. Im paarigen Modus (§8) ist
das die Voraussetzung überhaupt; im Kategorien-Modus ist es die Zusicherung,
dass der bekannte Problembuchstabe nicht strenger beurteilt wird als der Rest.

### 3.9 Zeitnahme je Urteil

Die Seite misst die Zeit pro Bild, und die Uhr läuft **nur bei sichtbarer
Seite**. Ermüdung und Drift werden damit gemessen statt wegangenommen; eine
Kaffeepause mitten im Bild darf nicht als langsames Urteil in die Statistik
gehen.

**Nicht rundenübergreifend vergleichbar:** Runde 01 maß etwas anderes — den
Abstand zwischen zwei Weiterklicks, Pausen eingeschlossen (daher dort der
Ausreißer `@1320s`). Die Sekunden einer Runde sind gegen die einer anderen
also nur zu halten, wenn beide dieselbe Uhr benutzt haben; die Drift
*innerhalb* einer Runde bleibt in beiden Fassungen aussagekräftig.

### 3.10 Wiederaufnahme

Der Zustand wird nach jedem Schritt gespeichert und beim Laden
wiederhergestellt, geschlüsselt über einen Fingerabdruck des Payloads (eine
andere Runde setzt also nie auf altem Zustand auf). Der gesamte Aufwand des
Instruments ist menschliche Geduld; sie an einen Tab-Absturz bei Bild 130 zu
verlieren, ist der teuerste denkbare Fehler.

Daraus folgt eine Regel, die eine Runde gekostet hat: **alles, woraus der
Ergebnistext gebaut wird, muss gespeichert werden.** Die Seite der Runde 01
schrieb `{at, seen, notes, stamps, picks}` und *las* beim Laden `spots` —
ein Feld, das nie jemand geschrieben hatte. Ein einziges Neuladen hätte damit
sämtliche bis dahin gesetzten Ortsmarker verworfen, still, und ausgerechnet
die Marker sind der einzige von unserer eigenen Rechnung unabhängige Teil des
Urteils. Die Asymmetrie ist unsichtbar, solange der Tab offen bleibt — also
genau dann, wenn niemand hinschaut. Sie ist heute festgenagelt
(`tests/test_humanbench_page.py`: jedes Zustandsfeld muss in *beiden*
Richtungen vorkommen).

---

## 4. Die Vorregistrierung

**Der Auswerteplan wird geschrieben, bevor die Labels da sind.** Sonst passt
man hinterher die Auswertung an die Daten an — bei sechs Kategorien und acht
Kennzahlen findet sich immer eine Zelle, die etwas zeigt, und man weiß
hinterher nicht mehr, ob man sie gesucht oder gefunden hat.

Der Plan muss festlegen:

1. **Die Reihenfolge der Auswertung, Verlässlichkeit zuerst.** Sie ist
   Vorbedingung, nicht Beiwerk: Liegt die Selbst-Übereinstimmung einer
   Kategorie unter der vorher genannten Schranke, wird für sie **keine**
   Blindheit behauptet — dann ist das Label unscharf, nicht die Kennzahl.
2. **Die Ausschlüsse.** `K` fliegt aus der Bewertung aller anderen Kategorien;
   `U`-markierte Urteile werden zweimal gerechnet (mit und ohne).
3. **Die Mindestbesetzung.** Eine Kategorie mit weniger als der vorher
   genannten Zahl Positiver bekommt **„zu wenig Daten“** statt einer Zahl. Die
   erwarteten Besetzungen gehören mit in den Plan, damit eine dünne Zelle
   später nicht als Befund verkauft wird.
4. **Die Auflösung, die die Daten tragen.** Der Standardfehler der AUC bei der
   erwarteten Besetzung, ausdrücklich mit der Folge: Unterschiede darunter
   werden **nicht** neu verhandelt.
5. **Die falsifizierbaren Erwartungen.** Je Kategorie, welche Kennzahl sie
   sehen sollte und welche nicht. Ohne sie ist jedes Ergebnis bestätigend —
   und die interessanteste Zeile des ersten Durchgangs war eine
   **falsifizierte** Erwartung.
6. **Was ein Ergebnis auslösen darf.** Welche Zahl welchen Auftrag
   rechtfertigt, und die Auflage dazu: Eine neue Kennzahl wird auf dem
   gelabelten Satz entwickelt und auf der **Reserve** bestätigt; eine
   Änderung, die das Gerenderte betrifft, braucht zusätzlich ein A/B gegen die
   gemessene Tinte und die Freigabe des Autors.

Und die Regel, die den Plan überhaupt bindend macht:

> **Was nicht im Plan steht, ist eine nachträgliche Idee und wird als solche
> gekennzeichnet** — mit Datum und Anlass, als eigener Nachtrag, und ohne eine
> vorregistrierte Auswertung zu ersetzen.

Ein Nachtrag zwischen Planschluss und Labels ist zulässig (der erste Durchgang
hat genau einen), solange er als „NACH Planschluss, VOR den Labels“
ausgewiesen ist und seine eigene Erwartung mitbringt, an der er scheitern
kann. Ein Nachtrag *nach* den Labels ist keine Vorregistrierung mehr, sondern
eine Hypothese für die nächste Runde.

Der Plan gehört zur Runde und wird mit den Urteilen aufbewahrt (§6).

---

## 5. Ablauf einer Runde

### Schritt 0 — Frage und Plan

Festlegen, was die Runde beantworten soll: ein **Kategorien-Durchgang**
(`single`, „was stimmt hier nicht?“), ein **paariger Vergleich** über einzelne
Buchstaben (`paired`, §8) oder eine **Wortrunde** (`word`, §8a). Bei beiden
paarigen gehört die **Frage selbst** in die Festlegung — „welche Linie folgt
der Tinte besser?“ solange es eindeutige Fehler gibt, „welche sieht echter
geschrieben aus?“ erst danach; die beiden messen Verschiedenes und ihre Runden
sind nicht vergleichbar (§8). Seit 2026-09-02 muss man sie nicht mehr nur
aufschreiben: die Frage steht im Seitenaufruf (`page.py --question ink |
authentic`) und färbt die **Kopfzeile des Ergebnistextes** (`VERGLEICH/n`
gegen `ECHTHEIT/n`), sodass ein Text seiner Frage auch dann noch zuzuordnen
ist, wenn der Plan verlorengeht. Dann den Auswerteplan schreiben (§4). Der
Plan darf nach dem Bauen entstehen — nie nach dem Labeln.

### Schritt 1 — Bauen

```bash
uv run python -m tools.humanbench.build --round 2 --n-label 150 --repeats 12
```

Voreinstellung ist der Kategorien-Durchgang. Die Vorkommen kommen aus
`--instances <datei>` oder, ohne Datei, über die deployte Lese-API; die
Absetz-Indizes aus `--starts <datei>` oder aus den (admin-gegateten)
Vorlagen-Rows. Ein paariger Vergleich bringt seine beiden Schnappschüsse
selbst mit:

```bash
uv run python -m tools.humanbench.build --round 3 \
    --paired temp/fits-alt.json temp/fits-neu.json
```

Ein Bestätigungsdurchgang über die Rückhaltemenge einer früheren Runde
schränkt zusätzlich ein (§3.3):

```bash
uv run python -m tools.humanbench.build --round 4 \
    --only temp/humanbench/runde-2/reserve.json
```

Eine **Wortrunde** bringt statt Vorkommen zwei Kompositionen mit und holt ihre
Ausschnitte aus einer eingefrorenen Wordbench-Wurzel (§8a):

```bash
uv run python -m tools.humanbench.wordarm --arm Basis --out temp/basis.json
uv run python -m tools.humanbench.wordarm --arm LF11 --laufform temp/lf11.json \
    --registration-from temp/basis.json --out temp/lf11.json
uv run python -m tools.humanbench.build --round 5 \
    --word-arms temp/basis.json temp/lf11.json --strata temp/klassen.json
```

Geschrieben wird nach `temp/humanbench/runde-<n>/`:

| Datei | Inhalt | archivierbar |
|---|---|---|
| `payload.json` | was die Seite zeichnet — Crop-Bild + Polylinien, sonst nichts; dazu der Umschlag, den die Runde über sich selbst kennt: Nummer, Frage und ihr eigener Speicher-Namensraum (Format 3) | nein |
| `key.json` | was sie nicht wissen darf — Glyph, Wort, Slot, Schwere, Rang, im paarigen Modus die Seitenzuordnung | nein |
| `vorkommen.json` | der **schmale Schlüssel**: uid → Glyph, Wort, Slot, `repeat_of` — was ein Kürzel *meint*, ohne jede Messung | **ja** |
| `reserve.json` | die Rückhaltemenge (§3.3), ungelabelt | nein |
| `provenance.json` | der Stempel (§7) | **ja** |

Der schmale Schlüssel wird vom Builder geschrieben und nicht je Runde von
Hand herausgeschnitten: Das Archiv soll eine **Kopie** des Schlüssels sein,
gegen den geurteilt wurde, nicht ein zweites, Monate später zusammengestelltes
Artefakt. Der `slot` steht mit drin, weil er der dritte Teil der Identität ist
— ohne ihn sind zwei Vorkommen desselben Buchstabens im selben Wort nicht
auseinanderzuhalten (Runde 01 hatte drei solche Paare).

Ein bereits gefülltes Rundenverzeichnis wird **nicht** überschrieben (`--force`
erzwingt es): Eine Runde wird einmal geschrieben, sonst weiß hinterher niemand
mehr, gegen welchen Payload die Urteile gefallen sind.

Die Ausgabe des Laufs ist zu **lesen**, bevor es weitergeht: die Rangspanne
der ersten 100 Bildschirme (die Präfix-Prüfung aus §3.1), Anzahl und Abstände
der Wiederholungen, und die Warnung, falls zu wenige platziert werden konnten.

### Schritt 2 — Seite rendern

```bash
uv run python -m tools.humanbench.page \
    --payload temp/humanbench/runde-2/payload.json \
    --out temp/humanbench/runde-2/befund.html --round 2
```

Der Modus folgt dem Payload, nicht einem Flag: ein Panel je Bild ergibt den
Kategorien-Durchgang, zwei den paarigen Vergleich. Seit Payload-Format 3 gilt
das auch für **Rundennummer und Frage**: der Builder schreibt sie in den
Umschlag, `--round`/`--question` sind nur noch da, um sie zu überschreiben. Das
ist keine Bequemlichkeit — eine Runde, deren Nummer auf der Kommandozeile
wiederholt werden muss, ist eine Runde, deren Nummer man beim Rendern
verwechseln kann, und die Nummer steht sowohl in der Kopfzeile des
Ergebnistextes als auch über der Frage. Die Seite ist in sich geschlossen —
Crops als `data:`-URIs, Stil und Skript inline, kein Font, kein CDN, kein
Netzzugriff.

**Jede Runde hat ihren eigenen Speicher-Namensraum** (auch im Umschlag). Zwei
Wortrunden über derselben Fixture-Wurzel zeigen dieselben Wörter in derselben
Reihenfolge unter denselben Anzeige-IDs; ein Schlüssel aus den IDs allein wäre
also GETEILT, und die zweite Runde öffnete stumm auf den Urteilen der ersten,
Fortschrittsbalken schon halb voll. Der Namensraum wird deshalb aus der
Identität der Runde gebildet UND aus dem, was gezeichnet wird: ein
byte-gleicher Nachbau setzt fort, eine nach einer Anzeige-Reparatur neu gebaute
Seite fängt sauber an — sonst spielte `restore()` die alten Urteile über den
Index auf Bildschirme, die etwas anderes zeigen (§3.6b, die andere Hälfte
desselben Defekts).

### Schritt 3 — Veröffentlichen

Als privates Artifact oder als Datei; entscheidend ist nur, dass die Seite auf
dem Gerät erreichbar ist, auf dem geurteilt wird — sie läuft auf dem Telefon
und ohne Verbindung. Grenze: 16 MB inklusive der eingebetteten Crops (die
Seite warnt ab 15 MB); Stellschrauben sind `--zoom` und `--n-label`.

### Schritt 4 — Labeln

In einem Zug, ohne Rücksprache, ohne eine Kennzahl daneben. Je Bild: die
Kategorie(n) über die Tasten 1–7, optional der Marker, optional eine
Freitextnotiz. Die Notizen sind nicht Zierat: Eine Handvoll freier Sätze hat
im ersten Durchgang mehr zur Diagnose beigetragen als manche Kategorie, weil
Prosa sagen kann, wofür es keinen Knopf gibt.

Am Ende „Aufhören und Ergebnis zeigen“: Die Seite gibt einen Textblock aus.
Dieser Text **ist** das Ergebnis der Runde und wird aufgehoben.

```
BEFUND/2 geprueft=162 von 162
S144:G@78s
S050:E#52,102@25s
S122:WE#49,195@55s "der buchstabe fängt zu spät an …"
```

Je Zeile `<uid>:<Kategorien>[#x,y][@Sekunden][ "Notiz"]`. Die Kategorien
stehen immer in derselben festen Reihenfolge (`G A W B E K U`), Marker und
Zeit fehlen, wenn nichts gesetzt bzw. gemessen wurde. `S…` ist ein
Erstauftritt, `R…` eine blinde Wiederholung. Im paarigen Modus steht statt der
Kategorien `L` / `R` / `N`.

### Schritt 5 — Auswerten

Der Ergebnistext wird über den `uid` mit `key.json` verbunden — **nie** über
die Reihenfolge. Über Runden hinweg verbindet **nicht** der `uid` (der ist die
Position in *dieser* Runde), sondern `key.identity`: Glyph, Vorlagenwort,
Slot.

Gerechnet wird strikt in der Reihenfolge des vorregistrierten Plans, und die
Verlässlichkeit zuerst (§4) — das erledigt `tools/humanbench/analyse.py`:

```bash
uv run python -m tools.humanbench.analyse \
    --result temp/humanbench/runde-2/urteile.txt \
    --key temp/humanbench/runde-2/key.json \
    --rows temp/humanbench/runde-2/rows.json \
    [--spots temp/humanbench/runde-2/spots.json] \
    [--gate 'spike>=8.0:A'] [--union W,B] [--drop-unsure] [--json auswertung.json]
```

Eine **paarige** Runde braucht dieselben zwei Dateien und sonst nichts — es
gibt weder Kennzahlen je Vorkommen noch Marker, und welcher der beiden Pläne
läuft, liest das Werkzeug am Antwort-Vokabular des Textes ab (`L`/`R`/`N`
gegen die Kategorienbuchstaben), nicht an einem Schalter:

```bash
uv run python -m tools.humanbench.analyse \
    --result temp/humanbench/runde-5/urteile.txt \
    --key temp/humanbench/runde-5/key.json [--json auswertung.json]
```

Die Reihenfolge steckt im Werkzeug, nicht im Kopf des Auswertenden: Eine
Auswertung, die nach dem Blick auf die Labels geschrieben wird, lässt sich so
lange umsortieren, bis sie etwas sagt. `--rows` liefert der Aufrufer als Datei
(eine Kennzahlen-Zeile je `uid`) — so bleibt die gelernte Geometrie außerhalb
des Repos (§6); `--drop-unsure` rechnet die zweite, `U`-freie Fassung, die der
Plan verlangt, und `--union W,B` legt zwei Kategorien zusammen, die der
Durchgang als nicht trennbar ausgewiesen hat (§9, der vorregistrierte
Rückfall — Verwechselbarkeit kostet dann Auflösung statt die Aussage zu
zerstören). Beides wird **verlangt, nie voreingestellt**: eine Zusammenlegung,
die von selbst passiert, wäre eine andere Auswertung als die geplante.

#### Die beiden Kennzahlen-Dateien

Ohne sie laufen Verlässlichkeit, Besetzung, Drift und die Notizen vollständig,
Schritt 3 und 4 fallen aus und Schritt 5 schrumpft auf die Markerquote — das
Werkzeug sagt jeweils, was es weglassen musste. Beide sind
**Vorkommens-Statistik** und bleiben unter `temp/` (§6).

`--rows`: eine Zeile je `uid`, Zahlenfelder frei benennbar (`--metrics`), die
Voreinstellung ist die Spaltenfolge der Runde 01:

| Feld | Was in Runde 01 darunter stand |
|---|---|
| `peak` | größter Abstand eines gefitteten Ankers zum nächsten Skelettpixel, in x-Höhen („Spitze → Tinte") |
| `med` · `p90` | Median bzw. 90. Perzentil derselben Abstände |
| `off10` · `off20` | Anteil der Anker weiter als 0,10 bzw. 0,20 x-Höhen von der Tinte |
| `geo` | `geo_rmse_px` des Fits (`core/fit.py`), aus `instances.measurements` |
| `cov` | `cov_rmse_local_px` desselben Fits |
| `spike` | `anchor_spike_ratio` (`tools/laufform/harvest.py`), die Kennzahl des ausgelieferten Ernte-Gates |

Boolesche Felder werden **nicht** als AUC gerechnet, sondern als zwei Quoten
(„Anteil der Kategorie, der die Marke trägt, gegen den Anteil aller anderen");
so war die Erwartung zu `E` formuliert (`at_edge` = das Maximum sitzt in den
ersten oder letzten drei Ankern).

`--spots`: je markiertem Bildschirm die Rückrechnung des Bildpunkts auf die
Ankerkette — `idx` (getroffener Anker), `rel` (Position in der Kette, 0…1),
`edge_dist` (Anker bis zur nächsten Strichgrenze), `argmax_idx` (wo *unsere*
Kennzahl ihr Maximum hat).

> **Offen — beide Dateien erzeugt heute kein Werkzeug.** In Runde 01 entstanden
> sie in Wegwerf-Skripten, die es nicht mehr gibt. Alles Nötige liegt beim
> Builder (Abstandsfeld, gefittete Punkte, Absetz-Indizes, die gespeicherten
> Fit-Kennzahlen), der Marker steht in der Ergebniszeile — wer den nächsten
> Kategorien-Durchgang auswerten will, schreibt diesen Schritt also **einmal**
> als vierten Baustein neben `build`/`page`/`analyse`, statt ihn erneut
> wegzuwerfen.

### Schritt 6 — Aufbewahren

Urteile, Plan, Auswertung und Stempel sichern (§6), die Befunde nach
[`messjournal.md`](messjournal.md) §14 schreiben.

---

## 6. Was aufbewahrt wird — und was nicht

**Committet wird:**

* **der Ergebnistext** — die Urteile selbst. Sie sind die eigene Aussage des
  Autors an einem bestimmten Tag, **unersetzlich** und nicht neu zu rechnen;
  und sie entstehen in einem Container, der am nächsten Tag weg ist. Sie
  enthalten keine Geometrie: ein Kürzel, ein Bildpunkt, Sekunden, Prosa.
* **der schmale Schlüssel** (`vorkommen.json`, vom Builder geschrieben) — uid
  → Glyph, Vorlagenwort, Slot, `repeat_of`; in der Wortrunde (§8a) statt
  dessen uid → Fixture-Eintrag, Worttext, Verdachtsklasse, `repeat_of`. Ohne
  ihn wäre eine Zeile wie `S026:AW#81,76` eine bedeutungslose Zeichenkette;
  welcher Buchstabe in welchem Wort einer gemeinfreien Tafel steht, ist keine
  gelernte Geometrie — die Klasse steht mit drin, weil die klassenweise
  Lesart des Verdikts zum Plan gehört und sonst den vollen Schlüssel bräuchte.
* **der Auswerteplan und die Auswertung** — Methode und Zahlen. In einer
  Wortrunde ist die Auswertung die einzige Stelle, an der das VERDIKT
  aufbewahrt ist: die Seitenzuordnung steht nur im vollen `key.json`, der
  draußen bleibt, also rechnet `analyse.py` aus dem committeten Schlüssel
  Bilanz, Unentschieden-Quote und Klassenbesetzung nach — aber nicht, welcher
  Arm gewonnen hat. Ihre `--json`-Ausgabe gehört deshalb mit ins Archiv.
* **der Stempel** (`provenance.json`) — Parameter und Zählungen, keine
  Geometrie.
* **diese Methodendoku**; die Befunde in `messjournal.md` §14 (die der
  Kategorien-Runden 01/02 in `qualitaetsmetrik.md` §9–§10).

**Nicht committet** (bleibt unter `temp/`, git-ignoriert):

* `payload.json` (Crops **und** Vorkommens-Geometrie), `key.json` (zusätzlich
  Schwere und Rang), `reserve.json` und jede Kennzahlentabelle je Vorkommen
  (`rows.json`, `spots.json`). Das ist gelernter Datensatz und
  Vorkommens-Statistik und fällt unter den Open-Core-Vorbehalt
  ([`quellen-und-rechte.md`](quellen-und-rechte.md) §5).

**Und der Grund, warum das nichts kostet:** Schlüssel und Payload sind aus
Saat, Instanz-Schnappschuss und Stempel **deterministisch wiederherstellbar** —
genau wie die eingefrorenen Bench-Fixtures, die aus demselben Grund nicht im
Repo liegen. Reproduzierbar ist alles außer dem Menschen; deshalb wird genau
der Teil aufgehoben, der es nicht ist.

Ein Vorbehalt gehört dazu: Die Wiederherstellung ist nur so gut wie der
Stempel und der Fit-Stand, auf den er zeigt. Sind die Vorkommen inzwischen neu
geerntet, baut derselbe Befehl eine **andere** Runde. Wer eine Runde exakt
reproduzierbar halten will, hebt den Instanz-Schnappschuss auf — privat, nicht
im Repo (`tools/dbsnapshot`).

---

## 7. Der Provenienz-Stempel

`provenance.json` schreibt der Builder ungefragt mit: Runde, Modus, Bauzeit,
Quelle und `source_id`, Saat, Bänder, Zoom, Rand, Wiederholungsregeln,
**Code-Commit und -Branch**, die verwendeten Eingaben (Dateien bzw. API) und
alle Zählungen (Vorkommen, Bildschirme, gelabelt, zurückgehalten, im paarigen
Modus auch die nicht zuordenbaren, dazu Glyphen- und Probenzahl des Satzes und
— nach Grund aufgeschlüsselt — die **nicht in Frage kommenden** Zeilen: ohne
Anker, Probe nicht vermessen, abgeleitete Variante, nicht in `--only`). Die
Grundgesamtheit einer Runde ist ein gefilterter Satz, und ein Filter, den
niemand gezählt hat, sieht aus wie gar keiner: nur mit dieser Aufschlüsselung
ist später „die Ernte hat sich geändert" von „der Filter hat sich geändert" zu
unterscheiden.

Drei Felder sind leicht zu übersehen und tragen den Nachbau: die beiden
Wiederholungsregeln, die **Konstanten statt Flags** sind
(`repeat_min_glyph_count`, `repeat_jitter` — eine Änderung daran verschiebt
lautlos, welche Bildschirme sich wiederholen), und `code_dirty`. Ein Commit
sagt nur dann, welcher Code die Runde gebaut hat, wenn der Baum sauber war;
stand `code_dirty` auf `true`, ist der Commit ein Anhaltspunkt und kein
Nachweis.

Eine Wortrunde (§8a) legt zwei Blöcke dazu: `question` (welche der beiden
paarigen Fragen gestellt wurde) und `arms` — je Seite Name, Datei und
**SHA-256** der gezeichneten Bytes, dazu die Einstellungen, mit denen der Arm
komponiert wurde (Nib, Laufform-Überlagerung, ob die Registrierung gepinnt
war, ob ein synthetischer Defekt injiziert wurde). Der Arm entsteht außerhalb
des Instruments; ohne seine Prüfsumme benennt die Runde eine Datei, die
seither umgeschrieben sein kann.

**Warum er zwingend ist:** Ein Urteil gilt gegen **einen** Stand des Fits.
Ändert sich der Algorithmus — und genau das ist der Zweck der Übung —, werden
die Urteile nicht wertlos: Sie werden zum **Vorher-Zustand**. Aber nur, wenn
festgehalten ist, worauf sie sich bezogen haben: welcher Commit die Fits
gerechnet hat, aus welchem Schnappschuss die Vorkommen stammen, welche Saat
die Reihenfolge gezogen hat, wie breit der Rand war. Fehlt das, ist eine
zweite Runde keine Fortsetzung, sondern eine neue, unvergleichbare Messung —
und die erste ist damit verloren.

Das ist auch der Grund, warum das Instrument ein **Werkzeug im Repo** ist und
kein Skript je Runde: Eine von Hand zusammengestellte zweite Runde wäre ein
anderes Instrument, dessen Zahlen man nicht gegen die erste halten dürfte.

Stempel und Ergebnistext gehören zusammen aufbewahrt.

### Eine Runde, eine Nummer

Die Archivnummer unter `data/humanbench/runde-<nn>-*` ist **maßgeblich** und
zählt die abgelegten Runden. `--round` setzt bloß die Kopfzeile des
Ergebnistextes und wurde bisher zweimal danebengesetzt — Runde 01 trägt
`BEFUND/2`, Runde 02 trägt `BEFUND/3`, weil der Schalter Bauläufe mitzählte
statt Runden. Beides steht im jeweiligen Stempel, aufgelöst statt
stillschweigend geduldet; die Regel für die nächste Runde ist: **`--round` auf
die Archivnummer setzen**, damit Dateiname und Kopfzeile dieselbe Runde meinen.
Drei Zählungen für zwei Runden sind genau die Art Unordnung, gegen die dieser
Abschnitt existiert.

---

## 8. Der paarige Folgedurchgang

### Warum ein zweiter Kategorien-Durchgang die Verbesserung nicht belegen kann

* **Maßstabsdrift zwischen Sitzungen.** „Gut“ ist kein absoluter Maßstab.
  Zwischen zwei Sitzungen verschiebt sich die Latte, und niemand kann sagen,
  um wie viel. Eine gesunkene Fehlerquote ist dann von einem milder gewordenen
  Beurteiler nicht zu trennen.
* **Nach Runde eins weiß der Beurteiler, wonach er sucht.** Er hat die
  Kategorien mitentwickelt, kennt die Symptome, ist der Autor des Fixes und
  hat eine Erwartung. Kein Blindheitsanspruch überlebt das.

Ein zweiter Kategorien-Durchgang bleibt trotzdem sinnvoll — aber für andere
Fragen: frische **Prävalenzen** von einem Satz, den der Beurteiler nie gesehen
hat (die Reserve), und die regelkonforme **Bestätigung** einer neuen Kennzahl
(§3.3). Nicht als Beleg dafür, dass etwas besser geworden ist.

### Die Frage des Vergleichs ändert sich mit der Qualität

Nicht nebensächlich, sondern die Entscheidung, die eine paarige Runde brauchbar
oder wertlos macht (Vorgabe des Autors, 2026-08-09):

**Solange es eindeutige Fehler gibt**, ist der Kategorien-Durchgang das
richtige Werkzeug und die paarige Frage lautet **„welche Linie folgt der Tinte
besser?"** — eine Genauigkeitsfrage, und Genauigkeit ist genau das, was ein
Ausreißer oder ein Bereich daneben verletzt.

**Wenn beide Linien gleich gut auf der Tinte liegen**, misst diese Frage nichts
mehr: zwei genaue Linien sind beide genau. Dann verschiebt sich das Kriterium
auf **„welche sieht echter geschrieben aus?"** — nicht Nähe zur Tinte, sondern
ob es nach Hand aussieht. Das ist eine andere Eigenschaft, sie kann der
Genauigkeit sogar zuwiderlaufen (eine Linie, die jeden Skelett-Zacken
mitnimmt, ist genauer und sieht weniger geschrieben aus), und sie ist der
eigentliche Maßstab des Projekts.

Praktisch: Der Wortlaut steckt in `page.py::CHOICES` („Links folgt besser").
Wer eine paarige Runde auf der Echtheitsfrage fahren will, ändert ihn dort —
und schreibt in den Auswerteplan, welche der beiden Fragen gestellt wurde.
Eine Runde, deren Frage nicht im Plan steht, ist hinterher nicht zuzuordnen;
zwei Runden mit verschiedenen Fragen sind nicht vergleichbar.

Die Reihenfolge ist damit vorgegeben und nicht umkehrbar: **erst die
eindeutigen Fehler weg** (Kategorien), **dann die Echtheit** (paarig). Ein
Echtheitsvergleich über Vorkommen, von denen eines noch einen Ausreißer hat,
misst den Ausreißer.

### Wie der Vergleich stattdessen aussieht

Dasselbe Vorkommen, **zweimal gerechnet**, nebeneinander auf **einem**
Ausschnitt, mit einer einzigen Frage: „Welche Linie folgt der Tinte besser?“
Drei gleichwertige Antworten — links / rechts / **kein Unterschied erkennbar**
(letzteres ist ein Ergebnis, keine Ausrede: der Streit liegt dann unter der
Sichtbarkeit). Eigenschaften, jede aus ihrem Grund:

* **Die Seite verrät nirgends, welche Seite welche Rechnung zeigt** — auch
  nicht im Quelltext. Die Zuordnung steht ausschließlich im Schlüssel.
* **Die Seitenverteilung wird je Bildschirm aus der Saat gezogen.** Ein
  Beurteiler, der still die linke Seite bevorzugt, verteilt diese Neigung dann
  gleichmäßig über beide Schnappschüsse, statt sie einem zu schenken.
* **Ein gemeinsames Bild für beide Panels.** Eigene Ausschnitte hätten
  unterschiedliche Maße und einen anderen Blick auf die Nachbartinte — ein
  Hinweis, der nichts mit den Fits zu tun hat und den man in einem Dutzend
  Bildschirmen lernt.
* **Wiederholungen werden gespiegelt gezeigt.** Die identische Ansicht ließe
  sich mit „links habe ich beim letzten Mal genommen“ beantworten; gespiegelt
  muss neu über die Tinte geurteilt werden, und eine systematische
  Seitenneigung erscheint als Uneinigkeit, statt sich in der
  Übereinstimmungsrate zu verstecken.
* **Die Bänder laufen über den ALTEN Fit**, damit ein Band dasselbe bedeutet
  wie in der Vorrunde und die beiden Runden vergleichbar bleiben.
* **Vorkommen, die nur ein Schnappschuss hat, werden verworfen und gezählt.**
  Eine Änderung, die still aufhört, einen Fit zu liefern, ist ein Ergebnis —
  sie darf nicht in einer kürzeren Runde verschwinden, die trotzdem
  vollständig aussieht.

**Was er misst und was nicht:** die **Richtung** („ist es besser geworden?“)
auf denselben Vorkommen — nicht die Prävalenz je Fehlerart und keine
Fehlerrate. Wer beides will, braucht beide Blöcke: die Reserve als
Kategorien-Durchgang mit den alten Fits, und die gelabelten Vorkommen paarig.

---

## 8a. Der Wortmodus — die Echtheitsfrage

> **Stand 2026-09-08: gebaut, synthetisch abgenommen — und viermal
> gefahren.** Die erste Runde (`sep02`, Basis gegen die LF11-Karte) hat
> den Modus getragen und dem Instrument die Konstruktionsregel §3.6b
> („gefüllte Ringe“) eingetragen. Ein **formales** Verdikt hat sie nicht
> geliefert: der Unentschieden-Anteil liegt mit 34,9 % über der
> vorregistrierten Schranke von 25 %, und auch die günstigste Teilmenge
> bleibt mit 25,6 % darüber. Die Richtung war eindeutig, der
> Autor hat auf dieser Grundlage freigegeben. Die zweite Runde
> (`sep05`, Basis gegen die J5-Klassenregel) hat als erste Nullproben
> mitgeführt — 12 von 12 richtig als „kein Unterschied“ erkannt, die
> Antwortoption ist also benutzbar und wurde benutzt (was die
> LF11-Tie-Quote auf NICHT identischen Tafeln nicht erklärt, siehe
> unten); ihr eigener Adoptionsanspruch fiel an den 4 statt 6
> Wiederholungspaaren (Rechnung unten). Die dritte Runde (`sep06`, Basis
> gegen den J4-Austritts-Trim) ist die erste, die den Wiederholungs-Boden
> nimmt — 12 Paare, 10/12 gleicher Arm bei 4/12 gleicher Seite — und
> trotzdem an der Tie-Schranke fällt (42,9 %): 21 der 27 Unentschiedenen
> liegen in der Klasse, für die die Vorregistrierung Unsichtbarkeit
> beschrieben hatte, während die andere bei 9,7 % steht. Was das der
> Schranke einträgt, steht als **Vorschlag** unter „Der Auswerteplan“.
> Die vierte Runde (`sep06`, Basis gegen die J6-Nahtverhandlung, geurteilt
> am 2026-09-08) hat alle Vorbedingungen genommen — 12 Paare, 10/12
> gleicher Arm, Nullprobe 6/6 richtig — und den Arm trotzdem nicht
> entschieden: 63,5 % „kein Unterschied“ bei 39,1 % Kandidat. Sie ist
> damit die erste, die die **Sichtbarkeitsschwelle** des Modus beziffert,
> ebenfalls unter „Der Auswerteplan“.
> Die Zahlen gehören nach
> [`messjournal.md`](messjournal.md) §14 („Laufform LF11 —
> humanbench-Wortrunde“, „Übergänge J5 `sep05`“, „Übergänge J4
> `sep06`“ und „Übergänge J6 `sep08`“); hier steht nur, wie sie zustande
> kommen.

### Warum ein dritter Modus

Das Audit vom 2026-09-02 (Befund 10) hat drei Defekte benannt, die **jedes
eingefrorene Lineal des Projekts übersieht**:

* den **Anker-Median-Zickzack** jeder Laufform-Zeile — das Wort-Lineal
  resampelt ihn weg, bevor es misst;
* den **um rund ein Viertel zu dünnen Strich** — keine Kennzahl beurteilt die
  Strichbreite. Blind ist das Wort-Lineal deshalb nicht: die Federbreite
  betritt `score_word` an genau einer Stelle (`stroke_px` beim Rastern der
  Komposition für den Rück-Chamfer) und wirkt von dort auf `coverage` UND
  `transition`. Die Wirkung ist aber einseitig — ein breiterer Strich malt eine
  Obermenge, das Distanzfeld wird punktweise kleiner, beide Terme können nur
  fallen. **Das Lineal belohnt die dickere Feder, gleich ob die Probe so dick
  ist** (gemessen, §14 „Platten-Nib A3 `sep04`": bei unveränderter Geometrie
  0,109218 → 0,101560, nur weil dem Lineal die breitere Feder genannt wurde).
  Ein Maß, das den Kandidaten konstruktionsbedingt bevorzugt, kann die Frage
  nicht entscheiden — das ist ein stärkerer Grund für die Menschenrunde als
  Blindheit, nicht ein schwächerer;
* den **Knick an der Naht** jedes Verbinder-Austritts — er sitzt unter dem
  0,05–0,12-xh-Fenster, in dem das Wort-Lineal arbeitet.

Der Kategorien-Durchgang sieht sie ebenso wenig, und zwar aus zwei
Konstruktionsgründen, die in §9 seit Runde 01 als Grenzen stehen: er zeigt
**einen Buchstaben**, nicht ein Wort, und er zeichnet eine **Mittellinie**,
keine Tinte. Der Zickzack und die Strichstärke sind aber Eigenschaften der
Tinte, und der Naht-Knick gehört dem Übergang zwischen zwei Buchstaben.

Solange dieses Instrument fehlte, war jede Verbesserung am Duktus — LF11, der
Platten-Nib, der Austritts-Trim — **unbeweisbar und jede Adoption
Geschmackssache**. Es ist zugleich der in
[`tintenfolger.md`](../proposals/tintenfolger.md) §7.9 zweimal vorgemerkte
**Tie-Breaker**: für die Methodik-Lücke (drei Kills, entschieden von
Netto-Deltas ≤ 0,0007, bei denen das Lineal nur zuckt) und als Rettungsweg für
K-E (Gewinn und Verlust in derselben Formulierung untrennbar, Lineal
indifferent).

Die Reihenfolge aus §8 gilt unverändert und ist nicht umkehrbar: **erst die
eindeutigen Fehler weg, dann die Echtheit.** Ein Echtheitsvergleich über
Wörter, von denen eines noch einen groben Fit-Fehler trägt, misst den Fehler.

### Was gezeigt wird

Ein **Specimen-Wort** aus einer eingefrorenen Wordbench-Wurzel (`crop.png` +
`word.json`), darüber **zwei Kompositionen** — Basis und Kandidat — auf
**einem** Bild und in **einem** Ausschnitt. Eine einzige Frage: „Welche Zeile
sieht echter geschrieben aus?“, drei gleichwertige Antworten (links · rechts ·
kein Unterschied erkennbar).

Die Regeln aus §8 gelten alle weiter — Seitenzuweisung nur im Schlüssel,
Seitenverteilung aus der Saat, ein gemeinsames Bild, gespiegelte
Wiederholungen, verworfene und gezählte Einzelgänger. Dazu kommen fünf, die
der Modus sich selbst eingehandelt hat:

**Gezeichnet wird die TINTE, nicht die Mittellinie.** Buchstabenkörper als
gefüllte Silhouetten (`rings`), erzeugte Verbinder als Kapseln ihrer eigenen
Breite (`stroke_width`). Das ist der ganze Zweck des Modus: ein Strich, der um
ein Viertel zu dünn ist, ist auf einer Haarlinie unsichtbar, und „sieht echter
geschrieben aus“ ist eine Frage an das Schriftbild, nicht an den Verlauf
seiner Mitte. Preis: **eine Wortrunde ist mit den Buchstabenrunden nicht
vergleichbar** — andere Frage, andere Darstellung. Das ist beabsichtigt und
steht in der Kopfzeile ihres Ergebnistextes (`ECHTHEIT/n`).

**Die Vorlage wird blass gelegt, statt die Tinte zu umsäumen.** Das
kartografische Casing aus §3.5 wäre hier genau die falsche Sicherung: ein
heller Saum um eine gefüllte Silhouette verändert, wie **schwer** sie
aussieht — und die Strichstärke ist das, worüber geurteilt werden soll. Also
läuft der Ausschnitt auf 45 % Deckkraft, die Komposition wird in ihrer wahren
Stärke gezeichnet, und der Fall, gegen den das Casing existierte (Linie
unsichtbar in fast schwarzer Tinte), kann gar nicht mehr eintreten. Die
Vorlage bleibt als **Maßstab dafür sichtbar, wie geschrieben aussieht** —
nicht als Ziel, das getroffen werden soll; genau das steht auch im Kopftext
der Seite.

**Jeder Arm bringt seine eigene Registrierung mit — und pinnt sie, wenn der
Mechanismus die Platzierung nicht bewegt.** Für die Echtheitsfrage ist eine
Verschiebung nicht das Beurteilte, also darf jeder Arm dort sitzen, wo das
Lineal ihn hinsetzt. Es ist aber die eine Stelle, an der die Blindheit lecken
kann: ein Arm, der systematisch tiefer sitzt, ist über eine Runde hinweg als
Gruppe lesbar, obwohl die Saat die Seiten würfelt. `wordarm.py
--registration-from` übernimmt deshalb die Registrierung des anderen Arms, und
der Stempel hält fest, ob das geschehen ist.

**Eine Komposition, die über ihren eigenen Crop hinausläuft, wird namentlich
gemeldet.** §3.4 mit einer wortgroßen Fehlerquelle: der Ausschnitt IST das
eingefrorene Rechteck der Fixture, es lässt sich also nichts jenseits davon
„herbeipolstern“. Wer sie stumm zeichnete, fragte den Beurteiler nach
Schreibung, die er nicht sehen kann. (Im ersten Bau der 63er-Wurzel betraf das
3 bzw. 6 Wörter — je nach Arm.)

**Auf dem Telefon stapeln sich die beiden Panels.** Die einzige Ausnahme von
§8s „nebeneinander bei jeder Breite“, und sie folgt aus dessen eigener
Begründung: verlangt ist, dass **beide gleichzeitig auf dem Schirm** sind. Ein
Wort ist breit und flach — nebeneinander bei 390 px sind es zwei Briefmarken,
an denen sich keine Strichstärke beurteilen lässt, gestapelt sind es zwei
lesbare Zeilen. Ausgelöst wird das aus dem Seitenverhältnis des Ausschnitts
(≥ 2 : 1), nicht aus dem Modus, also bleibt eine Buchstabenrunde unberührt.

### Woher die beiden Arme kommen

**Der Modus komponiert nichts.** Beide Arme kommen als Datei, genau wie der
paarige Modus zwei Instanz-Schnappschüsse bekommt. Ein Instrument, das seinen
Kandidaten selbst rechnete, könnte von dem Lineal wegdriften, das ihn
hinterher bestätigen soll — und dann verglichen zwei Runden Dinge, die
niemand sonst reproduzieren kann.

Der Vertrag steht im Kopf von [`build.py`](../../tools/humanbench/build.py):
je Wort eine Registrierung (`xh_px`, `tx`, `ty`) plus `strokes` (Punkte in
x-Höhen, y nach OBEN von der Grundlinie, dazu eine Strichbreite) und `fills`
(Silhouetten im selben Rahmen) — also wörtlich das, was `compose_word`
ohnehin liefert.

**Und `fills` ist je Federzug GRUPPIERT** — Außenring plus die Binnenflächen,
die er einschließt (das `Z` von „Zorn“ bringt 155 + 36 + 16 Punkte mit). Die
Gruppierung ist das Einzige, was einen Ring als **Loch** ausweist; flach
gelistet malt die Seite jede Schleifen-Innenfläche aus, und das Wort erscheint
genau dort als Klecks, wo es eine Schleife hat. Gezeichnet wird deshalb je
Federzug EIN Pfad mit `fill-rule="evenodd"`, wie es die Produktion seit jeher
tut (`app/src/lib/svg.ts::ringsToPathD`). Eine flache Ringliste wird
**abgelehnt** statt als Ein-Ring-Form gelesen: sie parst fehlerfrei und
scheitert lautlos: der Fehler, den der Autor 2026-09-02 auf dem ersten Blatt
sah, das er öffnete. Jeder Arm darf ihn schreiben;
[`wordarm.py`](../../tools/humanbench/wordarm.py) ist der Referenz-Erzeuger
und deckt die heute anstehenden Fälle ab: die **Basis**, eine
**Kandidaten-Laufformkarte** (`--laufform`, wie beim Wordbench) und einen
**anderen Nib** (`--nib`). Er komponiert dabei per IMPORT wie
`tools/wordbench/run.py` und platziert mit `core.word_metric.score_word` —
derselbe Rahmen, den das automatische Lineal misst.

Der Stempel führt je Arm Name, Datei und **SHA-256** — ohne den benennt eine
Runde eine Datei, die seither umgeschrieben sein kann, und „der Kandidat hat
gewonnen“ zeigt auf nichts. Seit `sep04` schreibt jeder Arm zusätzlich seine
**`join_rules`** in die Einstellungen (welche Übergangsregeln beim Komponieren
an waren): eine Runde soll nie einen Composer-Default stillschweigend erben,
sonst vergleichen zwei Runden aus verschiedenen Wochen Dinge, die gleich
heißen.

### Ein Arm kann auch eine BAHN sein — dann ist die Frage wieder die Genauigkeit

Seit `sep07` (Runde 9, K-E) trägt der Wortmodus einen zweiten Erzeuger:
[`tracearm.py`](../../tools/humanbench/tracearm.py) nimmt einen
**gefolgten Kandidaten** — die `--candidate-out`-Datei des Tintenfolgers
oder jede andere `tools.tracebench`-Kandidatendatei — und legt die Bahn in
den Rahmen des eingefrorenen Fixture-Eintrags. Er komponiert nichts und
misst nichts; er rechnet einen Rahmen um, aus demselben Grund, aus dem
`wordarm` nicht misst.

Das ist **kein vierter Modus**, sondern derselbe Wortmodus mit einer
anderen Frage und einer anderen Anzeige, und beides folgt aus dem
Gegenstand:

* **Die Frage ist die Genauigkeit** („welche Linie folgt der Tinte
  besser?", §8), nicht die Echtheit. Ein Folger-Arm verschiebt, wo die
  Bahn über der Tinte der Platte läuft; eine komponierte Strichstärke, über
  die zu urteilen wäre, gibt es dort gar nicht. Die Reihenfolge aus §8 ist
  damit gewahrt und nicht umgangen: die Genauigkeitsfrage gilt, solange es
  eindeutige Fehler gibt, und ein Folger-Arm handelt von genau diesen. Sie
  ist deshalb **kein Schalter**: `build.py::draws_ink` liest an den Armen
  ab, ob überhaupt Tinte gezeichnet wird, und schreibt die Frage so in
  Umschlag UND Stempel; ein `--question` beim Rendern, das dem Umschlag
  WIDERSPRICHT, wird abgelehnt (es bleibt für Payloads von vor Format 3).
  Ein Ergebnistext kann damit nicht behaupten, eine Frage beantwortet zu
  haben, die die Runde nie gestellt hat (§7).
* **Beide Arme müssen dasselbe zeichnen.** Ein komponierter Arm gegen einen
  Bahn-Arm bricht den Bau ab, wie die Referenz-Prüfung daneben: die Seite
  verblasst und entcast dann nur EIN Panel, die Seiten wären also auf einen
  Blick unterscheidbar — und einer der beiden bekäme eine Frage gestellt,
  die er nicht beantworten kann.
* **Die Anzeige ist die Mittellinie mit Casing über der UNVERBLASSTEN
  Platte** — die Anzeige der Buchstabenrunden 01/02 (§3.5). Sie stellt sich
  von selbst ein: die Seite liest an `fills`/`widths` ab, ob ein Panel Tinte
  zeichnet, und ein Bahn-Arm hat weder das eine noch das andere. Der Grund
  ist derselbe wie in §8a umgekehrt — ein Saum um eine gefüllte Silhouette
  verfälscht ihr Gewicht, eine Haarlinie ohne Saum ist in fast schwarzer
  Tinte unsichtbar.

Was daraus folgt und beim Bauen bindet: **eine Bahn-Runde ist mit einer
Kompositions-Wortrunde nicht vergleichbar** (andere Frage, andere Anzeige,
anderer Gegenstand) — genau wie §8a das schon für die Buchstabenrunden
festhält. Und die Kopfzeile ihres Ergebnistextes sagt es: `VERGLEICH/n`,
nicht `ECHTHEIT/n`. Alles andere gilt unverändert: gemeinsames Bild,
Seitenzuweisung nur im Schlüssel, gespiegelte Wiederholungen,
Verdachtsklassen in `--strata`, verworfene und gezählte Einzelgänger.

### Eine Runde über eine schmale Klasse — der Wiederholungs-Boden und die Nullprobe

Konstruktionsregel aus der J5-Runde (`sep04`), notiert neben dem Fehler, der
sie ausgelöst hat: eine Runde, die nur die Wörter zeigt, die ein Kandidat
bewegt, kann **keine einzige blinde Wiederholung tragen**. Der Builder zieht
Wiederholungen ausschließlich aus dem Anfang der Folge und braucht danach
`min_gap` + 25 Bildschirme Platz (`REPEAT_JITTER`) — mit dem Wortmodus-Default
`--min-repeat-gap 15` bleibt der Kandidatentopf also bis 40 Wörter leer, und
selbst mit dem kleinsten sinnvollen Abstand liegt die Schwelle noch über 25.
Ohne sie hat die Runde gar keine Verlässlichkeitsschranke mehr (§3.2). Für die
J5-Klasse (22 bewegte Wörter) hieß das: gebaut wie geplant, gemeldet „0 von 6
platziert“, unbrauchbar als Reliabilitäts-Aussage — und zwar auch nach
`--min-repeat-gap 5`, denn 22 < 5 + 25.

Der Ausweg ist keine gesenkte Schranke, sondern **Nullproben**: Wörter, die
der Kandidat gar nicht berührt, deren beide Tafeln also **bit-identisch** sind.
Sie kosten fast nichts, heben die Runde über den Boden — und messen dabei
etwas, das keine andere Schicht misst: **ob der Beurteiler „kein Unterschied
erkennbar“ überhaupt benutzt.** Genau daran hing das LF11-Verdikt, dessen
Unentschieden-Anteil in jeder Lesart über der Schranke lag, ohne dass jemand
sagen konnte, wie viel davon die Antwortgewohnheit ist und wie viel die Sache.
Eine Nullprobe beantwortet das direkt: wer dort „links“ oder „rechts“ sagt,
antwortet auf einen Unterschied, den es nicht gibt.

Also: **eine Runde über eine schmale Klasse mischt Nullproben unter**, deklariert
sie als eigene Schicht in `--strata` (damit die Wiederholungen über die Klassen
UND die Nullprobe verteilt werden), und ihre Auswertung liest zwei Zahlen
nebeneinander — den Kandidatenanteil auf den bewegten Wörtern und die
Unentschieden-Quote auf den unbewegten.

**Nachtrag aus der gefahrenen Runde (`sep05`): wie viele Nullproben es sein
müssen, ist eine Rechnung und keine Geste.** Die Zahl der Wiederholungen, die
eine Runde überhaupt tragen kann, ist der Umfang des Zieltopfs von
`pick_word_repeats` — und der ist **`n − min_gap − REPEAT_JITTER`**, mit `n` =
alle beurteilten Einträge (bewegte plus Nullproben). Die J5-Runde nahm 22
bewegte Wörter plus 12 Nullproben, bat um 6 Wiederholungen und bekam gemeldete
**4** — genau 34 − 5 − 25. Sie war damit von der ersten Zeile an eine Runde
**ohne Adoptionsanspruch** (Auswerteplan unten, Schritt 1: unter
`MIN_PAIRED_REPEATS` = 6). Die Nullproben haben getan, wofür sie da sind (12
von 12 richtig als „kein Unterschied“ erkannt), nur eben zu wenige. Was sie
dabei zeigen, ist genau eine Sache und keine zweite: **die Antwortoption ist
benutzbar und wurde benutzt.** Ob ein Beurteiler sie bei FEINEN Unterschieden
zu oft wählt — die Frage, an der das LF11-Verdikt hing —, prüft eine
bit-identische Tafel nicht; wer identische Bilder richtig als gleich erkennt,
kann daneben eine milde Schwelle haben. Wer eine
Adoption aus einer schmalen Klasse heraus WILL, rechnet vorher:
**`bewegte + Nullproben ≥ MIN_PAIRED_REPEATS + min_gap + REPEAT_JITTER`**, bei
`--min-repeat-gap 5` also ≥ 36 Einträge; für die 22 bewegten Wörter der
J5-Klasse wären das 14 Nullproben gewesen statt 12. Zwei kosten nichts, und die
Kürzung nachträglich zu bemerken kostet die ganze Runde.

Für ein Ergebnis, das den bestehenden Zustand **stützt**, ist der Boden
dagegen nicht bindend: die Schranke verhindert, dass auf Münzwurf-Antworten
etwas UMGESTELLT wird, sie verlangt nichts dafür, es zu lassen. Eine solche
Runde wird als das gebucht, was sie ist — Evidenz, kein Instrument-Verdikt —
und stützt sich dabei auf die Prüfungen, die sie doch bestanden hat
(Arm-Übereinstimmung der Spiegelpaare, Nullproben, Drift).

**Und der Bau bricht ab, wenn die beiden Arme nicht gegen dieselbe Referenz
komponiert wurden** (`build.py::check_arm_scope`: Stil, `source_id`,
Fixture-Wurzel und der Export-Zeitstempel der Wurzel, jeweils gegeneinander und
gegen die gebaute Runde). Die ganze Behauptung einer Wortrunde ist, dass sich
die beiden Bilder in der Komposition unterscheiden und **in nichts sonst** —
zwei Fixture-Wurzeln tragen aber andere Ausschnitte, andere eingefrorene Slots
und andere Registrierungen. Ohne die Prüfung baut die Runde trotzdem: 63
Bildschirme, ein sauberes Verdikt, und ein Vergleich zweier Dinge, die nie
dieselbe Messung waren. Der gefährlichste Fall ist dabei nicht hypothetisch —
ein Arm über `suetterlin-1922-abb22` ist eine **andere Hand**, die die
Same-Hand-Disziplin ohnehin nie in denselben Satz lässt. Ein Arm, der gar
nichts über seine Referenz sagt, kann nicht geprüft werden und wird dafür auch
nicht abgelehnt — er wird gemeldet.

### Bänder, Klassen und Wiederholungen

Die Schwere-Achse des Kategorien-Modus („wie weit liegt der Fit von seiner
Tinte“) gibt es hier nicht; an ihre Stelle tritt **wie weit der Kandidat das
Wort bewegt hat** (`arm_gap`, symmetrisch, in x-Höhen). Der Grund ist §3.1s:
Bildschirme, auf denen sich nichts bewegt hat, sind genau die, an denen eine
stille Seitenneigung sichtbar wird — jeder Präfix muss sie erreichen.

Die **Wiederholungen** werden reihum über die **Verdachtsklassen** ausgeteilt
(`--strata`, Wort-ID → Klasse; ohne Angabe treten die Bänder an ihre Stelle
und der Builder warnt). Nach Häufigkeit ginge es ohnehin nicht — jedes Wort
kommt einmal vor. Gemessen wird damit nicht die Verlässlichkeit einer
Kategorie, sondern die **Seitenneigung**, und die Klassen sorgen dafür, dass
sie über die Runde streut statt in einer Wortsorte zu sitzen.

Zwei Voreinstellungen folgen dem Modus statt dem Schalter, weil ein Wortsatz
ein Viertel so groß und sein Ausschnitt viermal so groß ist wie im
Buchstabenmodus: **Mindestabstand 15** statt 40 (bei 40 + 25 Jitter ließe sich
in 63 Wörtern keine einzige Wiederholung platzieren) und **Zoom 2×** statt 4×
(bei 4× sprengt eine 75-Bildschirm-Runde die 16-MB-Grenze eines Artifacts).
Dass der kürzere Abstand hier vertretbar ist, liegt an der Spiegelung: sie —
nicht der Abstand — ist es, die das Urteil neu erzwingt (§8).

### Der Auswerteplan (vorregistriert, vor jeder Runde)

Fünf Schritte in bindender Reihenfolge, im Werkzeug
(`analyse.py::analyse_paired`) und nicht im Kopf des Auswertenden:

1. **Seiten-Verlässlichkeit zuerst.** Aus den gespiegelten Wiederholungen:
   zweimal derselbe **Arm** genannt heißt, die Buchstaben sind gekippt;
   zweimal dieselbe **Seite** heißt, sie sind es nicht. Unter
   `MIN_PAIRED_REPEATS` = 6 Paaren oder auf Münzwurf-Niveau
   (≤ 7/12 Arm-Übereinstimmung) **trägt die Runde keinen Adoptionsanspruch** —
   ein Arm-Anteil aus Antworten, die nach Position gegeben wurden, ist ein
   Münzwurf mit Prozentzeichen.
2. **Seitenbilanz.** Wie oft links gewonnen hat, gleich welcher Arm dort
   stand. Berichtet, nie entscheidend: die Saat verteilt die Arme gleichmäßig
   über die Seiten, eine Neigung verbreitert das Ergebnis also, sie verschiebt
   es nicht.
3. **Das Verdikt gegen die vorher gesetzte Schwelle:**
   **Adoption bei ≥ 60 % Kandidat unter den ENTSCHIEDENEN Bildschirmen und
   ≤ 25 % „kein Unterschied“ über alle.** Zwei Bedingungen, weil sie zwei
   Dinge fragen — „wenn ein Unterschied sichtbar ist, wer gewinnt?“ und „ist
   er oft genug sichtbar, um etwas zu ändern?“. Die Unentschiedenen stehen
   deshalb nur im zweiten Nenner; im ersten mitgezählt, bestraften sie
   dieselbe Tatsache zweimal. Beide Nenner werden gedruckt, damit niemand
   raten muss, welcher gemeint war.
4. **Je Verdachtsklasse** dieselben drei Zahlen, unter
   `MIN_PAIRED_PER_CLASS` = 8 als „zu wenig“ statt als Anteil. Vorregistriert
   und nicht hinterher gesucht: nach der stehenden Direktive zu asymmetrischen
   Befunden (2026-08-26) wird ein Verlierer **erst in Klassen zerlegt**, bevor
   er verworfen wird, und Teil-Adoption ist ein legitimer Ausgang — aber nur,
   wenn die Aufteilung vor den Zahlen dastand.
5. **Drift** über die Sequenz (Armmix, Unentschieden-Quote, Mediandauer), dann
   die Notizen wörtlich.

Was ein Ergebnis auslösen darf, ist damit ebenfalls vorab gesetzt: `adopt`
verlangt **beide** Schwellen UND die Vorbedingung aus Schritt 1. Eine Runde,
die die Schwellen auf unzuverlässigen Antworten reißt, liest sich im Bericht
als das, was sie ist, und nicht als Adoption. Und wie überall gilt §4: eine
rendernde Änderung braucht zusätzlich das A/B gegen die gemessene Tinte und
die Freigabe des Autors — das Menschenurteil ersetzt es nicht, es entscheidet
den Fall, in dem das Lineal indifferent ist.

**Beobachtung aus Runde 5 (`sep06`) — die Tie-Schranke misst die
Klassenmischung mit, und das ist ein VORSCHLAG, keine Regeländerung.** Der
Nenner von Schritt 3 ist „alle Bildschirme"; die Klassen aus Schritt 4
schneidet der Runden-Autor aber ausdrücklich so, dass eine davon **wenig oder
nichts** zu sehen bekommt — die Kontrollklasse per Konstruktion, eine
„schwache" Klasse per Vorhersage. Runde 5 hat damit 42,9 % Unentschiedene über
alles gerissen, während dieselbe Runde in der Klasse, für die die
Vorregistrierung Sichtbarkeit behauptet hatte, bei 9,7 % lag; 21 der 27
Unentschiedenen kamen aus der Klasse, in der die Pre-Reg „wahrscheinlich kein
Unterschied" geschrieben hatte. Die Gesamtquote hat dort also nicht die
Sichtbarkeit gemessen, sondern die Mischung, die der Plan selbst gewählt hat —
je größer man die vorhersagbar unsichtbare Klasse zieht, desto sicherer reißt
das Gate. Der naheliegende Vorschlag lautet: **die Tie-Schranke je Klasse
lesen und sie nur dort verlangen, wo die Vorregistrierung Sichtbarkeit
BEHAUPTET hat**, mit der Gesamtquote weiterhin gedruckt und berichtet.

Er wird hier **nicht** übernommen, und der Grund gehört daneben: eine
Schranke, die sich an der Klassendeklaration derselben Runde ausrichtet, ist
nachträglich weicher zu machen, indem man die Klassen anders schneidet — genau
der Nachstimm-Mechanismus, den die Vorregistrierungs-Praxis verhindern soll.
Wer den Vorschlag will, hebt ihn deshalb erst in einer eigenen Änderung dieses
Dokuments und bindet ihn an eine Bedingung, die vor den Zahlen prüfbar ist
(etwa: die Klassenschnitte und die Sichtbarkeits-Behauptung je Klasse stehen
committet in der Pre-Reg, und die Klasse mit der behaupteten Sichtbarkeit ist
vorab benannt). Bis dahin gilt die Schranke wie geschrieben — und eine Runde,
die sie nur über die Mischung reißt, sagt das im Bericht und legt die
Entscheidung dem Autor vor, statt sie sich selbst zu erteilen (so gebucht in
`messjournal.md` §14 „Übergänge J4 `sep06`").

**Beobachtung aus Runde 7 (`sep08`) — der Modus hat eine Sichtbarkeits-
schwelle, und sie ist am `arm_gap` ablesbar. Auch das ist eine BAU-Auflage,
keine Auswerteregel.** Runde 7 hat jede Vorbedingung genommen — 12
Wiederholungspaare, 10/12 gleicher Arm, Nullprobe 6 von 6 richtig — und den
Arm trotzdem nicht entschieden: 63,5 % „kein Unterschied", 39,1 % Kandidat
unter den entschiedenen, und in der Klasse, für die die Vorregistrierung
Sichtbarkeit BEHAUPTET hatte, 34,5 % Ties bei 47,4 % Kandidat. Der Grund
steht in der Runde: ihr Kandidat bewegt die Zeichnung im Median um
**0,0221 xh** und höchstens um 0,0681, während die starke Klasse der Runde 5
bei **0,1186 xh** begann und mit 9,7 % Ties entschieden wurde; innerhalb der
Runde tragen die entschiedenen Bildschirme 0,0311 xh Versatz und die
unentschiedenen 0,0146. Die Gegenprobe gehört daneben und begrenzt die
Aussage: INNERHALB der starken Klasse trennt der Versatz kaum noch (0,0382
gegen 0,0316), der Zusammenhang ist also zwischen den Klassen deutlich und
innerhalb einer schwach.

Daraus folgt **keine** Schranke — ein Mindest-`arm_gap` als Adoptionsgate wäre
dieselbe Nachstimmerei wie oben, nur mit einer anderen Zahl. Was folgt, ist
eine Auflage an den BAU einer Runde, prüfbar vor den Labels: **wer eine Klasse
„sichtbar" nennt, nennt in der Vorregistrierung den Versatz, bei dem er das
behauptet**, und begründet ihn an den bisher gemessenen Punkten (0,0221 xh →
34,5 % Ties · 0,1186 xh → 9,7 %). Eine Runde, die das nicht tut, kann als
wahrscheinlichstes Ergebnis „kein Unterschied" haben, ohne dass jemand das
vorher gesagt hätte — und verbraucht dann eine Urteilssitzung für eine Frage,
die die Anzeige nicht tragen kann. Der andere Ausweg ist nicht die Schranke,
sondern der Rahmen: eine Runde, die den Ort ZEIGT, an dem der Arm arbeitet
(ein Ausschnitt je Naht statt je Wort), wäre eine Änderung an diesem Dokument
und am Instrument — sie gehört vorher hierher, nicht hinterher, und ihre
Zahlen wären mit denen der Wortrunden nicht vergleichbar
(`messjournal.md` §14 „Übergänge J6 `sep08`", Rettungsweg 5).

**Beobachtung aus Runde 9 (`sep09`) — die Schwelle ist keine Eigenschaft des
VERSATZES allein, und die Auflage von oben gilt auch für BAHN-Runden.** Die
erste Bahn-Runde (K-E, Genauigkeitsfrage, Mittellinien-Anzeige) ist mit **44
von 44 „kein Unterschied"** ausgegangen — kein einziger entschiedener
Bildschirm. Die Erklärung der Runde 7 greift hier nicht: fünf der beurteilten
Wörter tragen einen Arm-Abstand auf oder über den **0,1186 xh**, mit denen
Runde 5 bei 9,7 % Ties entschieden wurde, bis **0,3221 xh** hinauf, und alle
fünf blieben unentschieden. Das Instrument war dabei intakt (Nullproben 6 von
6 richtig, 77 s bzw. 74 s Betrachtungszeit auf den beiden auffälligsten
Bildschirmen gegen 3 s im Median). Der gemessene Grund steht in der Autopsie
des §14-Eintrags: **beide Arme trugen dieselbe dominante Störung**, und der
Unterschied zwischen ihnen lag daneben.

Daraus folgt wieder **keine** Schranke, sondern eine zweite Hälfte der
Bau-Auflage, prüfbar vor den Labels: **wer eine Klasse „sichtbar" nennt, nennt
den Versatz UND den Rahmen, in dem dieser Versatz sichtbar wäre.** Eine
0,05-xh-Nadel ist bei Zoom 2× über einem ganzen Wort wenige Bildschirmpunkte
groß; und eine Runde, deren beide Arme denselben dominanten Defekt zeigen,
fragt nach einem Unterschied, den die Anzeige neben diesem Defekt gar nicht
tragen kann — sie verbraucht eine Urteilssitzung, gleich wie groß der
Arm-Abstand ist. Der Ausweg ist derselbe wie oben und heißt hier
Ausschnitt je Nadel statt je Wort (`messjournal.md` §14 „Kette K-E `sep09`",
Rettungsweg 3).

### Was der Modus NICHT liefert

* **Keine Prävalenz und keine Fehlerrate.** Er misst eine Richtung auf
  denselben Wörtern, wie §8.
* **Keine Vergleichbarkeit mit den Buchstabenrunden** — andere Frage, andere
  Darstellung, anderes Objekt.
* **Kein Urteil über die Genauigkeit.** Wer wissen will, welche Zeile näher an
  der Tinte liegt, fragt das Lineal; die beiden können einander sogar
  zuwiderlaufen (§8).

### Grenzen dieses Modus

* **Ein Beurteiler, und er ist der Autor des Kandidaten.** Die Blindheit deckt
  ab, welche Seite welcher Arm ist — nicht, dass er eine Erwartung hat.
  Abkühlabstand zu eigenen Nachfahrungen einhalten.
* **Die Vorlage darunter ist Maßstab und Verzerrung zugleich.** Ein Kandidat,
  der der Platte näher kommt, kann „echter“ aussehen, *weil* er sie trifft —
  also genau die Genauigkeitsfrage in der Echtheitsfrage. Der Kopftext sagt es
  dem Beurteiler; eine Runde, die es prüfen will, braucht einen zweiten Block
  ohne Hintergrund und darf ihn nicht mit diesem mitteln.
* **63 Wörter sind die ganze Grundgesamtheit.** Es gibt keine Rückhaltemenge
  (§3.3) — was auf dieser Wurzel entschieden wird, ist auf ihr entwickelt
  UND bestätigt. Ein Bestätigungssatz müsste aus einer anderen Wurzel kommen
  (`abb22` ist eine andere Hand und darf nicht dazugemittelt werden).
* **Die Klassen sind eine Behauptung des Runden-Autors**, keine Messung. Sie
  gehören mit ihrer Begründung in den Plan, sonst ist die klassenweise Lesart
  aus Schritt 4 eine nachträgliche Idee.

---

## 8b. Der Streifen-Modus — die Kalibrierfrage der Tintentreue

**Angelegt 2026-09-20, vor der Runde und nicht nach ihr** — das ist der
Nachzieh-Anlass im Kopf dieser Datei, wörtlich: eine Runde, deren Aufbau vom
Beschriebenen abweicht, gehört vorher hierhin. Gegenstand ist die EINE blinde
Kalibrierung je Hand, die die geborgten Schwellen der
**Tintentreue** ersetzt (Autor-Entscheid Q10 b vom 2026-09-18;
`messjournal.md` §14 „Tintentreue `sep20`" führt die acht Startwerte samt
Herkunft, „Tintentreue-Kalibrierung `sep20`" die Vorregistrierung der Runde).
Keine der acht Zahlen ist an der Hand gemessen, über die sie urteilt; die
stärkste hängt an einem bekannten Abdeckungsversagen, die schwächste an gar
keiner Messung.

### Warum ein Nachbau und keine Konfiguration

Vier Eigenschaften des bestehenden Instruments passen nicht, und jede einzelne
wäre schon ein Grund:

* **Die Wurzel.** `build.py` schneidet seine Ausschnitte aus einer
  Wortbank-Fixture-Wurzel (`--fixtures`) und weist ein Verzeichnis ohne
  `manifest.json` ab. Die Streifen-Pixel liegen in gar keiner Fixture-Wurzel:
  sie stehen ausschließlich in der geteilten Datenbank und im gitignorierten
  lokalen Speicher, und der einzige zulässige Weg zu ihnen ist das LESEN über
  die admin-gegatete API (`tools/eigenhand/apiclient.py`,
  `tools/eigenhand/store.py`).
* **Die Taxonomie.** Sechs Fit-Kategorien gegen **drei** Ampelstufen. Eine
  Abbildung „`A`+`W` → folgt teils" wäre eine Behauptung, die niemand
  gemessen hat, und sie käme genau dort in die Rechnung, wo diese Runde eine
  Zahl setzen soll.
* **Der Gegenstand.** Dort ein BUCHSTABE im Federweg eines Vorlagen-Wortes,
  hier ein **Wortkasten der eigenen Hand** mit der Bahn, die ein Folger über
  seine Tinte gelegt hat. Ein Streifen trägt per Doktrin keine Referenzspur
  (`../proposals/eigenhand-erfassung.md` §12, Prüfstein 2) — es gibt nichts,
  wogegen der Abstand gemessen werden könnte, und genau deshalb urteilt hier
  ein Mensch.
* **Die Veröffentlichung.** Eine humanbench-Seite wird als Artifact
  veröffentlicht (§5, Schritt 3). Eine Streifen-Seite trägt die reservierten
  eigenen Pixel und darf das nie (§8b, Regel 1).

Geteilt wird deshalb genau das, was ohne Annahme über den Gegenstand gilt:
**die Seite** (`tools/humanbench/page.py`, ein vierter Kategoriensatz neben
den bestehenden) mit Casing, Zeitnahme, Wiederaufnahme und Ergebnisformat.
Der Bauer ist ein Geschwister und wohnt bei den Pixeln, die er liest:
`tools/eigenhand/tintentreue_calibration.py`.

### Die Frage

> **Folgt die gezeichnete Bahn der Tinte dieses Kastens?**

Eine Genauigkeitsfrage, kein Echtheitsurteil (§8): beurteilt wird die BAHN
gegen die Tinte, unter der sie liegt, nie die Schrift selbst. Der Kasten ist
die Handschrift des Autors — ob sie ihm gefällt, ist der **Befund**
(`core/eigenhand/befund.py`) und eine andere Frage über dasselbe Bild. Die
beiden dürfen nie zusammengeworfen werden: „sauber geschrieben, schlecht
gefolgt" ist der häufige Fall, nicht die Ausnahme.

### Die Kategorien

Ein Kasten bekommt **genau eine Stufe** und beliebig viele **Merkmale**. Die
Stufe ist das Urteil; ein Merkmal sagt nur, welcher Sensor es hätte sehen
müssen. Im Code: `tools/humanbench/page.py::STRIP_CATEGORIES`.

| Kürzel | Taste | Beschriftung | Art |
|---|---|---|---|
| `F` | 1 | Folgt | Stufe |
| `T` | 2 | Folgt teils | Stufe |
| `N` | 3 | Folgt nicht | Stufe |
| `X` | 4 | Nicht beurteilbar | Stufe (Ausschluss) |
| `O` | 5 | Tinte ohne Bahn | Merkmal |
| `P` | 6 | Bahn auf leerem Papier | Merkmal |
| `A` | 7 | Absetzer falsch | Merkmal |
| `H` | 8 | Sprünge und Haken | Merkmal |
| `U` | 9 | Unsicher | Modifikator |

* **`F` — Folgt.** Die Bahn liegt über die ganze Länge auf der Tinte, in der
  Reihenfolge, in der die Hand geschrieben hat. Keine Stelle, die man
  markieren würde.
* **`T` — Folgt teils.** Erkennbar dieselbe Schrift, aber mit einer Stelle,
  die man zeigen kann: ein Stück Tinte bleibt unbesucht, ein Stück Bahn liegt
  auf Papier, ein Absetzer sitzt falsch. Der Kasten bleibt als Nachweis
  brauchbar; er ist keine Vorlage.
* **`N` — Folgt nicht.** Die Bahn beschreibt nicht mehr, was da steht — ein
  ganzer Zug fehlt, die Reihenfolge ist eine andere, die Linie läuft über
  Papier von Buchstabe zu Buchstabe.
* **`X` — Nicht beurteilbar.** Kein Schweregrad, sondern ein **Ausschluss**,
  genau wie `K` in §2: der Ausschnitt zeigt die falsche Stelle, die Tinte ist
  zu blass, der Kasten ist leer geblieben. Solche Kästen fliegen aus jeder
  Auswertung; sie sind eine Aussage über den Streifen, nicht über die Bahn.
* **`O` · `P` · `A` · `H` — die vier Merkmale.** Sie **addieren sich** und
  löschen die Stufe NICHT: „folgt teils, weil ein Stück Tinte unbesucht
  bleibt" ist eine Antwort, „folgt nicht, und zwar wegen zweier Dinge"
  ebenfalls. (Im Fit-Modus löscht eine Fehlerart das `G` — dort schließen
  sich „gut" und „Fehler" aus. Hier nicht, denn die Stufe IST das Urteil.)
* **`U` — Unsicher** (Modifikator, kombinierbar mit allem): wie in §2, und
  ausgewertet wird wie dort **zweimal**, mit und ohne.

### Die Abbildung auf die drei Stufen

Sie ist **nicht** interpretativ, und das ist Absicht: die Stufe, die der
Mensch setzt, IST die Stufe, gegen die die Ampel gehalten wird. Die Merkmale
tragen die zweite Abbildung — je Merkmal genau ein Sensor:

| Urteil | Ampel (`core/eigenhand/tintentreue.py`) |
|---|---|
| `F` | `folgt` |
| `T` | `folgt teils` |
| `N` | `folgt nicht` |
| `X` | fällt aus jeder Auswertung |
| `O` | Sensor **Tinte ohne Bahn** (`ink_unvisited_share`) |
| `P` | Sensor **Papier-Exkursion** (`paper_excursion_xh`) |
| `A` | Sensor **Absetzer (Bahn)** (`paper_lifts + 1` gegen `body_runs_expected`) |
| `H` | Sensor **Sprünge und Haken** (`jumps + hairpins`) — heute ohne Grenze |

Zwei Lücken sind benannt statt gefüllt:

1. **`AIoU` hat kein Merkmal.** Das Flächenmittel sieht `O` und `P` noch
   einmal und unschärfer (es ist in `SENSOR_ORDER` deshalb hinter beiden);
   eine eigene Frage danach wäre dieselbe Beobachtung ein zweites Mal
   gezählt. Seine Grenze wird aus der **Stufe** abgeleitet, nicht aus einem
   Merkmal — und das ist die schwächste Ableitung der Runde.
2. **`H` hat ein Merkmal, aber keine Grenze.** Sprünge und Haken werden heute
   gelesen und angezeigt und bewerten nicht, weil ihnen ein Anker fehlt
   (§14 „Tintentreue `sep20`"). Das Merkmal ist genau der Versuch, ihnen
   einen zu geben; ob es reicht, entscheidet der Auswerteplan und nicht der
   Wunsch.

### Die Konstruktionsregeln des Streifen-Modus

Was aus §3 unverändert gilt, steht dort und wird hier nicht wiederholt:
kartografisches Casing (3.5), Zeitnahme (3.9), Wiederaufnahme (3.10), nichts
Identifizierendes im Payload (3.8). Sechs Regeln sind neu oder anders.

**1. Die Seite bleibt lokal.** Sie wird nicht als Artifact veröffentlicht,
nicht committet und nicht verschickt: ihre Ausschnitte sind die reservierten
eigenen Pixel (`../proposals/eigenhand-erfassung.md` §8, `quellen-und-rechte.md`
§5). Das ist der einzige Schritt, in dem sich diese Runde vom Ablauf in §5
unterscheidet — geöffnet wird die Datei, die der Bau geschrieben hat.

**2. Der Ausschnitt ist der Kasten des Servers, nicht ein eigener.** Das Bild
kommt als fertiger Wort-Crop aus der API (`?box=<n>&lineatur=ohne`, Flecken
per Vorgabe entfernt), und die Bahn wird mit dem Rechteck DESSELBEN Kastens
(`rect_px`) in den Crop gerechnet. Zwei Arithmetiken für dieselbe Kante wären
die stille Variante des Fehlers aus 3.6a: die Bahn läge um ein paar Pixel
versetzt über fremder Tinte, und der Beurteiler meldete einen Fehler, den die
Bahn nicht hat. Der Bau prüft darum die Bildmaße gegen das Rechteck und
bricht bei Abweichung ab.

**3. Absetzer werden als Absetzer gezeichnet** — wie 3.6, eine Ebene tiefer:
eine Bahn ist eine LISTE von Zügen, und jeder Zug ist eine eigene Polylinie.
Überbrückt gezeichnet zeigte die Seite einen Strich, den die Hand nie gemacht
hat, und das Merkmal `A` bekäme seine Positiven vom Zeichner.

**4. Die Stichprobe wird nach der VORLÄUFIGEN Stufe geschichtet** und reihum
ausgeteilt, mit gesätem Mischen innerhalb der Schicht (3.1). Grund ist
derselbe wie dort — jeder Präfix deckt die Bandbreite ab —, plus einer, der
hier dazukommt: ohne Schichtung besteht eine Runde über eine eingespielte
Hand fast nur aus grünen Kästen, und die Grenze, die gesucht wird, liegt
gerade dort, wo keine Fälle sind. **Jede Austeil-Runde wird vor dem Anhängen
noch einmal gemischt**, und das ist kein Schönheitsschritt: reihum in
Bandreihenfolge ausgeteilt, hieße Bildschirm 1 grün, 2 gelb, 3 rot und wieder
von vorn — die Position nennte genau die Stufe, die der Beurteiler nicht
sehen darf. So bleibt jeder Präfix bis auf einen Kasten stufen-ausgewogen,
und die Reihenfolge verrät nichts. Was die Schichtung kostet, ist benannt:
die **Prävalenz der Runde ist keine Aussage über die Hand** — und deshalb
wird die Falsch-Grün-Rate (Gate (C)) über die **ampelgrünen** Kästen gelesen
und nicht über alle, denn nur die erste Zahl ist gegen die Ziehung
unempfindlich. Ungemessene Kästen (jeder graue Zustand, jeder Skip-Eintrag)
kommen gar nicht erst in die Grundgesamtheit — es gibt an ihnen nichts zu
kalibrieren. Der Rest ist die **Rückhaltemenge** (3.3) und wird mit `--only`
bestätigt, nicht neu gewürfelt — sie ist dabei ausdrücklich **nicht**
stufen-ausgewogen: ausgeteilt wird aus jedem Band, bis eines leer ist, und
eine Stufe, von der die Hand nur eine Handvoll Kästen hat, kann der Durchgang
vollständig aufbrauchen. Keine Quote könnte Fälle herbeizaubern, die es nicht
gibt; darum druckt der Bau die Rückhaltemenge **je Stufe** und warnt, wenn
eine leer bleibt — dann ist vor dem Beurteilen bekannt, dass jene Grenze
hinterher nicht bestätigt werden kann.

**5. Die Wiederholungen sind nach STUFE geschichtet, nicht nach Häufigkeit.**
Die Regeln aus 3.2 gelten sinngemäß (Mindestabstand plus Zufallsversatz,
damit die Wiederholung neu beurteilt und nicht erinnert wird); die
Glyph-Häufigkeitsregel und die Ausschlussliste entfallen — jedes Wort kommt
einmal vor, und einen bekannt kaputten Buchstaben gibt es hier nicht. Die
Schichtung über die Stufen ist die Lehre aus der ersten Runde in 3.2: eine
Verlässlichkeit, die nur aus Einigkeit über die grünen Kästen stammt, sagt
über die Grenze nichts.

Der **Provenienz-Stempel** (§7) trägt zusätzlich die acht Schwellen, unter
denen geschichtet wurde. Ohne sie ist die Ziehung der Runde nicht
rekonstruierbar, sobald die Zahlen ersetzt sind — und ersetzt zu werden ist
ihr Zweck. `analyse` liest sie **aus dem Stempel** und nie aus dem laufenden
`SCHWELLEN_JE_HAND`: hat der Autor einmal kalibriert, wäre der lebende Satz
nicht mehr der, unter dem gezogen wurde, und der Bericht nennte die NEUEN
Zahlen „geborgt".

**6. Die Ergebnisdatei gehört zu EINEM Bau.** Ihre Kopfzeile trägt die Hand
und einen Inhalts-Digest des Baus, nicht nur die Rundennummer — jede Hand hat
eine Runde 1, jeder Neubau vergibt dieselben `S###`/`R##`-Kennungen, und eine
Datei aus der falschen Runde bestünde eine Kennungsprüfung Bildschirm für
Bildschirm. Zusätzlich wird die Zahl `geprueft=` gegen die gelesenen Zeilen
gehalten: eine abgeschnittene Einfügung ist eine kurze Runde, keine
vollständige.

### Der Auswerteplan (vorregistriert, vor den Labels)

Die Reihenfolge ist Code
(`tools/eigenhand/tintentreue_calibration.py`, Unterbefehl `analyse`), damit
sie nicht nachträglich umgestellt werden kann:

1. **Verlässlichkeit zuerst.** Über die Wiederholungspaare die
   Selbst-Übereinstimmung der STUFE, exakt und „höchstens eine Stufe
   daneben". Unter der vorher genannten Schranke wird **keine Schwelle
   gesetzt** — dann ist das Urteil unscharf, nicht die Zahl.
2. **Besetzung.** Wie viele Kästen je Stufe. Eine Stufe unter der
   Mindestbesetzung bekommt „zu wenig Daten", und jede Grenze, die sie
   tragen müsste, bleibt geborgt.
3. **Die Abbildung anwenden**, `X` ausschließen, `U` zweimal rechnen.
4. **Die Ampel gegen den Menschen** — Übereinstimmung, Monotonie und die
   **Falsch-Grün-Rate**, gerechnet gegen die vorläufigen Schwellen. Letztere
   wird zweimal gedruckt: über die **ampelgrünen** Kästen (so liest Gate (C)
   sie, weil nur diese Zahl gegen die Schichtung unempfindlich ist) und über
   alle gewerteten. Dazu, als eigener Schritt 4b, **Gate (B)**: wie viele der
   30 Kästen jeder der vier bewerteten Sensoren BENENNT — ein Sensor ohne eine
   einzige Nennung ist ein toter Zweig, und zwei davon töten die Runde. Das
   sind die Gates (A)–(C) des Eintrags „Tintentreue `sep20`"; sie entscheiden,
   ob überhaupt kalibriert wird oder ob der SENSORSATZ das Problem ist. Sie
   entscheiden es **im Code**: feuert eines ihrer Kill-Kriterien — oder (F),
   oder ist die Runde kürzer, als sie gezogen wurde —, bricht `analyse` hier
   ab, nennt jeden Grund einzeln und druckt **keinen** Block. Ein
   einfügefertiger Vorschlag unter einem gerissenen Gate wäre die eine Weise,
   in der dieses Werkzeug Schaden anrichten könnte.
5. **Die Grenzen je Sensor**, nach einer Regel ohne freien Parameter:
   die grüne Grenze ist das 90-%-Quantil der Lesungen über die als `F`
   beurteilten Kästen, die gelbe dasselbe über `F` ∪ `T` (bei AIoU, wo größer
   besser ist, die 10-%-Quantile von unten). Gerundet wird auf zwei
   Nachkommastellen in die **strengere** Richtung, weil ein falsches Grün die
   einzige Sorte Fehler ist, die Arbeit am falschen Ort erzeugt. Eine Grenze,
   die dabei nicht mehr strenger ist als ihre gelbe, wird **verworfen** statt
   geglättet — Gleichstand eingeschlossen, denn ein gelbes Band der Breite
   null wäre eine zweistufige Ampel; der geborgte Wert bleibt dann stehen und
   wird als solcher berichtet. Der Absetzer ist eine Regel und kein Quantil: seine gelbe
   Grenze fällt von ±1 auf 0, wenn mindestens fünf Kästen genau eine
   Abweichung tragen und die Mehrheit davon `N` heißt.
6. **Sprünge und Haken**, als benanntes offenes Stück: eine Grenze wird nur
   VORGESCHLAGEN, wenn mindestens fünf Kästen `H` tragen und die Lesungen der
   `H`-Kästen sich mit den übrigen nicht überlappen. Sonst bleibt der Sensor
   ungewertet — eine Grenze ohne Anker ist das eine, was eine Vorregistrierung
   verhindern soll.
7. **Ein Satz, ein Datum.** Die Zahlen werden als EIN datierter Satz
   übernommen (`SCHWELLEN_JE_HAND`), nie einzeln nachjustiert, nachdem
   sichtbar wurde, welchen Kasten eine kippt. Das Etikett „vorläufig" fällt
   dabei nur mit dem VOLLSTÄNDIGEN Satz — bleibt eine Grenze geborgt, bleibt
   es stehen, sonst behauptete der Satz eine Kalibrierung, die für einen Teil
   seiner Zahlen nicht stattgefunden hat. Die Übernahme selbst ist ein Schritt
   des Autors und trägt ihren eigenen §14-Eintrag.

### Was der Modus NICHT liefert

* **Keine Abdeckungsmatrix.** Vier Merkmale gegen vier Sensoren, 30 Kästen —
  das trägt eine Grenze, keine AUC-Tabelle.
* **Keine Aussage über die Hand.** Die Stichprobe ist nach der vorläufigen
  Stufe geschichtet; die Prävalenz der Runde ist eine Eigenschaft der
  Ziehung.
* **Keine Vergleichbarkeit zwischen Händen.** Die Schwellen sind an EINE Hand
  kalibriert; eine hand-übergreifende Verteilung wäre derselbe Fehler wie ein
  gemeinsamer `bench_loss`.
* **Keine Bench-Zahl.** Nichts aus dieser Runde erscheint in einem
  Bench-Report, und keine Fixture-Wurzel wird dafür angefasst.

### Grenzen dieses Modus

* **Der Beurteiler hat die Schrift selbst geschrieben.** Die Blindheit deckt
  ab, welchen Sensor die Ampel gesetzt hätte — nicht, dass er seine eigene
  Hand wiedererkennt. Deshalb ist die Frage ausdrücklich auf die BAHN gestellt
  und nie auf die Schrift.
* **Die Stufenwörter sind die der Ampel.** Das ist gewollt (nur so ist das
  Urteil vergleichbar) und zugleich ein Anker: der Beurteiler übernimmt einen
  Wortschatz, den er nicht erfunden hat. Was er dabei NICHT sieht, sind die
  Zahlen und die Stufe der Maschine — die liegen im Schlüssel.
* **30 Kästen sind wenig.** Sie tragen eine Grenze in der Größenordnung, in
  der sie heute geraten ist, und keine zweite Stelle hinter dem Komma. Wer
  schärfer will, braucht mehr Fassungen, nicht mehr Rechnung.
* **Ein Sensor ohne Merkmal bleibt an der Stufe hängen** (AIoU, oben). Fällt
  seine Grenze auffällig aus, ist das ein Grund für eine eigene Runde, kein
  Grund für einen Handgriff an der Zahl.

---

## 9. Bekannte Grenzen

* **Die gelabelten Vorkommen sind die Überlebenden.** Sie stammen aus den
  gespeicherten Fits, also aus dem, was die Ernte behalten hat: Was nie
  geerntet wurde oder was ein Gate abgelehnt hat, ist nicht darunter. Eine an
  diesem Satz kalibrierte Kennzahl gilt für frisch Geerntetes **nur unter
  Vorbehalt** — dort ist die Verteilung breiter, und die schlimmsten Fälle
  fehlen hier konstruktionsbedingt. (Deshalb ist die Gate-Validierung aus §1
  eine Aussage über *behaltene* Vorkommen, nicht über verworfene.)
* **Die Breite wird nicht beurteilt.** Dargestellt ist die Mittellinie; der
  Schwellzug (`half_widths`) kommt nicht vor. Eine Runde, die ihn mitfragen
  will, muss ihn als **zweite** Darstellung zeigen und mit eigener Kategorie
  fragen, ohne das Centerline-Urteil zu verändern — sonst ist die
  Vergleichbarkeit mit der Vorrunde dahin. Der **Wortmodus** (§8a) zeichnet
  die Tinte und sieht die Strichstärke damit; er ist genau deshalb eine
  eigene, mit den Buchstabenrunden nicht vergleichbare Messung und keine
  Erweiterung dieser hier.
* **Ein Buchstabe je Bild, nie ein ganzes Wort.** Fehler, die dem Wort gehören
  (Registrierung, x-Höhe, die Naht zwischen zwei Buchstaben), erscheinen als
  Häufung von Einzelurteilen und müssen erschlossen werden. Für den
  **paarigen** Fall ist das seit dem Wortmodus (§8a) behoben — dort ist das
  Wort das Objekt; für den **Kategorien**-Durchgang steht es offen, und ein
  Wort-Übersichtsbildschirm mit eigener Kategorie bliebe der Weg dorthin.
* **Ein einziger Beurteiler.** Gemessen ist die Übereinstimmung des Autors
  **mit sich selbst**. Übereinstimmung zwischen Personen ist nicht gemessen,
  und die Kategorien sind nie an einem Fremden erprobt worden — der Grund,
  warum die operativen Definitionen in §2 so ausführlich ausfallen.
* **Die Kategorien sind nicht disjunkt.** Fehlerarten treten gemeinsam auf.
  Zeigen Wiederholungen oder Ko-Vorkommen, dass zwei nicht trennbar sind,
  werden sie als **Vereinigung** ausgewertet (`analyse.py --union W,B`, eine
  eigene Spalte neben den Einzelkategorien): Verwechselbarkeit kostet dann
  Auflösung, statt die Aussage zu zerstören. In Runde 01 war der Rückfall
  nicht nötig — `W ∩ B` lag bei 20 % der Vereinigung und die Wiederholungen
  waren einig —, er gehört aber zum Plan und nicht ans Ermessen der Auswertung.
* **Gemessen wird Sichtbarkeit, nicht Wichtigkeit.** Eine Fehlerart, die der
  Beurteiler zuverlässig erkennt, muss nicht die sein, die das geschriebene
  Wort verdirbt. Was ein Befund auslösen darf, entscheidet der Plan (§4) —
  nicht die Größe einer Kategorie.

---

## 9a. Der Leitsatz: das Auge misst Stetigkeit, die Lineale messen Abstand

Zwei Wortrunden hintereinander sind gegen die automatischen Zahlen
ausgegangen — Runde 5 gab 34 : 2 einem Arm, den kein Lineal bevorzugte,
Runde 6 gab 20 : 1 der Basis gegen eine Regel, die JEDES Gate bestanden
hatte. Danach hat der Autor benannt, worauf er beim Urteilen tatsächlich
sieht (2026-09-06, wörtlich):

> „Direkt ins Auge stechen Übergänge, die mitten im Übergang Wackler drin
> haben oder in einem Punkt einen Knick haben, weil sie von 30° Steigung
> plötzlich auf 40° wechseln und davor und danach eine perfekte Linie
> haben. Es kommt nicht so auf den genauen Winkel an, ob es wirklich
> gerade ist oder der Kreis einen Radius von x oder y hat — die
> plötzlichen Änderungen an Stellen, wo sie nichts zu suchen haben, weil
> da kein Richtungswechsel ist, fallen extrem als unnatürlich auf."

Das ist kein Geschmacksurteil, sondern eine Aussage über die gemessene
Größe, und sie erklärt beide Runden auf einmal. Das Auge liest die
**Stetigkeit** von Tangente und Krümmung zwischen zwei Duktus-Ereignissen.
Die Lineale, die ein komponiertes WORT beurteilen, lesen **Abstand**:
`bench_loss` ist ein Chamfer gegen das Proben-Skelett, `dtw_xh` ein
Punkt-zu-Punkt-Abstand, `dconn`/`dspan` eine Verbinder-Formdistanz. Ein
Knick und ein glatter Bogen durch dieselben zwei Endpunkte bekommen von
allen dieselbe Zahl. (Referenzfreie Formterme gibt es — Glätte,
Eckenschärfe, Kollinearität der Natürlichkeitsmetrik —, aber am einzelnen
BUCHSTABEN, nicht an der Naht zwischen zweien.)

Drei Folgerungen, die für jede weitere Runde gelten:

* **Ein bestandenes Gate ist kein Freibrief.** Runde 6 ist der Beleg: die
  Apex-Übergabe ersetzte einen konkaven Anstrich durch eine Gerade und
  verlor 0,015–0,040 xh Pfeilhöhe, während jede Distanzzahl unauffällig
  blieb. Eine Regel, die eine Form GLÄTTET, muss vor dem Auge bestehen,
  nicht nur vor dem Lineal.
* **Der genaue Wert ist zweitrangig, die plötzliche Änderung nicht.** Eine
  Runde darf ihre Klassen nicht nach Winkel- oder Radiuswerten schneiden,
  wenn die Frage die Echtheit ist; sie muss nach dem schneiden, was die
  Regel an Stetigkeit ändert.
* **Die zwei Fehlerklassen `W` (Gewackel) und `E` (Knick nur am Rand)
  sind die Taxonomie-Seite genau dieses Satzes.** Sie stehen seit Runde 01
  im Instrument, ohne dass eine Zahl sie je gespiegelt hätte.

Seit `sep06` gibt es die geometrische Gegenseite: der
**Unstetigkeits-Sensor** (`tools/wordbench/continuity.py`) misst Knick,
Wackler und Pfeilhöhe an jedem Punkt der komponierten Mittellinie, der
keine Landmarke ist — als Report-Spalte, abgenommen an genau diesen beiden
Runden. Was er dort kann und wo er blind bleibt, steht in
[`messjournal.md`](messjournal.md) §14 („Übergänge S2"); ein Lineal ist er
nicht, und dieser Abschnitt macht ihn zu keinem.

---

## Querverweise

- [`qualitaetsmetrik.md`](qualitaetsmetrik.md) — die automatischen Metriken,
  gegen die die Urteile gehalten werden, dazu die Befunde der Kategorien-Runden
  01/02 (§9–§10); die Befunde aller späteren Durchgänge stehen in
  [`messjournal.md`](messjournal.md) §14, die Methode hierher
- [`werkzeuge.md`](werkzeuge.md) — Einstieg in die Dev-Tools unter `tools/`
- [`quellen-und-rechte.md`](quellen-und-rechte.md) §5 — der
  Open-Core-Vorbehalt, aus dem §6 folgt
- [`glossar.md`](glossar.md) — Fachbegriffe und Kennzahlen
- [`../proposals/optimierungs-werkbank.md`](../proposals/optimierungs-werkbank.md)
  — Stufen- und Rollen-Doktrin: wo ein menschliches Urteil Grundwahrheit
  schafft und wo Generiertes nur markiert, nie von Hand geflickt wird
