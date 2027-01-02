# Tintenfolger: der Prüfstand und die zwei Routen zur Wortbahn

> **Status (2026-09-13): teil-umgesetzt.** Das Duell ist komplett
> gemessen und §7 in Arbeit; **der Standard-Folger der Kampagne ist seit
> dem Autor-Entscheid A45 (2026-09-12) der Tintenpfad** (§4d,
> [`../reference/verfahren-tintenpfad.md`](../reference/verfahren-tintenpfad.md),
> §14 „Tintenpfad-Adoption `sep12`") — die Kette bleibt Baustein und
> messbare Route, aber nicht mehr die Duell-Basis. Daneben adoptiert:
> Kette **v5** (`aug26`),
> Lotse **v0.17** (`aug20`), die Lineal-Stände **v2.1** (`aug16`) /
> **L-U** (`aug26`) und die Laufform **LF11** („glatte Zeile", `sep02`,
> auf Autor-Entscheid nach der ersten humanbench-Wortrunde) — deren
> Zeilen seit dem **LF12**-Write (`sep05`) aus den Vorkommen des
> heutigen Ketten-Stands stammen. Der Ist-Stand mit Zahlen steht im nächsten
> Abschnitt „Stand der Kampagne“, die stehenden Rettungswege in §7.9,
> die offenen Arme und Autorenschritte in §7.11. Zahlen und
> Vorregistrierungen wohnen ausschließlich in
> [`../reference/messjournal.md`](../reference/messjournal.md)
> §14 (Register im Kopf der Sektion), die Routen-Ledger in
> [`../reference/verfahren.md`](../reference/verfahren.md).
> Historischer Kopf (2026-08-15): Alle Stufen der Leiter sind gemergt
> (#337–#356): die
> Baseline eingefroren (`dtw_xh` 0,062 med, Strukturzähler v2.1),
> die Arme ①⑤⑥⑥b⑨ gemessen (alle ehrliche Negative; Route-A-Fazit
> aus Arm ⑨: der Kettenfit steht am struktur-sicheren Optimum DIESER
> Formulierung), Route G als prior-freie Kontrolle (dtw 0,82 = 13×
> Kette — was der Duktus-Prior kauft), InkSight-T0 roh gemessen
> (derender 0,096 = 1,5× Kette, Kreuzungen sauberer, Retraces
> verloren). Kein `FOLLOW_*`-Default adoptiert — dieser Satz galt bis
> Kette v4 (`aug21`) und ist seit v5 (`aug26`) überholt: der ganze
> Wächter-Stack IST der Default.
> Ursprünglicher Plan-Kopf: Dieses
> Doc ist der fortschreibbare Plan zum §6-Nachtrag „Tintenfolger" in
> [`../research/bildsynthese-und-stiftbahn.md`](../research/bildsynthese-und-stiftbahn.md):
> das automatische Nachfahren der Wortproben (heute der Stage-B-Kettenfit)
> soll messbar besser werden, gemessen an einem manuell nachgefahrenen
> Referenzsatz — und zwei Routen treten dabei gegeneinander an. Baseline-
> Zahlen und Rundenergebnisse werden in
> [`../reference/qualitaetsmetrik.md`](../reference/qualitaetsmetrik.md)
> (neuer §14) geführt; dieses Doc trägt Plan, Stand und Entscheidungen.
> Jede Behauptung über Fremdsysteme/Metriken wurde in einer Recherche-Runde
> (2026-08-14, vier parallele Web-Agenten) gegen die Primärquellen geprüft;
> die Korrekturen sind eingearbeitet und unter „Verworfen / korrigierte
> Annahmen" festgehalten. **Seit `sep11` stand daneben ein Kandidat:** der
> **Tintenpfad** (Tinte zuerst, Buchstaben danach; §4d, verfahren-tintenpfad.md,
> §14 „Welle" + „Tintenpfad-Arme") — seit `sep12` adoptiert und Standard.

## Stand der Kampagne (2026-09-13)

Eine Seite, damit der aktuelle Stand nicht erst aus 6 200 Zeilen §14
zusammengelesen werden muss. **Jede Zahl hier ist ein datiertes Zitat**
— ihr Beleg wohnt im genannten §14-Eintrag, ihr Routen-Ledger auf der
Verfahrensseite; geändert wird sie nie hier.

> **Lineal.** `tools/tracebench` auf dem eingefrorenen dev-19-Satz
> (append-never), Strukturzähler **v2.1** (`aug16`), Marken-Kappe
> **1,5 xh** seit L-U (`aug26`). Wort-Lineal: Wörter **0,108339** ·
> Paare **0,148236** (Re-Baseline `sep10`, der `d`-Zeilen-Write;
> Wurzeln `a4eb48420ccb…` / `e3a5d03d0f37…`, `exported_at`
> 2026-09-10T20:44:33+00:00 bzw. …:32; Headline-Ledger im Kopf von §14).
>
> **Der Standard-Folger seit `sep12` (A45): der Tintenpfad** (§4d,
> [`../reference/verfahren-tintenpfad.md`](../reference/verfahren-tintenpfad.md),
> §14 „Tintenpfad-Adoption `sep12`"), mit der erklärten
> Acht-Schalter-Konfiguration (`tip_read` · `rail=tentfit` ·
> `edt_upsample=4` · `ink_bridge_xh=1.0` · `hairpin_tip` · `ride_back` ·
> `tip_grey_stop` · `self_jump`) als Vorgabe des Werkzeugs: dtw
> **0,038351** med · p90 0,048012 · aiou 0,7929 auf der Wurzel
> `c7f2efd9cf37…` (`exported_at` 2026-09-12T21:33:43+00:00) — gepaart
> **15 : 4** gegen die am selben Abend neu gemessene Kette (Δ-Median
> −0,008311, p 0,019), Papier-Umkehrungen über 63 Wörter 0 in der Maske
> (Kette 44), `retrace_missing` 7 → 0, `lift_delta_total` 6 → 0,
> `cross_spurious` 10 → 3, dagegen `cross_missing` 12 → 13; k0-Soll
> 81 → 80. Ohne die acht (`--legacy-p6`) steht er bei 0,045033 · 0,090673
> · 0,7867 und 7 : 12 — die Schalter sind der Unterschied. Die
> **Kette** bleibt Baustein und messbare Route, nicht mehr die Basis.
>
> **Duell, dev-19, Lineal-Kappe 1,5.** Tintenpfad und Kette stehen seit
> `sep12` auf der Wurzel `c7f2efd9cf37…`; **Lotse, InkSight und
> Nullprobe stehen weiter auf `ccb036a5eb20…`** (`suetterlin-1922`
> `exported_at` 2026-09-07T20:07:03+00:00, gebaut nach dem
> Komma-Ausschluss) und sind auf der neuen **noch nicht nachgemessen** —
> sie bleiben untereinander vergleichbar, §7.11.
> Kette **v5** (`aug26`), Zahlen `sep12` (§14 „Tintenpfad-Adoption
> `sep12`"): dtw **0,045772** med ·
> p90 0,088356 · aiou 0,7660 · 63er-Soll-Abstand 81 ·
> `cross_missing` 12 / `cross_spurious` 10; auf `ccb036a5eb20…` waren es
> 0,045881 ·
> 0,088356 · 0,7660 · Soll 85 (§14 „Komma-Ausschluss `sep07`"), der
> `d`-Zeilen-Write bewegt also den Median um −0,000109.
> Lotse **v0.17** (`aug20`, Zahlen `sep07` —
> die seit A37 fällige Karten-Nachmessung) dtw **0,053386** · p90
> 0,116668 · aiou 0,7473 · `cross_spurious` 4. Die Zahlen der `sep04`-Wurzel
> (Kette 0,045830 · Lotse 0,056080) und die der `aug26`-Wurzel
> (Kette 0,0446 · 0,0861 · 0,7608 · Soll 79) bleiben gültig und
> archiviert, sind aber mit diesen nicht vergleichbar — jede Wurzel
> trägt ihre eigene Registrierung und ihr eigenes Kompositions-Soll.
> InkSight **T0** (`aug17`) dtw 0,0951 auf der ALTEN Kappe 0,8, 5 von 19
> failed — auf 1,5 unvermessen, die Zahlen sind archiviert und nicht
> vergleichbar. Nullprobe dtw **0,8198** auf den 10 der 19 Wörter, die
> die gespeicherte Kontrolle abdeckt (`aug26`).
>
> **Der Weg des Tintenpfads zur Adoption** (§4d,
> [`../reference/verfahren-tintenpfad.md`](../reference/verfahren-tintenpfad.md)),
> gemessen auf `ccb036a5eb20…`, BLAS gepinnt — Strang-Dekodierung,
> Tinte zuerst, Buchstaben danach: #591 dtw **0,044230** · p90 0,090673 ·
> aiou 0,7867 (gepaart 7 : 12 gegen die Kette, §14 „Welle `sep11`"); die
> Kombination der drei tragenden Arme (#592, §14 „Tintenpfad-Arme
> `sep11`") dtw **0,041356** · p90 0,091040 · aiou 0,7876, 18 : 1 gegen
> #591, **9 : 10 gegen die Kette** (Δ-Median +0,000406), Papier-Umkehrungen
> 0 auf 63 Wörtern (Kette 49); die Ecken-Kombination vom `sep12` (PR #595:
> Haken-Spitze · Rückfahrt · Grauwert-Stopp ·
> Selbstsprung) dtw **0,038351** · p90 0,048012 · aiou 0,7929, **15 : 4
> gegen die Kette** (Δ-Median −0,008311, p 0,019) — der erste Stand, der
> sie gepaart schlägt. Diese Zahlen sind in der formalen Runde vom
> `sep12` auf der neuen Wurzel reproduziert worden und tragen dort die
> Adoption (A45).
> Daneben aus derselben Woche: die Nachtschleife (§14 „Kette
> Grob-richtig-Schleife `sep10`/`sep11`", sieben Kette-Schalter, It. 18 als
> Kandidat ohne Vorregistrierung) und die zwei Physik-Bauten Wellen-Basis
> (seit `sep13` als Baustein im Repo, Vorgabe AUS) und Schlange (noch
> ungemergt) (§7.9).
>
> **Adoptiert seit `aug14`.** Kette: v2 `marks_last` · v3
> `trace_repair` · v4 `ink_evidence` · v5 Kompositions-Soll + Ratsche +
> Zone 0,55 (der Marken-Nachfit A1 bleibt opt-in). Lotse:
> Schienen-Auslauf 1,0 · v0.5 Ritt-Doppelzonen · v0.7 Zonen-Ausweitung ·
> v0.9 gepinnte Fenster · v0.11 „windows“ · v0.13 Entdrillung 0,5 ·
> v0.16 „bridges“ + Lineal-Soll-Budget · v0.17 Reservierungs-Veto ·
> v0.19 Re-Denominierung. Komposition: K1 · K1b · P1/P1b Vorschub ·
> P2-Floor · B-Kringel (`aug30`). Laufform: LF3b-W — 13 geschriebene
> Zeilen ohne p (`aug26`) · LF8 Sprung-Gate τ 2,95 · LF9 Kopf-Gate
> τ 15°. Lineal: Strukturzähler v2.1 · L-U.
>
> **Verworfen, mit Rettungsweg (§7.9).** Folger-Arme ①⑤⑥⑥b⑨ · B1
> Best-of-N · P3-K1/K2/K3 · O2-Trim-Jitter · Lotse v0.2/v0.3/v0.4/v0.6/
> v0.8/v0.10/v0.12/v0.14/v0.15/v0.18 und die Auflösungs-Familie ·
> K0-Z/K0-Z-R (als K0-S wiedervorgelegt und in v5 aufgegangen) ·
> **K-E1/K-E2** (am Lineal `aug21` an Gate (3), vor dem Auge `sep09` mit
> 44 von 44 „kein Unterschied" — die Urteilsrunde war Rettungsweg (1) und
> schließt die Familie endgültig; offen bleibt allein der
> Distanzfeld-NUR-Claim) · **K-F Produktions-Init** (`sep04`) ·
> LF1/LF2/LF3/LF5/LF6/LF7/LF10 · J1/J2/J3 · J4/J4b ·
> **J5** (Apex-Übergabe am Lineal `sep04`, die Klassenregel als Ganzes
> vor dem Auge `sep05` — Autor-Entscheid A36: `stem_depart` bleibt aus,
> obwohl es jedes Gate bestand) · **J6 Nahtverhandlung** (am Lineal
> `sep06` an Gate (c), vor dem Auge `sep08` mit 39,1 % bei 63,5 %
> Unentschiedenen — der engere Arm J6b war nur bei ≥ 60 % lizenziert und
> bleibt damit zu). K-D
> wurde gegenstandslos, nicht verworfen. **Abgeschrieben `sep03`** (nie
> gemessen, Autor-Entscheid): die Folger-Arme ②③④⑦⑧ — Gewichts-Arme der
> Formulierung, die ①⑤⑥⑥b⑨ erschöpfend negativ beantwortet haben.
>
> **Adoptiert `sep02` auf Autor-Entscheid.** LF11 „glatte Zeile"
> (Sprosse Δs 0,16): alle vier Trocken-Gates grün, danach die erste
> humanbench-WORT-Runde. Sie ist verlässlich (10/12 Paare gleicher Arm)
> und ihre Richtung ist erdrückend — **40 : 1 für LF11** unter den
> entschiedenen Verdikt-Bildschirmen —, ein FORMALES Verdikt trägt sie
> aber nicht: der Unentschieden-Anteil liegt mit 34,9 % über der
> vorregistrierten Schranke von 25 %, und auch die günstigste Teilmenge
> bleibt mit 25,6 % darüber. Der Autor hat auf dieser Grundlage
> freigegeben; Snapshot `2026-09-02T21-58-16Z`, 22 Zeilen geschrieben,
> Readback 22/22. Die Laufform-Zeilen der 1922er Hand sind seither
> Spline-Basis-Mediane. Der Fall bleibt der, für den das Auge gebaut
> wurde — das Wort-Lineal belohnt den Zickzack stellenweise. **Offen:
> eine Wiederholungsrunde auf der sicher reparierten Anzeige, und die
> Klärung, ob ein Teil dieser Runde auf der defekten lief (§7.11).**
> Seit `sep05` steht daneben eine Teil-Auskunft: Runde 6 hat zwölf
> Nullproben mitgeführt und alle zwölf wurden richtig als „kein
> Unterschied" erkannt — die Antwortoption ist benutzbar und wurde
> benutzt. Warum LF11 auf NICHT identischen Tafeln so oft unentschieden
> war, sagt das nicht; die Wiederholungsrunde bleibt fällig.
>
> **Geschrieben `sep05`: LF12** (§14 „Laufform LF12 `sep05` —
> geschrieben"). Derselbe Schätzer, neue Evidenz: 18 Zeilen aus den
> Vorkommen des heutigen Ketten-Stands neu abgeleitet, die Zeile `S`
> gelöscht (Autor-Entscheid A35 — n = 2 und in der frischen Ernte ohne
> einen brauchbaren Fit; `S` komponiert seither aus der Tafelform).
> Der Neubau beider Wurzeln danach ist die Re-Baseline, die die Zahlen
> dieses Blocks trägt; unter dem Beweis-Boden stehen nur noch `P` und
> `s` (je n = 1).
>
> **Geschrieben `sep10`: die `d`-Zeile allein, auf ein Menschenurteil**
> (§14 „Laufform LF17 `sep10`"). Die humanbench-Runde 10 hat den
> Freiheitsgrad isoliert, den Runde 8 nur als bedingte Spalte lesen
> konnte, und die Klasse `d-rein` räumt beide vorregistrierten Schranken
> **ohne einen Gegenbeleg** (0 : 10 bei 0 % Unentschieden, 8/8 Paare
> gleicher Arm). Der Autor hat daraufhin die EINE Zeile geschrieben
> (Entscheid **A44**), und der Neubau der Wurzeln danach ist die
> Re-Baseline, die die Wort-Zahl dieses Blocks trägt. Das Wort-Lineal ist
> dabei wieder leicht dagegen (+0,000186) — und in `d-rein` trägt sein
> Vorzeichen nachweislich keine Information über das Urteil. **Offen
> geblieben ist ein Gegenbefund:** in den vier `und…`-Wörtern geht die
> Zeile 4 : 0 an die BASIS. Das ist eine Naht-, keine Zeilenfrage und
> steht als eigener Arm auf der Route Übergänge (§7.11).
>
> **Offen (§7.11).** KI-messbar: LF4 (p) ·
> Abstandsterm/Schleifen-Halteterm für die 13 v5-Rückweisungen ·
> Distanzfeld-NUR-Claim (seit `sep09` der einzige verbliebene K-E-Weg, und
> nur noch mit der Sichtbarkeits-Auflage der Runde 9) · die **Saat-Distanz
> als Kette-Arm** (der Composer-Auftrag e-Breite, §7.2 — vom Beurteiler der
> Runde 9 als Hebel benannt) · Lotse-Zonen-Stufe · InkSight B2 und die
> Nachmessung auf Kappe 1,5 · die drei LF10-Konversionen
> (Richtungs-Abstand · Tinten-Evidenz der Zeile · humanbench-Zeilen-
> Runde) · von den zwei J4-Konversionen noch die Ankunftsseite (der
> Sensor `dspan` ist seit `sep04` gebaut und abgenommen, §14
> „Übergänge S1 gemessen" — er rettet J4 nicht, macht die Klasse aber
> beurteilbar) · von den zwei **J5-Konversionen** noch die Übergabe mit
> der gemessenen Anstrich-Pfeilhöhe statt der Sehne (der Sensor, der die
> Krümmung eines Aufstrichs sieht, ist seit `sep06` gebaut und an beiden
> Wortrunden abgenommen, §14 „Übergänge S2 gemessen") · der **Rausch-Boden des
> Folgers** und die zwei Arme
> dahinter (§14 „Kette K-F `sep04`") · formtreue Fenster-Pinnung · seit
> `sep07` die **zug-übergreifenden Schleifen in `loop_ranges`** (was das
> `t` braucht, vor dem nächsten Laufform-Write) und ein **Folger-Pfad
> für die Ernte** (ohne ihn erreicht kein Bahn-Arm die Kennzahl der 24
> schließenden Wörter) · seit `sep10` die **`d`→`u`-Naht** (der 4 : 0
> Gegenbefund der Runde 10, Route Übergänge) und die **Duell-Nachmessung
> auf der `sep10`-Wurzel** (der `d`-Zeilen-Write hat das Kompositions-Soll
> bewegt; Kette und Lotse stehen weiter auf `ccb036a5eb20…`). **Erledigt
> `sep04`:** die Duell-Nachmessung auf der damals heutigen Wurzel — beide
> Duell-Zahlen stehen auf derselben Wurzel, und der LF12-Write vom
> `sep05` hat sie dort gehalten, weil er den Lotsen mitgemessen hat.
> Autorenschritte: Bestätigungssatz
> A/B · St-Ligatur im Wizard · Laufform-Lücke G/W/K/ue/F/ae/b, seit
> `sep05` zusätzlich `S` · die Herkunft der `aug30`-Fixture-Wurzel.
> Der **Prod-Re-Harvest der `traced`-Zeilen mit Kette v5** ist seit
> `sep05` erledigt (LF12, geschrieben), die humanbench-WORT-Runde seit
> `sep02` kein offener Autorenschritt mehr, sondern ein gefahrenes
> Instrument.
>
> **Regeln.** Zahlen wohnen in §14, die Verfahrensseiten sind das
> Routen-Register, jede Re-Baseline ist datiert und nennt seit `sep02`
> `exported_at` und Digest ihrer Fixture-Wurzel. Das CI-Gate dazu ist
> `tools.docs_register check`.

## 1 Ausgangslage

Alle automatischen Wortbahnen (`word_instances`, Provenienz `traced`) sind
Ausgaben des Kettenfits (`tools/pairlab/chain.py` via
`tools/laufform/harvest.py --path chain`). Der Kettenfit ist ein
**Mess-Fit**: seine Regularisierung zieht die Bahn absichtlich Richtung
Vorlagenform, damit die Hand-Statistik robust wird — als Tintenfolger war
er nie gedacht, und der Owner beurteilt ihn dort als „weit weg von
perfekt". Ein Kandidat kann nicht sein eigener Maßstab sein
(bildsynthese-und-stiftbahn.md §6 Nachtrag), deshalb war der erste
Handgriff Handarbeit:

**Der Referenzsatz.** Am 2026-08-13 hat der Autor 10 Abb.-19-Wörter im
Wort-Editor (Werkbank W3) per S-Pen nachgefahren, gespeichert als
`provenance: "authored"` (von keiner Re-Ernte überschreibbar):

> die · laden · linken · mit · muß · und · unter · Wer · will · zwei

Das ist der eingefrorene **Entwicklungssatz** (`TRACEBENCH_DEV_IDS`,
append-never). Jedes SPÄTER nachgefahrene Wort ist per Definition
**Bestätigungsmaterial** (Reserve-Muster der humanbench-Methodik) und
wandert nie in den Dev-Satz — so bleibt prüfbar, ob ein Folger-Gewinn echt
ist oder Anpassung an die ersten 10 Wörter. Abdeckungslücken des Dev-Satzes
(bewusst benannt): kein Umlaut-Wort, kein langes ſ, nur ein Versal; genau
die stehen im Autoren-Brief für den Bestätigungssatz (Todoist).

**Die zwei Routen:**

- **Route A — der prior-geführte Weg:** Kettenfit als Initialisierung
  (Topologie, Strichfolge, Kreuzungsauflösung aus dem Duktus-Prior), darauf
  eine neue **Verfeinerungsstufe**, die die Form-Regularisierung Richtung
  Vorlage löst und die Bahn auf das gemessene Skelett zieht — „Geometrie
  ganz aus der Tinte, Ordnung ganz aus dem Prior". Kein GPU, kein
  Fremdmodell.
- **Route B — der gelernte Weg:** InkSight Small-p (Apache 2.0, offene
  Gewichte), zuerst roh als T0-Prüfstein (dokumentiert die
  Out-of-Distribution-Lücke); danach NICHT das ursprünglich angedachte
  Fine-Tuning (unmöglich, siehe §5), sondern perspektivisch ein kleines,
  eigenes Trajektorien-Modell auf Engine-Paaren (GPU: RTX 4090 vorhanden,
  sobald der PC läuft).

Beide Routen liefern Kandidaten im selben Frame und werden auf demselben
Prüfstand gemessen; später ist auch ein **Fusions-Kandidat** denkbar
(Übereinstimmung = Konfidenz, Widerspruch = Prüfstelle — die wertvollste
Handarbeit wandert an die informativsten Stellen). Die Duktus-Wahrheit
(Ordnung, Richtung) bleibt dabei IMMER beim Prior: gelernte Bahnen sind
Geometrie-Material, nie Duktus-Quelle.

## 2 Der Prüfstand (`tools/tracebench`)

### 2.1 Der Vergleichs-Frame (tragende Entscheidung)

Gespeicherte `(u,v)`-Trace-Koordinaten sind NICHT kanonisch: `tx` stammt
aus der Composer-Grid-Search (±0,6 xh, bewegt sich mit dem Composer), und
der Editor faltet `ty` (±4 px) in `baseline_row`. Ein Vergleich in den
eigenen Labels meldet Registrierungs-Buchhaltung als Nachfahr-Fehler.
**Bench-Frame = Crop-Pixelgitter, re-expressed in xh, abgeleitet NUR aus
den eingefrorenen Fixture-Daten** (`word.json`: `xh = baseline_y −
midband_y`, `baseline_row = baseline_y − rect[1]`). Jede Bahn — Referenz
UND Kandidat — wird über ihre EIGENE Registrierung zurück nach Crop-px und
dann in den Bench-Frame gemappt.

### 2.2 Das eingefrorene Referenz-Artefakt (Stufe A — gebaut)

`fixtures/<style>/<source>[-set]/word_instances.json` neben
`pair_instances.json` (gleiches Muster: `{hand_id (modal), rows[...]}`,
atomarer Write, `--only`-Refill): ALLE Zeilen des Sets, `authored` wie
`traced`, lean projection `WORD_MEASUREMENT_KEYS = (registration_px,
xh_px, fit_path)`. Dazu das **Frame-Gate** — die #334/#336-Fehlerklasse
(Rect unter gespeicherter Bahn editiert) als Maschinencheck:
`|baseline_row+ty − (baseline_y−rect[1])| ≤ 4 px` und `|xh_px −
(baseline_y−midband_y)| ≤ 0.51`; Fehlschlag stempelt `frame_stale` mit
Grund, nie gedroppt (excluded-and-counted). Beim `--only`-Refill prüft das
Gate gegen die EINGEFRORENEN `word.json` des Roots (über deren Crop
zeichnet der Bench), nicht gegen das heutige Sidecar — der Live-Beweis am
Bautag: gegen die alten Roots (2026-07-31) stempelte es exakt die vier
#334/#336-Zeilen (`ein`, `einen`, `regieren`, `zwei`).

### 2.3 Die Maße (Stufe B — nach Recherche korrigiert definiert)

Keine Referenz-Implementierung existiert im Feld (PEN-Net-Repo enthält nur
Trainingscode, TRACE hat keins); Validierung daher über synthetische
Verzerrungen nach PEN-Nets eigenem Rezept, und **kein Kriterium
referenziert publizierte Zahlen**.

- **`dtw_xh`** (Headline, EIGENER Name): unconstrained DTW, euklidisch in
  Bench-xh, forward-only (Richtung ist Duktus-Wahrheit; report-only
  `dtw_reversed_better`), normalisiert durch die Länge des optimalen
  Warping-Pfads (= PEN-Nets LDTW-Normalisierung), beide Seiten vorher
  arc-length-resampelt (Schrittweite: Start 0,02 xh, einmaliger
  dokumentierter Sweep 0,02/0,03/0,05). Nicht vergleichbar mit
  publizierten LDTW-Werten (Resampling + xh-Einheit) — deshalb eigener
  Name. QC-Spalte `dtw_max_absorption` (Singularitäts-Wächter).
- **`aiou`** (papertreu, gegen die TINTENMASKE): Kandidat 1 px gerastert
  (Pen-Lifts nie überbrückt), 3×3-Dilatation iterativ bis IoU maximal —
  gegen `ref_mask.png`, NICHT gegen eine Referenzbahn. Funktioniert
  dadurch auf allen 63 Wörtern ohne Nachfahrung. Publizierte
  Größenordnungen (0,45–0,55 CASIA-Zeichen; ~0,75 Diffusion 2026) sind
  auflösungs- und skriptabhängig und NIE Zielwerte.
- **Chamfer, getrennt in beide Richtungen** (TRACE-Präzedenz):
  `chamfer_cand_ref_xh` (Precision) und `chamfer_ref_cand_xh` (Recall —
  ein fehlender i-Punkt bläht NUR diese Hälfte). Kein symmetrisches
  Mittel als Headline.
- **Strich-Behandlung:** Marken (i-Punkt/-Strich, Umlaut, u-Deckstrich —
  Klassifikation via `DIACRITIC_MIN_Y` + Bogen-Kappe ≤ 1,5 xh; bis
  `aug26` 0,8, was den u-Deckstrich entgegen dieser Aufzählung zum
  Körper machte, siehe messjournal.md §14 „Lineal L-U") werden vor
  dem Body-DTW herausgelöst (Delayed-Strokes-Praxis; entschärft zugleich
  die Deferred-Diakritika-Ordnungsfalle der Engine) und per Zentroid mit
  Refusal gematcht: **`marks_missing` ist Co-Primär-Gate**, mit gutem
  Body-DTW nicht rückkaufbar. Body beider Seiten in Schreibreihenfolge
  konkateniert (die Reihenfolge ist die Wahrheit); Pen-Lifts bleiben
  AUSSERHALB der DTW-Kosten → Spalten `lift_delta`, `lift_pos_err_xh`.
- **Fehlerzähler an den harten Stellen** (Kontrakt: detect auf beiden
  Seiten, Match mit Refusal, `ref/cand/matched/missing/spurious/pos_err`):
  Schleifenkreuzungen (`landmarks.landmark_crossings`, Schwellen
  unverändert, Match 0,55 xh), Marken (s. o.), Retrace-Segmente
  (`core.geometry.detect_retrace_pairs`, robusteste Zahl
  `retrace_arc_ratio`). **Die vierte Landmarke ist der KRINGEL** — seit
  `sep06` als eingefrorener Katalog je Buchstabe und je Schleife
  (Größenklasse `klein`/`mittel`/`groß` in Breiten der Plattenfeder,
  Zustand `offen`/`wechselnd`/Punktkringel), gelesen von
  `tools/tracebench/kringel.py` als **reine Report-Spalte**
  `kringel_lost`: nur eine Schleife, die die Platte in ≥ 80 % ihrer
  Vorkommen offen zeigt, ist ein Verlust, wenn sie zuläuft.
- **Einmaliger Richtungs-Audit** der authored-Bahnen gegen die
  Duktus-Richtung des Priors (Forward-only-DTW macht Richtungs-Willkür
  der Nachfahrung sonst zu Modellfehlern); Abweichung =
  Fixture-Qualitätssignal, nicht Kandidatenfehler.
- **Benannte Vertagungen:** semantische Read-back-Spalte (Lexikon-argmin
  über `score_word`), Subsequenz-DTW-Strichmatching, pfad-constrained
  LDTW, Wordbench-AIoU-Spalte (anderes Objekt, eigenes Issue).

### 2.4 Harness, Kandidaten-Kontrakt, Split (Stufe C)

CLI `uv run python -m tools.tracebench.run [--split dev|confirm-a|confirm|all]
[--candidate chain|authored|traced|file] [--compare …]`. Ein Kandidat ist
wörtlich eine `word_instances`-Zeile (Strokes + Registrierung + xh) —
Bench-Input = Produkt-Speicherformat; File-Provider mit Pflicht-Literal
`"frame": "word_registration"` + Schema-Bounds-Validierung. Provider:
`chain` (Baseline — läuft über den Harvest-Codepfad selbst, nie eine
Nachbildung), `authored` (Identitäts-GATE: dtw=0, alle Zähler matched,
sonst ist das Lineal kaputt und keine Zahl wird gelesen), `traced`, `file`
(Folger/InkSight). `TRACEBENCH_DEV_IDS` = die 10 oben, committete
Konstante, append-never; `--split confirm` verweigert unter 5 Wörtern und
öffnet auch den versiegelten Satz B, `--split confirm-a` (seit 2027-01-02)
misst Satz A allein (§2.5); Startup-Assertion: jede Dev-Id muss authored und nicht-frame-stale im
Artefakt sein, sonst harter Fehler.

**Kriterien (relativ, vorregistriert in messjournal §14 VOR der
ersten Zahl):** Primär `dtw_xh`-Median der gepaarten Differenzen vs.
Chain-Baseline ≥ 20 % Fall; Co-Primär-Gates `marks_missing` und
`cross_missing+spurious` ohne Netto-Anstieg; Kosten-Wächter (p90 ≤ +10 %,
`aiou` fällt nicht, Recall-Chamfer fällt nicht, `retrace_arc_ratio`
entfernt sich nicht von 1); Sanity `dtw_reversed_better = 0`. **Ein
Strukturdefekt vetot jeden Distanzgewinn.** Kill: Gewinn überlebt den
Bestätigungssatz nicht → verworfen; Marken/Kreuzungen verloren →
verworfen, nicht nachgestimmt. Mit dem Commit der ersten Baseline-Tabelle
friert das Lineal (Metrik-Module, `landmarks.py`, `core/geometry.py`,
Fixture-Roots) — jede spätere Änderung ist eine datierte Re-Baseline.

### 2.5 Split-Neuziehung (vorregistriert 2026-08-16, Owner-Go)

Die 10 Dev-Wörter aus §2.4 sind die zufällig ZUERST nachgefahrenen — kein
gewählter Schnitt. Owner-Entscheid: Sobald **alle 63 Wörter** `authored`
sind, wird der Split stratifiziert neu gezogen. Der Schlüssel ist hiermit
VOR jeder Zahl festgelegt (performance-blind: er liest ausschließlich die
eingefrorenen Slot-Inhalte, nie eine Bench-Zahl; die neu nachgefahrenen
Wörter waren zum Zeitpunkt dieser Festlegung noch nie gebencht).

**Der Schlüssel.** Buchstaben-Klassen über `glyph_keys`: Arkade
(n m i u ü) · Rundkörper (a o e c ä ö) · Schleifen-Oberlänge (l h k b f t)
· d-Schleife (d) · Unterlänge (g z p q j) · s-Formen (s ſ ß) · r-Arm (r)
· w/v/x · Versal · Marken-Träger (i u ü ä ö t z ß). Wiederholungen
(die-2, muß-2/-3, und-2/-3/-4 …) splitten als WORT, nie über die Grenze.
Die 10 getunten Wörter sind VERBRANNT und liegen zwingend auf der
Dev-Seite; frei verteilt werden nur die 53 übrigen. Dev wird greedy
aufgefüllt, bis jede Klasse ≥ 2-mal vertreten ist (Gewinn = meiste noch
unterdeckte Klassen; Gleichstand: weniger Vorkommen, dann alphabetisch);
der Rest teilt sich klassensortiert alternierend in zwei Hälften.

**Die Zuordnung (hiermit fixiert, 12 / 19 / 19 Wörter):**

- **Dev (Tuning, 19 Vorkommen):** die 10 aus §2.4 + **Galoppieren** +
  **das**.
- **Bestätigung A (offen, 20 Vorkommen):** Einen · Gaul · Gewehr · Kugel
  · Silber · Soldaten · Sporn · Säbel · Zorn · auch(+1) · daß · ein ·
  han · im · macht · regieren · scharfen · von · zu („+n" =
  Wiederholungs-Vorkommen desselben Worts).
- **Bestätigung B (VERSIEGELT, 24 Vorkommen):** Feinde · Pulver · Seiten
  · Sprünge · Zaum · Zügel · an · der(+2) · einen · einer · er(+2) ·
  fechten · haben · kann · schießen · schwer · streiten · wenn(+1) · zum.

**Inkraftsetzung, zweistufig.** Die **Versiegelung gilt ab sofort**:
Bestätigungswörter werden außerhalb einer vorregistrierten
Bestätigungsmessung nicht gebencht, B-Wörter gar nicht — B öffnet erst
für die großen Adoptionsentscheidungen (gestaffeltes Aufdecken gegen
Bestätigungs-Abnutzung). Die **Dev-Erweiterung** (Galoppieren + das,
Änderung von `TRACEBENCH_DEV_IDS` in `tools/tracebench/sets.py`) tritt
erst in Kraft, wenn alle 63 Wörter `authored` sind — als deklarierte
Lineal-Änderung mit datiertem Re-Baseline-Lauf aller stehenden Routen
(Kette · Lotse · InkSight · Nullprobe) auf dem neuen Dev-Satz.

**Aktivierungs-Nachtrag (Owner-Go in Session, 2026-08-17):** Die
Dev-Erweiterung tritt VOR der Voll-Autorisierung in Kraft — zu dem
Zeitpunkt, an dem der DEV-Satz vollständig `authored` ist (alle 19
Vorkommen, inkl. Galoppieren + das; Bestätigung A stand bei 5/20,
B bei 4/24). Das ändert am Blindheits-Argument nichts: die Zuordnung
selbst war seit 2026-08-16 fixiert, Galoppieren/das waren nie
gebencht, und der Weg Dev → Bestätigung existiert nicht — vorgezogen
wird nur der Messbeginn, nicht die Wahl. Die Versiegelung von A/B
gilt unverändert. Der datierte Re-Baseline-Lauf der stehenden Routen
auf dem 19er-Dev-Satz steht in `messjournal.md` §14
(„Re-Baseline `aug17`").

**Benannter Notausgang.** Wird die Kapital-Join-Klasse Tuning-Fokus,
darf EIN weiteres Versal-Wort mit eigener Vorregistrierung von A nach
Dev wandern — BEVOR die erste Kapital-Tuning-Zahl gelesen ist, nie
danach. Der umgekehrte Weg (Dev → Bestätigung) existiert nicht.

**Drills sind keine Wörter.** Die 33 Abb.-20-Paare bilden einen EIGENEN
Pool außerhalb des Wort-Splits (die K3-Lektion aus §7.9: derselbe Join
verhält sich im Wort und im Drill gegenläufig — gemischt verwässern
beide Signale). Ihre eigene Zweiteilung wird HIERMIT gezogen — jetzt,
weil kein Drill je getraced oder trace-gebencht wurde und die Blindheit
darum vollständig ist. Schlüssel: Exit-Klasse des linken Buchstabens
(Kringel b/o · Schleife d/s · r-Arm · Rückwärts-Curl v/w/x · ſ · ß ·
Versal), je Klasse alphabetisch alternierend. Es gibt keinen
Drill-Dev-Zwang (nichts ist verbrannt), also zwei Gruppen:

- **Drill-offen (18):** bi · Bi · bs · bz · df · do · ds · dx · In ·
  rb · rx · sa · ssi · vp · vx · wi · Wu · ßi — für vorregistrierte
  Wort/Drill-Diagnosen und etwaiges künftiges Drill-Tuning.
- **Drill-versiegelt (15):** bp · bx · dk · dp · dt · Du · dz · Of ·
  on · rp · rz · sg · vs · vz · xi — Bestätigungsmaterial, öffnet wie
  Bestätigung B erst für große Entscheidungen. (IDs wie im Sidecar;
  sa/sg/ssi schreiben auf der Platte ſ.)

Die Versiegelung betrifft AUSSCHLIESSLICH die Rolle als nachgefahrene
Trace-Referenz (das Ink-Folgen). Die KOMPOSITIONS-Messung läuft
unverändert über alle 33: `wordbench --set pairs` (`pair_loss`) misst
die komponierten Joins gegen die Drill-Tinte, und die sezierten
`pair_instances` (doff/dconn, pairmeas) bleiben Platzierungs-Evidenz —
genau darin liegt der Wert der Drills fürs RICHTIGE SCHREIBEN: 31 der
33 tragen Übergänge, die in keinem einzigen der 63 Wörter vorkommen
(nur `on` und `wi` überlappen). Fürs Schreiben sind sie damit die
einzige Evidenz dieser Join-Klassen; fürs Ink-Folgen sind sie
Rückhaltematerial.

**Eigenhand-Bahnen sind Trainingsmenge, kein Mess-Satz** (Autor-Entscheid
2026-09-18, Q4 a mit Zusatz in
[`admin-redesign.md`](admin-redesign.md) §4.5; wörtlich: „die hand
nachgefahrenen linien dienen auch als trainingsmenge um den folger
nachhaltig immer besser zu machen"). Die von Hand nachgefahrenen
Streifen-Bahnen der Eigenhand (`eigenhand_strips.pfade`, `verfahren:
authored`) und die von Hand korrigierten Buchstabengrenzen darauf bilden
eine DRITTE Menge neben den eingefrorenen Sätzen dieses Abschnitts: das
Material, an dem der Folger und der Span-Zuordner besser werden. Sie
gehört zu keinem der Splits oben und bewegt keinen — **die dev-19-Kopfzahl
liest sie NIE**, kein Bestätigungssatz nimmt sie auf, und die
Platten-Referenz bleibt das Lineal. Gemessen wird auf ihr nur mit einer
eigenen, VOR der ersten Zahl vorregistrierten und eingefrorenen
Rückhaltemenge (§14-Eintrag im Messjournal), wie es
[`eigenhand-erfassung.md`](eigenhand-erfassung.md) §12, Prüfstein 2,
verlangt; der Export ist lokal und gitignored (`tools/`, nie Repo-Inhalt).
Gebaut ist davon nichts — der erste nachgefahrene Kasten entsteht mit
Phase 2 des Admin-Redesigns.

## 3 Route A: die Verfeinerungsstufe (`tools/pairlab/follow.py`)

**Formulierung: re-linearisierender Restart, KEIN Snake.** Zweiter Solve
auf einem NEU gebauten `_ChainProblem`, Init-Anker = Chain-Optimum
(`respec_from_solution`): frische Spline-Parameterisierung (die
Chord-Parameterisierung friert heute an den Canonical-Ankern — nach
0,75-xh-Deltas genau dort stale, wo der Fit am härtesten arbeitete),
frische Landmark-Korrespondenz, eigenes Reisebudget relativ zum
Chain-Optimum. Im Rebuild wird der Tikhonov-Term zu δ vom Chain-Optimum =
**Proximal-/Trust-Region-Term**, kein Form-Prior mehr — das IST „die
Form-Regularisierung Richtung Vorlage lösen". λ_prox bleibt > 0 (der
EDT-Term hat entlang des Grats Null-Gradient; λ=0 ist die dokumentierte
Zick-Zack-Degenerierung, als Charakterisierungstest gepinnt). Ein dichter
Snake kauft bei ~1,5-px-Ankerabstand auf ~4-px-Strich KEINE Auflösung und
verlöre Width-Term und Landmark-Op — die zwei Kreuzungs-Auflöser.

**Geschärft nach Recherche:**

- **Retrace ist der blinde Fleck beider Datenterme** (Reverse-Coverage ist
  von EINEM Pass über doppelt beschriebene Tinte befriedigt; Ridge-Pull
  belohnt den Kollaps beider Pässe auf den Grat; nur der Form-Prior
  unterscheidet sie): Retrace-Zonen (Detektor auf der Init-Bahn) behalten
  volles λ.
- **Width als Modulator, nicht Residual** (eigener Arm): publizierte
  Praxis RELAXIERT die Zentrierung, wo die Breite lokal hoch ist
  (Kreuzungen/Retraces — dort verdoppelt sich die gemessene Breite; ein
  Konsistenz-Residual kämpft gegen die richtige Antwort).
- **Landmark-Ziele = extrapolierte Schnittpunkte der einlaufenden
  Centerlines**, nicht rohe Skelett-Branch-Points (publizierte
  Junction-Unsicherheit ≈ lokale Strichdicke, ±2–4 px > Ankerabstand);
  Kalibrierung im eigenen vorregistrierten A/B.
- **Mechanik ehrlich:** Die Chain-Anker liegen schon in der Haarlinie zur
  TINTE — die Gewinne kommen aus STRUKTUR (Drift −0,5 xh, Kreuzungshöhen
  0,202 xh), und genau die sieht der Bench, weil er gegen die NACHFAHRUNG
  misst. `stranded_anchors` ist Pflicht-Kostenspalte (§11a: Coverage 32×
  anti-aligned — Reg-Release dreht die Strandungskraft auf); λ_prox wird
  aus den gemessenen Term-Verhältnissen am Solve-1-Optimum kalibriert
  (`gradlab`), nie als „klein" behauptet; Akzeptanz entscheidet NIE das
  DT-Residual, das der Solve selbst minimiert — nur der Bench.

**Arme (einer je Runde, v1 ändert genau EINE Sache: reg→prox):**
① λ_prox {0 · 1 % · 10 % · 50 % von e_geo · 1.0-Kontrolle} ② rounds
③ samples/Anker ④ coverage (Kostenspalte stranded) ⑤ overlap {0.2, 0}
(§13-Bremse-Hypothese) ⑥ landmark · ⑥b klassenbewusste Korrespondenz
(die vorregistrierte Antwort auf die Korrespondenz-Kappe des
⑤/⑥-Befunds) ⑦ width-Modulator ⑧ bind (zuletzt, nur
bei überlebendem Zick-Zack, mit §11d-Nachmess-Pflicht). Erwartete
Fehlermodi je Wort stehen in §14; Kill-Kriterien s. dort.

**Leitplanken:** strikt additiv/opt-in; `KS_FOLLOW_*` bewegt nie
`CHAIN_*`; Chain-Solves byte-identisch (Test); Harvest bekommt in diesen
PRs keinen Folger-Pfad; `instances`/`letter_gate`/`pair_aggregates`
unberührt. Späterer DB-Schrieb: eigener PR, Owner-Go, `dbsnapshot`
vorher; Empfehlung `provenance: "traced"` + `fit_path: "follow"` — **nie
`authored`** (reserviert für die menschliche Hand; die API-Protection
hält den Folger von seiner eigenen Ground Truth fern).

## 4 Route B: InkSight T0 (`tools/inksight/`)

Isoliertes Python-3.11-venv (tensorflow-text-Wheels sind die Bindung),
`tensorflow-cpu==2.20.0` + `tensorflow-text==2.20.1`, **XLA-Flags aus
InkSights `utils/tensorflow.py` VOR dem TF-Import** (TF ≥ 2.18 ändert
sonst still die erzeugte Bahn — für ein Messprojekt der schlimmste
Fehlermodus). Laden über das GCS-Zip `small-p-cpu.zip` +
`tf.saved_model.load` (der dokumentierte `from_pretrained_keras`-Weg ist
mit huggingface_hub v1.0 tot). Drei Stufen, damit keine Dependency
kreuzt: `prepare.py` (Repo-venv: Crops + Engine-Render + lateinisches
Kontrollwort + 2–3 unnachgefahrene ſ-Wörter → PNGs + `frames.json`) →
`run_inksight.py` (TF-venv; alle DREI Prompts je Crop, insbesondere
`"Derender the ink: <wort>"` mit unserem perfekten Text; Token-Zahl
loggen, Decoder-Kontext ≈ 500 Punkte) → `to_candidate.py` (Affine exakt
invertieren, **Quantisierungsschritt des 225er-Token-Gitters in Crop-px
je Wort mitreporten**, Umrechnung über dieselbe Funktion wie der Folger).
Strokes EXAKT wie emittiert — keine Säuberung. CPU-Laufzeit ist unbelegt:
erste halbe Stunde MESSEN; pathologisch → 4090 (Ada, vom sm_120-Bug nicht
betroffen) oder GPU-Stunde. InkSight-Geometrie bleibt in `tools/`
(Messschicht) — nie `core/`, DB oder Rendering (deckt sich mit der
Ethik-Notiz der Model-Card).

### 4b Route G — der prior-freie Kontrollkandidat (Owner-Entscheid 2026-08-14)

Als dritter Kandidat kommt der lernfreie geometrische Klassiker aufs
Duell: Skelett → Segmentgraph → Kreuzungsauflösung per Gute-Fortsetzung
(Diaz et al. 2022, Writing-Order-Recovery, Code offen — Quellen im
Recherche-Doc §8). Seine Rolle ist nicht „Konkurrent", sondern
**Kontrolle**: Er rät Ordnung und Astwahl OHNE den Duktus-Prior — die
Differenz zwischen ihm und dem Kettenfit auf denselben 10 Wörtern
beziffert erstmals, wie viel der Prior wirklich kauft (architektur.md §2
als gemessene Zahl statt Architektur-Glaube; schlägt der Kettenfit ihn
NICHT klar, ist das ein Befund erster Güte). Anschluss über den
Kandidaten-Kontrakt (§2.4, eigener `--candidate-file`, isoliertes
Tool-Verzeichnis nach dem `tools/inksight`-Muster), kein GPU; nach der
Baseline, unabhängig von Folger und InkSight.

**Nachtrag 2026-08-14 — der Referenz-Code ist MATLAB, die Kontrolle ist
darum eine eigene Minimalfassung (`tools/routeg`):**
<https://github.com/gioelecrispo/wor> trägt eine echte
**MIT-Lizenz** (LICENSE-Datei, „Copyright (c) 2020 Gioele Crispo") — die
Lizenz ist NICHT die Schranke. Die Schranke ist die Laufzeit: 234
`.m`-Dateien, **MATLAB 2016a+ mit der Image Processing Toolbox**, kein
PyPI-Paket, kein `setup.py`, keine Octave-Zusage (classdef mit
`persistent`-Settern, `+logging`-Paketordner); dazu ein unlizenziertes
`SalernoSkeletonization.jar` im Baum (quellen-und-rechte.md: die Lizenz
folgt den Bytes — nicht vendorn). Letzter Commit 2022-10-06, ein offener
PR seit ~4 Jahren. Weder MATLAB noch Octave existieren hier oder in CI,
also wäre eine `wor()`-Zahl von niemandem reproduzierbar, der die Gates
dieses Repos laufen lässt. Statt eine Abhängigkeit zu erfinden oder den
Kontroll-Platz leer zu lassen, füllt ihn die **eigene Minimalfassung**:
Skelett → Segmentgraph (benachbarte Verzweigungspixel = EIN Knoten, der
„Cluster" des Papiers) → Greedy-Traversierung per Gute-Fortsetzung, drei
Entscheidungen (linkester Endpunkt · ein Skalarprodukt am Knoten ·
Absetzen bei Sackgasse). Die Tür zum echten Lauf bleibt offen:
`prepare.py` schreibt genau das dokumentierte `wor()`-Eingabeformat (vor-
gedünntes, 8-verbundenes PNG, Tinte = 0). Bewusst NICHT übernommen sind
die gewichtete `π_ij`-Fortsetzung samt Cluster-Rang-Klassifikation und
Dijkstra durch den Cluster — und vor allem der **gelernte
Startpunkt-Prior** `statisticalInitialPointComputed.mat` (2-D-Gauß, auf
SigComp2009-UNTERSCHRIFTEN gefittet): eine Kontrolle, die eine gelernte
Tabelle borgt, ist nicht mehr prior-frei. Ehrlich mitgesagt: Die
publizierte Abstimmung und Auswertung von WOR ist durchweg auf
Unterschriften, und das Papier nennt die Dünnungsqualität selbst als
begrenzenden Faktor — verbundene deutsche Kurrent ist härter als alles
dort Gemessene. Zahlen des Kontrollaufs in
[`../reference/messjournal.md`](../reference/messjournal.md)
§14, Rezept und Provenienz in `tools/routeg/README.md`.

### 4c Duell-Ansicht + Chronik (Owner-Wunsch 2026-08-14)

Die Verfahren sollen SICHTBAR gegeneinander stehen — nicht nur als
Zahlenzeilen: **`tools/tracebench/view.py`** rendert je Wort alle
Kandidaten als schaltbare Ebenen über dem echten Crop, die
Hand-Nachfahrung immer als grüne Referenz (zuletzt gezeichnet, damit
kein Kandidat sie überdeckt), mit Zahlenleiste je Kandidat — und einem
Play-Knopf, der alle sichtbaren Bahnen SYNCHRON in Schreibreihenfolge
animiert (`stroke-dashoffset`, konstante Stiftgeschwindigkeit in xh,
Absetzen als echte Lücke; die MVP-Animationsdoktrin aus
animation-rendering.md). Ein selbst-enthaltenes HTML, deterministische
Bytes, kein CDN.

**Chronik:** Jede Optimierungsrunde wird als create-only Snapshot
außerhalb des Arbeitsbaums abgelegt (`tools/tracebench/chronik.py`,
dbsnapshot-Disziplin: Wurzel neben dem privaten Archiv-Klon, nie
löschen/überschreiben, leere Snapshots verweigert, INDEX.md je Zeile)
— Bahndaten sind gelernter Datensatz und bleiben per Open-Core-Regel
aus dem Repo. Benanntes Fernziel des Owners: eine öffentliche
Website-Seite, die das Verfahren grob erklärt und mit kuratierten
Beispielen aus dieser Chronik visualisiert, was die Schritte waren —
eine bewusste Produkt-Flächen-Entscheidung wie `/write`, getroffen
DANN, nicht implizit jetzt.

### 4d Route Tintenpfad — Tinte zuerst, Buchstaben danach (Standard-Folger seit 2026-09-12, A45)

**Was er ist.** Der Autor hat am Mittag des 2026-09-11 zwei Sätze
gesetzt, die diese Route definieren: die Physik-Bedingung („die Punkte
können sich nur so, wie so eine Welle, zusammenhängend verschieben") und
die Reihenfolge („erst mal wirklich der Tinte folgen, erst danach
überlegen, welcher Bereich der gefolgten Tinte welchem Buchstaben
entspricht"). Der Tintenpfad (`tools/pairlab/tintenpfad.py`, Glossar
„Strang-Dekodierung") setzt den zweiten Satz als Programm um und macht
den ersten gegenstandslos: Stufe 1 baut aus dem eingefrorenen
Tintenskelett STRÄNGE ohne jeden Prior (Sporn-Beschnitt, glatteste
Fortsetzung an jeder Kreuzung, Subpixel-Schiene auf der
Distanztransformation); Stufe 2 nimmt aus der komponierten Saat NUR die
Reihenfolge und dekodiert sie per Viterbi durch die Stränge. Es gibt keine
Anker und kein Verschiebungsfeld — die freien Variablen sind diskret
(welcher Strang, welche Richtung, wo der Stift abhebt), und jede bewegt
einen ganzen Strang. Die Buchstabenzuordnung IST die Ausrichtung
(`meta.letter_spans`). Literatur-Anker: Nel/du Preez/Herbst (HMM aus dem
statischen Bild, bekannte Referenz hindurch dekodiert), Kato & Yasuhara,
Qiao & Yasuhara — [`../research/wellen-recherche.md`](../research/wellen-recherche.md) §1.

**Was er misst — und was nicht.** Die zwei Papier-Sensoren der
Nachtschleife (Papier-Umkehr, Papier-Strecke) sind für eine
skelettgebundene Bahn nahezu vakuös (nur 14 von 9 761 Skelettpixeln
bestehen den Grau-Test); informativ sind die **Tinten-Umkehrungen** und
ihr **Hand-Überschuss** (Glossar: Hand 47 gegen Kandidat 79 auf dev-19,
der Defekt ist +32), der Roh-Knick, die Struktur-Zähler und das gepaarte
Lineal. Die Papier-Strecke hat zudem zwei Lesungen (Grau gegen Maske),
die an blasser Spitzentinte auseinanderlaufen — beide werden berichtet.

**Stand** (alle Zahlen datierte Zitate aus §14 „Welle `sep11`" und
„Tintenpfad-Arme `sep11`", Wurzel `ccb036a5eb20…`, BLAS gepinnt): #591
13 Zeilen 0 · 93 · 0,78 xh, 63 Wörter 0 · 331 · 1,49, dev-19 dtw 0,044230
· p90 0,090673 · aiou 0,7867, gegen die Kette 7 : 12; die Kombination der
drei tragenden Arme (Spitzen-Lesung · Normalen-Fit · Tinten-Brücke, #592)
0 · 95 · 1,34 und 0 · 330 · 4,77, dtw **0,041356** · p90 0,091040 · aiou
0,7876, 18 : 1 gegen #591, 9 : 10 gegen die Kette, 10 : 9 gegen It. 18 der
Nachtschleife.

**Adoptiert am `sep12` (Autor-Entscheid A45).** Die formale Runde (§14
„Tintenpfad-Adoption `sep12`", Wurzel `c7f2efd9cf37…`) hat Basis und Arm
neu gemessen: dev-19 **0,038351** · p90 0,048012 · aiou 0,7929 gegen
Kette v5 0,045772 · 0,088356 · 0,7660, gepaart **15 : 4** (Δ-Median
−0,008311, p 0,019), Papier-Umkehrungen über 63 Wörter 0 in der Maske
(Kette 44), k0-Soll 81 → 80 (dessen Gate ist auf einem Folger-Paar nicht
verwertbar; das Verdikt trägt die drei anderen). Die **erklärte
Acht-Schalter-Konfiguration**
(`tip_read` · `rail=tentfit` · `edt_upsample=4` · `ink_bridge_xh=1.0` ·
`hairpin_tip` · `ride_back` · `tip_grey_stop` · `self_jump`) ist seither
die VORGABE von `TintenpfadWeights`; der Stand, gegen den die Arme
gemessen wurden, bleibt als ganze Konfiguration reproduzierbar
(`--legacy-p6`). Ledger und offene Blöcke:
[`../reference/verfahren-tintenpfad.md`](../reference/verfahren-tintenpfad.md);
offene Arme in §7.11, die Negative der Runde (Stummel-Filter,
Doppelstrich-Evidenz) in §7.9.

**Doktrin-Fragen, die nur der Autor entscheidet:** ob das Grau des Crops
als Grenzlage innerhalb der Maskenränder noch „eine Lesung der Tinte" ist
(Normalen-Fit); Lift gegen Chord (13 Absetzer kaufen 0,78 xh, JUMP 1,0
gibt 7 bei 4,12 — das Lineal trennt beide nicht, die Bilder schon); ob
ein Spitzenlauf (`tip_extend`) Lesung oder Erfindung ist; ob die
Rückfahrt auch an Großbuchstaben-Stämmen fahren darf (`Pulver`, `Einen`);
und — seit A45 die eine noch offene Ernte-Frage — ob die VORKOMMEN aus
der Tintenpfad-Bahn geschnitten werden sollen. Der Ernte-Schalter
`--follower tintenpfad` ist gebaut und Vorgabe, aber er bewegt nur die
gespeicherte BAHN: eine Laufform-Zeile ist ein Ankersatz, der Tintenpfad
dekodiert eine Bahn, und eine per Bogenlänge erfundene Anker-Zuordnung
wäre eine stille Umdefinition dessen, was eine Laufform misst.
Rückfallebene der ganzen Route, wörtlich:
„wenn das nicht klappt muss ich jedes Wort von Hand nachzeichnen".

## 5 Verworfen / korrigierte Annahmen

- **„Small-p auf der 4090 fein-tunen" — verworfen (2026-08-14):** Es gibt
  keinen Trainingscode und wird keinen geben (Autoren: PaLI-Stack nie
  open-source, Release „unlikely"; frozen SavedModel; keine
  Community-Fine-Tunes). Ein Fine-Tune hieße ViT-B/16 + mT5-base
  reimplementieren — ein eigenes Forschungsprojekt. Ersatzrichtung: nach
  T0 ein kleines, EIGENES Trajektorien-Modell auf Engine-Paaren
  (Cursive-Transformer-Präzedenz: ~3.500 Wörter genügen); Gewichte auf
  DB-Inhalten bleiben per Open-Core-Regel außerhalb des Repos.
- **„LDTW = auf 512 Punkte resampeln und durch 512 teilen" — verworfen:**
  PEN-Nets LDTW ist unconstrained DTW geteilt durch die Länge des
  OPTIMALEN Pfads. Unsere Headline übernimmt genau diese Normalisierung
  und heißt `dtw_xh`, weil Resampling + xh-Einheit sie trotzdem
  unvergleichbar mit publizierten Werten machen.
- **„AIoU = beide Bahnen mit gemessenem Halbbreiten-Radiusfeld sweepen" —
  verworfen:** Das Paper vergleicht die PREDICTION per
  argmax-3×3-Dilatation gegen die TINTENMASKE des Bildes; ein
  Halbbreiten-Radiusfeld würde den bewusst getrennten Breiten-Kanal in
  die Geometriezahl zurückkoppeln und wäre kein AIoU. Wir implementieren
  papertreu gegen `ref_mask.png` — was die Spalte nebenbei auf alle 63
  Wörter ohne Nachfahrung ausdehnt.
- **Symmetrisches Chamfer-Mittel als Begleitzahl — verworfen:** Es
  maskiert genau die Asymmetrie (fehlende Marke → nur Recall-Hälfte),
  die das Marken-Gate braucht; beide Richtungen werden getrennt geführt.
- **Ein einziger gewichteter `trace_loss` — verworfen:** Ein erfundenes
  Gewicht zwischen „0,02 xh Body-Fehler" und „ein fehlender i-Punkt"
  wäre eine Zahl, die niemand gemessen hat; deshalb Co-Primär-Gates
  statt Loss-Faltung.

## 6 Stand & Leiter

| Stufe | Inhalt | Stand |
|---|---|---|
| **A** | `word_instances.json`-Artefakt + Frame-Gate (Exporter + Fetcher), deklarierter Fixture-Re-Export (Re-Baseline nach #334/#336), dieses Doc | **PR #337** |
| **B** | `tools/tracebench`-Lineal (Metriken + Zähler + Split) + Vorregistrierung §14 + Glossar | **PR #339** |
| **C** | Harness + Provider + authored-Gate + erste Baseline-Tabelle (= Freeze-Akt; Kette: dtw 0,062 med · 19 erfundene Kreuzungen · Retrace-Ratio 1,51) | **PR #341** |
| **D** | **Duell-Ansicht** (alle Kandidaten + Hand-Referenz über dem Crop, final UND als Schreib-Animation) + **Chronik** (create-only Rundenhistorie, dbsnapshot-Muster) | **PR #344** |
| **1** | `tools/pairlab/trace.py`-Move + 3 additive chain.py-Affordances (inert bewiesen) | **PR #338** |
| **2/3** | `tools/pairlab/follow.py` + CLI + Tests (**PR #343**); §14-Vorregistrierung der Arme (**PR #342**) | **gemergt** |
| **4** | Folger-Sweeps: Arm ① λ-Leiter (**PR #345**, ehrliches Negativ), Arm-⑥-Unterbau (**PR #346**), Arme ⑤+⑥ (**PR #347**, Overlap freigesprochen · Korrespondenz-Kappe), Arm ⑥b klassenbewusste Korrespondenz (**PR #348**, Hypothese bestätigt, keine Adoption), Arm ⑨ Topologie-Wächter (**PR #355**, Kontrakt hält, beide Kills feuern — Route-A-Fazit); kein Default adoptiert | **abgeschlossen** |
| **5** | `tools/inksight/`-Pipeline (isoliert, Umgebung verifiziert, erstes Kurrent-Ergebnis) | **PR #340** |
| **6** | Das Duell: Struktur-Zähler v2/v2.1 + Soll-Spalten (**PR #351/#352/#353**), Route G (**PR #354**), InkSight-T0 (**PR #356**), Duell-Seite mit 6 Ebenen | **abgeschlossen** |
| **7** | humanbench-WORT-Runde (neuer Item-Renderer; Bias benannt: der Autor beurteilt eigene Nachfahrungen — Abkühl-Abstand oder Zweitrichter) | **erste Runde gefahren `sep02`** (Basis gegen LF11, Adoption ausgelöst); der K-E-Tie-Breaker ist am `sep09` als **Runde 9** gefahren und geht 44 : 0 unentschieden aus — der Modus entscheidet diesen Fall nicht |

**Betriebsregeln:** DB wird von Bench/Folger nie beschrieben; Fixtures +
`landmarks.py` + `core/geometry.py` + `core/quality_suetterlin.py`
(Retrace-Konstante) sind während einer Folger-Runde eingefroren; ein Voll-Re-Export der Fixture-Roots ist IMMER eine
deklarierte Doppel-Re-Baseline (wordbench + tracebench) mit datiertem
§-Eintrag — der erste Akt einer Runde ist `--only instances` gegen die
bestehenden Roots.

## 7 Optimierungsplan je Verfahren (2026-08-15)

Grundlage: die Befund-Matrix „Wort × Verfahren" über alle
Duell-Artefakte (`temp/tb-v21-chain-r0`, `tb-guard-*`,
`follow-guard-*-run`, `tb-inksight-*`, `tb-routeg-t0`) plus eine
Recherche-Runde (vier parallele Agenten: Befund-Mining, Route-A- und
Route-B-Literatur mit Quellen-Verifikation, Composer-Verortung im
Code). Jede Maßnahme unten ist ein KANDIDAT — sie wird erst gebaut,
wenn sie ihren eigenen vorregistrierten §14-Eintrag hat, und nach den
bestehenden Betriebsregeln gemessen (tracebench + Soll-Spalten
eingefroren; Composer-Änderungen messen zusätzlich wordbench
`word_loss`/`pair_loss` und deklarieren den compose-golden-Bruch als
datierte Re-Baseline).

### 7.1 Befundlage — wo die Fehler wirklich sitzen

1. **Zwei Wörter tragen 59,8 % des Kettenfit-Fehlers:** `unter`
   (dtw 0,4389 — Berührungs-/Überlagerungs-Stapel: `touch` 1→5,
   `overlap` 0→3) und `muß` (0,2421 — die ß-Retrace-Zone sitzt am
   falschen Ort, `retrace_matched` 0). Bei `muß` ist InkSight roh
   **2,9× besser** als der Kettenfit auf demselben Bild — der Defekt
   ist fit-spezifisch, nicht bildbedingt.
2. **Die Berührungs-Klasse bricht 6 von 7 Wächter-Zurückweisungen**
   und kostet damit den gesamten Release-Gewinn (dtw-Δ Median exakt
   0,0 auf allen drei prox-Sprossen).
3. **Strukturdefekte sind dtw-unsichtbar:** `will` schreibt 1 von 3
   Kreuzungen bei unauffälliger dtw 0,0453, `laden` hat 2 fehlende +
   2 erfundene Kreuzungen bei 0,0746. Nur die Zähler sehen das.
4. **Die i-Punkte sitzen beim Kettenfit SCHLECHTER als bei der
   prior-freien Kontrolle** (`mark_pos_err_xh` Median 0,129 gegen
   0,046) — ein isolierter, billig behebbarer Defekt.
5. **InkSight:** `und` ist ein reiner Bahnfehler (0,395 = 8–9,6×
   Kette bei Struktur-Σ 0), `Wer` scheitert an einem
   Ein-Punkt-Strich (Kontraktverletzung, `status: failed`), und die
   Retraces gehen systematisch verloren (11–12 von 15 Zonen, +20/21
   Pen-Lifts). Verdacht für das „hinten heraus kippt es"-Muster
   (Owner-Beobachtung an `unter`): die breitesten Crops (bis 310 px,
   w/h ≈ 4–5) liegen an bzw. jenseits der
   Aspect-Ratio-Filtergrenze 4,0 der InkSight-Trainingsdaten.
6. **Korrektur einer §14-Attribution:** die „9 erfundenen
   Berührungen der Komposition" (Arm-⑨-Fazit) gehören dem
   KETTENFIT (`touch_cand` 17 gegen Hand 8). Die Komposition selbst
   schreibt nur 2 Berührungen (beide w-intern) und 4 Überlagerungen
   (alle t-Balken-intern) vor — sie ist strukturell knapp, aber
   nicht zu eng. Nachtrag in §14 im selben PR.

### 7.2 Verfahren 1: die Komposition (Initialisierung) — der Top-Hebel

Gemessen: Komposition 22 Kreuzungen gegen Hand 23, aber die Differenz
ist wortweise größer, als die Summe zeigt (`soll_cross_agree` 7/10,
`soll_zones_agree` 6/10 — Abweichler `mit`, `unter`, `Wer`, `zwei`,
`linken`). Drei Mechanismen, alle im Code verortet:

- **K1 — „Schnitt am Kreuzungspunkt" wird „Schnitt mit Überstand".**
  Drei Klassenregeln schneiden heute je genau eine Kreuzung weg, weil
  der Strich AM Kreuzungspunkt endet und der Durchstoß-Zähler
  (`PIERCE_MARGIN_UNITS` 0,05 xh) eine Endpunkt-Berührung nicht
  zählt: der t-Balken-Schnitt (`BAR_EXIT_BASES`,
  `core/compose.py:1720-1748`), `LOOP_EXIT` am
  Schleifen-Selbstschnitt (`:1666-1682`) und `KRINGEL_EXIT`
  (`:1689-1711`). Kandidat: ein kleiner Überstand (~0,03 xh, auf den
  Platten nachmessbar) jenseits des Schnittpunkts; beim t zusätzlich
  die Startanker-Frage (Join ab Stamm vs. ab Balkenende — die
  Gegenprobe „Schnitt ganz aus" gewinnt die t-Kreuzung, verliert aber
  die Join-Kreuzung, das Wort-Total bleibt 2/3). Misst:
  `soll_cross_agree` JE WORT (nie über die Summe — 2 fehlende und 1
  überzählige Kreuzung heben sich sonst auf), `word_loss` der
  t-Wörter.
- **K2 — Pass-Through-Kopplung.** Jede Kopplungsregel endet den
  Verbinder heute AUF dem Zielbuchstaben (der Endpunkt `p3` ist das
  x-verschobene erste Tinten-Sample des Zielglyphen,
  `core/compose.py:1194`) und löscht den Anstrich unter dem
  Kopplungspunkt (`:2100-2113`); die join-gebildete Schleife (d/e —
  in `die` ist die EINZIGE Hand-Kreuzung join-gebildet) entsteht nur
  dort, wo zufällig nicht getrimmt wird. Die Gegenprobe zeigt: Trim
  abschalten allein erzeugt KEINE Kreuzung (22 bleibt 22, Zonen
  11→14) — der Wirkstoff ist ein ÜBERSCHIESSEN des Verbinders über
  den Kopplungspunkt hinaus (~0,08–0,12 xh, Kreuzungshöhe =
  `ENTRY_COUPLE_Y`). Risiko: Doppelung statt Schleife bei zu kurzem
  Überstand; `linken` liegt schon bei Soll 4 gegen Hand 3
  (Über-Kreuzen möglich).
- **K3 — der W-Ansatz ist KEIN Composer-Fehler.** Der Composer hat
  gar keinen Eintritts-Retrace-Mechanismus, und die W-Chartzeile ist
  ein einziger Strich ohne Retrace-Paare und ohne Laufform-Zeile —
  Stufe `chart_ductus`: das W braucht eine Neu-Tracierung mit
  Ansatz-Retrace durch den Autor (+ danach die W-Laufform). Ein im
  Composer ERFUNDENER Ansatz ohne Plattenmessung wäre
  Doktrin-widrig. → Korb/Todoist, Owner-Schritt.
  **Zurückgezogen `aug19`** (§14 „Zweiter Nachtrag"): die
  19er-Referenz zeigt KEINEN W-Ansatz-Retrace — die These stammte
  aus der Zeit vor der Nachfahrung. Die fehlende Wer-Soll-Zone ist
  die doppelt gefahrene e→r-Diagonale der Hand
  (Beleg-Eigenschaft). Das reale W-Problem ist per Autopsie (§14
  „Dritter Nachtrag") NICHT der Join (Verbinder bleibt ≤ 0,56 xh,
  komponiertes e normal bei 0,94): die komponierte W-FORM liegt
  ~0,4 xh links der Hand-Apexe, das folgende e startet in der
  dritten Hand-W-Schleife — die Laufform-Lücke des W (1 QC-Fit,
  kein `LAUFFORM_SX`-Eintrag) — Laufform-Arm, kein
  Autorenschritt.
- **K4 — keine Berührungs-Maßnahme.** Nach der korrigierten
  Attribution (§7.1 Punkt 6) gibt es composer-seitig nichts zu
  entschärfen; die Kandidaten-Konstanten (`ARM_FUSE_GAP`,
  `ALIGN_MIN_CLEARANCE`) feuern auf diesem Wortsatz nachweislich
  nicht.
- **K5 — der Composer-Auftrag e-BREITE, seit `aug16` offen, seit
  `sep09` beziffert.** Er stammt aus der `aug20`-Autopsie zu K-C
  (Befund (d), `unter`: komponiertes `e` 1,32 xh gegen 0,65 xh der
  Hand) und hatte bis zur Runde 9 keinen Adressaten aus einer
  Urteilsrunde. **Stand nach Autor-Entscheid A39 (2026-09-09):** der
  Auftrag ist BESTÄTIGT und bleibt ein Composer-Auftrag — der
  Saat-Abstand-Sensor (`tools.pairlab.seedgap`, §14 „Kette K-G
  Saat-Registrierung `sep09`") hat die beiden Hälften des Problems
  getrennt gemessen, und die FORM-Hälfte („Saat-Rest") ist der
  stärkere Prädiktor der sichtbaren Zickzack-Zonen (Pearson +0,691
  gegen +0,417 für die Platzierungs-Hälfte, partiell bei kontrollierter
  Wortlänge +0,592 gegen +0,157). Die Platzierungs-Hälfte ist
  werkzeugseitig als Kette-Arm K-G gefahren; die Form-Hälfte ist es
  ausdrücklich NICHT, weil sie `core/compose.py` bewegt — also
  Produktoberfläche unter der goldenen Fixture
  `tests/fixtures/compose_golden.json.gz` und damit eine deklarierte
  Re-Baseline. **Sie braucht eine eigene Vorregistrierung und den
  Autor-Entscheid, nicht einen Folger-Arm.** Was sie hätte: eine
  Messung der Hand-Buchstabenbreite je Vorkommen gegen die komponierte
  (die Ernte hat die Vorkommen, `laufform`-Zeilen die Breiten), und
  eine Klassenzerlegung, bevor irgendeine Konstante bewegt wird.

### 7.3 Verfahren 2: Kettenfit + Folger (Route A) — Formulierung statt Gewichte

Das Arm-⑨-Fazit steht: mit DIESER Formulierung (EDT-Punktdatenterm +
Prox-Release + Budget-Veto nach dem Solve) ist der Fit am
struktur-sicheren Optimum; weitere Gewichts-Arme sind sinnlos. Was
bleibt, sind Änderungen der FORMULIERUNG — geordnet nach
Aufwand/Risiko:

- **A1 — Marken separat nachfitten (billig, isoliert).** Die
  Kontrolle beweist, dass 0,046 xh Marken-Ortsfehler aus derselben
  Tinte lesbar ist; der Kettenfit liegt bei 0,129, und bei
  muß/und/unter/zwei matcht gar keine Marke. Ein Mini-Fit nur der
  Marken-Striche auf die Restmaske (Tinte minus Körper-Claim), nach
  dem Körper-Solve, unabhängig vom Solver.
- **A2 — Datenterm härten: SDM + Dichtebewusstheit.** Der
  EDT-Punktterm ist tangential blind (Anker rutschen ENTLANG der
  Tinte) und dichteblind (zwei Pässe auf einer Kante kosten nichts).
  Squared Distance Minimization (Wang/Pottmann/Liu, ACM TOG 2006)
  liefert das korrekte lokale Abstandsmodell (tangential weich,
  normal steif); ein dichtebewusster Chamfer-Term (Density-aware CD,
  Wu et al., NeurIPS 2021) bestraft Mehrfachzuordnung. Adressiert
  Stranding UND den Pass-Kollaps mit der kleinsten Code-Änderung.
- **A3 — Kreuzungen als explizite Variablen.** Die
  PolyVector-Flow-Zerlegung (Puhachov et al., SIGGRAPH Asia 2021):
  erst Keypoints (Kreuzungen/Endpunkte), dann Topologie (wer
  verbindet sich mit wem), dann erst Geometrie. Unser
  `landmarks.py` ist bereits die Ink-Seite dieser Korrespondenz,
  und das Duktus-Soll sagt a priori, WELCHE Kreuzungen existieren
  müssen — die KreuzungsHÖHE wird damit gemessene Variable statt
  Nebenprodukt. Direkt gegen `laden`/`will`/`zwei` (fehl- oder
  unplatzierte Kreuzungen bei unauffälliger dtw).
- **A4 — Barriere statt Veto.** Das IPC-Muster (Li et al., ACM TOG
  2020): die vom Duktus-SOLL erlaubten Kreuzungspaare werden von der
  Prüfung ausgenommen, jedes andere Segmentpaar bekommt eine glatte
  Barriere plus eine kollisionsgefilterte Schrittweite — dann KANN
  der Fit keine neue Kreuzung erfinden, das Budget-Veto wird
  strukturell überflüssig (und das Budget kommt aus dem Soll statt
  aus der Chain-Init, die es heute selbst verletzt). Preis: eigene
  Line-Search oder eine äußere Augmented-Lagrange-Schleife um
  L-BFGS-B; das ist die teuerste Route-A-Maßnahme.
- **A5 — Retrace als Zwei-Pass-Zwang aus Breiten-Evidenz.** Der
  gemessene Blindfleck beider Datenterme. Die Breite liegt als
  2·EDT längst vor: eine Zone mit lokaler Breite ≈ 2× Strich-Median
  ist Doppelpass-Evidenz (Kato/Yasuhara führen „double-traced" als
  eigenen Kantentyp; StrokeStrip zeigt die gemeinsame
  Parametrisierung, in der zwei Pässe verschiedene
  Parameterintervalle belegen und der Kollaps nicht mehr
  kostenfrei ist). Direkt gegen `muß` (ß-Zone) und die
  Retrace-Ortsfehler (`laden` 0,246 xh).
- **A6 — Schedule umdrehen (GNC).** Heute: erst fitten, dann Veto.
  Standard der Literatur: Struktur-Constraints hart ab Iteration 0,
  Datenterme über einen Graduated-Non-Convexity-Kern langsam
  hochfahren (Blake/Zisserman 1987; Yang et al., RA-L 2020). Erst
  sinnvoll, wenn A4 die harten Constraints liefert.

- **A7 / K-C — Tinten-Evidenz-Maske (Autor-Fund „Flecken",
  2026-08-20).** Der Autor las die K0-Z-R-Augenschein-Seite und
  fragte nach Flecken; die Autopsie bestätigte es an zwei (zwei
  Nadeln enden IM Fleck), Galoppieren (Durchschein der Rückseite,
  drei von vier Exkursionen) und die-2 (dort die eigene Marke). Der
  Fit sieht ALLE Komponenten der eingefrorenen Maske als Zugfeld und
  Coverage-Ziel; Dunkelheit trennt echte von fremden Komponenten
  vollständig (Lücke 0,38–0,74). Evidenz-Hygiene VOR jeder
  Formulierungsänderung — §14 „Kette K-C". **GEMESSEN `aug20` nacht:
  alle sechs Gates bestanden** (Soll 107 → 86 bei 0 schlechter, null
  aiou-Verlierer, dev-dtw-Median 0,0453 = Bestwert, Galoppieren −83 %,
  40 fremdtintenfreie Wörter byte-gleich). **ADOPTIERT als Kette v4
  (`aug21`, Autor-Go):** `ink_evidence=True` als Folger- UND
  Harvest-Default (Archäologie `--no-ink-evidence`), datierte
  Re-Baseline §14 „Kette v4 `aug21`". Nächste Kettenarme
  (Kampagnen-Reihenfolge, Autor `aug21`): Marken-Claim-Trennung
  (Tinten-Zuweisung per Strecke: Stufe 1 Marken, Stufe 2 Kringel),
  dann Soll-Quellen-Autopsie (daß) → K0-Z-R-Wiedervorlage auf
  K-C-Evidenz → K-D Tinten-Korridor.
- **A9 / K-E — Tinten-Zuweisung per Strecke (Autor-Ansatz,
  2026-08-21).** Nicht welche Tinte zieht (K-C), sondern WEN sie
  ziehen darf: heute sehen alle Samples eines Runs ein Feld und
  einen Coverage-Topf — der eigene i-Punkt zieht in die-2 die
  d-Schleife (V-Nadel, der einzige v4-Verlierer), und dasselbe
  plattgezogen ist der Verdacht hinter den 7 verbliebenen
  unechten Retrace-Zonen an kleinen Kringeln. **Stufe 1
  (Marken-Claim-Trennung):** Marken-Strecken (Assembler-Kriterium
  am Init) claimen ihre dunkle Komponente im
  0,6-xh-Lineal-Radius; ein Claim schaltet Feld UND Coverage um,
  ohne Claim ändert sich nichts. Pre-Reg §14 „Kette K-E".
  **Stufe 2 (Kringel):** nur bei haltender Stufe 1 — braucht den
  Duktus-Prior als Verbrauchs-Zuordnung; Messgröße unechte
  Retrace-Zonen an Schleifenbuchstaben; eigene Pre-Reg.
  **GEMESSEN `aug21`: K-E1 und die Ein-Faktor-Konversion K-E2
  (Breitenfelder ungeteilt) beide per aiou-Gate verworfen** — die
  benannten Ziele heilen (die-2: Soll 4 → 1/2, dtw −0,028, V-Nadel
  weg; netto-Kreuzungen −3, Retrace −2), aber vier diffuse
  Körper-Deckungs-Risse hängen nachweislich an denselben
  Distanz-/Coverage-Kanälen wie die Heilung (Breiten-Hypothese
  per Byte-Identität widerlegt). Familie geschlossen, Stufe 2
  nicht eröffnet; Wege §7.9 (humanbench-Tie-Breaker ·
  Distanzfeld-NUR-Claim).
- **A8 / K-D — Tinten-Korridor (Autor-Idee, 2026-08-20).** Eine
  Sperrzone um die erweiterte Tinte, die die Bahn nicht durchstoßen
  darf (Barriere auf dem Abstandsfeld statt weichem Zug): verbietet
  Schräg-Abkürzungen durch Gegenschleifen (unters e) und Nadeln ins
  Papier unabhängig von der Maske. Benanntes Risiko: ein versetzter
  Seed (unter: 0,65 xh) erreicht seine Tinte dann nicht mehr über
  Papier und wird auf der falschen eingesperrt — unters Wurzel ist
  die komponierte e-Breite (§7.2), die kein Korridor heilt.
  **GEMESSEN `aug21` (§14 „Kette K-D"): GEGENSTANDSLOS NACH v4
  geschlossen, ohne Implementierung** — das vorregistrierte
  Exkursions-Inventar (Sprosse 0, kein Solve) findet auf v4-Basis
  UND v5-Anwärter kein einziges Wort über 0,35 xh Papier-Exkursion
  (Set-Maximum 0,33): die Nadel-Klasse, für die der Korridor
  erfunden wurde, ist von K-C an der Wurzel geheilt.
  Wiedervorlage-Auslöser: ein künftiges Inventar zeigt eine neue
  Papier-Nadel-Klasse (das Inventar-Skript ist der stehende Sensor).
  **Der Auslöser ist `sep09` zum ersten Mal gezogen worden** (§14
  „Kette K-G `sep09`"): auf dem Saat-Arm steht `regieren` bei
  **0,427 xh** mit 0,16 xh Bogenlänge über der Schwelle, während die
  Basis desselben Tages kein Wort über 0,35 kennt (Maximum `Sporn`
  0,323). Der Arm ist NICHT adoptiert, die Produktions-Kette also
  unberührt — der Korridor bleibt geschlossen, aber die Auslöse-Zeile
  ist ab jetzt eine gemessene und keine hypothetische. Wer den
  Korridor wiedervorlegt, tut das gegen einen Arm, der die Klasse
  erzeugt, nicht gegen die Produktion.

Reihenfolge (Autor-Auftrag `aug21`): K-C ✓ (v4) → K-E Stufe 1 →
(K-E Stufe 2 nur bei haltender Stufe 1) → Soll-Quellen-Autopsie
(daß) → K0-Z-R-Wiedervorlage auf K-C-Evidenz → K-D; danach
A2 → A3 → (A4 oder A5) → A6. A1 ist adoptiert (opt-in). NICHT
wieder aufgenommen: weitere λ/Gewichts-Sweeps der alten Formulierung
(durch ①⑤⑥⑥b⑨ erschöpfend negativ beantwortet).

### 7.4 Verfahren 3: InkSight roh (Route B1) — ohne Training

- **B1 — Best-of-N über Input-Augmentierungen (~1 Tag, erster
  Griff).** N Decodes über augmentierte Crops (Rotation-,
  Scale-Jitter, Strichbreite — exakt die InkSight-eigenen
  Trainings-Augmentierungen, also in-distribution), gerankt mit
  unserem vorhandenen Lineal gegen die GEMESSENE Tinte
  (Chamfer/DTW). Präzedenz aus derselben Gruppe: Afonin et al.,
  ICDAR 2023 („more than halving the character error rate").
  Nebeneffekt: der `Wer`-Ein-Punkt-Strich verschwindet, sobald EIN
  Ensemble-Mitglied kontraktkonform ist.
- **B2 — Tiling auf Seitenverhältnis ≤ 2 (1–2 Tage).** Die
  InkSight-Trainingscrops sind auf 0,5 &lt; w/h &lt; 4,0 gefiltert;
  unsere breitesten Wörter liegen daran/darüber und verschenken über
  die Langseiten-Skalierung die halbe Token-Auflösung in y. Zwei
  überlappende Fenster je breitem Wort, Bahn-Stitching im Overlap —
  die Rücktransformation existiert in `to_candidate.py` bereits.
  Erklärungs-Kandidat für das Owner-beobachtete „hinten heraus
  kompletter Quatsch" bei `unter`.
- **B3 — billige A/Bs (Stunden).** Padding-Farbe (`pad_black` ist
  Colab-Default, für Papier-Crops nicht offensichtlich richtig),
  Kontrast/Binarisierung vor der Inferenz; einmalig `Recognize and
  derender.` messen (erwartet schlechter: konditioniert auf die
  eigene Fehllesung — der text-Prompt-Befund legt das nahe).
  Decoder-Parameter sind im SavedModel NICHT exponiert
  (`serving_default` nimmt nur `input_text` + `image/encoded`).
- **B4 — InkSight als Initialisierung des eigenen Fits (Tage).**
  Das etablierte Muster „learned init + classical refine"
  (ConvexAdam; Deep Vectorization of Technical Drawings): unsere
  Verfeinerung existiert bereits, nur die Init wird getauscht.
  Ehrlich segmentweise einsetzen, nicht global — InkSight ist in
  dtw 1,5× schlechter, aber an Kreuzungen sauberer und bei `muß`
  2,9× besser: der Tausch lohnt DORT, wo der Composer-Init
  nachweislich schwach ist.
- **B5 — Retrace-Rückgewinnung über den Prior (Tage bis 1 Woche).**
  Der SET/SORT-Befund benennt das Formulierungsproblem: eine
  Segment-PERMUTATION kann einen Retrace nicht ausdrücken, eine
  Segment-SEQUENZ MIT WIEDERHOLUNG schon. Die vom Duktus-Soll
  geforderten, von InkSight ausgelassenen Zonen werden als
  Wiederholung des betroffenen Segments wieder eingesetzt, die +20
  Lifts entlang der Soll-Strichfolge wieder verbunden — Ordnung und
  Retrace-Wissen kommen vom Prior, die Geometrie bleibt gelernt.

### 7.5 Verfahren 4: eigenes Trajektorien-Modell (Route B2, 4090)

Erst NACH den B1-Hebeln (einziger Punkt mit echtem Projektrisiko).
Zuschnitt nach Cursive-Transformer-Vorbild (Greydanus/Wimpee 2025:
442k Parameter, 3.500 Wörter genügten; Repo ohne Lizenz → aus dem
Paper nachimplementieren, keinen Code kopieren), bildkonditioniert
per Cross-Attention; Ausgabe ist eine geordnete Koordinatensequenz,
Retraces sind also NATIV darstellbar — der Punkt, an dem InkSight
strukturell scheitert. Trainingsdaten: Engine-Renderings
(kalligrafisch korrekt über die Federmodelle — das verkleinert den
Sim-to-Real-Gap gegenüber naiven Rasterizern) mit
Augraphy-Degradation (MIT; Tinten-Bleed, Papiertextur,
Scan-Artefakte), 3.500–50.000 Wörter, auf der 4090 in 1–2 Wochen
messbar. Die ~63 getracten Belege sind der Held-out-Realtest; die
Gewichte bleiben per Open-Core-Regel außerhalb des Repos (auf
DB-Inhalten trainiert). Skriptübergreifender Transfer ist belegt
(Diffusion-TR generalisiert von Chinesisch auf ungesehene lateinische
Buchstaben). Fallback, falls from-scratch stockt: keiner über
InkSight (kein Trainingscode, §5) — dann ist B4/B5 die Route.

### 7.6 Verfahren 5: Fusion (nach ersten §7-Ergebnissen)

Ordnung/Strichfolge/Retrace-Wissen vom Prior, Geometrie vom besten
verfügbaren Kandidaten je Region; Übereinstimmung = Konfidenz,
Widerspruch = Prüfstelle. Publizierte Vorbilder für die Mechanik:
Raster-to-Vector (Liu et al., ICCV 2017 — Netz schlägt Junctions
vor, ein Integer-Programm erzwingt die Topologie) und Free2CAD
(Li et al., SIGGRAPH 2022 — Zwischenergebnisse werden geometrisch
korrigiert, BEVOR sie als Kontext weiterlaufen: das Gegenmittel
gegen Reihenfolge-Drift). Ehrlicher Befund der Recherche: KEINE
publizierte Arbeit fusioniert eine handautorierte Duktus-Bibliothek
mit einem gelernten Derendering-Modell — hier gibt es kein Rezept
zum Abschreiben. Die Kontrolle `routeg` wird grundsätzlich NICHT
optimiert (sie bleibt die Nulllinie des Duktus-Prior-Werts).

### 7.7 Wellen, Messdisziplin, Owner-Schritte

| Welle | Maßnahmen | Charakter |
|---|---|---|
| **1** (sofort, billig, unabhängig) | K1 ✓ (#358) · K1b ✓ (#359, ersetzte K2: der Evidenz-Rest war das Stamm-Retrace, nicht die Kopplung) · A1 ✓ (#360, −55 % Marken-Ortsfehler, opt-in) · B1 ✓ gemessen (ehrliches Negativ: Orakel-Lücke = der Fund) · B3 (A/Bs, offen) | **abgeschlossen bis auf B3** |
| **1b — Vorschub** (Owner-Fund an den K1b-Overlays) | P1 ✓ (#361: Bowl-Tuck · w/v-Rückwärts · Balken-Steigung) · P1b ✓ (#362: longs-Ausnahme) · P2 ✓ (#363: align-Floor; Arkaden = Beleg-Varianz, geschlossen) — `word_loss` 0,1110 → 0,1081, `pair_loss` 0,1657 → 0,1466 | **abgeschlossen**; §14 „Welle 2 · P1/P1b/P2" |
| **2** | **P3 KOARTIKULATION (Owner-Priorität „zeitnah", 2026-08-15) — ABGESCHLOSSEN `aug16`, §14 „Welle 2 · P3": die Vorstudie (248 Vorkommen) maß die Asymmetrie — Schwanz = Klassenkonstante (Chart-/Laufform-Frage), Kopf = echte Koartikulation nach Hoch-Exits (p < 0,0001); die drei vorregistrierten Entry-Klassenregeln K1 (Balken→Rund) · K3 (Deckstrich→Arkade) · K2 (d-Abgangs-WINKEL) wurden alle gemessen und von ihren eigenen Gates verworfen (K1: Klassen-Split, K3: Wort/Drill-Split, K2: beide Lineale monoton dagegen) — die Knöpfe bleiben deklariert-aber-neutral für die Bestätigungssatz-Nachkalibrierung; stehend: Verbinderform-Hypothese + O2-Trim-Jitter-Bugfix** · B2 (Tiling) · A2 (SDM/DCD) · K3 (Owner: W-Trace + Laufform, z prüfen) | je eigene Vorregistrierung |
| **3** | A3 (Kreuzungs-Variablen) · B4 (Init-Tausch, segmentweise) · A5 (Zwei-Pass-Zwang) · ordnungs-bewusstes B1-Auswahlsignal (Ziel +0,0067, Deckel −0,0124) | Tage bis 1 Woche |
| **4** | A4 (Barriere) · A6 (GNC) · Route B2 (eigenes Modell) · Fusion | die großen Umbauten |

Messdisziplin unverändert: jede Maßnahme bekommt VOR der ersten Zahl
ihren §14-Eintrag (Hypothese, erwartete Wörter, Kill-Kriterien);
Composer-Maßnahmen (K1/K2) messen dreifach — `soll_cross_agree`/
`soll_zones_agree` je Wort, wordbench `word_loss`/`pair_loss` (dürfen
nicht regressieren) und den deklarierten compose-golden-Bruch als
datierte Re-Baseline; alle Nachfahr-Maßnahmen laufen auf den 10
Dev-Wörtern, der Bestätigungssatz (Owner, sobald wieder am Tablet:
Umlautwort, langes ſ, +1 Versal, Marken mit Absetzen) bleibt der
Schlussstein, an dem jeder adoptierte Gewinn bestehen muss.

**Nachkalibrierungs-Protokoll bei neuen authored-Wörtern**
(Owner-Direktive 2026-08-15: „nur 10 Wörter — fix einplanen, dass
weiter getuned wird, wenn mehr verfügbar sind"). Die Evidenz der
Kalibrierungen hat zwei EHRLICH VERSCHIEDENE Böden: Die
VORSCHUB-Konstanten (Bowl-Tuck, w/v-Rückwärts, Balken-Steigung,
align-Floor) ruhen auf den ~218 QC-gefilterten Dissektionen des
HARVESTS über alle 63 Wörter + 33 Drills — aus dem Scan lesbar,
ohne Nachfahrung, solide n. Die TOPOLOGIE- und ORDNUNGS-Wahrheiten
(dtw, Strukturzähler, Marken-Orte, Soll-Vergleiche, Retraces —
alles, was der Scan prinzipiell NICHT hergibt: Strichfolge,
Absetzen, doppelt beschriebene Tinte) ruhen auf den 10
nachgefahrenen Wörtern und sind entsprechend dünn (Balken-Klasse
n=6, longs-Rückwärts n=1). DESHALB, stehend: Jede neue
authored-Charge löst denselben Ablauf aus — (1) `--only
word-instances`-Refill der Fixture-Roots, (2) die
Diagnose-Erhebung neu (Drift-Profil + signierte doff-Attribution
je Platzierungsregel), (3) jede Konstante, deren Klassen-Median
sich um > 0,05 xh bewegt oder deren Varianz-Verdikt kippt
(Arkaden-Luft!, Diagonalen-Trim, longs-Ausnahme), bekommt eine
datierte Nachkalibrierung mit den P1/P2-Gates, (4) die
`--split confirm`-Wörter bleiben dabei Bestätigung und wandern NIE
in den Dev-Satz (Append-never).

### 7.8 Namensfamilie und die Lotse-Route (Owner-Entscheid 2026-08-16)

**Die Anzeige-Namen.** Die Duell-Seite (und die spätere öffentliche
Methoden-Seite) führt die Verfahren unter lesbaren Namen; die
technischen Namen (Kettenfit, Route G, `routeg-graph`) bleiben in
Code und datierten §14-Einträgen unverändert — die Übersetzungstabelle
ist der Glossar-Eintrag „Duell-Namen":

| Anzeige-Name | technisch | Stand |
|---|---|---|
| **Hand** | die eigene S-Pen-Nachfahrung (Referenz) | steht |
| **Kette** | Kettenfit MIT Struktur-Wächter (Arm ⑨) | steht — seit A45 (`sep12`) Baustein und messbare Route, nicht mehr die Duell-Basis |
| **InkSight** | Small-p, derender-Prompt | steht (text-Prompt = Diagnose, von der Seite genommen) |
| **Nullprobe** | Route G / `tools/routeg` | steht |
| **Zögling** | eigenes Trajektorien-Modell (Route B2, §7.5) | geplant |
| **Vier Augen** | Fusion (§7.6) | geplant |
| **Feinschliff** | Natürlichkeitsfilter (zweite Stufe, Glättung mit Struktur-Wächter) | als MESS-Arm verworfen (§14 Lotse v0.6 `aug16`: das Lineal sieht den Zickzack nie — Resampling schluckt ihn; Glättung ist eine reine Darstellungsstufe beim Konsumenten) |
| **Chor** | ordnungs-bewusste Auswahl unter Varianten (B1-Nachfolger) | Welle 3 |
| **Lotse** *(Arbeitstitel)* | Skelett direkt fahren, Duktus als Karte (unten) | v0.9 (`aug17`, §14): dev-19 dtw 0,0578 = Ketten-Niveau, gepaart −24 %, p90 halbiert, Netto-Kreuzungsdefekte 7 (Rest = Soll-Differenzen); adoptiert: Auslauf 1,0 · Doppelzonen-Kartenfahrt · Zonen-Ausweitung 0,35 · gepinnte Selbstschnitt-Fenster 0,35 |
| **Tintenpfad** | Strang-Dekodierung, `tools/pairlab/tintenpfad` (§4d): Tinte zuerst, Buchstaben danach | Kandidat (`sep11`, §14 „Welle" + „Tintenpfad-Arme"): Kombination dtw 0,041356 · aiou 0,7876, 9 : 10 gegen die Kette; Ecken-Kombination (`sep12`, PR #595) dtw 0,038351 · aiou 0,7929, **15 : 4 gegen die Kette**. **Seit A45 (`sep12`, §14 „Tintenpfad-Adoption") der STANDARD-FOLGER** — die erklärte Acht-Schalter-Konfiguration ist die Vorgabe des Werkzeugs, die Zahlen auf der Wurzel `c7f2efd9cf37…` reproduziert, [`../reference/verfahren-tintenpfad.md`](../reference/verfahren-tintenpfad.md) |

**Verfahrensseiten (seit 2026-08-18):** Je stehendem Verfahren führt
eine Register-Seite Steckbrief + Versions-Ledger —
[`../reference/verfahren.md`](../reference/verfahren.md) (Übersicht +
Versions-Konvention) mit den Seiten Kette · Lotse · InkSight ·
Nullprobe. Diese Tabelle bleibt die Übersetzungstabelle der Namen;
Zahlen wohnen weiter in messjournal.md §14.

**„Kette+ ist die einzige Kette."** Owner-Entscheid nach der
Kreuzungs-Frage: es gibt KEIN Beispiel, wo eine vom Fit ERFUNDENE
Kreuzung das Wort richtiger macht — join-gebildete Kreuzungen (der
einlaufende Verbinder formt die e-Schleife) stecken bereits im
Soll-Budget, und wo die HAND mehr kreuzt als die Komposition
(t-Deckstrich, ß, e-Einläufe), ist das ein Composer-Defekt, der am
Soll zu fixen ist, nie eine Fit-Freiheit. Die Duell-Seite zeigt
darum nur noch die gewachte Variante als „Kette". Die
PRODUKTIONS-Seite (structure_guard als Harvest-Default für die
`traced`-Zeilen) ist ein eigener, messungs-affiner Schritt mit
eigener §14-Vorregistrierung: dtw-neutral erwartet (Arm ⑨ maß Δ
exakt 0), die Strukturzähler müssen Richtung Soll fallen, dbsnapshot
vor jedem Re-Harvest, Owner-Go vor dem DB-Write.

**Route „Lotse" (Owner-Idee 2026-08-16).** Nicht Buchstabe
auflegen-und-verformen (Kette), sondern wie die Nullprobe DIREKT auf
der Tinten-Mitte fahren (Skelett-Graph) — und nur an den
Entscheidungsstellen (Kreuzung, Berührung, Abzweig, Lücke) den
Duktus wie eine KARTE fragen: links oder rechts? Geometrie damit
ganz aus dem Skelett (die Nullprobe zeigt, dass genau das perfekt
auf der Tinte liegt: AIoU 0,833 > Hand 0,685), Ordnung, Topologie
und jeder Abbiege-Entscheid ganz aus dem Prior (komponierte Bahn
oder Chain-Init als Karte) — die Doktrin „Geometrie aus der Tinte,
Ordnung aus dem Prior" radikaler als die Kette, und kein
#278-Bruch, denn der Duktus entscheidet die Route. Bausteine liegen
bereit: der routeg-Skelettgraph, `landmarks.py`, das Soll-Budget
(Kreuzungen/Retraces a priori), Retrace = dieselbe Kante zweimal
fahren, Marken per Prior zuweisen, Lücken als Prior-Brücke. Eigene
§14-Vorregistrierung VOR der ersten Zahl, wenn begonnen.

### 7.9 Rettungswege der ehrlichen Negative (stehende Liste)

**Owner-Direktive 2026-08-16** (nach der P3-0/3-Runde): Ideen, die
beim Verwerfen aufkommen — und was eine verworfene Maßnahme doch noch
ins Ziel bringen könnte — werden festgehalten statt in §14-Schwänzen
zu verstreuen. Stehende Regel: **jeder §14-Ergebnis-Eintrag eines
Verworfenen schließt mit benannten Rettungswegen oder explizit
„keiner benannt"**, und diese Tabelle wird im selben PR ergänzt.
Leitplanke: Konversion heißt immer neuer MECHANISMUS, neue EVIDENZ
oder neuer SENSOR mit frischer Vorregistrierung — nie derselbe Knopf
mit weicheren Gates (das wäre genau das Nachstimmen, das die
Disziplin verhindert).

**Nachtrag 2026-09-02 — ein Sensor für die Naht.** Mehrere Rettungswege
dieser Tabelle (J1 · J2 · J3 und „Verbinder-FORM statt gerader
Balken-Linie“) zielen auf denselben, bis dahin unvermessenen Ort: den
Knick, mit dem ein generierter Verbinder den Buchstaben verlässt und den
nächsten erreicht. Seit PR #478 misst ihn `seam_deg` als reine
Report-Spalte (Glossar „Naht-Winkel“, `tools/wordbench/seam.py`);
das Fenster ist mit 0,05 xh Bogenlänge bewusst kleiner als die 0,12 xh,
auf die der Composer seine Verbinder-Tangenten ausrichtet. Erste Zahl auf
der eingefrorenen Worttafel 1922: Abgang **+12,52°**, Ankunft
**−3,40°** im Median über 207 der 214 Joins (Fixture-Wurzel `sep02`);
auf der `aug14`-Wurzel derselben Platte +11,87° / −3,26° über 206 der
214 — der Unterschied liegt an der Wurzel, nicht am Sensor. Der
Verbinder geht also systematisch STEILER ab, als der Buchstabe zuletzt
lief, und kommt nur wenig flacher an. Damit hatte der Rettungsweg
„Verbinder-Form“ erstmals ein Maß — und noch am selben Tag seinen Arm:
J4 (`exit_trim`) beseitigt den Knick fast vollständig (+12,52° →
−1,39°), scheitert aber an Gate (b), weil `dconn` über eine Naht, die
die Grenze zwischen Buchstabe und Verbinder verschiebt, konstruktiv gar
nicht urteilen kann. Der Sensor hat also gehalten, was er sollte: er
hat den Defekt sichtbar gemacht UND die Blindstelle des Lineals. Die
Zeile dazu steht unten (J4/J4b), die Konversionen in §7.11.

| Verworfen (§14) | Fund / gemessene Decke | Rettungsweg | Auslöser |
|---|---|---|---|
| B1 Best-of-N (`aug15`) | Orakel −0,0124 in denselben N Antworten bewiesen; Ranker ist ordnungs-blind | ordnungs-bewusstes Auswahlsignal („Chor", Ziel +0,0067) | Welle 3 |
| P3-K1 Balken→Rund (`aug16`) | +126°-Ankunftsfehler bleibt real; verworfen wurde nur der HÖHEN-Knopf | Verbinder-FORM: gekrümmter Einfall statt gerader Balken-Linie | eigene Pre-Reg |
| P3-K3 Arkaden-Lift (`aug16`) | Wort/Drill-Split desselben Joins; Nebenfund: Spline-Jitter deaktiviert den generischen O2-Trim für Arkaden-Köpfe | (a) O2-Trim-Jitter-Bugfix als eigener Gewinnkandidat → **GEMESSEN `aug16` (§14 „O2-Trim-Jitter"), Ausgang (b): der Bugfix verliert und wird verworfen** — der Jitter war keine Schlamperei, sondern eine zufällig entstandene KLASSENREGEL (`n` profitiert von hoher Toleranz, `r` von tiefer); die Toleranz bleibt deklariert 0. Stehender Nachfolger: dieselbe Trennung ABSICHTLICH als Klassenregel formuliert, mit frischer Vorregistrierung; (b) Kontext-Regel statt Uniform-Konstante | (a) erledigt — verworfen, Klassenregel-Nachfolger offen; (b) Bestätigungssatz |
| P3-K2 d-Abgangswinkel (`aug16`) | beide Lineale monoton dagegen, kein Split | nur Nachkalibrierung (Klassen-n 8/18) | Bestätigungssatz |
| Arm ⑨ Topologie-Wächter (`aug16`) | Tinten-Gewinn und Struktur-Erfindung in DIESER Formulierung untrennbar; `structure_guard` bleibt Werkzeug | Route „Lotse" (§7.8): Skelett fahren, Duktus als Karte | eigene Pre-Reg |
| Arm ⑥/⑥b Landmark-Gewicht (`aug14`) | Korrespondenz-Kappe gelöst (classed punktweise kostenlos), Gewicht trotzdem nutzlos im Folger-Setting | klassenbewusste Ziele stehen bereit für ein Setting, in dem die Kreuzung wirklich wandern kann (Lotse) | mit der Lotse-Runde |
| Folger-Arme ②③④⑦⑧, **abgeschrieben 2026-09-03** (Autor-Entscheid; §14 „Vorregistrierung der Folger-Arme `aug14`", Nachtrag `sep03`) | Kein eigenes Negativ, sondern ein geerbtes: alle fünf sind GEWICHTS-Arme derselben Formulierung, und die hat Arm ⑨ mit dem Route-A-Fazit geschlossen (der Kettenfit steht am struktur-sicheren Optimum DIESER Formulierung, dtw-Δ exakt 0). Was die Route seit `aug14` bewegt hat, waren Formulierung und Evidenz (K-A · K-B · K-C · K0-S), kein Gewicht | Kein Rettungsweg innerhalb der Gewichts-Familie — das wäre derselbe Knopf mit weicheren Gates. Der einzige benannte Weg zurück ist eine **neue Formulierung, in der ein Gewicht überhaupt etwas anderes tun kann** (die Wächter-Schicht ist der Präzedenzfall: sie hat den Fit nicht neu gewichtet, sondern ihm eine Annahmeregel gegeben); dann frische Vorregistrierung, neue Arm-Nummer, nie die alte wieder aufmachen | keine Wiederaufnahme ohne neue Formulierung |
| P2a Arkaden-Luft · P1 Diagonalen-Trim (`aug15`) | Beleg-Varianz ±0,1 xh, Ruler monoton dagegen | Dissektions-Forderung im Nachkalibrierungs-Protokoll (§7.7) | Bestätigungssatz |
| Methodik-Lücke (quer, `aug16`) | drei Kills wurden von Netto-Deltas ≤ 0,0007 entschieden — das Lineal ZUCKT dort nur, die Gates machen daraus ein Nein | humanbench-WORT-Runde als vorregistrierter Tie-Breaker für ruler-indifferente Fälle (\|Netto-Δ\| < ε bei starker Dissektions-Evidenz) | eigene Pre-Reg + Runde |
| Lotse v0.2 (A5) Parallel-Versatz (`aug16`) | `DOUBLE_PASS_OFFSET_FRACTION` aus der Breiten-Evidenz bringt keine Kreuzung zurück: fast-parallele Züge kreuzen einander nie transversal, ein Versatz verschiebt sie nur | Knoten-Sehne statt Parallel-Versatz (als v0.3 versucht, s. u.); die Klasse selbst ist mit der Karten-Geometrie in den Ritt-Doppelzonen gelöst → **UMGESETZT als v0.5, adoptiert** | **erledigt** |
| Lotse v0.3 Knoten-Sehne (`aug16`) | `JUNCTION_CHORD_RADIUS_FRACTION` — aiou-Kill; der Fund darunter ist real und trug die ganze weitere Route: lange GETEILTE Schienen, auf denen beide Pässe denselben Korridor fahren | (a) Karten-Vorfahrt genau in diesen Zonen — als v0.4 am falschen Trigger versucht, als v0.5/v0.9 richtig getroffen und adoptiert; (b) Sub-Strich-Trennung der geteilten Schiene | (a) **erledigt**; (b) offen, geringer Leidensdruck |
| Lotse v0.4 Karten-Vorfahrt in Retrace-Zonen (`aug16`) | `MAP_PRIORITY_IN_RETRACE` — nicht der Mechanismus war falsch, sondern der TRIGGER: Karten-Retrace-Zonen sind nicht die Orte, an denen der Ritt die Karte braucht | derselbe Mechanismus am Ritt-Doppelzonen-Trigger → **UMGESETZT als v0.5, adoptiert** (dtw 0,101 → 0,085, fünf Kreuzungen zurück) | **erledigt** |
| Lotse v0.6 Feinschliff (`aug16`) | `SMOOTH_ITERATIONS` — das Wort-Lineal ist für den Zickzack der Route blind (dtw/aiou indifferent), eine Glättung kann sich darauf also nie belegen | Glättung ist eine DARSTELLUNGS-Stufe beim Konsumenten, keine im Kandidaten; als Kandidaten-Knopf `aug20` endgültig geschlossen (Glättungs-Proben: auch am Betriebspunkt kein Fenster ohne Verlierer). Soll der Zickzack zählen, braucht er einen eigenen SENSOR — die humanbench-WORT-Runde ist der benannte | Sensor-Weg: eigene Runde |
| Lotse v0.10 Punkt-Knoten (`aug19`) | Anker-Offsets als Punkt-Knoten scheren das Feld an der Kreuzung (Merge/Oskulation in dichten Clustern); Gewinnseite real (aiou +0,027, Ortsfehler halbiert, Spurious-Heilung) | Plateau-Feld = starre Cluster-Translation → **UMGESETZT als v0.11, adoptiert** | erledigt |
| Lotse v0.11 Stufe "all" (`aug19`) | Zonen-Rides/Brücken-Pinning scheitert um genau EIN Galoppieren-Doppel-X (Netto 8 > 7); die Doppel-X-Duplikate sind 4 der 6 Rest-Spurious | EIN X je Knoten-Cluster — als v0.12 Plateau-Sehne versucht und VERWORFEN (s. u.); wartet auf einen Mechanismus, der Duplikate schließt, ohne das X zu kosten | wartet |
| Lotse v0.12 Plateau-Sehne (`aug19`) | der Wackel WAR das X: an Schleifenschlüssen laufen beide Pässe tangential, ihre Sehnen sind parallel und schneiden sich gar nicht (missing 1 → 8, Retraces zerstört); die Duplikate sind zugleich KEINE Topologie-Erfindung (das X ist real, nur doppelt) | (a) Entdrillung des kleineren Wiggle-Bogens zwischen Duplikat-Paaren; (b) asymmetrische Sehne (nur der spätere Pass) | je eigene Pre-Reg, geringer Leidensdruck |
| K0-Wächter „strikt besser" (`aug16` zweiseitig · `aug19` soll-bewusst) | die Struktur friert beide Male (104=104 bzw. 107=107); das aug19-Protokoll beweist die Ursache: die runden-ATOMARE Rückweisung verwirft eine gebündelte Soll-Reparatur (unter: overlap 3→2 erlaubt, touch 3→6 verboten — beides in EINEM Solve) | **zonale Rückweisung** → **GEMESSEN `aug20` (K0-Z + Ratsche K0-Z-R): beide per Gate verworfen, die Substanz ist enorm** (Ratsche+0,55: Soll 107 → 99, null aiou-Verlierer, Tinten-Gewinne bis +0,15, dev-dtw-Median-Bestwert; Zone 0 byte-identisch) — der letzte Riss (daß 2 → 3) autopsiert zu ZWEI DIVERGIERENDEN SOLL-QUELLEN (Guard `structure_zones` = 2 Retrace am daß-Init, Metrik `ductus_soll` = 1) · **Soll-Quellen-Autopsie** (welche Zählung der daß-Komposition stimmt?), dann Wiedervorlage mit EINER Pipeline für Budget/Guard-Soll/Counts/Metrik; der zwei-Trade (dtw +0,014 gegen aiou +0,092) ggf. per humanbench-Tie-Breaker. **Autopsie ERLEDIGT `aug21` (§14 „Kette K0-S"): die Metrik hatte recht** — die zusätzliche Wächter-Zone ist ein plattgezogener Init-Splitter am daß-d-Kopf (Chart-Anker + Verbinder drücken den Schleifenschluss zusammen), die Komposition kreuzt sauber; das aug19-Soll las die Init-Nachbildung statt der kanonischen Quelle. Wiedervorlage vorregistriert: `soll_source=composition` (geteilter Kompositions-Builder aus `ductus_soll`), Leiter Divergenz-Karte → Soll-Stack → Ratsche+0,55, Gates unverändert. **GEMESSEN `aug21` (K0-S): ALLE Gates bestehen auf beiden Sprossen** — Divergenz-Karte: 40/63 Runs, jedes d-Wort trägt die daß-Signatur; Ratsche+0,55 auf Kompositions-Soll: Soll 85 → 77 bei 0 schlechter, dev-aiou-Median +0,0216, schlechtester dtw +0,0014, der alte zwei-Trade INVERTIERT (−0,0100 dtw) — beide aug20-Risse als gelöst gemessen; **ADOPTIERT `aug26` als Kette v5** (§14 „Kette v5"): Autor-Go 25.08., gegen die vorregistrierte Soll-Stack-Basis nachgemessen — 63er-Soll 86 → 79 (7 besser · 0 schlechter), aiou-Median der bewegten +0,073, null Verlierer; der Mechanismus per `guard_outcome`-Spalte sichtbar (26 von 31 bewegten Wörtern waren in der Basis ein Runde-1-Rollback auf den Init, die Zone rettet sie). Offen bleiben die 13 Wörter, die auch v5 auf den Init zurückwirft — Rettungswege dafür sind PRÄVENTIVE Terme im Abstieg (Abstandsterm gegen erfundene Berührungen, Schleifen-Halteterm gegen Kreuzungskollaps), nie Annahme-Regeln; „Fallback auf das ungewächterte Ergebnis" ist geprüft und verworfen (= Abschaffung des Wächters, Soll ~107 > Init 86) | **erledigt — adoptiert** |
| Lotse v0.13 Stufe 0,8 (`aug19`) | das weite Entdrillungs-Fenster tötet auch GENUIN nahe echte Paare (mits t-Doppel 0,07 xh) — Geometrie allein kann Gewebe-Duplikat und echtes enges Doppel nicht trennen. **Autopsie-Nachmessung `aug20`:** auch MIT Lineal-Soll-Budget bleibt 0,8 tot — Galoppieren würde komplett heilen (Netto 2 → 0), aber unter verliert ALLE drei X, weil die Karte unters Kreuzungs-ORTE nicht kennt (vierte Platzierungs-Bestätigung); der Punkt-Abstand trennt die Klassen nicht (0,27–0,29 gegen 0,17–0,32 xh, überlappend) | **präzisiert `aug20` (Karten-Soll-Autopsie):** die Platzierungskarte matcht 40/41 Hand-X (median 0,150 xh) — der 0,8-Blocker ist Soll-VOLLSTÄNDIGKEIT, nicht Platzierung (unters t-Stamm-Doppel: Hand 2 X — Abstieg + versetzter Rückpass —, Karte 1; jedes Zähl-Veto fällt am 12-Events-über-1-Soll-Cluster als Commons-Problem; das Reservierungs-Veto v0.17 rettet ein X, das ungedeckte fällt weiter) → erst der **Karten-Soll-Vollständigkeits-Arm** (Composer: Join- und Rückpass-Schleifen, „Hand 34 > Komposition 25"), dann das Fenster wiedervorlegen. **Weiter präzisiert (`aug20` spät, t-Stamm-Autopsie): der Composer ist unschuldig** — die rohe Komposition führt 41/41 Hand-X; die „Lücke" ist die 0,12-xh-Abtastung (Auflösungs-Grenze, v0.18) | schritt-invariante Reskalierung (v0.18-Weg b), dann Fenster + Leiter |
| Lotse v0.18 Auflösungs-Leiter (`aug20`) | Struktur-These exakt bestätigt (Netto 5 → 3, unters letzter missing heilt, ein Galoppieren-Gewebe fällt) — aber die Ritt-ÖKONOMIE ist sample-denominiert (`RIDE_DOUBLE_MIN_GAP` in Samples, Brücken-Preis pro Sample): dtw bis +0,035 (muß-Familie), aiou-Median −0,004, neue Retrace-Defekte; 0,04 = Drift, keine Konvergenz. Rettungsweg „feine Emission" an den Proben tot (die rohe Karte trägt Kompositions-Mikrostruktur: 32 Spurious — die 0,12-Glättung ist Teil des FILTERS) | **schritt-invariante Reskalierung**: MIN_GAP in xh, Brücken-Preis pro Arc — dann die Leiter wiedervorlegen (die Netto-3-Ernte wartet dort). **Wiedervorlage `aug20` spät (v0.19): Re-Denominierung bleibt (Sprosse 0 byte-identisch), Leiter ERNEUT verworfen** — der Drift ist Emissions-Feinheit, nicht Ökonomie: feinere Brücken emittieren die Karten-Mikrostruktur mit; Struktur und Geometrie hängen an derselben Auflösung · ~~Karten-Glättung vor Feinabtastung~~ **an den Proben verworfen (`aug20` nacht): der Drift besteht auf geglätteter Karte fort — die letzte Kopplung ist die ENTSCHEIDUNGS-GRANULARITÄT des Viterbi selbst.** Die Auflösungs-Familie ist ausgemessen und geschlossen (Ökonomie invariant ✓, Emission ✓, Karte ✓); 0,12 = Betriebspunkt, unters t-X2 = bleibende Grenze. Der Betriebspunkt-Glättungs-Kandidat wurde an der Fenster-Feinleiter ebenfalls verworfen (kein Fenster ohne Verlierer; Entscheidungs-Kipp-Punkte, keine Systematik) — **die Karten-/Abtastungs-Familie ist erschöpft, die Route sitzt in einem empfindlichen Optimum** | kein weiterer Anlauf dieser Familie; verbliebene Lotse-Wege: Zonen-Stufe (p-Oskulations-Mechanik) · anderer Solver; nächste Kampagnen-Arme: Kette K0-zonal · InkSight B2/B3 |
| Lotse v0.14 „all"+Entdrillung (`aug19`) | Tinten-Gewinne real (aiou +0,012, G erstmals fast hand-gleich geritten — Sichtbeweis), aber die Struktur kippt in GENAU den zwei schlimmsten Karten-Form-Regionen (G-Kopf-X stirbt an der formfremden G-Karte, p erfindet eines) — Netto 8 > 6. **Wiedervorlage `aug19` spät auf der LF3b-Karte: erneut verworfen (Netto 7 > 5), und die Karten-Form-These ist damit WIDERLEGT** — dieselbe Galoppieren-Bruchstelle auf topologie-sauberer Chart-G-Karte; die Tinten-Gewinne bestätigen sich (aiou +0,004, p90 −0,001, kein dtw-Verlierer) | (a) G-Kopf-Ritt-Autopsie unter „all" → **ERLEDIGT `aug20`**: der Riss ist die parität-blinde ENTDRILLUNG, nicht die Pinnung (vor der Entdrillung hat „all" das X und den saubersten Ritt); (b) selektive Pinn-Stufe → **UMGESETZT als v0.16-Leiter**: „bridges"+Lineal-Soll-Budget ADOPTIERT (reiner Tinten-Gewinn, Struktur stellen-identisch), „zones"/„all" scheitern nur noch an der p-Oskulation (+1, Platzierungs-Familie) — das G-Kopf-X überlebt dort unter Budget | Zonen-Stufe: nach dem K1-p-Platzierungs-Arm wiedervorlegen |
| Lotse v0.15 soll-budgetierte Entdrillung (`aug19`) | das Budget erbt die Karten-Platzierungsfehler (unters e→r-Soll liegt neben der Tinte → echtes Paar stirbt trotz Budget) und die Radius-Zählung vetiert wills Fix (benachbartes echtes X in der Gewebe-Nachbarschaft) — dritte unabhängige Bestätigung der Karten-Form-Decke | Wiedervorlage GEMEINSAM mit v0.14 nach den Laufform-Armen → **UMGESETZT `aug20` als Lineal-Soll-Budget (v0.16), ADOPTIERT**: die Autopsie fand die Wurzel — die rohe Soll-Zählung listet jeden Karten-Schnitt ~doppelt (wills falsches Veto: 6 „Soll" gegen wahre 4); mit dem gefrorenen Kreuzungs-Detektor als Soll-Quelle löst sich wills Veto und das G-Kopf-Veto feuert korrekt | erledigt |
| Lotse v0.8 Selbstschnitt-Fenster (`aug17`) | Topologie vollständig bestätigt (Netto-Defekte 32 → 4, dtw erstmals unter der Kette), aber die ROHE Karten-Geometrie der Fenster kostet Tinten-Deckung (aiou-Kill um 0,003 bzw. 0,075) | v0.9: dieselben Fenster ans Ink GEPINNT (Topologie/Winkel von der Karte, Lage von den Board-Punkten) | eigene Pre-Reg, gemessen in derselben Runde |
| Laufform LF1 Lücken-Schluss, beide Stufen (`aug19`) | die Gewinnseite ist die größte der Lotse-Kampagne (aiou 0,7398 → 0,7527, wordbench −0,0024, spurious 5 → 3, linken-Soll heilt) — verworfen an EINEM Riss: der frische G-Median verliert die zweite Chart-G-Kreuzung (`cross_missing` 2 > 1), und auch die G-Einzelfits zählen nur 0/1/1 | **Topologie-Reparatur LF3**: lokale Chart-Rückblendung im 0,5-xh-Fenster um die verlorene Kreuzung, minimales t per Bisektion — Breite bleibt Laufform, Topologie bleibt Chart | eigene Pre-Reg, gemessen in derselben Runde |
| Laufform LF2 Topologie-Wächter, Voll-Entfernung (`aug19`) | Kern-Erwartung erfüllt (Galoppieren-Soll 6 → 8 = Hand-Übereinstimmung, netto 4), aber die volle Breiten-Entfernung kostet Tinte (+0,00136, schießen +0,034) und kippt den Galoppieren-i-Punkt aus dem Ritt (Marken-Gate) | Reparatur statt Entfernung (→ LF3); der Wächter selbst bleibt als Write-Path-Prinzip (nie eine Zeile speichern, die Topologie verliert) | eigene Pre-Reg, gemessen in derselben Runde |
| Laufform LF3 Buchstaben-Orakel (`aug19`) | Mechanismus richtig (Marken bleiben, aiou +0,007), Orakel zu schwach: das minimale Zellen-t überlebt den Kompositions-Kontext nicht (Galoppieren Buchstaben-Soll 7, Kompositions-Soll bleibt 6) | Kompositions-Orakel → **UMGESETZT als LF3b, alle Gates bestanden, als Kandidaten-Karte adoptiert** | erledigt |
| Laufform LF3b-W, 14-Zeilen-Schreib-Karte (`aug26`) | alles besteht (wordbench −0,0025 bei 16:5, Lotse aiou +0,0086 / spurious 5 → 4, Kette aiou +0,006, Galoppieren-Kette aiou +0,071) — verworfen an EINER Kreuzung auf der Kette (`cross_missing` 13 → 14): Galoppierens o-Saum, den die Karte auf beiden Roots gleich vorschreibt, der Init an derselben Stelle zeichnet und die v2.1-Ring-Regel auf der Schreib-Root als retrace-intern verwirft (2/11 statt 2/1 Partner-Treffer); die Basis ist dort der zurückgefallene Init | **Glyph-Auswahl (vorregistriert): die 13-Zeilen-Karte ohne p besteht ALLE Gates → Write hinter Autor-Go**; p als LF4-Arm: (1) Init-Wächter gegen das Kompositions-Soll, (2) Stamm-Freigabe am Bogen-Rücklauf (K1-Familie), (3) Ring-Regel-Sensor (`CROSS_PARTNER_MIN_HITS`) | je eigene Pre-Reg |
| Laufform LF5 Endblende, volle Chart-Rückblendung an den Strichenden, W {0,25 · 0,5} (`aug29`, Korb #7) | Mechanik richtig (t-Landetangente 86,8° → 37°, K-Austritt −49° → +40°, Korb-Wörter besser: Kugel −0,005, unter −0,008), verworfen an Gate (a): wordbench +0,0114 / +0,0220, Breite 0,161 → 0,188 — die gefitteten Endstrecken sind LÄNGER als die Chart-Stubs, und diese Ausdehnung ist Breite der Hand | Quer-Endblende LF6 (nur der Quer-Anteil zurück) · Fit-Prior an den Endankern (Kette/M4) · evidenz-gesteuerte Blende nur unter dem Boden n < 3 | LF6 in derselben Runde gemessen |
| Laufform LF6 Quer-Endblende, W {0,25 · 0,5} (`aug29`) | Erwartung widerlegt: +0,0132 / +0,0286, dieselben e/n/i/m-Verlierer, Breite UND Übergang steigen — bei gut belegten Buchstaben (e 34, n 31, i 20) sind die Laufform-Enden in keiner Zerlegung Drift, sondern die Hand; nur t (n=4, Kringel-Zug) und K (n=1) enden im Rauschen. Eine GLOBALE Endregel ist der falsche Ort | (1) Prior-Landerichtung in der Grammatik (J1, gemessen: (a) −0,0010 grün, (c) rot) · (2) Fit-Prior an den Endankern · (3) evidenz-gesteuerte Blende je Glyph | J1 gemessen, J2 vorregistriert |
| Übergänge J1 Prior-Landerichtung (`aug29`) | (a) grün (0,106720 → 0,105757, 18 : 14), (c) rot: unter n→t unverändert — `ALIGN_MAX_ENTRY_Y` 0,62 (der `jul`-Workaround für die steile Tangenten-Lesung) sperrt den t-Anstrich (Fuß 0,64/0,70) vom Pass-through, der Kandidaten-Scan bricht am Haken-Segment ab, `d_in` misst am Haken; nicht adoptiert, weil (c) Gate ist | **J2 Anstrich-Verlängerung in den Schaft** (Klassenpfad t/ſ nach Sägezahn: Prior-Richtung + FORK-Kopplungsindex + gerade Linie mit Trim, wie f→t) — J1 wird dort mitgemessen | J2 gemessen `aug29` und verworfen (eigene Zeile), weiter als J3 |
| Übergänge J2 Anstrich-Verlängerung in den Schaft (`aug29`) | (a) rot (+0,0041, 2 : 6), (c) formal erreicht — aber die sieben `fit_ok`-Dissektionen widerlegen die Prämisse: die Hand kommt auf FUSSHÖHE des t an (Anstieg 0,17–0,31 xh, Sehne ≈ 48°, Länge 0,20–0,48 xh, Versatz 0,23), die Regel schreibt die doppelte Plattenlänge (0,81–1,10 xh, Ankunft 0,965); der Haken ist der Laufform-Kopf, nicht die Kopplungshöhe | **J3 tiefe Schaft-Kopplung** (Platzierung unangetastet, gerade Linie zur tiefsten Flankenprobe über dem Haken, Haken getrimmt) · Kopf-Sensor auf der Zeile (erstes Segment gegen die Chart-Landerichtung, t 135° gegen 40°) · aus den Dissektionen kalibrierte Ankunftshöhe | J3 gemessen `aug29` und verworfen (eigene Zeile); Kopf-Sensor → LF9 |
| Übergänge J3 tiefe Schaft-Kopplung (`aug29`) | (a) (b) (c) grün (+0,0001, nur die acht Klassenwörter bewegt, `touch` −1 in allen acht), (d) rot: `dconn` steigt 7/7 — die dissezierten Verbinder enden steil (57–85°), die Platte läuft flach in die Fußregion und der Anstrich steigt erst dann; die gerade Linie schneidet die Ecke ab (Verbinder-Strafe unter 0,05 → 0,09). Der Haken ist die ZEILE: Anker 0 des Laufform-t liegt rechts von Anker 1, Kopf 104° gegen 37° Chart | **LF9 Kopf-Gate** (Fensterrichtung des ersten Zugs, Zeile gegen Chart, τ = 15° = halbes Align-Band) · gezielte Kopf-Reparatur der Zeile (Anker 0 aus den Fits mit maskierter Übergangs-Tinte) | LF9 vorregistriert, dieselbe Runde · eigene Pre-Reg |
| Laufform LF7 Zeilen-Gate über die Natürlichkeits-Lücke N(Chart) − N(Zeile) (`aug29`) | Vorhersage falsch: τ (max der 21 vertrauten Zeilen) = 0,31, das K liegt mit +0,237 darunter; auch „Glätte zuerst" verfehlt es (τ 0,572) — der Kollinearitäts-Term wird auf der Laufform anwendbar, auf der Chart nicht (Äpfel/Birnen), und der Glätte-Term bestraft den Anker-Median-Jitter der vertrauten Zeilen stärker als große Wellen | **Sprung-Ratio auf der Zeile (LF8, adoptiert):** derselbe Detektor wie am Ernte-Gate, τ 2,95, trennt ue/F/ae/b/K von allen vertrauten Zeilen · für Form-Drift ohne Sprung (v, E, P, k): Form-Abstand zur Tafel je Anker in Nib-Radien gegen die vertraute Population (eigene Pre-Reg) | LF8 umgesetzt; Form-Abstand als LF10 `sep01` gemessen und verworfen (eigene Zeile) |
| Laufform LF10 Form-Abstand auf der Zeile (`sep01`) | Vorhersage (i) falsch: τ_form (max p90 der 20 vertrauten Zeilen des Neuexports) = 1,40 — gesetzt vom w (linke Flanke des ersten Schafts und die enger sitzende Schlussschleife: Breite der Hand) —, die Referenzzeile P liegt mit 1,01 darunter (Rang 5 von 22, unter w, Z, sz, g); die Negativkontrolle s (0,42) bleibt frei. Keine der sechs vorregistrierten Varianten kehrt das um (Median 0,48 gegen P 0,36, Maximum 3,00 gegen 2,55, je Richtung, index-weise, zug-agnostisch, Polylinie), und auch die Zug-Zerlegung NACH der Zahl nicht (P-Zug 1 p90 1,15 < sz-Zug 1 1,69). Der Sensor misst Geometrie treu — das Bild zeigt den P-Bogen einen Nib-Radius innerhalb der Tafel, wie die letzte Arkade des w; was das Auge an P als „daneben" liest, ist kein Abstandsbetrag. v, E, k blieben in der Sitzung unmessbar (in Prod seit LF9 gelöscht; Archiv-Kopie und Rekonstruktion aus den Vorkommen vom Auto-Mode-Klassifikator verweigert) | (1) Richtungs-Abstand — Tangentenwinkel Zeile gegen Tafel je Anker, p90 (das flache Segment statt der v-Diagonale ist ein Richtungs-, kein Lagefehler); (2) Tinten-Evidenz der Zeile — Rückzugs-Treue der Fits, aus denen der Median kam, gegen ihre Masken (die n=1-Zeile IST ihr Einzelfit); (3) humanbench-Zeilen-Runde — das Wahrnehmungs-Lineal über die 22 Zeilen als Bilder (menschliche-bewertung.md), das erst sagt, WAS an P stört; (4) Nachtrag v/E/k über `inventory --laufform` (Archiv-Snapshot `2026-08-26T23-16-40Z`, `styles/suetterlin/templates.json` Variante 100, oder Rekonstruktion per-Anker-Median → `build_laufform_canonical`) — bestätigt oder widerlegt die Klasse, hebt das P-Negativ nicht auf | (1)–(3) je eigene Pre-Reg; (4) Autor-Nachtrag |
| K-E1/K-E2 Marken-Claim-Trennung (`aug21`) | die benannten Ziele heilen spektakulär (die-2: Soll 4 → 1 bzw. 2, dtw −0,028, V-Nadel weg; netto-Kreuzungen 22 → 18/19, Retrace 14 → 12, dev-Median exakt gehalten), aber vier DIFFUSE aiou-Risse (auch/schießen/Einen/muß-2, −0,013 bis −0,027): Körper-Deckung über die ganze Wortbreite. **K-E2 (Ein-Faktor: Breitenfelder ungeteilt) widerlegt die Breiten-Hypothese sauber** — 55/63 Kandidaten byte-gleich zu K-E1, darunter auch und muß-2 (zwei der vier Verlierer: der Breiten-Kanal war für sie inert); der Treiber ist die Distanzfeld-/Coverage-UMVERTEILUNG selbst, dieselben Kanäle tragen die Heilung — Gewinn und Verlust in DIESER Formulierung untrennbar (das Arm-⑨-Muster eine Schicht tiefer). Stufe 2 (Kringel) nicht eröffnet (Autor-Bedingung) | (1) **humanbench-Tie-Breaker** — der vorregistrierte Methodik-Fall in Reinform (aiou-Median der bewegten −0,0002 = Lineal-Indifferenz; lokale aiou-Verluste gegen die-2-Heilung + Struktur-Gewinne); (2) **Distanzfeld-NUR-Claim** (Coverage-Topf bleibt v4-Ökonomie, nur das Anziehungsfeld trennt je Klasse; die die-2-Nadel war 4,2× distanzfeld-getrieben; frische Pre-Reg); (3) Claim-Schärfung für Bogen-Strecken (unter/Seiten-Soll-Risse; nachrangig) | (1) **gegangen `sep09` — Runde 9 ist geurteilt und entscheidet nichts** (44 von 44 „kein Unterschied"; eigene Zeile unten, §14 „Kette K-E `sep09`"). Der Arm war zwangsläufig K-E2: der Breitenfeld-Split von K-E1 ist nie committet worden — der Squash-Merge #400 legte nur die Ein-Faktor-Form ab. Damit ist die Familie endgültig zu; (2) eigene Pre-Reg, **neu mit der Sichtbarkeits-Auflage der Runde 9**; (3) danach |
| Übergänge J5 Apex-Übergabe (`sep04`, Audit-Befund 33 / Autor-Entscheid A4) | Die Klasse ist sauber geschnitten und feuert wie vorhergesagt (15/15 Vorkommen; das Golden bricht auf GENAU den sieben vorher gelisteten Wörtern), die Platzierung bleibt byte-gleich (0 von 248) und kein Join verliert seinen Verbinder (335/335) — verworfen an zwei Gates: `pair_loss` +0,002420 (Schranke +0,002) und `gleichzug_doublings` 13 → 17 / 3 → 5. Die beiden roten Gates haben VERSCHIEDENE Träger: alle vier neuen Verdopplungen sitzen auf ß und dem Drill ſſi (Abstand 0,165–0,172 xh bei Nib 0,145), der Paar-Verlust auf t und k (`dk` +0,0305, `mit-2` +0,0252, `dt` +0,0218). Deshalb ist die naheliegende Verengung KEIN Rettungsweg: ohne ß und ſſ steht der Rest bei 3 besser : 8 schlechter mit positiver Summe — der Arm wird röter. Rauschboden desselben Laufs, mitgemessen: dieselbe Zeichenkette spreizt ±0,01 je Wort (`muß`/`muß-2`/`muß-3` −0,0026/+0,0106/+0,0220) | (1) **Die AKTION, nicht die Klasse** — „die Platte schreibt EINE Gerade zum Scheitel" ist aus dem Tafelbogen behauptet, nie an der Probe gemessen; erst den Anstrichbogen der Probe an den 15 feuernden Vorkommen aus `ref_skel` messen, und wenn er bei ≈ 0,06 statt 0,00 liegt, ist eine leicht GEBOGENE Übergabe der nächste Arm; (2) **die Sensorfrage vor der Regeländerung** — zeigt die ß der Platte dieselbe fast-parallele Spitze, die `PARALLEL_DEG` (22°) meldet? Dann gehört das Band des Detektors für gespitzte Scheitel auf den Prüfstand, als eingefrorene Report-Definition mit eigener Pre-Reg; (3) **humanbench-Wortrunde** — Runde 6 liegt fertig (38 Bildschirme, 12 Nullproben, 4 blinde Wiederholungen), identische Platzierung, ein Freiheitsgrad | (1)/(2) je eigene Pre-Reg, Messung ZUERST; (3) **gegangen `sep05`** — Runde 6 gefahren (§14 „Übergänge J5 `sep05`"): das Auge bestätigt das Negativ (Apex-Klasse 1 von 12 für den Kandidaten) und beantwortet Weg (1) nebenbei — die Klasse war richtig, die AKTION ist falsch, gemessen im Payload als 1,67–1,84 xh schnurgerade Übergabe (Pfeilhöhe 0,001–0,002 xh) statt des Anstrich-Bogens. Eigene §7.9-Zeile unten |
| Tafelform r (`sep04`, Audit-Befund 33) | Kein Arm, ein Klassen-Ausschluss mit Messung: in der LF11-Zeile, die in jedem gebundenen Lauf ≥ 3 rendert, bleiben hinter dem letzten Scheitel des r nur **0,072 xh** Bogen und die Spitze liegt **0,004 xh** darunter (Chart 0,411 / 0,094); Austrittstangente über 0,12 xh Chart +25,9°, Laufform **−0,2°**. Es gibt dort keinen Stummel mehr, den ein Übergang übernehmen könnte — eine Absorption löschte die Fahne, statt sie in die steigende Welle der Platte zu verwandeln. Die Fahne ist Buchstabenform geworden | **Autorenfall, kein Code-Weg:** Wizard-Nachfahrung des r mit Wellen-Fahne (Platten `Wer`/`Gewehr`/`unter` als Vorlage, Snapshot vorher), danach Neu-Ernte der r-Laufform (n = 7 Vorkommen ≥ Boden 3). Ein Sonderfall im Code wäre genau das, was A4 vermeiden wollte | Autorenschritt (Todoist) |
| Übergänge J4/J4b Austritts-Kollinearität (`sep02`, Audit-Befund 19) | Der Naht-Knick ist real und die Regel beseitigt ihn fast vollständig: `seam_dep` der Klasse (155 von 207 Joins) +12,52° → −1,39°, Joins über 10° 103 → 15, `word_loss` −0,000535 bei 27 : 33, Paare und PLATZIERUNG byte-gleich (0 von 344 Buchstaben-Anfängen bewegt), 0 `failed`. Verworfen an Gate (b): `dconn` fällt nur in 20 % der gefeuerten Joins. Zwei Drittel des Anstiegs sind Rahmen-Artefakt (der getrimmte Verbinder ist LÄNGER als der dissezierte — die `dconn`-Variante des Vorbehalts, den `pairmeas.py` für `doff` notiert): auf dem gemeinsamen Abschnitt 0,102 → 0,099, aber Fallquote nur 51 % — auch bereinigt fehlt die Evidenz. Post-hoc J4b (nur Joins mit Basis-Knick > 20°) rettet nichts: `dconn` 43 %, `seam_dep` bleibt bei +8,02°. Nebenwirkung: die Ankunft wird schlechter (−3,40 → −6,53) | (1) **Nur die Ankunftsseite** als eigener Arm (der vorregistrierte Kill-Weg, jetzt zusätzlich motiviert); (2) **neuer SENSOR: ausdehnungs-normierte Formdistanz** — `dconn` kann per Konstruktion nicht über eine Naht urteilen, die die Grenze Buchstabe/Verbinder verschiebt; erst bauen und einfrieren, dann den Arm neu vorregistrieren; (3) **humanbench-Wortrunde** (T4) — der Knick liegt unter der Auflösung des Wort-Lineals und J4 ist ein fertiges Kandidatenpaar mit EINEM Freiheitsgrad; (4) den Flick eine Stufe tiefer gar nicht erst lernen (Endblenden-Familie LF5/LF6) | (1) eigene Pre-Reg, ab jetzt mit `dspan`-Gates; (2) **gegangen `sep04`** — `dspan` gebaut, vorregistriert und an J4 abgenommen (§14 „Übergänge S1"): der Artefakt ist beseitigt (Δ +0,0036 gegen +0,0615 bei Start-Ausrichtung derselben Kurven, Fallquote 48,8 % gegen 19,8 % roh und 51 % handbereinigt), das 60-%-Gate des Arms fällt trotzdem — der Sensor macht die Klasse beurteilbar, er rettet J4 nicht; (3) **gegangen `sep06` — Rettungsweg gemessen: Richtung bestätigt, Adoption beim Autor** (§14 „Übergänge J4 `sep06`"): Runde 5 geht **34 : 2** für den Trim unter 36 entschiedenen Bildschirmen (94,4 % gegen ≥ 60 %), die Tie-Schranke fällt mit 42,9 % — und zwar klassenrein: `naht-stark` 26 : 2 bei 9,7 % Ties (beide Schranken ✓), `naht-schwach` 8 : 0 bei 72,4 % Ties, die Klasse, in der die Vorregistrierung Unsichtbarkeit erwartet hat. Damit ist die Blindstelle des Lineals belegt statt behauptet: der GANZE Wort-Verlust des Arms (+0,000581 auf der `sep05`-Wurzel) sitzt in der starken Klasse, und von den 30 dort bestraften Wörtern gehen 18 : 0 an den Kandidaten. Die Verengung als Klassenregel ist in derselben Runde gemessen und verworfen — `exit_trim_min_kink_deg` trennt die beiden Klassen bei keiner Schwelle (ihr Knick ist gleich: +7,90 gegen +7,44), kostet zwischen 5° und 25° mehr als der volle Trim und gibt die Naht-Reparatur zurück. `adopt: false` bleibt korrekt; die Umschaltung ist eine rendernde Änderung und damit Autor-Entscheid (LF11-Präzedenz) — **gefallen am 2026-09-06 als A37: `exit_trim` ist Default**, Wörter 0,108444 → 0,109026 auf unveränderter Wurzel, Paare byte-gleich, Golden deklariert neu gebacken (§14-Nachtrag). Damit ist diese Zeile als Rettungsweg erledigt; offen bleibt allein Weg (1); (4) Laufform-Arm |
| Lotse **Karten-Abdrift** (`sep04`, Absprung-Forensik — kein verworfener Arm, sondern eine benannte Fehlerklasse) | Die Zonen-Vorfahrt (v0.5/v0.7) reicht die Karte WÖRTLICH durch: über die 11 geerbten Zonen-Absprünge ist der Überschuss des Stifts über die Karte im Median exakt **+0,0000** — in allen 11 lag die Karte schon außerhalb des Tintenkörpers. Die Klasse trägt die tiefsten (bis 0,269 xh, `muß-2`) und längsten (Bogen bis 0,84 xh) Absprünge der Runde und ist per Konstruktion ungepinnt (`MAP_RUN_PIN_KNOTS` = „bridges"). Die Ursache liegt damit nicht im Folger, sondern in der PLATZIERUNG der Komposition | (1) **neue EVIDENZ** — die 11 Ereignisse sind eine lokalisierte Platzierungskarte (Ort, Tiefe, Bogenlänge, Knotengrad je Ereignis) und gehören als Eingabe in die offenen Platzierungs-Arme LF4-p / K1-p, nicht in den Lotsen; (2) **bekannter MECHANISMUS** — die in §7.11 offene Zonen-Stufe (`MAP_RUN_PIN_KNOTS` = „zones") holt genau diese Läufe an die Tinte zurück und bekommt hier ihre zweite, unabhängige Begründung | (1) Eingabe für LF4/K1, keine eigene Pre-Reg; (2) Wiedervorlage nach dem p-Platzierungs-Arm |
| Lotse **Fenster-Versatz** (`sep04`, Absprung-Forensik — benannte Fehlerklasse) | In 11 von 15 Fällen lag die KARTE auf der Tinte und der Stift trotzdem daneben: die starre Verschiebung von `_pin_map_runs`/`_pin_forced_runs` zieht die ENDEN des Fenster-Laufs auf die Bord-Punkte und trägt den Bauch mit hinaus (Median-Überschuss **+0,0928 xh**, max +0,2146 bei `Galoppieren`). Der einzige Absprung-Mechanismus, den die Route selbst herstellt — und zweischneidig: in 12 anderen Fenstern zieht dieselbe Pinnung um −0,0165 xh ZURÜCK, weshalb sie in der Summe unauffällig blieb und die v0.9/v0.11-Gates bestand | (1) **neuer MECHANISMUS: formtreue statt starre Pinnung** — Enden auf die Bord-Punkte, Inneres auf den Tintenkörper projiziert (Ähnlichkeits- statt Translations-Fit); (2) **neuer SENSOR: `map_slack_xh`** (`tools/inkpilot/forensics.py`) als Budget in der Form des v0.16-Soll-Budgets — eine Pinnung darf den Tintenkörper-Abstand eines Laufs nicht ERHÖHEN; das erste Gate, das den Defekt je ORT trifft statt in der Summe | je eigene Pre-Reg; Sensor steht bereits |
| K-D Tinten-Korridor (`aug21`) | GEGENSTANDSLOS NACH v4 — das vorregistrierte Exkursions-Inventar (Sprosse 0, ohne Solve) findet auf v4-Basis und v5-Anwärter KEIN Wort über 0,35 xh Papier-Exkursion (Set-Maximum zum 0,33; die aug20-Nadel-Klasse lag bei 0,5–0,83 xh): K-C hat die Wurzel (Fremdtinten-Magneten) geheilt, bevor das Symptom-Verbot gebaut war; kein Negativ der Mechanik | Wiedervorlage-Auslöser: ein künftiges Inventar (`tools/tracebench/excursions.py`, Minuten je Kandidat) oder ein neuer Arm zeigt eine neue Papier-Nadel-Klasse → Barriere mit frischer Pre-Reg, unter-Risiko unverändert benannt | Sensor steht; kein Anlauf ohne neue Klasse |
| **Kette K-F Produktions-Init** (`sep04`, Autor-Entscheid A34) | Verworfen, zurechenbar an Gate 2 (63er-Soll 76 → 77) und Gate 4 (`Galoppieren` +0,0055 dtw, Kreuzungsdefekte 19 → 20); Gate 1 und 5 bestehen. **Der eigentliche Befund ist eine Nullprobe, die die Runde selbst produziert hat:** für 23 der 63 Wörter weicht das Anker-Array des Inits um höchstens **1,78·10⁻¹⁵** ab (nächste Klasse ab 0,00346) — auf dieser bedeutungslosen Störung kippen **9 Wächter-Verdikte**, aiou −0,0298 … **+0,0800**, **4 Verlierer unter der −0,003-Schranke von Gate 3**, Soll netto ±0. 8 der 19 dev-Wörter sind Nullklasse. Gate 3 fällt damit schon gegen eine Null-Änderung: **ein Arm auf der Init-Ebene ist mit dieser Gate-Form nicht entscheidbar**, und die Aussage „der Init kippt Verdikte" ist widerlegt — 1,8·10⁻¹⁵ tut dasselbe. Die Majuskel-Klasse ist die einzige negative Teilmenge (n = 11, Mittel −0,0177; Mechanismus: Produktion startet bis 1,998 xh vom Körperende entfernt, die Naht gehört aber dem Buchstaben), unter dem Rausch-Boden aber nicht separierbar | (1) **sperrend: der Rausch-Boden** — den Folger gegen einen nachweislich bedeutungslos gestörten Init laufen lassen (die 10⁻¹⁵-Umordnung dieser Runde oder ein erklärter 10⁻¹²-Jitter) und die Streuung je Wort als BODEN veröffentlichen; jedes künftige Init-Gate wird in Vielfachen davon formuliert; (2) **naht-verankertes Abspielen** — Grammatik aus der Produktion, Enden auf die Naht der Kette (`prodconn.replay` mit dem Versatz Austritt→Körper-Endpunkt), gegen den Boden aus (1) gemessen; (3) **das Wächter-Verdikt zur Messgröße machen** — eine Stabilitäts-Kennzahl auf Rundenebene (Abstand zur Budget-Grenze) macht aus dem Münzwurf eine Ablesung und ist zugleich das Instrument für den Abstandsterm/Schleifen-Halteterm (§7.11). Ausdrücklich KEIN Weg: derselbe Knopf mit weicheren Gates — (1) ist ein eigener Messakt, keine nachträgliche Lockerung | (1) zuerst, eigene Pre-Reg; (2)/(3) danach, je eigene Pre-Reg |
| **Übergänge J5 Klassenregel vor dem Auge** (`sep05`, humanbench-Runde 6, Autor-Entscheid A36) | Das Menschenurteil verwirft die Regel als Ganzes: **Basis 20 : Kandidat 1** von 21 entschiedenen Bildschirmen (4,8 % gegen die vorregistrierten ≥ 60 %). Je Klasse `apex` 1/12 — und `stem` **0/7 bei EINEM Unentschieden, obwohl `stem_depart` am `sep04` jedes Gate bestanden und beide Headline-Zahlen verbessert hatte** (−0,000100 / −0,001441, 14 : 4). Schärfer noch: die fünf Wörter, die das Wort-Lineal dem Apex-Arm gutgeschrieben hatte (`Soldaten` · `schießen` · `fechten` · `muß-2` · `linken`), gehen **5 : 0 an die Basis** — wo die Kennzahl belohnt, verwirft das Auge. Das Instrument ist dabei sauber: **12/12 Nullproben** korrekt als „kein Unterschied" erkannt (12 der 13 Ties sind sie, unter den 22 bewegten Wörtern bleibt genau eines unentschieden — die Antwortoption ist benutzbar und wurde benutzt; über die LF11-Tie-Quote auf nicht identischen Tafeln sagt das nichts), Verlässlichkeit 4/4 gleicher Arm bei nur 1/4 gleicher Seite, keine Drift — aber **4 < `MIN_PAIRED_REPEATS` 6**, die Runde trägt also keinen ADOPTIONS-Anspruch (den sie nicht braucht: sie stützt den Standard, der ohnehin gilt). Der gemessene Grund steht im Payload und deckt sich mit dem Satz des Beurteilers („unnatürlich gerade Linien … obwohl die einen leichten Bogen haben sollten"): die Übergabe läuft 1,67–1,84 xh mit einer Pfeilhöhe von **0,001–0,002 xh** (in `streiten` 3,30 xh am Stück) und löscht dabei einen Anstrich, der 0,015–0,040 xh Bogen trug — die Tafelzelle trägt t 0,180 · ſ 0,136 · k 0,187 · ß 0,175 xh | (1) **Die Übergabe trägt den Bogen** (neuer Mechanismus): die erzeugte Übergabe bekommt die gemessene Pfeilhöhe ihres Zielbuchstabens mit statt der Sehne; Zielmenge sind die 14 Wörter dieser Runde, in denen die Regel feuert, Gate „Pfeilhöhe/Sehne im Band der Tafelzelle ±25 %" plus die Bedingung, dass `gleichzug_doublings` nicht steigt; (2) **ein Sensor, der die Krümmung sieht** (neuer Sensor): Pfeilhöhe über Sehne des letzten Zugs vor einem Scheitel bzw. des ersten nach einem Austritt, je Join — erst eingefrorene Report-Spalte, Abnahme wie bei `dspan` (Nullproben + Trennschärfe an den 21 entschiedenen Bildschirmen), dann erst Gate. Ohne ihn konnte `stem_depart` alle Gates bestehen; (3) **Autorenweg, von A4 schon benannt**: t/ſ/k im Wizard mit verbindungsfähigem Anstrich nachfahren — dann muss kein Generator einen Bogen erfinden; (4) **dieselbe Klasse mit ≥ 6 Paaren** — ausdrücklich keine weicheren Gates, sondern ein höherer Boden: `n − min_gap − REPEAT_JITTER` ≥ 6 verlangt bei `--min-repeat-gap 5` **≥ 36 Einträge**, für diese Klasse also 14 statt 12 Nullproben; fällig erst, wenn Weg (1) einen neuen Kandidaten liefert | (1) eigene Pre-Reg, jetzt mit Sensor messbar; (2) **gegangen `sep06`** (§14 „Übergänge S2"): der **Unstetigkeits-Sensor** ist gebaut, eingefroren und an BEIDEN Wortrunden abgenommen — Nullproben exakt (Neukomposition trifft die gespeicherten Verbinder auf 0,000e+00, die 3 + 12 identischen Wörter bewegen keine Spalte), und auf `apex` fällt `bow_join` 0,0066 → 0,0034 in 12 von 12 Wörtern, während `kink_max_deg` 38,46 → 50,46 steigt. Instrument gewonnen, mit einer benannten Grenze: KEINE einzelne Spalte ist über alle vier entschiedenen Klassen richtungstreu, und `bow_join` allein hätte Runde 6 falsch entschieden (Rahmen-Artefakt der Population, wie bei `dconn`/`dspan`) — ein Gate darauf braucht die Kanäle getrennt und den Rahmen fixiert; (3) Autorenschritt (Todoist); (4) nur mit neuem Kandidaten |
| **Ink-Clearance an die Feder** (`sep05`, Folgearm des Platten-Nibs, Autor-Entscheid statt Runde) | Jede Tinten-Clearance in Nib-Radien statt x-Höhen, am Kalibrierwert 0,07251 geklemmt. Verworfen an Gate 1 (Verdopplungen bei Halbbreite 0,097 **21 → 21**: `Wer` geheilt, `Seiten` re-segmentiert) und Gate 2 (`coverage` 0,101516 → 0,105761); Golden byte-gleich, Chart-Nib ziffernweise 0,109218 · 0,148198. **Der Grund ist geometrisch und trifft die ganze Klasse:** ACHT der neun neuen Verdopplungen sind der Deckungs-Join NEBEN dem Körper, in den er landet — eine Platzierungs-Clearance verschiebt Join und Landekörper GEMEINSAM, `sep` kriecht 0,176 → 0,178 gegen eine Bandobergrenze 0,262 (das Band zu verlassen bräuchte Skala ≈ 20); die neunte (`Galoppieren` r × e) ist Körper gegen Körper an einer gewollten Arm-Fusion, die per Konstruktion unter jeder Clearance liegt. Die nicht vorregistrierte Empfindlichkeits-Leiter zeigt dazu: Skala 2,0 drückt die Zahl auf 8, fabriziert dabei `regieren` neu, lässt sieben von acht Stellen in Wörtern stehen, die die Chart-Feder gar nicht kennt, vervierfacht den Deckungspreis und ist nicht monoton (9 bei 3,0) — **kein Punkt der Leiter besteht Gate 1**. Zweitbefund, vom Detektor per Konstruktion unsichtbar: neun Glyphen (`a` `o` `sz` `g` `r`-Chart `p`-Laufform `v` `k` `G`) verlieren unter der schweren Feder ihre Binnenfläche, `f` wird eingeschnürt — 31 der 63 Wortproben betroffen, der Befund des Autors | (1) **neuer MECHANISMUS: eine ANFLUG-Regel im Verbinder** statt eines Abstands — der Join dreht seinen letzten Abschnitt vom Landekörper weg, statt neben ihm herzulaufen (Verwandtschaft J4 `exit_trim`, das die Austrittsseite fasst); fällig erst, wenn die Feder wirklich gewechselt werden soll; (2) **Laufform-Zeile statt Chart-Form**, wo die Zeile die weitere Binnenfläche trägt (`r`: 0,0663 gegen 0,0428 — die Zeile überlebt, die Chart-Form nicht; beim `p` umgekehrt): die Öffnungsweite je Zeile als GATE in den nächsten Prod-Re-Harvest (LF12) aufnehmen, heute misst sie kein Laufform-Gate; (3) **Autoren-Nachzeichnung** der acht Formen unter `2·Δhalf` = 0,049 xh, bzw. der Eigenhand-Bestand als zweite Quelle, weil er mit der schweren Feder entsteht. **Nachtrag 2026-09-06, nach der Kringel-Diagnose** (`notes/kringel-binnenflaechen-2026-09-06.md`; die Mittellinien-Schleife der Komposition ist 0,10–0,20 xh enger als die der Platte, davon 0,035–0,104 xh schon in der Mittelachse und 0,004–0,082 xh beim Schritt Vorkommen → Zeile, während je Schleife drei Viertel des Kette-Defizits aus der Mittelachse geerbt sind — Median 0,75, p25 0,50 · p75 1,03; „Kette gegen Skelett" ist signiert −0,0116 und dem Betrag nach 0,0329 xh): (4) **Öffnungsweiten-Gate im Laufform-Schätzer** — eine Zeile darf keine Binnenfläche verlieren, die ihre Vorkommen tragen; macht Weg (2) aus einer Absicht eine Messgröße und trägt sofort das `p`, dessen Laufform-Zeile ihren Kringel schon heute verloren hat (`D0` 0,0095 gegen 0,2556 der Chart-Zeile); (5) **schleifen-treuer Median statt des elementweisen** — die Vorkommen vor dem Median je Schleife ausrichten, damit die Zeile die Form mittelt und nicht Form gegen Lage; (6) **Schleifen-Geometrie aus der Evidenz** für die engen Formen (die Kette hält 7 von 8 offen); (7) **Sensor zuerst: Verschmelzungs-Anzeiger** `(D0_skel − Öffnungsweite)/2` gegen `w_pen` als Report-Spalte, bevor irgendein Öffnungs-Term in einen Fit-Loss geschrieben wird. Ausdrücklich KEIN Weg: die Skala hochdrehen — und ebenso wenig die Feder dünner rechnen, bis die Löcher aufgehen | (1) eigene Pre-Reg, nach dem Feder-Entscheid; (2) mit LF12; (3) Autorenschritt (Todoist); (4) **gegangen `sep06`** als Gate (a) von LF13 — rot, aber 4 verletzte Bereiche der Basis gegen 2 des Kandidaten, keine Regression; (5) **gegangen `sep06`** und verworfen (§14 „Laufform LF13 gemessen"): der Schätzer war nie der Träger, gegen den EIGENEN Stapel kostet er 0,005–0,029 xh gegen 0,016–0,057 xh der Ernte davor, und die Decke jedes schätzerseitigen Mechanismus ist EIN Buchstabe (`sz`), weil `a`/`o`/`g` schon in den Vorkommen zu sind; eigene §7.9-Zeile unten; (6) unverändert offen und jetzt der einzige Weg, der die 0,10–0,20 xh ganz zurückholen kann; (7) **gegangen `sep06`** — gebaut und geeicht (monotone Kurve über sechs Bänder 0,609 → 0,878, `S` bei 0,970), bleibt Report-Spalte |
| **Laufform LF13 schleifen-treue Zeile** (`sep06`, Rettungswege (4)/(5) der Kringel-Diagnose) | Die Registrierung jeder Schleife auf Lage UND Größe des Stapel-Medians vor dem Median. Verworfen an Gate (a) (zwei von sechzehn Schleifenbereichen bleiben unter dem Vorkommens-Median — die Basis verletzt VIER, der Kandidat zwei, keine Regression) und Gate (c) (`bench_loss` 0,108444 → 0,108637, `pair_loss` +0,000003); (b) 0,0268 von 0,03, (d) Identitäts-Gate PASS, (e) Golden byte-gleich. Kennzahl 26 → **23** schließende Wortproben, Verdopplungen bei 0,097 22 → 21, alles über die eine Glyphe `sz`. **Der Grund ist zurechenbar und liegt vor dem Schätzer:** gegen den EIGENEN Eingangs-Stapel gemessen (der LF12-Stapel leitet alle 18 Zeilen byte-gleich ab) kostet die Zeilenbildung nur 0,005–0,029 xh, während die ERNTE davor — das Zerlegen eines Kette-Wortfits in ein zentriertes 120-Anker-Vorkommen — 0,016–0,057 xh kostet; Anteile am Restverlust Lage −22 % · Größe −1 % · Basis +21 % · Formstreuung +53 %. Und die Decke ist gemessen: nur `sz` (0,2167) und `r` (0,2177) tragen in den Vorkommen mehr als die 0,194, die bei Halbbreite 0,097 zum Offenbleiben nötig sind — `a` 0,1909, `o` 0,1654, `g` 0,1809 sind schon in der Evidenz zu | (1) **die ERNTE statt des Medians** — warum verliert die Dissektion 0,016–0,057 xh? Erst als Zerlegung messen (Fit-Residuum gegen Öffnungsweite je Vorkommen), dann ein Arm; (2) **R3** (Schleifen-Geometrie aus der Evidenz) unverändert offen und jetzt der einzige Weg, der die 0,10–0,20 xh ganz zurückholen kann; (3) **der `sz`-Teilerfolg als enger Arm** — nur dort registrieren, wo der Lage-Anteil über 50 % liegt, statt das Lineal über alle Zeilen zu belasten (Asymmetrie-Regel `aug26`); (4) Autorenweg unverändert. Ausdrücklich KEIN Weg: den Öffnungsweiten-Boden doch bauen (Decke gemessen = ein Buchstabe) | (1) **gegangen `sep06` und GESTRICHEN** (§14 „Laufform LF14"): auf EINEM chart-verankerten Bereich an beiden Enden gemessen kostet die Ernte −0,0002 bis +0,0077 xh, nicht 0,016–0,057 — die alte Zahl vergleicht zwei verschiedene Schleifen (Zuordnung über Nähe im 0,45-xh-Fenster). Eigene §7.9-Zeile unten; (2) **damit der einzige verbliebene Weg**; (3) eigene Pre-Reg; (4) Autorenschritt |
| **Laufform LF14 Ernte-Zerlegung** (`sep06`, Rettungsweg (1) von LF13) | Die Zerlegung streicht ihren eigenen Anlass: von der Kette-Bahn zum gespeicherten Vorkommen gehen −0,0002 bis +0,0077 xh Öffnungsweite verloren (40 von 44 Vorkommen unter 0,01, und von den vier übrigen verliert genau eines), das `o` gewinnt an der Fluent-Weitung, Zentrierung und Rundung bewegen im Median 0,0000 bei einem Raster-Boden von 0,0008. Der eingefrorene Sampling-Operator — der Hauptverdächtige — trägt 0,0000–0,0080. Der EINE reale Schritt ist die Nachreparatur gestrandeter Anker („**Schleifen-Sehne**"): von 235 Vorkommen werden 20 repariert, 12 davon mit messbarer Binnenfläche, und die 4, deren Reparatur innerhalb einer Schleife landet, verlieren alle vier (Median 0,0410, schlimmstenfalls 0,1068 xh), während die 8 außerhalb ≤ 0,0021 bewegen. Arm `LOOP_AWARE_REPAIR` verworfen an Gate (b) (0,0486 xh Zeilenbewegung am `Z` für 0,0045 xh Öffnung) und Gate (c) (Paare 0,148352) — **beide Lineal-Zahlen trägt die Kontrollkarte**, der Arm bewegt Wörter um −0,000044 und Paare um 0,000000; Gate (a) grün (1 → 0 Brüche von 44), (d)/(e) grün. Kennzahl 26 → **26**: drei Vorkommen gehen auf, kein Wort, weil ein reparierter Fit in einem Stapel von vier den Median nicht über 0,194 zieht (`g` 0,1743 → 0,1823) | (1) **R3** — Schleifen-Geometrie aus der Evidenz, jetzt ohne Konkurrenz: die Ernte reicht weiter, was die Kette findet, also sitzt der Verlust im Übergang Vorkommen → Zeile und davor in der Mittelachse; (2) **der Fixpunkt der Ernte** — eine frische Ernte der `sep05`-Wurzel leitet jede Zeile 0,0025–0,0283 xh neben der ab, aus der die Wurzel geschrieben wurde (`--jobs 1` = `--jobs 4` byte-gleich; Ursache `chain_seed="composed"` auf einer Komposition aus den Zeilen selbst) — messen, ob die Iteration konvergiert und ob `chain_seed="grid"` sie löst; (3) den Schalter als ENGEN Arm nur dort, wo die Reparatur der einzige Träger der Zeile ist (`g`), Asymmetrie-Regel `aug26`; (4) Autorenweg unverändert. Ausdrücklich KEIN Weg: `STRANDED_STEP_RATIO` aufweichen | (1) eigene Pre-Reg, zuerst; (2) **gegangen `sep06` als LF15** — sie konvergiert nicht, und die Chart-Saat löst sie; (3) eigene Pre-Reg; (4) Autorenschritt |
| **Kringel-Landmarke** (`sep06`, Sensor statt Arm; Autor-Entwurf 2026-09-06) | Kein Negativ, sondern die ZERLEGUNG der Kennzahl 26, mit der jeder Rettungsweg der Kringel-Diagnose jetzt ein Ziel je Schleife hat statt einer globalen Schwelle. Der eingefrorene Katalog `tools/tracebench/kringel_catalogue.json` gibt für 46 Schleifen über 27 Glyphen die Größenklasse (in Breiten der Plattenfeder) und den Zustand (`offen` · `wechselnd` · Punktkringel) — 22 klein · 16 mittel · 8 groß, 41 offen · 4 wechselnd · 1 punkt. **Auf #551s Messpfad sind 24 der 27 schließenden Wörter echte `offen`-Verluste und 3 nur `wechselnd`; über ALLE Schleifen verlieren 34 der 63 Wörter bei 0,097, dazu 19 Topologie-Verluste in 14 Wörtern.** Die d-Schleife braucht nichts (0,017 xh weiter als die Platte), die e-Öse ist der größte relative Verlust und trotzdem kein Defekt, und das `t` hat gar keinen Duktus-Schleifenbereich | (1) **R3 mit Zielgröße je Schleife** statt einer globalen: `a` +0,1055 · `o` +0,1461 · `sz` +0,1349 · `r` +0,1182 xh (neue EVIDENZ für den bestehenden Weg); (2) **ein Duktus-Schleifenbereich für das `t`** und die Prüfung der sechs range-losen Glyphen (`n` `m` `i` `u` `c`) — neuer MECHANISMUS, ohne ihn ist das größte Defizit des Katalogs für LF13/LF14 unsichtbar und der einzige Verlust, der auch bei 0,0724 bleibt; (3) **Skelett-Schleifen für Versalien** (`G` `k` `v` `P` `F` `W` ohne Laufform-Zeile, H3); (4) **Topologie-Verlust als eigene Klasse vor die Öffnungsweite** — 19 nie gezeichnete Binnenflächen holt kein Weitungsterm zurück, hier greift der Mittelachsen-Term (R4-Anzeiger) plus ein Zwei-Zug-Modell an verschmolzenen Stellen. Ausdrücklich KEIN Weg: Klassen- oder Zustandsschwellen nachziehen | (1) mit dem nächsten R3-Arm; (2) **vor dem nächsten Laufform-Write**; (3) eigene Pre-Reg; (4) eigene Pre-Reg, nach (2) |
| **Kette R3 Zwei-Züge-Modell** (`sep07`, Rettungsweg R3 der Kringel-Diagnose, Autor-Entscheid „2 ja") | **Die Binnenflächen gehen auf, und jedes der vier gemessenen Gates fällt an der AUSFÜHRUNG.** Die Feder herausrechnen statt den Klumpen skelettieren: keine Stützstelle näher als `w_pen` = 0,0968 an einer `offen`-Binnenfläche des Katalogs. Ergebnis: **107 von 108 korrigierten Schleifen offen bei 0,097** (vorher 102/108); `a`#0 0,2024 → 0,2746, `o`#0 0,1741 → 0,2516, `sz`#0 0,2231 → 0,3063. **(a) rot** — die Weite trifft die Platten-Erwartung nur in 83/108, gefordert ist sie je Schleife. **(c) rot am p90** (+0,000699), während Median (−0,000701), Vorzeichentest **14 : 3** (p = 0,0127), aiou 0,7583 → 0,7601, Chamfer beidseitig und der 63er-k0-Soll (80 → 79) besser lesen. **(b) rot** (`cross_missing` 12 → 13, `cross_spurious` 7 → 9 — **der ganze Betrag auf `will` und `Galoppieren`**, 17 der 19 dev-Wörter bewegen keinen Zähler). **(d) rot** (1 626 neue `kink`-Ereignisse, p90-Δ +16,70°). **Die Ursache ist gemessen und ist eine Länge:** die Stützstellen stehen 0,0265 xh auseinander, die deklarierte Anti-Raster-Glättung 0,0363 umfasst 1,37 davon und die C¹-Blende 0,0725 nur 2,74 — beide Fenster sind in Federbreiten gedacht und in Stützstellen zu kurz, also landet das Pixelraster der Platte (±0,5 px ≈ 0,015 xh) ungefiltert in der Federbahn, und es begrenzt zugleich, wie genau der Schub seine eigene Zielweite treffen kann | (1) **R3b — die Blende ans Lesefenster** (in derselben Runde vorregistriert und gefahren): Blenden-Maßstab von einer halben auf zwei Federn, Glättung damit auf eine Feder = das Fenster, mit dem der Sensor liest; abgeleitet, nicht gewählt, und mit vorab benanntem Preis an Gate (a); (2) **die enge Klasse** — nur die Schleifen korrigieren, deren Wort keinen Strukturzähler bewegt (`will` und `Galoppieren` sind zwei von 19; Asymmetrie-Regel `aug26`); (3) **der Öffnungs-Term im SOLVE statt danach** — jetzt belegt statt vermutet: eine punktweise Nachbearbeitung kann per Konstruktion nicht glatter sein als ihr Raster, ein Constraint im Folger-Solve schon (R4s Warnung „erst der Sensor" ist mit #556/#558 erfüllt); (4) **die Korrektur auf die EVIDENZ statt auf die Ausgabe** — dieselbe Entfaltung auf das Skelett gelegt, das der Lotse reitet und an dem sich die Kette misst (R4, Mittelachsen-Term), mit den 106 Zahlen dieses Arms als Eichung. Ausdrücklich KEIN Weg: die Feder dünner rechnen, ein Gate lockern, oder den Schub kappen, bis die Zähler wieder stimmen | (1) **gefahren `sep07` und ausgemessen**: Knicke 1 626 → 462, p90 +16,70° → +4,77°, `cross_spurious` zurück auf 7 — aber Gate (a) 83/108 → 62/112, (c) weiter rot am p90 und k0-Soll 79 → 81, also auch nicht adoptiert. **Der Weg ist damit geschlossen und trägt (3):** beides hängt an derselben Länge; (2) eigene Pre-Reg, jetzt auf EIN Wort verengt (`Galoppieren`); (3) **gefahren `sep07` als R3c und ausgemessen** — Gate (d) grün (Knicke 2 296 → 2 258 statt +1 626), Gate (a) aber nur 64/156: die Bedingung im Solve bewegt nur, was schon offen war. Der Weg ist damit ebenfalls geschlossen und trägt (4); eigene §7.9-Zeile unten; (4) **damit der aussichtsreichste**, eigene Pre-Reg |
| **Kette R3c Binnenflächen-Bedingung im Solve** (`sep07`, Konversion (3) von R3) | **Das genaue Gegenstück zu R3: die Glätte ist umsonst zu haben, die Weitung nicht.** Dieselbe Aussage über die Tinte, aber als quadratischer Hinge auf dem vorzeichenbehafteten Abstandsfeld der `offen`-Binnenflächen, den der Folger in jeder Runde sieht — normiert wie `e_geo`, über `sampling_op` auf die Anker gefaltet, `fit_word_chain` unberührt, ohne Blende und ohne eigene Abnahmeregel. **Gate (d) grün:** `kink`-Ereignisse 2 296 → **2 258** (R3: +1 626, R3b: +462), Median 8,08° → 7,53°, `wobble`-Median besser. **Gate (a) rot auf JEDER Sprosse** der Leiter {1, 4, 16, 64, 256}: 22 · 38 · 52 · **64** · 51 von 156 Treffern gegen die geforderten 149, mit einem INNEREN Maximum bei 64 (bei 256 setzt der Wächter Wörter ganz auf den Kettenfit zurück, `h`#0 steht wieder exakt auf dem Basiswert). **Die Zerlegung:** nach Klasse der Basis-Schleife trifft der Arm 61 von 124 schon offenen (Median-Bewegung +0,0227) und **1 von 13 kollabierten sowie 2 von 18 zugelaufenen (Median-Bewegung je +0,0000)** — er hilft nicht dort, wo der Defekt sitzt, weil der Tinten-Term an einer verschmolzenen Stelle selbst auf der Klumpenachse liegt. (b) rot (`cross_missing` 11 = 11, `cross_spurious` 9 → 10, dieselbe Signatur schon bei Gewicht 16), (c) rot am p90 (+0,001618) bei besserem Median (−0,000365) und `aiou` 0,7660 → 0,7611, (e) 63er-Soll **85 → 81**, (f) Headline 0,109026 · 0,148236 unverändert, (g)/(h) grün (Determinismus 63/63 strichgleich, 0,000e+00). Nebenbefund über den Wächter: 26 der 63 Wörter verlieren ihre Folge ganz oder halb (14 revert-init · 12 revert-r1 · 19 zonal · 18 sauber) — eine RUNDEN-Regel dort, wo R3 eine Regel je SCHLEIFE hatte | (1) **eine Abnahmeregel je SCHLEIFE statt je Runde** — die zonale Rückweisung (K0-Z) um die Binnenflächen-Stellen erweitern, damit eine Schleife, die ihre Kreuzung verliert, nur ihre eigenen Anker pinnt; (2) **die enge Klasse** — nur die 124 Schleifen binden, die die Basis schon offen zeichnet (dort 61 Treffer und +0,0227 Median-Bewegung, an den übrigen 31 nachweislich nichts), Asymmetrie-Regel `aug26`; (3) **der weite Geltungsbereich als eigener Arm** (`--counter-size-classes klein,mittel,gross`, gebaut und messbar, vor der ersten Armzahl zurückgenommen) — erst nach (1); (4) **die Bedingung auf die EVIDENZ statt auf das Objektiv** (R4, Mittelachsen-Term): die Feder aus dem Abstandsfeld herausrechnen, das der Tinten-Term liest, mit den 156 Zahlen dieser Runde und den 106 von R3 als Eichung. Ausdrücklich KEIN Weg: die Feder dünner rechnen, ein Gate lockern, den Wächter abschalten, das Gewicht über die Leiter hinaus treiben | (1)–(3) je eigene Pre-Reg; (4) **der aussichtsreichste**, eigene Pre-Reg — beide Klammern (R3 hinter dem Solve, R3c im Solve) zeigen auf dieselbe Ursache |
| **Laufform LF15 Ernte-Fixpunkt** (`sep06`, Rettungsweg (2) von LF14 · Autor-Entscheid „3 ja") | Kein Negativ, aber eine vertagte Adoption, und deshalb hier: die Iteration der Ernte KONVERGIERT NICHT — über drei Schritte bewegt sich die schlimmste Zeile 0,0582 → 0,0627 → 0,0627 xh, die Richtung wechselt je Zeile, der angenommene Satz wandert 235 → 232 → 239 mit, und selbst die Kringel-Ablesung überschreitet die 0,194-Marke allein durch Weiterernten. Die **Chart-Saat** (`chain_seed="chart"`, Default AUS) schneidet die Rückkopplung: `K1` = `K2` = `K3` byte-gleich samt Vorkommen, wobei `K3` aus einer 0,058 xh entfernten Karte startet. Alle vier Gates grün — (F) 0,0000, (G) `cross_missing` 12 = 12 bei `cross_spurious` 7 → 6 und dtw-Median −0,000087, (H)/(I) byte-gleich —, der Schalter bleibt trotzdem AUS, weil Bericht (J) vor der Zahl feststand und 8 von 21 Zeilen mehr als 0,03 xh bewegen: das ist eine deklarierte Re-Baseline, kein Beifahrer. Kostenseite benannt: 226 statt 235 Vorkommen (`connector_degenerate` 24 → 30, `anchor_spike` 8 → 11, Fitgüte dagegen besser: `geo_rmse` 1,002 → 0,982), `Z` unter dem Beleg-Boden, `aiou` −0,0049 und drei deutlich schlechtere Wörter (`Galoppieren` +0,0280) | (1) **Die 9 Vorkommen zurückholen** — sie fallen an Startlage-Gates, nicht an der Fitgüte: ein Zwei-Stufen-Lauf (Chart-Saat solven, dann EINMAL auf dem eigenen Ergebnis nachsolven) bliebe zeilen-unabhängig und säße näher an der Tinte; (2) **Saat aus dem gespeicherten Vorkommen** (Kandidat (c), nicht gebaut) — näher an der Tinte, trägt aber eine eigene Rückkopplung und muss sie mitmessen; (3) **das `Z` unter dem Boden** — entweder Weg (1) holt das dritte Vorkommen zurück oder die Zeile bleibt beim Bestand; (4) Autorenweg: die Adoption als Default IST ein Re-Baseline-Write. Ausdrücklich KEIN Weg: den Beleg-Boden senken, und keine Karte nur noch gegen ihre Kontrollkarte berichten — die ist die richtige Vergleichsgröße, macht die Iteration aber nicht kleiner | (1) eigene Pre-Reg; (2) eigene Pre-Reg; (3) **gegenstandslos auf dem heutigen Composer** (§14 „Laufform LF16 `sep07`": `Z` steht chart-gesät auf n = 3, also auf dem Beleg-Boden — unter ihm bleiben nur `P` und `s` wie am Bestand); (4) **gegangen 2026-09-07 (A38)**: die Chart-Saat IST der Ernte-Default, der Write hängt an der Urteilsrunde 8. Die stehende Regel „**zweimal ernten**" bleibt, hat aber ihren Anlass verloren und ist jetzt eine Selbstprüfung mit erwartetem Ergebnis (`werkzeuge.md`) |
| **Übergänge J6 Nahtverhandlung** (`sep06`, Autorenregel vom 2026-09-06) | Die Naht schließt sich, und zwar an BEIDEN Enden: über alle 240 gemessenen Nähte fällt der Betrags-Median des Abgangs von 2,67° auf **0,01°** und der der Ankunft von 10,80° auf **0,01°**, keine einzige Naht verlässt das 3°-Band nach oben, und jede verhandelbare Klasse geht auf ≤ 0,36° (Arkade→Arkade **18,57 → 0,00** über 24 Wort-Joins, sonstige 17,24 → 0,03, Gabel 14,43 → 0,01). Die Platzierung ist beweisbar unberührt (`meas_doff` 0,129 = 0,129, wenn der Arm ohne J4 läuft) — der Nahtpunkt ist der Drehpunkt. **Verworfen an Gate (c):** die Gleichzug-Verdopplungen der Paare steigen 3 → 5, und die Träger sind zurechenbar: an `dp` und `ds` muss der Verbinder **32,9°** bzw. **31,9°** tragen, die der 8°-Deckel dem Buchstaben verwehrt, und der so entstehende Haken legt sich 0,117/0,119 xh neben die eigene absteigende Tinte des `d` (Nib 0,145, Doppelungsband 0,073–0,196, Bogen 0,25–0,26 xh). Gate (b) rot nur am MAXIMUM (an der Naht +0,14°, p90 über den Blend +0,46°/+1,67°; die Maxima sitzen an Vertices mit 14,6° bzw. 133° Eigendrehung), Gate (a1) rot aus Prinzip (auf der Skala des einzelnen Segments ist der Rest die Spitzenkrümmung der Buchstaben; ihn wegzubekommen hieße gerade Auslaufstücke einzusetzen, was die Vorregistrierung als Sensor-Trickserei verboten hat). Der am selben Tag gelandete Unstetigkeits-Sensor folgt dem Arm NICHT: `cont_kink_total` 337 → 349 (Wörter) und 81 → 92 (Paare), teils mechanisch, weil `cont_measured` um 51 bzw. 86 steigt — Punkte verlassen die Ecken-Ausnahme und werden erstmals gemessen | (1) **J6b — nur verhandeln, wo sich beide Seiten treffen KÖNNEN** (`max_jump` = 2 × Deckel = 16°): post-hoc gemessen, Gate (c) grün (3 = 3), Nähte 0,00/0,02 — der Preis ist benannt, die größte Ankunftsklasse bleibt stehen (Arkade→Arkade 18,57° über 24 Joins); frische Pre-Reg nötig; (2) **J6c — den Anteil des Verbinders über seinen GANZEN Bogen verteilen** statt über 0,45 davon: der Haken entsteht, weil 33° in 0,3 xh liegen, über den vollen Bogen wäre dieselbe Drehung eine Krümmung (neuer Mechanismus, nicht derselbe Knopf weicher); (3) **der Deckel je Klasse, gemessen an den Vorkommen** — ein Schleifen-Exit darf in seiner letzten Kurve mehr drehen als eine Arkade, womit der Anteil des Verbinders genau dort sinkt, wo er heute den Haken macht; (4) **identische Punktmenge für den Unstetigkeits-Sensor**, bevor seine Kink-Zahl einem Arm zugerechnet wird (dieselbe Rahmen-Regel, die `spanmeas` für `dconn` erzwungen hat); (5) **humanbench-Runde 7** liegt gebaut. Ausdrücklich KEIN Weg: den Deckel hochdrehen, bis die Naht auch ohne Verbinder-Anteil zugeht | (1)–(3) je eigene Pre-Reg; (4) zuerst, sonst ist der Sensorbefund nicht zurechenbar; (5) **gegangen `sep08`** — die Runde ist geurteilt und ging mit 39,1 % aus, also ist auch J6b nicht lizenziert (eigene Zeile darunter, §14 „Übergänge J6 `sep08`") |
| **Kette R4 Feder-Entfaltung der Evidenz** (`sep07`, Konversion (4) von R3 UND R3c) | **Zuerst eine Diagnose, und sie schließt einen ganzen Zweig:** die Verschmelzung, auf deren Achse der Tinten-Term liegt, ist **echte Tinte und kein Raster-Artefakt**. Der Fixture-Ausschnitt ist ein unskalierter Schnitt der Platte (30–33 px/xh, `words-abb19.png` byte-identisch von Commons), und der zweite committete Scan derselben Platte trägt für sie **weniger** Auflösung, nicht mehr — `suetterlin-leitfaden-1926/p060.jpg` ist eine GANZSEITEN-Aufnahme, Handschrift-Zeilenabstand **≈ 104 px gegen ≈ 110 px** (nachgemessen nach einem Copilot-Fund, der die erste, bloß behauptete Fassung dieses Satzes zu Recht angriff); eine globale 50-%-Niveaulinie liest bei 1× ziffernweise dieselbe Binnenfläche wie die adaptive Maske, bei 4× bikubischem Grau eine **kleinere** (0,1118 gegen 0,1290 — 0,53 px im Durchmesser, die Größenordnung der deklarierten Halb-Pixel-Konvention), und der Mittelachsen-Anzeiger bleibt bei 4× fast unverändert (0,807 → 0,790). Beide vorregistrierten Schranken (+0,016 xh · +0,10) klar verfehlt. **Der Arm dazu — die Feder aus dem Attraktor herausrechnen — ist nicht adoptiert, bewegt aber als erster die richtige Klasse:** von den 33 Schleifen, die die Basis zu zeichnet, gehen **8 auf** (7 zugelaufene, 1 kollabierte: `Feinde` `F`#1 0,0025 → 0,3184), wo R3c dort 0 bewegt hat; offen bei 0,097 **124 → 129**, referenzfreier 63er-Soll **85 → 70** (R3 80 → 79, R3c 85 → 81), Gate (b) erstmals BESSER als die Basis (`cross_spurious` 9 → **7**, `retrace_spurious` 10 → 9) und Gate (d) nur noch +34 statt +1 626 (R3) bzw. +462 (R3b) Knicke. Gefallen ist er an Gate (c) — rot unter BEIDEN Lesarten (gepaart p90 +0,000834, eigene Verteilung Median +0,000385), also Kill — und an Gate (a) mit **36 von 157** statt 149. Der Preis ist scharf geschnitten: **drei vorher offene Schleifen fallen ganz zusammen** (`unter` `t`#1 · `Kugel` `K`#1 · `macht` `a`#0, je auf den Ableseboden 0,0025), das ist Topologie und keine schlechtere Weitung | (1) **die enge Klasse** — nur die 33 zu-Schleifen korrigieren: dort gewinnt der Arm 8 und kann die drei offenen, die er heute verliert, per Konstruktion nicht mehr anfassen (Asymmetrie-Regel `aug26`); (2) **ein glattes Feld statt eines Rasterbandes** — dieselbe Niveaulinie sub-pixel ausgewertet und mit `DIST_FIELD_SIGMA_PX` geglättet, R3cs eigene Konvention auf die Evidenz übertragen; zielt auf (d) und die Treffgenauigkeit von (a) zugleich; (3) **die drei Totalverluste zerlegen** (Wächter-Ausgang, ersetzter Bogen) — erst messen, dann ein Arm; (4) **eine Abnahmeregel je SCHLEIFE**, unverändert die Vorbedingung aus R3c (27 der 63 Wörter verlieren ihre Folge ganz oder halb an einer RUNDEN-Regel); (5) **die Evidenz für die ERNTE**, sobald ein Folger-Pfad existiert. Ausdrücklich KEIN Weg: die Feder dünner rechnen, ein Gate lockern, den Wächter abschalten, den Geltungsbereich auf `gross` erweitern, oder die Lesart von Gate (c) nach der Zahl auswählen | (1)–(3) je eigene Pre-Reg, (1) zuerst; (4) steht schon in §7.11; (5) hinter dem Folger-Pfad. **Der Rasterzweig ist für die Bilder im Repo geschlossen** (beide gemessen); eine GRÖSSERE IIIF-Ableitung der Tafel gibt es NICHT (Recherche 2026-09-07 auf den Autor-Entscheid zur Sammelfrage 4, „recherchieren, dann entscheiden"): der Commons-Scan der Abb. 19 (1756 × 1783 px, aus dem `words-abb19.png` byte-identisch stammt) hat in seiner Dateihistorie nur diese eine Version, die SUB Hamburg liefert die Ausgabe 1926 per IIIF mit höchstens 2278 × 3040 px je Seite und gröberem Zeilenabstand (104 gegen 110 px), der DNB-BookReader der Ausgabe 1922 gibt bei `reduce=1` 1838 × 2486 px je Seite und rechnet alles darunter serverseitig hoch (gemessen: 4×-Zoom gegen die hochgerechnete Vollseite identisch, Restdifferenz 3 Graustufen), HathiTrust, Internet Archive und Google Books führen keinen Scan, die DDB kennt nur die Hamburger Exemplare. Offen bleibt allein ein EIGENER Scan eines physischen Exemplars (1917/1922/1926, 600–1200 dpi) — Quell-Commit plus Re-Export, also eine deklarierte Re-Baseline und ein Autorenschritt, kein Arm. **Autor-Entscheid vom 2026-09-09 (A41): dieser Scan kommt NICHT** — wörtlich „glaub eher nicht, haben ja dann meine geschriebenen Wörter". Die höher aufgelöste Quelle für die Binnenflächen ist damit die Eigenhand-Ernte ([`eigenhand-erfassung.md`](eigenhand-erfassung.md)) und nicht eine bessere Aufnahme der 1922er Tafel; der Auflösungs-Zweig ist geschlossen, die fünf Rettungswege links davon sind unberührt. Der Datierungs-Nebenbefund (Commons-Dateiseite 1917 gegen `SOURCE.md` 1922) bleibt als Provenienz-Notiz stehen — für einen Kauf ist er jetzt gegenstandslos |
| **Übergänge J6 vor dem Auge** (`sep08`, humanbench-Runde 7, Rettungsweg (5) der Zeile darüber) | **Das Menschenurteil entscheidet den Arm nicht — und genau das ist der Befund.** Basis 14 : Kandidat 9 von 23 entschiedenen (**39,1 %** gegen ≥ 60 %) bei **63,5 %** Unentschiedenen (Schranke ≤ 25 %); klassenweise löst sich nichts auf, `naht-stark` steht 9 : 10 bei 34,5 % Ties und `naht-schwach` 0 : 4 bei 85,7 %. Das Instrument ist sauber: 12 Wiederholungspaare, 10/12 gleicher Arm, die 7 Seiten-Übereinstimmungen SIND die 7 Doppel-Ties (kein Paar nannte zweimal dieselbe Seite, während es eine nannte), die zwei Uneinigkeiten sind nie Basis gegen Kandidat, und die Nullprobe antwortet 6/6 richtig. **Der gemessene Grund ist die Dosis:** der Arm bewegt die Zeichnung im Median um 0,0221 xh und höchstens um 0,0681 — ein Fünftel dessen, was Runde 5 bewegt hat, deren starke Klasse bei 0,1186 xh begann und mit 9,7 % Ties entschieden wurde; entschiedene Bildschirme tragen 0,0311 xh Versatz, unentschiedene 0,0146 (innerhalb der starken Klasse trennt das kaum noch: 0,0382 gegen 0,0316, deshalb Beobachtung und keine Schranke). Autor wörtlich: „nicht besser nur bischen weniger wellen mal da oder dort". **Damit ist J6 zweimal gefallen** — `sep06` an Gate (c), weil die Dosis auf den Zwei-Buchstaben-Übungen `dp`/`ds` zu GROSS ist, und `sep08` am Auge, weil sie überall sonst zu klein ist, um gesehen zu werden | (1) **die identische Punktmenge für den Unstetigkeits-Sensor, jetzt ZUERST** — Weg (4) der Zeile darüber, unverändert im Mechanismus und neu in der Dringlichkeit: wenn das Auge bei dieser Dosis nicht entscheidet, ist S2 das einzige Lineal, das die Größe des Autors misst, und sein +12/+11 bleibt unzurechenbar, solange `cont_measured` mitwächst; (2) **J6c über den ganzen Bogen** (Weg (2) darüber) — **neu: mit einer vorregistrierten Sichtbarkeits-Vorbedingung.** Wer eine Klasse „sichtbar" nennt, nennt vorher den Versatz, bei dem er das behauptet; der gemessene Anhalt liegt zwischen 0,0221 xh (34,5 % Ties) und 0,1186 xh (9,7 %); (3) **der Deckel je Klasse aus den Vorkommen** (Weg (3) darüber) — er senkt nicht nur den Verbinder-Anteil dort, wo der Haken entsteht, er vergrößert auch den Versatz dort, wo die Regel am meisten zu tun hat; (4) **J6b bleibt ZU** — die Runde war seine Bedingung und ist unter 60 % ausgegangen; Wiedervorlage nur als frischer Arm mit frischer Pre-Reg, sinnvoll erst hinter (1); (5) **die Naht ZEIGEN statt sie im Wort zu verstecken** (neues Instrument): ein Ausschnitt je NAHT statt je Wort, dieselben Arme, dieselbe Frage — gehört als Instrument-Änderung VOR der Runde nach `menschliche-bewertung.md` §8a, und ihre Zahlen sind mit denen der Wortrunden nicht vergleichbar. Ausdrücklich KEIN Weg: die Schranken senken, die Klassen nachschneiden, bis `naht-stark` 60 % erreicht, oder dieselbe Runde ein zweites Mal vorlegen — das misst den Beurteiler, nicht die Regel | (1) zuerst und Vorbedingung für alles Weitere; (2)/(3) je eigene Pre-Reg, (3) vor (2), weil sie beide Fehlschläge zugleich adressiert; (4) gesperrt bis zu einer eigenen Vorregistrierung; (5) erst nach der Instrument-Änderung, eigene Pre-Reg |
| **Laufform-Schreibliste der Chart-Saat** (`sep08`, humanbench-Runde 8) | **Das Auge verwirft die Karte als Ganzes, und diesmal auch der Richtung nach:** Basis **20** : Kandidat **13** von 33 entschiedenen Bildschirmen (39,4 % gegen die vorregistrierten ≥ 60 %) bei **47,6 %** unentschieden (gegen ≤ 25 %) — beide Schranken, anders als bei J4, wo nur die Tie-Schranke fiel. Die Runde trägt den Anspruch (10/12 gleicher Arm bei 6/12 gleicher Seite, 12 ≥ 6 Paare) und ihr Instrument ist sauber (Nullprobe 6/6 richtig als „kein Unterschied"). **Der vorregistrierte Rückfall greift nicht:** die Liste ohne `Z` ist exakt lesbar — `Z` berührt nur `Zaum` `Zorn` `Zügel`, die übrigen 60 Bildschirme SIND die 14-Zeilen-Karte — und ändert 39,4 % / 47,6 % auf **38,7 % / 48,3 %**; `Z` trägt ein Drittel des LINEAL-Verlusts und ist am Auge die unauffälligste Zeile der Karte (1 : 1 bei einem Tie). **Die Decke liegt in der Zerlegung je Zeile** (nachgereicht, nicht vorregistriert): genau eine der 15 räumt beide Schranken, `d` mit 10 : 2 = 83,3 % bei 14,3 % Ties, und ohne die vier `und…`-Wörter sogar 10 : 0 ohne Tie; dagegen `h` **0 von 8** und `n` 3 von 15, beide über dem Klassenboden. Gegenbefund zum Lineal, je Zeile beziffert (§9a `menschliche-bewertung.md`): `p` (3 : 0 besser, Median −0,01013) und `w` (4 : 2, −0,00472), die zwei vom Wort-Lineal am stärksten belohnten Zeilen, lehnt das Auge glatt ab (0 von 2 bzw. 0 von 6), während es die vom Lineal bestrafte `d`-Zeile trägt | (1) **die `d`-Zeile als EIGENER Arm** — frische Ernte auf der heutigen Wurzel `ccb036a5eb20…`, ein Overlay aus nur dieser Zeile, eigene kurze Runde über ihre 14 Wörter; erst das macht aus der bedingten Lesart ein Verdikt (§7.11); (2) **die Zwei-Stufen-Saat** (LF15-Rettungsweg, §7.11) — sie ändert die Zeilen selbst und nicht nur ihre Auswahl, ist also ein neuer Kandidat und kein weicheres Gate; (3) **mehr Evidenz je Zeile** — `c` `w` `g` `longs` `p` `Z` scheitern an der Wortzahl (n < `MIN_PAIRED_PER_CLASS` = 8), nicht am Urteil; Weg ist die laufende Eigenhand-Ernte oder eine zweite Platte derselben Hand; (4) **der Unstetigkeits-Sensor S2** (`sep06`) über die `d`-Wörter — er hat noch keine Laufform-Runde gesehen und wäre das erste Lineal für das, was der Beurteiler an der Zeile sieht. Ausdrücklich KEIN Weg: die Schranken senken, die Nullproben aus der Tie-Quote herausrechnen, oder die `d`-Zeile aus DIESER Runde heraus schreiben | (1) braucht das „ja" des Autors zur Teil-Schreibliste und eine eigene Pre-Reg; (2)/(4) je eigene Pre-Reg; (3) läuft mit der Eigenhand-Erfassung |
| **K-E vor dem Auge** (`sep09`, humanbench-Runde 9, Rettungsweg (1) der Zeile K-E1/K-E2) | **Das Menschenurteil entscheidet nichts, und das ist der Befund:** 44 von 44 Bildschirmen „kein Unterschied" (100 % gegen die vorregistrierten ≤ 25 %), kein entschiedener Bildschirm, also auch kein Kandidaten-Anteil — `adopt: false`. Drei der vier falsifizierbaren Erwartungen fallen: `ziel` 0 : 0 statt 2 : 0 (die die-2-Heilung, die die Familie begründet hat, ist für das Auge keine — der Halbsatz „V-Nadel im Augenschein weg" der `sep07`-Zeile war eine BAU-Aussage, kein Urteil), `riss` 0 : 0 statt 2 : 0 (das −0,003-aiou-Gate bestraft an `regieren`/`muß` etwas, das kein Mensch sieht), nur die Nullprobe hält mit 6/6. **Die Dosis erklärt es diesmal NICHT** — anders als bei J6: fünf Wörter liegen auf oder über den 0,1186 xh, mit denen Runde 5 bei 9,7 % Ties entschieden wurde (`Zügel` 0,3221 · `Sprünge` 0,2756 · `die-2` 0,2436 · `die` 0,1881 · `Silber` 0,1720), alle fünf unentschieden. **Die Autopsie sagt, warum:** beide Bahnen tragen dieselbe dominante Störung — Zickzack-Zonen im PAPIER, 29 : 27 über 44 Wörter (ad-hoc-Zähler, kein Lineal; die erste, duktus-blinde Zählung 528 : 555 wurde auf Einspruch des Autors zurückgezogen) —, und der Claim bewegt sie in beide Richtungen (`Sprünge` 4 → 0, `die`/`die-2` 1 → 0 gegen `regieren` 4 → 9, `Zügel` 2 → 5). Autor wörtlich: „schlimm zu schlimm aber bischen anders nichts besser" | (1) **Die SAAT-Distanz als Arm** — der Hebel, den der Beurteiler selbst nennt: nicht der Claim, sondern die Startlage. Wo die Saat um mehr als `max_delta` danebenliegt, quetscht der Solver die Bahn auf die falsche Tinte (K-C-Autopsie `aug20` am `unter`: komponiertes `e` 1,32 xh gegen 0,65 der Hand, Saatfehler 0,81 gegen `max_delta` 0,75) — der offene Composer-Auftrag e-Breite (§7.2) hat damit erstmals einen Adressaten aus einer Urteilsrunde; gemessen gegen die Papier-Umkehren und eine eigene Runde; (2) **Distanzfeld-NUR-Claim** unverändert offen (§7.11), **neu mit der Auflage**, den Rahmen zu nennen, in dem die behauptete Sichtbarkeit sichtbar wäre; (3) **den ORT zeigen** statt ihn im Wort zu verstecken — Ausschnitt je Nadel/Zickzack-Zone, gezoomt, statt des ganzen Wortes bei 2× (Instrument-Änderung, gehört VOR der Runde nach `menschliche-bewertung.md` §8a; verwandt mit Rettungsweg (5) der Runde 7). Ausdrücklich KEIN Weg: die Schranken senken, die Klassen nachschneiden oder dieselbe Runde ein zweites Mal vorlegen | (1) eigene Pre-Reg, und der erste Weg, weil er den vom Auge benannten Defekt trifft; (2) eigene Pre-Reg; (3) erst nach der Instrument-Änderung |
| **Kette K-G Saat-Registrierung** (`sep09`, Autor-Entscheid A39, Rettungsweg 1 der Runde 9) | **Der Startort IST der Hebel, den der Beurteiler gemeint hat — und der Schalter dafür ist zu grob.** `--chain-seed grid` startet jeden Slot-Block bei der Verschiebung seiner eigenen Rastersuche statt bei der komponierten Platzierung; Zielfunktion, Gewichte, Wächter, Evidenz und Lineal bleiben Byte für Byte gleich. Der Arm **heilt genau das Wort, das der Autor benannt hat** (`unter` aiou +0,1072, Papier-Umkehren **5 → 0**, dazu `fechten` 8 → 4 und `kann` 5 → 1) und **beschädigt genau das, das er gut nennt** (`Wer` −0,0187). Referenzfrei fällt der 63er-Soll-Abstand **85 → 74**, die Papier-Umkehren **49 → 42** (ohne `regieren` 45 → 32). Gerissen sind Gate (a) mit zwei Wörtern (`Wer` −0,0187 · `das` −0,0074), Gate (b) mit `cross_missing` 11 → 13 und Gate (d) an der p90 (+0,000425 bei Median −0,000034) — **ehrliches Negativ, kein Default-Wechsel, keine Vorlage**. Die Zerlegung sagt, wo der Schalter falsch greift: im untersten Spannweiten-Terzil, wo die Saat gar nicht danebenliegt, verschlechtert er 5 → 8; und `regieren` startet gemischt (sieben Slots registriert, der achte liegt AN der Blockschranke und bekommt darum keinen Seed) und verdoppelt dort seinen Papier-Zickzack 4 → 10 — als einziges der VIER gemischt startenden Wörter, der gemischte Start ist also nicht hinreichend. Nebenbefund: der Arm löst zum ersten Mal den stehenden K-D-Wiedervorlage-Auslöser aus (Papier-Exkursion `regieren` **0,427 xh** > 0,35; die Basis kennt kein Wort darüber) | (1) **bedingte Saat je Slot** statt pauschal — nur seeden, wo die Rastersuche mehr als eine vorab benannte Schwelle verlangt; (2) **den Slot an der Blockschranke klemmen statt auslassen**, damit ein Wort nicht gemischt startet (Nullprobe ist `regieren` selbst); (3) der **Composer-Auftrag e-Breite** (§7.2 K5) für die andere Hälfte — Autorensache, kein Arm; (4) **Runde 11**, die Bahn-Runde mit Ausschnitt-Anzeige, gebaut und ungeurteilt. KEIN Weg: die aiou-Schranke lockern oder das Netto der Papier-Umkehren als Adoptionsgrund lesen |
| **Die `d`-Zeile an der `u`-Naht** (`sep10`, humanbench-Runde 10, Gegenbefund innerhalb einer ADOPTION) | **Kein verworfener Arm — die eine Hälfte eines angenommenen.** Die Zeile ist am `sep10` geschrieben (Autor-Entscheid A44), weil `d-rein` beide Schranken ohne Gegenbeleg räumt (0 : 10 bei 0 % Unentschieden). Was dabei NICHT durchkam, ist einstimmig und steht getrennt: **alle vier `und…`-Wörter gehen an die BASIS** — `und` `und-2` `und-3` `und-4`, 4 : 0, kein Tie, und die beiden gespiegelten Wiederholungen bestätigen es. Genau dort saßen schon in Runde 8 beide Basis-Stimmen der `d`-Spalte. n = 4 liegt unter `MIN_PAIRED_PER_CLASS` = 8, die Klasse ist also **beschreibend** und kein Verdikt; das Wort-Lineal sagt zur Richtung ebenfalls nichts (2 : 2, Median −0,000098). Die gemessene Decke ist damit benannt: **die Zeile ist besser, wo `d` allein steht, und schlechter, wo `d` auf `u` trifft** — ein Ort, keine Dosis | (1) **Die `d`→`u`-Naht als eigener Arm auf der Route Übergänge** (§7.11) — eigene Vorregistrierung, gemessen an den vier `und…`-Wörtern plus einer vorab geschnittenen Klasse von `d`→Vokal-Nähten, mit `seam_deg`/`dspan` als Anzeiger; **kein Knopf benannt**, das gehört in die Vorregistrierung; (2) **`d-und` zerlegen mit EVIDENZ statt mit einem Schnitt** (Rettungsweg 3 der LF17-Vorregistrierung): die vier Wörter tragen `d`, `u` und `n` zugleich, und welcher Nachbar die vier Basis-Stimmen verdient hat, entscheidet keine der beiden Runden — der Weg ist ein Wortsatz, der `d`+`u` von `u`+`n` trennt; (3) **der Unstetigkeits-Sensor S2 über die `d`-Wörter**, jetzt erstmals gegen ein Urteil eichbar. Ausdrücklich KEIN Weg: die vier Wörter nachträglich aus `d-rein` herausrechnen (sie waren nie darin), aus `d` auf die übrigen Zeilen schließen, oder n = 4 als Verdikt lesen | (1) eigene Pre-Reg, und der erste Weg, weil er den gemessenen Ort trifft; (2) läuft mit der Eigenhand-Erfassung; (3) eigene Pre-Reg |
| **Formglätte** `--letter-smooth` (`sep10`/`sep11`, It. 16 der Nachtschleife — Werkstatt ohne Vorregistrierung) | **Ein zweiter Form-Prior, kein Glätter:** zweite Differenzen der Verschiebung gegen die Saat je Federzug nehmen etwas Zittern aus der Tinte (Tinten-Umkehrungen 142 → 124 · 131 auf zwölf Wörtern bei Gewicht 0,5 · 2), treiben die Bahn aber ins Papier (Papier-Umkehrungen 24 → 34 · 34, Papier-Strecke 41 → 46 · 48 xh) — wer einen Buchstaben auf anders geformte Tinte legt, muss genau die zweiten Differenzen ändern, die der Term bestraft. Dritte gemessene Bestätigung im Repo, dass Kohärenz kein GEWICHT sein kann (Displacement-Steifigkeit 0,0, Lotse v0.6, R3-Blende) | (1) **weniger Freiheit statt mehr Strafe** — ein Affin-Block je Buchstabe VOR der elastischen Verformung (in It. 17 als Gauß-Verschiebung gebaut, trägt am Lineal); (2) **bandbegrenztes Verschiebungsfeld je Federzug** — die Wellen-Basis der Welle (Zeile unten); (3) **Anker-Dichte senken** (120 freie Anker bei ~0,03 xh Abstand sind die Ursache), statt den Zack zu bepreisen | (1) gebaut `sep11`; (2) gemessen `sep11`, Teil-Negativ; (3) eigene Pre-Reg |
| **Wellen-Basis** `--wave-spacing` (`sep11`, Hook A der Welle; seit `sep13` als Baustein im Repo, Vorgabe AUS) | **Die Physik geliefert, das Tor an den Tinten-Umkehrungen gerissen:** die B-Spline-Verschiebungsbasis im Kettenlöser nimmt die Zacken (49 → 11, −78 %), die Papier-Strecke (−54 %) und den dtw-Median (0,041403, 15 : 4 gegen die Basis — gegen den Amtsinhaber It. 17 nur 10 : 9 bei schlechterem Mittel, p90 und worst), aber die Tinten-Umkehrungen steigen 162 → 200 (+23 %) in jeder Strukturklasse und auf jeder Sprosse, und der Pflicht-Anker `das` fällt +0,0782: ein kohärentes Feld kann eine falsch platzierte Affin-Saat nicht punktweise reparieren, es legt eine Sehne durchs Papier statt in die a-Schale; dazu wenige GRÖSSERE Einzelsprünge an Blockenden (schlimmste Spitze 0,0474 → 0,0861 xh) | (1) **dieselbe Basis auf die Tintenpfad-Saat setzen** statt auf die affine — die Saat, die `das` heute schon auf der Tinte hat; (2) bedingte/geklemmte Saat (K-G) für `das`/`mit-2`; (3) `--wave-arc seed` als EIGENER Arm (repariert die Rundenkomposition der Dehnung, Lipschitz 32 → 8/xh, nicht die Sensoren); (4) geteilter End-Koeffizient über Stift-Lifts und Schnitt bei Sehnen > 4Δs; (5) ein wackel-bewusster Sensor, der Knicke gegen Wackeln entscheidet (Knicke −37 %, Wackel-RMS +1,1° — sensorabhängig, in beiden Richtungen offen) | (1) eigene Pre-Reg, der erste Weg; (2)–(5) je eigene Pre-Reg |
| **Schlange** `tools/pairlab/schlange.py` (`sep11`, Hook B der Welle, Zweig `wellen-schlange` ungemergt) | **Zwei Sensoren mit Abstand gewonnen, das Lineal verloren:** Zickzack je xh 3,718 → 0,009 (Ablation: die Sobolev-METRIK ist der Mechanismus, die Biege-Energie Feinschliff), Papier-Umkehr 18 → 0, 0 · 78 · 4,47 auf den Zwölfen — aber dev-19 0,045881 → 0,051445, 6 : 13, in drei benannten Klassen: das-Becken (a-Bauch von der affinen Saat übersprungen, +0,064), muß/ß (ß als eigener Zug ab der Oberlänge, +0,03–0,04), Kapitale/W (die Schlange deckt die Tinte der Kapitale nochmal ab); 18 von 111 Kurven gestrandet, ALLE Diakritika. Zwei Liturgie-Funde des Prüfers: β_e 64 biegt die eigene Vorregistrierung (regelkonform gewänne 16 mit 105 · 5,34 xh), der Kohärenz-Quotient ist durch den Nenner verfälscht | (1) **Zähler-Schranke als abstoßende Kraft** für den a-Bauch (`counter_field_for_case`, `reason == ''` geprüft); (2) **K-E-Markenfelder** für die 18 gestrandeten Diakritika; (3) **ß-/Kapital-Zugstruktur** (Naht u→ß im Duktus, W-Fuß); (4) weiche Zuordnung `cov_soft_k 4` mit eigener Pre-Reg über 19/63 (der einzige Arm, der das 5-Wort-Lineal dreht, 3 : 2); (5) die regelkonforme Schlagzeile β_e 16 statt der gebogenen 64. Die drei Verlierer-Klassen sind ein ZERLEGBARER Befund, kein Grund, den Folger wegzuwerfen | je eigene Pre-Reg; (1) zuerst, weil er den größten Einzelverlierer trifft |
| **Stummel-Filter** `stub_xh` (`sep11`, Tintenpfad-Arm 2) | **No-op auf der Bahn, Hypothese an der Quelle widerlegt:** byte-identisch zu #591 auf 13/13 und 63/63 Zeilen, weil KEINE der 91 Haarnadeln auf einem Strang unter 0,5 xh sitzt (Minimum 0,69, Median 3,37) — 38 sind Wenden ≤ 0,10 xh vor einem Strangende (Sütterlin-Spitzen), 53 mitten im Strang. Der Nebenbefund ist der Ertrag: die Hand schreibt auf dev-19 selbst 47 Tinten-Umkehrungen, der Tintenpfad 79 — der Defekt ist der **Hand-Überschuss +32**, nicht die Rohzahl 93 | (1) **Hand-Überschuss als Sensor** statt der Rohzahl (Pre-Reg auf ≤ +20, kein Wort mehr als 1 schlechter, Exkursionen nicht höher, Retrace-Lücke ≤ 0,154); (2) **saat-bedingte Haarnadel-Regel** — eine Haarnadel ohne Saat-Umkehr binnen ±0,3 xh als Absetz-Ereignis bepreisen, Duktus-Retraces unangetastet (anders als `turn_cost` 30, das 74 holt, aber 25 Brücken-Exkursionen kauft); (3) **Spitzen-Paarung in Stufe 1** — 38 von 91 Haarnadeln sind ungepaarte Spitzen an Strangenden: beide Stränge an einem scharfen Grad-2-Knoten zu einem verbinden, Ecke im Strang statt Rückfahrt und Sprung (ändert den Strangsatz, Substrat-Pin neu); (4) die +32 je Wort mit Bildern zerlegen, `unter` +7 zuerst | (1) eigene Pre-Reg; (2)–(3) eigene Pre-Reg; (4) Zerlegung vor jedem Knopf |
| **Doppelstrich-Evidenz** `double_ink_ratio=1.4` (`sep11`, Tintenpfad-Arm 5) | **Negativ auf der PRÄMISSE:** die Evidenz feuert auf 0 von 63 Wörtern — die drei ß-Stämme lesen 1,00–1,33 × Federbreite in ganzen Pixelschritten, das Grau trägt nichts (die Platte von 1922 ist gedruckt, der Retrace liegt exakt auf dem Abstrich); bei 1,25 feuert sie auf sechs Strängen, fünf davon t-/Anstrich-Verschmelzungen — keine Schwelle, die einen muß-Stamm einschließt, ist retrace-spezifisch. Der Mechanismus ist gebaut und als inert bewiesen | (1) **die reine Dekoder-Regel `ratio 1,0`** (Evidenz nicht verlangt, Mindest-Bogen 0,5 xh bleibt): vom Prüfer auf 63 Wörtern gemessen — 7 Rückfahrten, dev-19 3 : 0, p90 0,090673 → 0,053472, `retrace_missing` 3 → 0, das benannte Risiko (t-Balken in `mit`/`macht`) trat nicht ein — aber NACH dem Sehen der muß-Bilder gewählt und 4 der 7 Treffer ohne Handspur; (2) **die Komposition schreibt den Retrace** — die authorierte ß-Vorlage trägt den Stamm hinunter UND hinauf, dann hat die Saat die Haarnadel (Autor-Glyphe, Todoist); (3) Unterpixel-Breite — nur lohnend, wenn eine gedruckte Platte das Signal trägt (`muß` liest 1,00, also vermutlich nicht) | (1) eigene Pre-Reg, bestätigend gemessen; (2) Autorenschritt; (3) zuletzt |
| **Saat-Korrespondenz als VORKOMMENS-Quelle** `harvest --occurrences tintenpfad` (`sep13`, A48, Weg 1 der §7.11-Zeile „Vorkommen aus der Tintenpfad-Bahn") | **Die Zuordnung trägt, die Zeile nicht:** die Korrespondenz beweist sich auf **277 von 277** Slots (Scheiben-Rest ≤ 1e-13, kein Slot ohne einen einzigen gedeckten Anker) und setzt **92,5 %** aller Anker (30 736 von 33 240) — sie ist damit kein Schätzer, sondern eine Ablesung. Sie scheitert an der GANZEN Zeile: die Komposition schneidet die Kopplungs-Enden weg, über alle Slots fehlen **7,5 %** der Anker (2 504 von 33 240; im Median-Slot 7 von 120, den 212 unvollständigen 9), und weil ein Vorkommen ein VOLLER Ankersatz ist, bleiben **58 von 277** statt 227. Wo beide Wege einen Satz liefern, sind sie nicht dasselbe: Anker-Abstand Median **0,0542 xh**, p90 0,1436, max 0,5235 — weit über dem Ableseboden, der Arm misst also wirklich etwas anderes | (1) **die geschnittenen Enden FITTEN statt sie auszulassen** — Weg (2) der §7.11-Zeile (`core.fit` im Spann-Fenster, nur für die ungedeckten End-Anker, die gedeckten bleiben Ablesung): er adressiert genau die 7,5 %, die diesen Arm zu Fall bringen, und erbt seine Korrespondenz als Randbedingung; (2) **die Komposition Buch führen lassen** — ein Abtastindex je Mittellinien-Punkt unter `provenance=True` in `core/compose.py` macht das eine geschätzte Glied der Kette exakt und hebt die Deckung dort, wo heute der stückweise Anstieg (`d`) und die Vorlauf-Vertices den Beweis kosten; ein Autor-Entscheid, weil er `core/compose.py` anfasst; (3) **die Zeile aus den gedeckten Ankern allein** — nur zulässig mit einer vorab erklärten Umdefinition dessen, was eine Laufform misst, und daher ausdrücklich NICHT als stiller Ausweg. **Randbedingung für (1) und (2), weil beide die Korrespondenz weitertragen:** `identify_slice` rangiert die Kandidaten-Verschiebungen nach lokalem Residuum und nimmt bei Gleichstand die erste — bei einem Zug mit wiederholter Teilform könnten zwei Verschiebungen beide beweisen und die Anker woanders landen. Auf dieser Wurzel nicht beobachtet (Reste 1e-15, weit unter dem nächsten falschen Versatz), aber dieselbe Fehlerklasse, für die die Vorregistrierung die „Nächster-Punkt-Suche" abgelehnt hat: wer darauf aufbaut, bringt einen Sensor dafür mit. Kein Weg: Anker über die Bogenlänge verteilen, den Vollständigkeits-Anspruch aufweichen, oder die Deckung durch eine lockerere Beweis-Schranke kaufen | (1) zuerst, eigene Pre-Reg; (2) Autor-Entscheid; (3) nur mit erklärter Umdefinition |
| **Eigenhand-Eingabe A3 Saat-Registrierung** `--register-seed` (`sep24`, Folger-Eingabe-Leiter, Sprosse 3 — **R-gate**) | **Die Hand gewinnt, die Platte zahlt:** auf den 7 Kästen von B0001 hält A3 alle drei Bedingungen (7 von 7, cov-Median +0,2481 gegen A2, Züge 42 → 25, Absetzer 36 → 10), reißt aber den Platten-Wächter am aiou-Median (0,7929 → 0,7895, bei dtw 0,038351 → 0,036680) — nicht an der Katastrophe (`mit`, k 7,71, sy 0,129), sondern am Medianwort `die-2`; je Wort 8 besser, 10 schlechter, 1 gleich. Die Bereichsgrenzen des Werkzeugs retten den Wächter nicht (0,038371 / 0,7895) | **R-gate:** Stufe 3 NUR auf Bogen-Eingabe (ein Kasten mit gedruckter Lineatur), nie auf einem Plattenwort — der Platten-Wächter wird damit Byte-Identität per Konstruktion wie für A1/A2. Ehrliche Kehrseite, im Eintrag festzuhalten: das Tor entzieht Stufe 3 dem Platten-Lineal, statt sie dort als harmlos zu beweisen; `sep24` zeigt sie dort etwa neutral (−0,0034 am Medianwort), und diese Zahl wird weiter berichtet, nie verschwiegen | vorregistriert: §14 „Stufe 3 gezielt: R-gate + R-split `sep24b`" (eigener Commit vor jedem Arm); **gebaut** (Arm-Commit `d50f886`, `origin` `eigenhand:`) und in (a) gemessen (`sep25`): G1 63/63 byte-gleich, G2 63/63 · 19/19 — der Wächter hält per Konstruktion; die ungetorte Plattenzeile wird weiter berichtet (R-k 0,7929, R-ky 0,7895) |
| **Eigenhand-Eingabe A3 Saat-Registrierung** (dieselbe Sprosse — **R-split**) | **sy ist vermutlich Schätzer-Rauschen, k der Träger:** auf Plattenwörtern mit sy = 1,0 per Definition liest der Moden-Schätzer 0,13–1,37 (`mit` 0,13 und `mit-2` 0,57 mit feuernder Bereichsgrenze; ohne die beiden 0,74–1,37); auf dem Bogen 0,74 neben 1,00 in EINER Sitzung; die Kalibrierung R = 9/14 ist selbst ein Warnzeichen. k (Tinten- gegen Saatbreite) ist direkt gemessen und liegt überall bei 0,70–0,98 — die Saat von 1922 ist für diese Hand zu breit. Ob ein hohes sy den Platten-Median kostet, ist eine Hypothese: von den acht Wörtern mit sy > 1,15 fallen vier (`die-2`, `das`, `laden` bei 1,35; `will`) und steigen vier (`zwei` bei 1,37, `die`, `Wer`, `Galoppieren`) — das prüft erst R-split | **R-split:** die beiden Skalen als eigene Sprossen — erst k allein (R-k), dann sy + Grundlinie darauf (R-ky); dazu ein **Sensor** als Berichtsgröße, den das Lineal nicht hat: Bahn-Unstetigkeit und Kurzsehnen (das Zittern entlang der Schäfte und die Sehnen unter 0,2 xh, die das Blindurteil an A3 sah) | vorregistriert mit R-gate in `sep24b` (Sprossen R-k, R-ky), der Sensor dort nur berichtend; **(a) gemessen `sep25`: k trägt den Gewinn** (R-k gegen C0 7 von 7, +0,2481), sy + Grundlinie tragen auf der Hand nichts (R-ky gegen R-k 2 von 7, Median-Δ 0) und kosten auf der Platte den aiou-Median (0,7929 → 0,7895, k allein 0,7929); (b) offen, nominiert Plattenmaßstab + R-k |
| **Eigenhand-Eingabe R-ky: sy + Grundlinie** (`sep24b` (a), Sprosse 3 — schlägt R-k nicht) | Auf den 7 Kästen ändert die vertikale Registrierung über k hinaus fast nichts: 2 von 7 besser, Median-Δ genau 0 (*things*, *doctor* lesen sy = 1,000 und sind dieselbe Bahn), schlechtester −0,0048; ungetort auf der Platte kostet sie das Medianwort `die-2` (0,7929 → 0,7895). Der Moden-Schätzer liest auf Plattenwörtern mit sy ≡ 1 0,13–1,37 — die Zahl ist auf dieser Hand nicht von Rauschen zu trennen | (1) **R-sy-Schätzer:** ein anderer x-Höhen-Schätzer (etwa Mittelband-Histogramm der Tinte gegen die komponierte Saat), vorregistriert zuerst gegen die Plattenwörter mit sy ≡ 1 als Sensor (Streuung muss deutlich unter 0,13–1,37 fallen), erst dann auf der Hand; (2) **R-price:** ty ±4 px ist auf 31 px/xh schon 0,13 xh — ob die eingefrorene Registrierung den Grundlinien-Versatz (3–5 px) bereits auffängt, zeigt ein Plattenarm, der ty in x-Höhen ausdrückt; (3) **eine zweite Sitzung in (b):** sy kann erst dort etwas tragen, wo die geschriebene x-Höhe messbar von der gedruckten abweicht | offen, je eigene Pre-Reg; kein Weg ist „R-ky mit weicheren Gates" |
| **Eigenhand-Eingabe A1 und A2** (`sep24`, Sprossen 1–2 — „nicht besser" nach der Regel) | A1 schlägt B0 nicht (4 von 7, +0,0023) — eine Maske kann keine Tinte zum Decken hinzufügen; sie nimmt fremde weg (off 0,0226 → 0, Sehnen 2 → 0) und ist seit dem Autor-Entscheid vom 2026-09-24 trotzdem Vorgabe. A2 schlägt A1 nicht (6 von 7, +0,0237); die Registrierung (ty ±4 px) sitzt auf dem nativen Streifen in 12 von 14 Zeilen am Anschlag, bei 31 px/xh in 4 von 7 | für A2: **R-price** (die Pixelpreise und -konstanten in x-Höhen statt Umtasten, ein Plattenarm unter den dev-19-Gates, Lotse-Präzedenz v0.18/v0.19) · **R-reach** (weitere Reichweite der Buchstaben-Affinität auf dem Streifen); stehend aus der Vorregistrierung außerdem R-slant · R-grid · R-truth · R-forms · R-loops | je eigene Pre-Reg |

### 7.10 Runde aug17: die Befund-Matrix des 19er-Dev-Satzes und der Maßnahmenplan

Grundlage: die Re-Baseline aller stehenden Routen auf dem
aktivierten 19er-Dev-Satz (messjournal.md §14 „Re-Baseline
`aug17`") plus die Autopsien derselben Session (Kreuzungs-
Positionskarten Hand/Kette/Lotse, Ritt-Instrumentierung `will`,
Fenster-Bilder will/die/muß, Kompositions-Soll-Abgleich
Galoppieren). Jede Maßnahme ist ein KANDIDAT mit eigener
§14-Vorregistrierung vor der ersten Zahl.

**Befundlage — präzisiert gegenüber §7.1:**

1. **Die muß-Klasse ist klassenhaft, kein Einzel-Beleg:** alle drei
   Vorkommen tragen beim Kettenfit dtw 0,21–0,24 mit derselben
   Signatur (ß-Retrace-Zone 0/1 gematcht, r 0,18–0,24). Der Lotse
   gewinnt die Klasse geschlossen (0,11–0,15), verliert aber die
   ß-Stamm-Kreuzung und führt die ß-Bögen als eigenen Strich ohne
   Stamm-Durchstoß (+1 Lift je Vorkommen, `direction_uncertain`
   je 1 Strich — Autopsie-Bild: Bögen erreichen den Stamm nie,
   der Stamm selbst ist ein Deckungs-Ritt-Gewirr mit
   Skelett-Spornen).
2. **Galoppieren (neu, 0,2349 Kette) zerlegt sich in DREI
   Mechanismen:** (a) 2 der 8 Hand-Kreuzungen fehlen schon der
   KOMPOSITION — die p-Unterlängen: die Tafel-Hand schreibt die
   p-Rückkehr als schmale Schleife (Kreuzung bei v ≈ 0,1–0,2),
   die Vorlage als exakten Retrace → Stufe `chart_ductus`/
   Laufform, Autorenfrage (wie K3/W-Ansatz); (b) 3 weitere hat
   die Komposition, der FIT verliert sie (die §13a-Höhenfrage);
   (c) der Lotse verliert alle 8 (Befund 3). Dazu die fehlende
   i-Marke und +1 Lift.
3. **Der Lotse-Kreuzungsverlust ist mechanisch lokalisiert — der
   JUNCTION-PINCH:** am Schleifenschluss routet der Viterbi beide
   Pässe über dieselben 1–3 Korridor-Pixel des Knotens; statt
   eines transversalen X entstehen zwei tangentiale
   Y-Zusammenläufe, die der Durchstoß-Zähler zu Recht nicht
   zählt. Die adoptierte v0.5-Kartenfahrt TRIGGERT dort korrekt —
   aber nur auf 1–2 Samples (Instrumentierung `will`: 4 von 173
   Samples, je 1 pro l-Schleifenschluss), und ein einzelnes
   karten-gerittenes Sample macht aus dem Pinch kein X. Der
   Trigger ist richtig, die WIRKUNG zu schmal. 31 von 46
   Hand-Kreuzungen fehlen; JEDES Wort verliert, auch die
   join-gebildete die-Kreuzung.
4. **Die Kreuzungs-HÖHE bleibt der Ketten-Restdefekt der kleinen
   Wörter:** das stapelt die d-Schleifen-Kreuzung dreifach auf
   1,0–1,26 xh (Hand 0,94 → 2 unechte), die/die-2 setzen sie
   0,25–0,3 xh zu hoch — dieselbe §13a-Klasse, jetzt mit
   frischen Belegen.
5. **Soll-Abweichler des 19er-Satzes benannt:** Galoppieren 6 vs 8
   (Befund 2a), Wer-Zonen 1 vs 2 (der W-Ansatz-Retrace, K3 —
   steht beim Autor), linken 4 vs 3 und mit-2 2 vs 1
   (Beleg-Varianz: DIESE Hand kreuzt das t nicht).
6. **InkSight-Prüffall:** der Galoppieren-Crop liegt mit
   w/h = 4,34 ERSTMALS jenseits der
   InkSight-Trainingsfiltergrenze 4,0 — der vorregistrierte
   B2-Fall (Tiling) hat damit seinen Probestein im Dev-Satz.
7. **Fusion-Orakel neu:** 0,0491 (worst muß-2 0,147) — die Decke
   liegt weiter unter beiden Routen; der referenzfreie Auswähler
   bleibt bis zum Bestätigungssatz gesperrt (Dev-Fishing-Verbot).
8. **Fixture-Qualität:** `marks_uncertain` 9/19 (verbundene
   Marken) — der Bestätigungs-Brief-Hinweis gilt fort.

**Maßnahmenplan (Reihenfolge = erwarteter Ertrag ÷ Risiko):**

| # | Maßnahme | Mechanismus | Stufe/Route | Stand |
|---|---|---|---|---|
| L1 | **Zonen-Ausweitung der Ritt-Doppelzonen-Kartenfahrt** (`RIDE_DOUBLE_ZONE_MARGIN_UNITS`) | der v0.5-Trigger bleibt, seine Wirkung wird zum ZONEN-Fenster ausgeweitet — der spätere Pass fährt die Karte durch den GANZEN Pinch, das X entsteht mit dem Winkel der Karte | Lotse | **v0.7 adoptiert 0,35** (§14; Punkt-Pinch-Klasse; Schleifen-Klasse blieb → L1b) |
| L1b/L1c | **Karten-Vorfahrt an Karten-Selbstschnitten**, roh (v0.8) bzw. ans Ink gepinnt (v0.9) | die Schleifen-Klasse ist kein Occupancy-Fall — der Ritt ersetzt den Karten-Selbstschnitt durch einen Board-Hop; das Fenster fährt die Karte, gepinnt an die Board-Punkte | Lotse | **v0.8 verworfen (aiou-Kill), v0.9 adoptiert 0,35** (§14: dev-19 gepaart −24 %, Netto-Defekte 7) |
| L1d/L1e | **Knoten-Anker-Pinnung der Karten-Läufe** (v0.10 Punkt-Knoten, v0.11 Plateau-Feld) | der Owner-Sichtfund aug19 (k-Kringel/W/r): verschmolzene Fenster-Läufe bis 4,3 xh reichen die rohe Karte durch; Anker = nächster Skelett-Verzweigungsknoten je Karten-Selbstschnitt, als starres Plateau global fusioniert | Lotse | **v0.10 verworfen (Punkt-Feld schert), v0.11 adoptiert "windows"** (§14 `aug19`: Defekte 7, missing 3 → 1, Ortsfehler −43 %, k-Kringel nachgefahren; "all" um ein Doppel-X verworfen) |
| L2 | ß-Klasse des Lotsen (Bögen-Strich ohne Stamm-Durchstoß, Sporn-Ritte) | Autopsie nach L1 (L1 kann die Stamm-Kreuzung schon liefern); dann eigener Arm | Lotse | durch v0.9 weitgehend gedeckt; **Rest-Autopsie erledigt `aug19`, Attribution korrigiert** (§14 „L2-Rest-Autopsie"): die Kollaps-Klasse unter + muß×3 ist ORDNUNGS-dominiert, aber KETTEN-seitig — die Assembly emittiert den abgesetzten Deckbogen zwischen den Runs (Permutations-Beweis: unter 0,450 → 0,085 byte-geometriegleich); Kandidat „marken-endständige Assembly" (eigene Pre-Reg + Re-Baseline) |
| G1 | p-Unterlängen-Schleife (Tafel kreuzt, Vorlage retraced) | Autorenentscheid Chart/Laufform — KEIN Composer-Hack (Doktrin: Manual nur, wo es Ground Truth schafft) | chart_ductus | **aufgelöst `aug19`** (§14 „Zweiter/Dritter Nachtrag"): die Komposition fährt die Unterschleife MIT, und das CHART-p kreuzt sogar — verloren geht der Durchstoß in der **Laufform-AGGREGATION** (der Anker-Median bügelt den Schleifenschluss glatt: Annäherungs-Spalt 0,126 → 0,081, der v2.1-Retrace-Filter wirft das tangentiale X zu Recht); messbarer Laufform-Arm **LF2 „p-Topologie"** (eigene Pre-Reg nach Autopsie), kein Composer-Hack, kein Autorenschritt |
| A3′ | Kreuzungs-Höhen als Variablen (jetzt mit das/die-Stapel-Evidenz) | die §7.3-A3-Route, unverändert Welle 3 | Kette | wartet |
| B2 | Tiling w/h ≤ 2 | die §7.4-Maßnahme; Galoppieren-T0-Zahl entscheidet die Dringlichkeit | InkSight | nach dem T0-Lauf dieser Session |
| — | Auswähler „Vier Augen" | gesperrt bis Bestätigungssatz | Fusion | steht |

Messdisziplin unverändert (§7.7): Lotse-Arme messen auf dem
19er-Dev-Satz gegen die `aug17`-Ketten-Baseline, Gates wie v0.1
plus die aiou-Zusatz-Kill-Schranke; Komposition/Kette bleiben in
dieser Runde unberührt (kein compose-golden-Bruch).

### 7.11 Offene Arme (angelegt 2026-09-02)

Was aus einer geschlossenen Runde als NÄCHSTER Schritt benannt wurde,
stand bisher nur im Fließtext des jeweiligen §14-Eintrags — wer die
Kampagne fortsetzen wollte, musste die Sätze dafür wieder
zusammensuchen. Diese Tabelle sammelt sie. Sie trägt **keine Zahlen**
(die wohnen in §14) und ist **kein Plan**: ein Arm ist erst ein Arm,
wenn er seine eigene Vorregistrierung hat. Eine Zeile verschwindet
hier, sobald ihr Arm gemessen ist — dann steht sie als §14-Eintrag mit
Registerzeile und, wenn sie ein Negativ war, mit ihrer §7.9-Zeile.

**KI-messbar** (nichts davon braucht die Hand des Autors):

| Arm | Herkunft | Auslöser / Lage | Stand |
|---|---|---|---|
| **LF4 — die p-Laufform** | §14 „Laufform LF3b-W `aug26`" | die 13er-Schreib-Karte ist geschrieben, p blieb an EINER Kreuzung draußen | drei benannte Sprossen: Init-Wächter gegen das Kompositions-Soll · Stamm-Freigabe am Bogen-Rücklauf (K1-Familie) · Ring-Regel-Sensor (`CROSS_PARTNER_MIN_HITS`); je eigene Pre-Reg |
| **Die drei LF10-Konversionen** | §14 „Laufform LF10 `sep01` — gemessen", §7.9 | der Form-Abstand als Betrag ist verworfen (P liegt unter τ_form), das Auge sieht an v/E/P/k trotzdem etwas | offen: (1) Richtungs-Abstand statt Lage-Abstand · (2) Tinten-Evidenz der Zeile gegen ihre Masken · (3) humanbench-Zeilen-Runde; je eigene Pre-Reg |
| **Die offenen J4-Konversionen** (2 von 4 sind gegangen) | §14 „Übergänge J4/J4b `sep02`", §7.9 | der Naht-Knick ist beseitigbar, aber `dconn` kann per Konstruktion nicht darüber urteilen: (2) `dspan` hat das `sep04` behoben, (3) die Wortrunde hat den Arm `sep06` mit 34 : 2 bestätigt und der Autor ihn adoptiert (A37) — die Details stehen in §7.9 | **(1) die Ankunftsseite: gemessen `sep06`** von der Nahtverhandlung (§14 „Übergänge J6"), die sie mit der Austrittsseite zusammen schließt — auf dem adoptierten Stand fällt der Betrags-Median der Ankunft von 10,80° auf **0,01°** über 240 Nähte —, an Gate (c) aber verworfen; der Arm bleibt als Schalter stehen, ein eigener Arm nur für die Ankunft ist damit nicht mehr die offene Frage, sondern J6s Rettungswege sind es (§7.9). **(4) den Flick eine Stufe tiefer gar nicht erst lernen** (Endblenden-Familie LF5/LF6) bleibt offen, unverändert ein Laufform-Arm ohne eigene Messung |
| ~~**Lotse-Karte nach der J4-Adoption**~~ | §14 „Übergänge J4 `sep06` — Adoption" | die Lotse-Karte IST die komponierte Bahn, und der Trim hat sie verändert: die dev-19-Zahlen vom `sep05` stehen auf einer Komposition, die es nicht mehr gibt. Dasselbe gilt für die S2-Report-Spalten (dort nachgemessen). **Korrektur `sep07`:** „die Kette ist ausgenommen" galt dem **Soll**, nicht dem **Fit** — der Trim schneidet den Buchstaben-Austritt, also wandern die Init-Anker mit: dtw-Median 0,045384 → **0,045881**, aiou 0,7583 → **0,7660**, `cross_missing`/`cross_spurious` 12/7 → **11/9** | **Beide erledigt `sep07`.** Kette: die Basis der R3c-Runde IST die Nachmessung (§14). Lotse: mitgemessen im Komma-Ausschluss (§14) — dtw 0,053393 → **0,053386**, p90 → 0,116668, aiou → 0,7473, `cross_spurious` 5 → 4; die Bewegung gehört A37, nicht dem Komma (63/63 Lotse-Zeilen byte-gleich) |
| **Abstandsterm · Schleifen-Halteterm** | §14 „Kette v5 `aug26`", jetzt auch „Kette K-F `sep04`" | 13 Wörter wirft auch v5 in Runde 1 auf den Init zurück — und K-F hat denselben Mechanismus von der anderen Seite gemessen: die Annahmeschwelle ist so empfindlich, dass eine Störung von 1,8·10⁻¹⁵ neun Verdikte kippt | offen; ausdrücklich PRÄVENTIVE Terme im Abstieg, nie Annahme-Regeln. Seit `sep04` zusätzlich die **Vorbedingung** dafür, dass ein Init- oder Startpunkt-Arm überhaupt entscheidbar wird |
| **Die zwei J5-Konversionen** | §14 „Übergänge J5 `sep05`", §7.9 | die Klasse ist richtig geschnitten, die AKTION ist falsch: die Übergabe zieht den Anstrich gerade, wo die Tafel ihn wölbt — und `stem_depart` bestand trotzdem jedes Gate, weil kein eingefrorenes Lineal die Krümmung eines Aufstrichs misst | (2) **erledigt `sep06`** (§14 „Übergänge S2"): der Unstetigkeits-Sensor ist gebaut, eingefroren und an beiden Wortrunden abgenommen — er beziffert erstmals, was das Auge liest, und trifft `apex` (`bow_join` 12/12) wie `stem` (`curv_loss` 8/8). Instrument gewonnen, Gate NICHT: keine einzelne Spalte ist über alle vier entschiedenen Klassen richtungstreu. Offen bleibt (1) Übergabe mit der gemessenen Pfeilhöhe des Zielbuchstabens statt der Sehne — jetzt mit einem Sensor, der das Ergebnis messen kann; eigene Pre-Reg |
| **Zwei-Stufen-Saat** (holt die 9 Vorkommen der Chart-Saat zurück) | §14 „Laufform LF15 `sep06`" | die Chart-Saat ist der einzige gemessene Ernte-Fixpunkt, kostet aber 9 Vorkommen — und zwar an `connector_degenerate`/`anchor_spike`, also an der Startlage, während die Fitgüte sogar steigt (`geo_rmse` 1,002 → 0,982) | offen, frische Pre-Reg: Chart-Saat solven, dann EINMAL auf dem eigenen Ergebnis nachsolven — bleibt zeilen-unabhängig, sitzt näher an der Tinte |
| **Vorkommens-Saat** | §14 „Laufform LF15 `sep06`" (Kandidat (c), nicht gebaut) | die dritte vorregistrierte Saat: aus dem gespeicherten Vorkommen desselben Slots statt aus einer Komposition; näher an der Tinte, aber mit eigener Rückkopplung (Vorkommen und Zeilen stammen aus demselben Lauf) | offen; erst wenn die Zwei-Stufen-Saat die 9 Vorkommen nicht holt |
| **Die vier J6-Konversionen** | §14 „Übergänge J6 `sep06`" und „J6 `sep08`", §7.9 | die Naht ist an beiden Enden zu (Abgang 2,67° → 0,01°, Ankunft 10,80° → 0,01° über 240 Nähte, Platzierung unberührt) — und die Rechnung steht auf drei Zwei-Buchstaben-Übungen, weil der Verbinder dort 33° in 0,3 xh wegdrehen muss und sich neben die eigene Tinte des `d` legt. **Seit `sep08` kommt der zweite Fehlschlag dazu:** Runde 7 ist geurteilt und entscheidet den Arm nicht (39,1 % Kandidat bei 63,5 % Unentschiedenen), weil er die Zeichnung nur um 0,0221 xh im Median bewegt | offen, neu geordnet nach Runde 7: (1) **die identische Punktmenge für den Unstetigkeits-Sensor ZUERST** — ohne sie hat kein Nachfolger ein Lineal, seit das Auge bei dieser Dosis nicht entscheidet · (2) den **Deckel je Klasse** aus den Vorkommen messen (senkt den Verbinder-Anteil dort, wo der Haken entsteht, und vergrößert den Versatz dort, wo die Regel arbeitet) · (3) **J6c**, den Verbinder-Anteil über seinen ganzen Bogen verteilen — mit einer vorregistrierten Sichtbarkeits-Vorbedingung, weil eine Runde unter ~0,02 xh Versatz nichts entscheidet · (4) **J6b ist ZU**: Runde 7 lizenzierte ihn nur bei ≥ 60 % und ging mit 39,1 % aus; Wiedervorlage nur als frischer Arm mit frischer Pre-Reg. Daneben neu: **eine Runde, die die NAHT zeigt statt sie im Wort zu verstecken** — eine Instrument-Änderung, die vor der Runde nach `menschliche-bewertung.md` §8a gehört |
| **Distanzfeld-NUR-Claim** | §14 „Kette K-E2 `aug21`", jetzt auch „Kette K-E `sep09`" | die Claim-Familie ist geschlossen, dieser Ein-Kanal-Schnitt aber nie versucht. **Seit `sep09` ist er der einzige verbliebene Weg der Familie** — Rettungsweg (1), die Urteilsrunde, ist gegangen und hat nichts entschieden | offen, frische Pre-Reg — **neu mit der Sichtbarkeits-Auflage der Runde 9**: wer eine Klasse „sichtbar" nennt, nennt den Versatz UND den Rahmen, in dem er sichtbar wäre (Runde 9 hat bei 0,24 xh nichts entschieden) |
| **Die Saat-Distanz als Kette-Arm** (der Composer-Auftrag e-Breite bekommt einen Adressaten) | §14 „Kette K-E `sep09`" (Rettungsweg 1), Mechanismus in §7.2 und in der K-C-Autopsie `aug20` | Runde 9 hat gefragt, welche Bahn der Tinte besser folgt, und der Beurteiler hat zurückgefragt, warum dasselbe `er` einmal gut und einmal „richtig richtig schlimm" aussieht. Die Antwort steht seit `aug20` gemessen da: wo die komponierte Saat um mehr als `max_delta` (0,75 xh) danebenliegt — `unter`: komponiertes `e` 1,32 xh gegen 0,65 der Hand, Saatfehler am `e`-Austritt 0,81 —, quetscht der Kettensolver die Bahn auf die falsche Tinte; in `Wer` passt dasselbe Paar, weil das `e` der Hand dort 0,81 xh breit ist | offen, eigene Pre-Reg: ein Arm, der die SAAT verändert (e-Breite im Composer oder eine `max_delta`-treue Saat je Slot), gemessen an den Papier-Umkehren der beiden Bahnen und an einer eigenen Runde. Kein Folger-Knopf — die Formulierung ist seit Arm ⑨ ausgemessen |
| **Lotse-Zonen-Stufe** | §14 „Lotse v0.16 `aug20`", jetzt auch „Lotse Absprung-Forensik `sep04`" | „zones"/„all" scheitern nur noch an der Galoppieren-p-Oskulation — und die Forensik gibt der Stufe eine zweite, unabhängige Begründung: die ungepinnten Zonen-Läufe sind die tiefste Absprung-Klasse (Karten-Abdrift) | wiedervorlegen NACH dem p-Platzierungs-Arm |
| **Rausch-Boden des Folgers** (sperrt jeden weiteren Init-Arm) | §14 „Kette K-F `sep04`", jetzt auch „Kette K-G `sep09`" | K-F hat unfreiwillig eine Nullprobe gefahren: 23 Wörter bekamen einen Init, der um höchstens 1,8·10⁻¹⁵ abwich, und trotzdem kippten 9 Wächter-Verdikte mit aiou −0,0298 … +0,0800 und 4 Verlierern unter der 0,003-Schranke. Solange dieser Boden nicht beziffert ist, kann kein Init- oder Startpunkt-Arm WORTWEISE entschieden werden. **K-G hat die Sperre `sep09` gegen sich selbst geprüft:** seine Störung (0,047–0,615 xh) liegt fünfzehn Größenordnungen über dem K-F-Rauschen, der Arm ist also als SET-Aussage entscheidbar — die Wortaussage bleibt gesperrt, und die Runde hat kein Wort einzeln adoptiert oder verworfen | offen für WORTWEISE Aussagen: den Boden mit einer erklärten Null-Störung messen; danach (a) naht-verankertes Abspielen, (b) das Wächter-Verdikt als Messgröße statt Etikett — K-G liefert die erste Eichung (Wechsel auf `revert-init` kostet im Median 0,077 aiou, der Wechsel davon weg bringt 0,103), (c) die Wiedervorlage von K-F; je eigene Pre-Reg |
| **Bedingte Saat-Registrierung** (Konversion 1+2 von K-G) | §14 „Kette K-G `sep09`", §7.9 | `--chain-seed grid` heilt, wo die Saat danebenliegt (`unter` +0,1072 aiou, 5 → 0 Papier-Umkehren), und schadet, wo nicht (unterstes Spannweiten-Terzil 5 → 8); dazu `regieren`, das gemischt startet, weil sein drittes `e` an der Blockschranke liegt und der Schalter solche Slots auslässt — als einziges von VIER gemischt startenden Wörtern schlechter, die Reparatur ist also naheliegend und nicht bewiesen | offen, frische Pre-Reg: (1) eine vorab benannte Schwelle, unter der ein Slot KEINEN Seed bekommt; (2) den Schranken-Slot klemmen statt auslassen — je eine andere AUSWAHL desselben Knopfs, also ein neuer Mechanismus und kein weicheres Gate |
| **Formtreue Fenster-Pinnung** | §14 „Lotse Absprung-Forensik `sep04`", §7.9 | die starre Pin-Translation trägt den Bauch des Fenster-Laufs aus der Tinte (11 von 15 Ereignissen mit der Karte AUF der Tinte, Median +0,0928 xh) — und repariert in 12 anderen Fenstern, ist also nicht abzuschalten, sondern zu ersetzen | offen: Ähnlichkeits- statt Translations-Fit · dazu das Budget „eine Pinnung darf `map_slack_xh` nicht erhöhen"; je eigene Pre-Reg |
| **InkSight B2 (Tiling)** | §14 „Welle 1 · B1 `aug15`", verfahren-inksight.md | Galoppieren liegt jenseits der Trainingsfiltergrenze und ist der gemessene Probestein | offen seit `aug15` |
| **InkSight-Nachmessung auf Marken-Kappe 1,5** | §14 „Lineal L-U `aug26`" | ohne sie ist die vierte Route mit den anderen dreien nicht vergleichbar | offen; braucht das isolierte Python-3.11-TF-venv |
| ~~**Folger-Arme ②③④⑦⑧**~~ | §14 „Vorregistrierung der Folger-Arme `aug14`" (Nachtrag `sep03`) | nie einzeln gemessen; Gewichts-Arme derselben Formulierung, die ①⑤⑥⑥b⑨ erschöpfend negativ beantwortet haben | **abgeschrieben 2026-09-03** (Autor-Entscheid) — keine Messung mehr; Wiederaufnahme nur mit frischer Vorregistrierung und einer neuen Formulierung, in der ein Gewicht etwas anderes tun kann (§7.9) |
| **Zug-übergreifende Schleifen in `loop_ranges`** (was das `t` braucht) | §14 „Kringel-Landmarke `sep06`" (Rettungsweg 2), vermessen in „Kette R3 `sep07`" | **Strukturell, und gemessen:** `loop_ranges` sucht Selbst-Kreuzungen JE PEN-ZUG, das `t` schließt seine Binnenfläche aber zwischen SEINEN ZWEI ZÜGEN — Tafelzeile 120 Anker, `stroke_starts [0, 83]`, Schleifen je Zug `[[], []]`, beide zusammen ein Loch `D0 = 0,2475`, umspannt von den Ankern **66..109**, quer über die Zug-Grenze. Ein Bereich über eine Feder-Hebung ist im heutigen Modell nicht ausdrückbar; `align_loops` müsste erst entscheiden, was er dort bedeutet | offen, eigene Pre-Reg — **vor dem nächsten Laufform-Write**: ohne ihn bleibt `t`#1 (0,0517 gegen 0,3912), das größte Defizit des Katalogs und der einzige Verlust auch bei 0,0724, für LF13/LF14 unsichtbar |
| **Ein Folger-Pfad für die Ernte** | §14 „Kette R3 `sep07`" | Der Weg von einer korrigierten Kette-Bahn zur Laufform-ZEILE ist zu: die Ernte fährt ihre eigenen Kettenfits, und §3 verbietet ihr einen Folger-Pfad. Ohne ihn erreicht kein Bahn-Arm die Kennzahl der 24 schließenden Wörter | offen, eigene Pre-Reg; **hinter dem Fixpunkt-Arm** |
| **R4b — die enge Klasse der Feder-Entfaltung** | §14 „Kette R4 `sep07`" (Rettungsweg 1) | R4 hat den Mittelachsen-Term gemessen: er bewegt als erster die richtige Klasse (8 der 33 zu-Schleifen gehen auf, R3c dort 0) und verliert dabei drei vorher offene Schleifen ganz. Auf die 33 verengt kann er die 124 offenen per Konstruktion nicht mehr anfassen — dort bewegt er ohnehin nur +0,0198 in eine Weite, die sie schon hatten | offen, eigene Pre-Reg; Eichung liegt vor: 157 Zahlen aus R4, 156 aus R3c, 106 aus R3 |
| **Ein glattes Evidenz-Feld statt eines Rasterbandes** | §14 „Kette R4 `sep07`" (Rettungsweg 2) | R4s korrigierte Evidenz ist ein ein Pixel breites Band, also erbt der Attraktor das ±0,5-px-Raster der Platte — daher die 34 neuen Knicke und die Treffgenauigkeit von nur 36 von 157. Dieselbe Niveaulinie sub-pixel ausgewertet und mit `DIST_FIELD_SIGMA_PX` geglättet ist R3cs eigene Konvention, auf die Evidenz übertragen | offen, eigene Pre-Reg; zielt auf Gate (a) und (d) zugleich, sinnvoll erst nach oder mit R4b |
| **Die drei Totalverluste von R4** | §14 „Kette R4 `sep07`" (Rettungsweg 3) | `unter` `t`#1, `Kugel` `K`#1 und `macht` `a`#0 fallen von 0,22–0,26 auf den Ableseboden 0,0025, verlieren also ihre Schleife GANZ statt sie zu verengen. Scharfe Signatur, drei Fälle, und eine andere Ursache als eine zu enge Weitung | offen: erst als Zerlegung messen (welcher Wächter-Ausgang, welcher Bogen wurde ersetzt), dann ein Arm |
| **Eine Abnahmeregel je SCHLEIFE im Folger** | §14 „Kette R3c `sep07`" | Der `structure_guard` ist eine RUNDEN-Regel: auf dem R3c-Arm verlieren 26 der 63 Wörter ihre Folge ganz oder halb (14 revert-init · 12 revert-r1 · 19 zonal), während R3 für denselben Fall eine Regel je Schleife hatte (`REFUSAL_CLOSURE_LOST`, 10 von 108). Die Körnung kostet dem ganzen Wort die Runde | offen, eigene Pre-Reg: die zonale Rückweisung (K0-Z) um die Binnenflächen-Stellen erweitern; **vor** jedem weiteren Bedingungs-Arm |
| ~~**Die `d`-Zeile als eigener Laufform-Arm**~~ | §14 „Laufform LF16 `sep08`" (Rettungsweg 1), dann „Laufform LF17 `sep09`", jetzt „Laufform LF17 `sep10`" | Runde 8 hat die 15-Zeilen-Karte als GANZE verworfen, ihre Zerlegung aber genau eine Zeile gefunden, die beide vorregistrierten Schranken räumt: `d` mit 10 : 2 von den entschiedenen Wörtern (83,3 %) bei 14,3 % Unentschieden — und ohne die vier `und…`-Wörter, wo `d` auf `u` trifft, sogar 10 : 0 ohne einen einzigen Tie. Der Beurteiler hat sie von sich aus genannt („also das d sieht definitiv besser aus"). Die Zahl ist bedingt: alle 15 Zeilen liefen zugleich | **Vorregistriert und gebaut `sep09`** auf Autor-Entscheid A40 (§14 „Laufform LF17 `sep09`"): die frische Ernte auf `ccb036a5eb20…` ist wieder ein Fixpunkt und die Zeile kommt **byte-identisch** heraus wie die geurteilte — der Komma-Ausschluss berührt kein `d`-Wort, die Wurzel-Einschränkung geht für sie also auf null. `n` und `h` bleiben mit 20,0 % bzw. **0 von 8** ausdrücklich zu. **Erledigt `sep10`:** Runde 10 geurteilt, `d-rein` **0 : 10 bei 0 % Ties**, die Zeile auf Autor-Entscheid A44 geschrieben und beide Wurzeln neu gebaut (§14 „Laufform LF17 `sep10`"). Was der Arm hinterlässt, ist der `d-und`-Gegenbefund (4 : 0 für die Basis) — er steht als eigene Zeile unten |
| **Die `d`→`u`-Naht nach dem `d`-Write** (Route Übergänge) | §14 „Laufform LF17 `sep10`", §7.9 | Die geschriebene Zeile ist besser, wo `d` allein steht (`d-rein` 0 : 10), und schlechter, wo `d` auf `u` trifft (`d-und` **4 : 0 für die Basis**, kein Tie, beide Wiederholungen bestätigend). Der Ort ist damit benannt und ist **kein Zeilen-, sondern ein Naht-Problem**: die Laufform beschreibt den Verlauf EINES Buchstabens, die Übergabe an den nächsten macht die Join-Grammatik. Das Wort-Lineal ist dort indifferent (2 : 2, Median −0,000098), sieht den Defekt also nicht | **Offen, ohne benannten Knopf** — der gehört in die eigene Vorregistrierung und nicht hierher. Gemessen würde an den vier `und…`-Wörtern plus einer vorab geschnittenen Klasse von `d`→Vokal-Nähten, mit `seam_deg`/`dspan` als Anzeigern; Route **Übergänge** (seit A43 mit eigener Verfahrensseite und Ledger-Pflicht). Schwester-Weg ohne Arm: `d-und` mit EVIDENZ zerlegen statt mit einem Schnitt (§7.9) |
| **Duell-Nachmessung — noch offen für Lotse, InkSight, Nullprobe** | §14 „Laufform LF17 `sep10`", jetzt „Tintenpfad-Adoption `sep12`" | Der `d`-Zeilen-Write bewegt die Komposition und damit das Kompositions-Soll, auf das jede prior-geführte Route startet — dieselbe Lage, die der LF12-Write am `sep05` mit einer eigenen dev-19-Runde aufgelöst hat | **Für die KETTE erledigt `sep12`** (in der Adoptionsrunde mitgemessen: dtw 0,045881 → **0,045772**, sonst keine Kopfzahl bewegt; der Tintenpfad steht ohnehin neu auf dieser Wurzel). **Offen für Lotse** (`inkpilot`, BLAS gepinnt, `--expect-root c7f2efd9cf37`, auf dev-19 gescoret, danach Ledger-Zeile und Stand-Spalte) sowie für InkSight und Nullprobe, die zusätzlich auf der alten Lineal-Kappe stehen. Es ist eine Re-Baseline, kein Arm: keine Route bekommt einen Knopf |
| **`--chain-seed auto` — die Auswahl je Wort als Folger-Schalter** (Route Kette) | §14 „Kette Grob-richtig-Schleife `sep10`/`sep11`" (It. 15/18) | jedes Wort mehrfach fahren (Gauß · Breite · ohne Saat) und die Bahn mit der kleinsten eigenen Tinten-Distanz behalten, heute ein Skript über drei Läufe; 63 Wörter 49 → 13 Papier-Umkehrungen bei besserem Lineal — aber zusammen mit „Wächter aus" eine Doktrin-Änderung der Produktions-Kette, und die Nacht hatte keine Vorregistrierung | offen: eigene Pre-Reg auf der `sep10`-Wurzel, BLAS gepinnt, plus Autor-Go; erst nach einem abgenommenen Bogen |
| **Wellen-Basis auf Tintenpfad-Saat** (Route Kette) | §14 „Welle `sep11`", §7.9 | das kohärente Feld reparierte die affine Saat nicht punktweise (`das` +0,0782, Tinten-Umkehrungen +23 %); die Tintenpfad-Bahn liegt schon auf der Tinte | offen, eigene Pre-Reg; der Baustein selbst liegt seit `sep13` im Repo (`--wave-spacing`), offen ist nur seine Verdrahtung auf die Tintenpfad- statt die affine Saat |
| ~~**ß-Dekoder-Regel**~~ (Route Tintenpfad) | §14 „Tintenpfad-Arme `sep11`", §7.9; `sep12` als `ride_back=1` gebaut und mit eigener Pre-Reg gemessen (PR #595, [`../reference/verfahren-tintenpfad.md`](../reference/verfahren-tintenpfad.md)) | dev-19 3 : 0 : 16, muß ×3 0,11 → 0,03…0,05, `retrace_missing` 1 → 0; feuert auch an den Großbuchstaben-Stämmen `Pulver`/`Einen` | **entschieden 2026-09-13 (A46): so lassen, kein Kleinbuchstaben-Gate.** Gebaut, in der Ecken-Kombination; Autor-Entscheid zu den Großbuchstaben-Stämmen erledigt (§14 „Tintenpfad-Arme `sep11`" Nachtrag) |
| **Grauwert-Stopp der Spitzen-Lesung** (Route Tintenpfad) | §14 „Tintenpfad-Arme `sep11`"; `sep12` als `tip_grey_stop=1` gebaut (PR #595) | Papier-Strecke grau 1,34 → 0,72 auf 13 Zeilen, 12 : 5 gegen #592, alle Gates; reicht bis in die Haken-Walks | **gebaut, in der Ecken-Kombination** |
| **Ecke statt Bogen — Spitzen-Paarung in Stufe 1** (Route Tintenpfad) | §14 „Tintenpfad-Arme `sep11`", §7.9 (Stummel-Filter); `sep12` die Brücken-Variante `bridge=corner` gemessen (Zweig `tintenpfad-ecken-ecke-statt-bogen`) | die Brücken-Variante feuert nie (schärfste Übergangs-Kosinus −0,43); die Schlaufen waren abgeschnittene Haken, die die **Haken-Spitze** (`hairpin_tip=1`, PR #595) bis zur Tintenspitze liest | Brücken-Variante zu (Kontrolle); die Paarung in Stufe 1 bleibt offen, eigene Pre-Reg, Substrat-Pin neu. **Seit `jan02` weniger dringend:** Die Spitzenregel legt die Spitzen NACH dem Folger neu (§14 „Spitzenregel `jan02`, Ergebnis", verfehlte Ecken 20 → 4 von 60 auf fremden Wörtern) |
| **Spitzenregel auf der eigenen Hand** (Route Tintenpfad) | §14 „Spitzenregel `jan02`, Ergebnis" | auf der Platte bestanden, die eigene Hand ist ungeprüft: Alle sieben eingelesenen Kästen sind vorbelastet | offen: (1) hinter den Folger der eigenen Hand schalten, mit der Bahn davor und den neu gelegten Stellen daneben gespeichert, und je Wort die Zahl der Kreuzungen davor und danach berichtet; (2) Stufe (b) mit eigener Pre-Reg und einem Eckensensor für Streifen |
| **Absetzen in Großbuchstaben** (Route Tintenpfad) | §14 „Spitzenregel `jan02`, Ergebnis" (Nebenbefund); A46 | Die Handspur setzt in `Einen` und `Säbel` je einmal ab, der Folger fährt zurück; es sind die zwei schlechtesten dtw der fünf Wörter. Zwei Ursachen: in `Einen` `ride_back` (2,3 xh über den `E`-Stamm), in `Säbel` die Saat, die nach dem `S` nicht absetzt (3,8 xh über den `S`-Körper, `ride_back` feuert nicht) | offen: für `Einen` steht A46, der Gegenbefund gehört dem Autor vorgelegt; für `Säbel` wäre es ein Absetzer in der Saat nach dem `S`, eigene Pre-Reg |
| **Normalen-Fit: Absetzer und die schlankere Einstellung** (Route Tintenpfad) | §14 „Tintenpfad-Arme `sep11`"; `sep12` die Absetzer als `self_jump=1` behoben (PR #595) | `Galoppieren` und `will` wieder ein Zug, `lift_delta_total` 4 → 3; `edt_upsample=4` allein weiter nie durchs Lineal gelaufen | Absetzer **gebaut**; offen die eine Lineal-Messung der schlanken Einstellung und die Autor-Frage, ob das Grau eine Lesung der Tinte ist |
| **Abdeckung im Dekoder** (Route Tintenpfad) | §14 „Tintenpfad-Arme `sep11`" (Tinten-Brücke R1/R2) | über k→a in `kann` und den `regieren`-Lücken liegt kein Haarstrich; der k-Auslauf wird nie geboardet (`ink_unvisited_share` 0,096) | offen: unbesuchte Stränge zwischen die Lauf-Enden eines Absetzers einfügen (R1) oder Abdeckungspreis im Viterbi (R2); Gate `kann` → < 0,03 |
| ~~**Ernte-Schalter `--follower tintenpfad`**~~ (Route Tintenpfad) | §4d, §7.11 „Ein Folger-Pfad für die Ernte" | ob der Tintenpfad Default-Folger und Ernte-Pfad wird, war ein Autor-Entscheid | **erledigt `sep12` (A45):** `tools/laufform/harvest.py --follower`, Vorgabe `tintenpfad`; die gespeicherte Bahn kommt aus der Strang-Dekodierung und trägt deren `letter_spans`. Was bleibt, ist die Zeile darunter |
| **Vorkommen aus der Tintenpfad-Bahn** (Route Tintenpfad) | §14 „Tintenpfad-Adoption `sep12`", jetzt „Laufform A48 `sep13`" | Der Ernte-Schalter bewegt nur die BAHN. Eine Laufform-Zeile ist ein ANKERSATZ (fester Anker-Index je Tafelzeile, über den medianisiert wird), der Tintenpfad dekodiert eine BAHN ohne Anker. Zwischen beiden fehlt eine Zuordnung; eine per Bogenlänge erfundene würde still umdefinieren, WAS eine Laufform misst — und zwar unsichtbar, weil jede Zahl weiter plausibel aussähe | **Weg (1) ist gemessen und geschlossen** (Autor-Entscheid **A48**, `sep13`, §14 „Laufform A48 `sep13`"): die **Saat-Korrespondenz** trägt als ZUORDNUNG — sie beweist sich auf allen 277 Slots und setzt **92,5 %** der Anker —, aber nicht als VORKOMMEN: die Komposition schneidet die Kopplungs-Enden des Buchstabens weg, also haben im Median **7 von 120** Ankern dort gar keine Stelle, und die Ganz-oder-gar-nicht-Regel einer Zeile lässt 58 von 277 übrig (Fit-Basis 227). Ehrliches Negativ an Gate (G); Rettungswege in §7.9. **Offen bleiben (2)** die Tafel-Anker an die geschnittene Spanne FITTEN (`core.fit` im Spann-Fenster) — der Weg, der genau die fehlenden Enden adressiert, und nach A48 der nächste — **und (3)** die Statistik beim Buchstabenfit lassen, der heutige Stand. Gate für (2) unverändert: die Ernte muss Fixpunkt bleiben (zweiter Lauf byte-gleich) |
| **`k0eval` soll die Folger-Identität lesen** (Lineal) | §14 „Tintenpfad-Adoption `sep12`" (Nachtrag 2026-09-13, A47) | Die sechs `STACK_FLAGS` kommen aus `meta.weights` der ersten Zeile; der Tintenpfad hat keinen Struktur-Wächter, also lesen sie dort `None` und der Sensor meldet bei JEDEM Folger-Wechsel Abweichung — er sagt damit nichts, wo er am meisten sagen müsste. **Entschieden 2026-09-13 (A47):** die Buchung von Gate (4) der Adoptionsrunde als „nicht lesbar" bleibt, das Verdikt ruht auf den Gates (1)–(3) | offen, eigener Arm mit eigener Vorregistrierung und eigenem PR: ein FOLGERBEWUSSTES Stack-Kriterium — der Sensor muss erkennen, dass zwei verschiedene FOLGER verglichen werden, und dann die Flags des jeweiligen Folgers lesen (oder die Prüfung ausdrücklich als „nicht anwendbar" melden) statt einer Warnung, die nichts bedeutet. Kleine Tool-Änderung, aber am LINEAL — nicht während einer Runde ändern (Frozen-Ruler-Regel) |
| **Stufe 3 gezielt: R-gate + R-split** (Streifen-Eingabe) | §14 „Folger-Eingabe-Leiter `sep24`", §7.9 | A3 hebt die Hand 7 von 7 und reißt den Platten-Wächter (−0,0034 am Medianwort); sy liest auf der Platte 0,13–1,37 (`mit` 0,13 und `mit-2` 0,57 mit feuernder Bereichsgrenze; ohne die beiden 0,74–1,37) | **vorregistriert** (§14 „… `sep24b`"); **(a) gemessen `sep25`** (§14 „Stufe 3 gezielt `sep24b`, Stufe (a)"): R-k besteht, R-ky schlägt R-k nicht — nominiert für (b) ist das Paket Plattenmaßstab + R-k. (b) wartet auf S0182–S0188 vom nächsten Bogen B0005 — gezogen ist seit dem 2026-09-21, Schlüssel `mn-suetterlin-2026-09-21` (berichtigt 2026-09-24); danach der Blindlauf des Autors auf dem Paar, das in (b) besteht |
| **R-price auf dem Streifen** | §14 „Folger-Eingabe-Leiter `sep24`", Beob. 2 | ty ±4 px nativ in 12 von 14 Zeilen am Anschlag | offen, eigene Pre-Reg (Plattenarm, dev-19-Gates) |

**Autorenschritte** (nur der Autor kann sie tun oder freigeben; jeder
davon liegt zusätzlich als Todoist-Aufgabe im Projekt „Kurrentschrift"):

| Schritt | Herkunft | Warum er hängt | Stand |
|---|---|---|---|
| **Bestätigungssatz A, dann B** | §2.5, verfahren-lotse.md | Schlussstein vor jeder Adoption jenseits der Routen-Konstanten; er sperrt außerdem den referenzfreien Auswähler „Vier Augen" | **A zu einem Viertel geöffnet `jan02`:** die fünf nachgefahrenen Wörter (`ein` · `Einen` · `Kugel` · `scharfen` · `Säbel`) hat die Spitzenregel verbraucht (`--split confirm-a`), 15 Vorkommen sind noch nicht nachgefahren. B ist unberührt |
| **humanbench-WORT-Runde** | §14 „Methodik-Lücke `aug16`", K-E1/K-E2 | der einzige benannte Tie-Breaker für ruler-indifferente Fälle | **erste Runde gefahren `sep02`** (Basis vs. LF11, Fassung A2): das Instrument steht und war verlässlich (10/12), ein formales Verdikt trug die Runde aber nicht — der Unentschieden-Anteil lag mit 34,9 % über der Schranke von 25 % (§14 „Laufform LF11 — humanbench-Wortrunde"). **Für K-E ist sie am `sep09` gefahren** (Runde 9, Autor-Entscheid A2; §14 „Kette K-E `sep09`") — Basis = Produktions-Kette v5, Arm = `--mark-claim`, gefolgte BAHNEN statt Kompositionen, also die Genauigkeitsfrage und die Mittellinien-Anzeige der Buchstabenrunden. **Sie hat den Tie-Breaker nicht gebrochen:** 44 von 44 Bildschirmen „kein Unterschied", kein entschiedener Bildschirm, `adopt: false` — der Modus kann einen Fall entscheiden, aber nicht diesen, weil beide Arme dieselbe dominante Störung tragen. Damit ist der Schritt als AUTORENSCHRITT erledigt; was offen bleibt, ist die Instrument-Frage (§7.9, Weg (3): den Ort zeigen statt ihn im Wort zu verstecken) |
| **LF11-Wiederholungsrunde auf der sicher reparierten Anzeige** | §14 „Laufform LF11 — humanbench-Wortrunde" | zwei gemessene Gate-Fehlschläge: der Unentschieden-Anteil liegt bei 34,9 % (ganze Runde) bzw. 25,6 % (günstigste Teilmenge) gegen ≤ 25 %, und jene Teilmenge hätte nur 3 der nötigen 6 Wiederholungspaare. Ungeklärt bleibt daneben, ob die Anzeige „gefüllte Ringe" überhaupt Urteile erreicht hat | offen: ~10 min Urteilszeit, gleiche Karten — sie ersetzt den Autor-Entscheid durch ein Instrument-Verdikt und klärt den Anzeige-Zweifel gleich mit. **Teil-Auskunft seit `sep05`:** Runde 6 hat 12 Nullproben mitgeführt und alle zwölf wurden richtig als „kein Unterschied" erkannt — die Antwortoption ist benutzbar und wurde benutzt. Die LF11-Quote erklärt das NICHT (dort waren die Tafeln verschieden; ein Beurteiler kann Nullproben richtig treffen und bei feinen Unterschieden trotzdem zu oft unentschieden sein), beide Fragen bleiben offen |
| ~~**Prod-Re-Harvest der `traced`-Zeilen mit Kette v5**~~ | §14 K-B · v4 · LF3b-W | seit `aug19` viermal vertagt; die gespeicherten Bahnen stammten noch aus älteren Ketten-Ständen | **erledigt `sep05`** (§14 „Laufform LF12 `sep05`"): 18 Zeilen neu abgeleitet, Readback identisch, `S` auf Entscheid A35 gelöscht, beide Wurzeln neu gebaut als deklarierte Re-Baseline. Nachfolger ist die Eigenhand-Ernte für `P`/`s`/`p`/`S` |
| **St-Ligatur im Wizard nachfahren** | §14 „Übergänge Korb-Runde `aug30`" (Korb #9) | bis dahin greift der Ligatur-Zerfall, und `Stube` fällt aus dem Quiz-Pool | offen |
| **Laufform-Lücke G · W · K · ue · F · ae · b**, seit `sep05` auch `S` | §14 „Lotse v0.15 `aug19`" (dritter Nachtrag), LF8/LF9, LF12 | 43 von 62 Glyphen komponieren aus der rohen Chart-Form, weil ihnen die Laufform fehlt oder sie ein Gate nicht bestand; `S` kam mit dem LF12-Write dazu (Zeile gelöscht, A35), `P`/`s` (je n = 1) stehen unter dem Beweis-Boden | offen; der Weg dorthin ist für alle dieselbe Eigenhand-Ernte |
| **Herkunft der `aug30`-Fixture-Wurzel** | §14 Headline-Ledger, Nachtrag `sep02` | ohne die Auskunft bleiben alle Zahlen ab `aug30` nur untereinander vergleichbar | offen |
| ~~**Chart-Saat als Default**~~ | §14 „Laufform LF15 `sep06`", jetzt „Laufform LF16 `sep07`" | sie ist der einzige gemessene Ernte-Fixpunkt, aber ihre Übernahme leitet Zeilen um mehr als 0,03 xh neu ab — ein Re-Baseline-Write, und der ist Autorensache | **entschieden 2026-09-07 (A38): ja.** `chain_seed="chart"` ist der Ernte-Default (`tools/laufform/harvest.py`); Trace-Bench und Folger behalten `composed`. Der WRITE der chart-gesäten Zeilen bleibt getrennt und hängt an der Zeile darunter |
| ~~**Runde 8 urteilen — und danach der Write der 15 Zeilen**~~ | §14 „Laufform LF16 `sep07`", jetzt „Laufform LF16 `sep08`" | die Adoption der Saat ist eine Aussage über die Reproduzierbarkeit der Ernte, der Write eine über die FORM der Zeilen; das Wort-Lineal ist mit 0,109026 → 0,112123 gegen den Kandidaten, und dieselbe Konstellation hat `sep06` den Austritts-Trim getragen (Runde 5, A37) | **Geurteilt 2026-09-08, kein Write.** Basis 20 : Kandidat 13 von 33 entschiedenen (39,4 % gegen ≥ 60 %) bei 47,6 % unentschieden (gegen ≤ 25 %) — anders als bei J4 zeigt auch die Richtung zur Basis, die Runde ist dabei verlässlich (10/12) und die Nullprobe 6/6 sauber. Die vorregistrierte Ohne-`Z`-Liste ändert das nicht (38,7 % / 48,3 %). Der Write der Karte ist damit erledigt und findet nicht statt; **offen ist nur noch die `d`-Zeile** — die Zeilen-Zerlegung gibt ihr 83,3 % bei 14,3 % Ties und der Autor hat sie von sich aus genannt. Sie braucht sein „ja" und einen eigenen Arm (Zeile in der KI-Tabelle oben), nicht diesen Write |
| ~~**Runde 10 urteilen — und danach der Write der EINEN `d`-Zeile**~~ | §14 „Laufform LF17 `sep09`" (Autor-Entscheid A40), jetzt „Laufform LF17 `sep10`" | ein Laufform-Write ist ein Autorenvorgang und eine deklarierte Re-Baseline; und die Runde kann sich per Konstruktion keine Adoption selbst erteilen (26 bit-identische Nullproben sind ein Tie-Boden von 65 %, nötig für die blinden Wiederholungen) | **Geurteilt 2026-09-10, und geschrieben (A44).** 48 von 48 Bildschirmen in einem Zug, 177 s, ohne Notiz. `d-rein` **0 : 10 bei 0 % Ties**, `nullprobe` 26/26, 8/8 Paare gleicher Arm — der vorregistrierte Auslöser ist gefallen, und der Autor hat noch am selben Abend die eine Zeile geschrieben (Snapshots davor/danach, Readback-Abweichung 0,000000). Die Re-Baseline danach trägt die Wort-Headline 0,108339. Offen bleibt allein der `d-und`-Gegenbefund (Zeile in der KI-Tabelle oben) |
| **B0005 schreiben und einlesen** (die sieben Referenzstreifen S0182–S0188) | §14 „… `sep24b`" (Fassung 3a), „Trainingssatz `sep20`" (Nachtrag 2026-09-24) | Stufe (b) braucht ungesehene Kästen, die die Ziehung vom 2026-09-21 in `practice` gelegt hat, und die sieben Referenzwörter stehen erst auf dem nächsten Bogen; B0002–B0004 sind seit dem 2026-09-08 gedruckt und unterwegs und tragen sie nicht. **Nichts zu ziehen:** gezogen ist seit dem 2026-09-21 (`mn-suetterlin-2026-09-21`, Archiv-Commit `9efe356`) — `training_set --draw` wird für diese Hand nie wieder aufgerufen | offen: B0005 im Admin erzeugen, schreiben und einlesen |
