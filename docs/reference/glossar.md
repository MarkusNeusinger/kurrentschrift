# Glossar — Fachbegriffe und Repo-Redewendungen

> **Status (2026-12-10): lebend.** Nachschlagewerk über die Begriffe, die
> in `docs/`, in Issues/PRs und in der Admin-Oberfläche vorkommen — rund
> 380 Einträge (knapp 470 Begriffe im Schnellindex), rund 107 000 Token.
> Am 2026-12-10 gegen den Baum nachgelesen: die Pfad-, Konstanten- und
> Routen-Anker lösen auf (ausgenommen Arbeitsnamen geplanter Einträge und
> gitignorte Laufzeit-Wurzeln); seit dem 2026-09-25 ruhte der Code bis auf
> Abhängigkeits-Updates.
>
> **Diese Datei liest man nicht am Stück.** Sie ist die
> **Nachschlage-Instanz**: Einstieg ist der alphabetische
> [Schnellindex](#schnellindex-alphabetisch), der jeden Begriff seinem
> Themenblock zuordnet (**§1** Schrift · **§2** Architektur & Datenmodell
> · **§3** Mess- und Fit-Vokabular · **§4** Metriken & Benchmarks · **§5**
> Werkbank & Prozess · **§6** Extern/Forschung · **§7** Öffentliche
> Seiten). Für den Einstieg in eine Sitzung steht seit 2026-09-04 die
> Kurzfassung [`kurzglossar.md`](kurzglossar.md) auf der Pflichtlektüre —
> Kurzeinträge, je ein bis zwei Sätze, jeder mit dem Sprung hierher; sie
> ersetzt dieses Glossar nicht, sie ersetzt nur das Am-Stück-Lesen.
>
> **Was ein Eintrag verspricht.** Einen allgemeinverständlichen Teil ohne
> Vorkenntnisse und, wo es etwas zu verankern gibt, den Modul-, Formel-
> oder Konstantennamen zum Weitergraben. Kein API-Verzeichnis: aufgenommen
> ist, was ein Leser in Prosa, Issue oder UI antrifft.
>
> **Was offen ist:** Ein Eintrag mit „(geplant)“ benennt einen Plan, keinen
> Code — gesammelt vor allem im Unterblock
> [Admin-Redesign](#admin-redesign-geplant-2026-09-17) von §5 (die Pläne
> `admin-redesign.md` und `freigabe-maschine.md`); die Marke fällt in dem
> PR, der den Begriff in Code bringt.
>
> **Nachzieh-Pflicht: jedes Doc und jeder PR, der einen neuen Fachbegriff
> oder eine neue Kennzahl prägt, legt im selben Zug einen Eintrag hier an**
> — Themenblock **und** Schnellindex (Regel auch in `CLAUDE.md`
> § „Working guardrails“, `.github/copilot-instructions.md` und den Skills
> `/write-docs` + `/open-pr`). Erreicht der Begriff danach Code, die
> Agenten-Dateien oder PR-Beschreibungen, folgt der Kurzeintrag im
> Kurzglossar (Schwelle und Ausschlüsse stehen in dessen Kopf).

Dieses Projekt hat über die Läufe hinweg eine eigene Sprache entwickelt —
teils Paläografie („Schwellzug“, „Duktus“), teils Architektur („Laufform“,
„Bibliothekseinheit“), teils Hausmaße aus einzelnen Messrunden
(„gen_chamfer“, „Bézier-Handle-Floor“, „degenerierte Solves“). Wer neu
dazukommt — Mensch oder KI — trifft diese Wörter im Fließtext, ohne dass
sie dort noch einmal erklärt werden.

**Wie dieses Glossar gedacht ist:** jeder Eintrag hat einen
allgemeinverständlichen Teil (keine Vorkenntnisse nötig) und, wo es etwas
zu verankern gibt, einen technischen Nachsatz mit dem Formel-, Modul- oder
Konstantennamen. Der Nachsatz ist bewusst *Anker-Vokabular*: einen Eintrag
in einen beliebigen KI-Chat kopiert, hat man genug Stichworte, um
tiefer zu graben („Erklär mir Tikhonov-Regularisierung“, „Was ist eine
Chamfer-Distanz“), ohne dass dieses Repo die halbe Numerik-Vorlesung
mitliefern muss.

**Was es nicht ist:** keine API-Referenz und keine Vollzählung aller
Bezeichner. Aufgenommen ist, was ein Leser in Prosa, Issue oder UI
antrifft und nicht raten können soll.

---

## Schnellindex (alphabetisch)

Die Ziffer nennt den Themenblock unten: **§1** Schrift & Paläografie ·
**§2** Architektur & Datenmodell · **§3** Mess- und Fit-Vokabular ·
**§4** Metriken & Benchmarks · **§5** Werkbank & Prozess ·
**§6** Extern/Forschung · **§7** Öffentliche Seiten.

- **A** — `add_header`-Vererbungsfalle §2 · Alltagswelle (Eigenhand) §5 · Anker · Sample · Schritt §4 · Abdeckungsmatrix §4 · abgeschnittener Anstrich §4 · Absetzen §1 · Absprung (Lotse) §4 · Arm-Datei (humanbench) §4 · Abstandsprofil (Werkbank) §5 · Abzugs-Linse §5 · Abzugsstelle §5 · Abzugs-Token §5 · Aggregat §2 · AIoU §6 · Allograph §1 · Analysis-by-Synthesis §2 · Änderungsprotokoll der Applies (→ Laufform-Stand) §5 · Anker §2 · Anker im leeren Papier §4 · Anheftung (Eigenhand) §5 · Anstrich/Auslauf §1 · Apex-Übergabe (`apex_handover`) §2 · Apply-Guard (Eigner-Regel) §2 · Arbeitslinie (→ Laufform-Stand) §5 · Arbeitsliste §5 · Auftragskorb §5 · Auftragskorb-Protokoll §5 · Ausbau-Quote (→ Bestandsbericht) §5 · Ausgangsschrift §1 · Auslieferung (→ Auslieferungs-Zeiger) §5 · Auslieferungs-Nummer (→ Auslieferungs-Zeiger) §5 · Auslieferungs-Zeiger (geplant) §5 · Ausreißer §4 · Austritts-Trim (`exit_trim`) §2 · authored-Span (→ Span-Herkunft) §5
- **B** — Bahn §5 · Bahn-Archivkette §5 · Bahn-Arm (humanbench) §4 · Bahn-Deckung (geplant) §5 · Bahn-Marke §5 · Bahn-Unstetigkeit (vorregistriert) §4 · Band-Basis (→ Varianten-Band) §5 · Band-Regel (→ Varianten-Band) §5 · Bandzugfeder §1 · Bbox §2 · Befahren-Regel (→ Nachmessung) §5 · Beleg (Eigenhand) §5 · Belegleiste (geplant) §5 · bench_loss §4 · Bereich daneben §4 · Berührung (Struktur-Zähler) §4 · Beschriftungszonen (→ Eingabestufen) §5 · Bestandsbericht §5 · Bestätigung A/B (→ Referenzsatz) §4 · Bewertungsdurchgang §4 · Bézier-Handle-Floor §3 · Biasing §6 · Bibliothekseinheit §2 · bindend §5 · Binnenflächen-Bedingung §3 · blinde Wiederholung §4 · Body-Grenze (`body_limit`) §2 · Bogen (Eigenhand) §5 · Bogen-Kappe §4 · bogengleich §3 · Boot-Smoke §5 · Bot-Site (`bot_fetch`, abgelöst) §2 · Bowl-Exit-Tuck §2 · Buchstabengrenzen einer Bahn §5
- **C** — CER §6 · Chamfer-Distanz §4 · Changelog-Fragment §5 · Chart §2 · Chart-Saat §4 · Chor (geplant) §4 · Chronik (tracebench) §4 · Cloudflare-Urteil §2 · Cusp-Connector §3
- **D** — dconn §4 · Deckung §3 · Deckungslücke §3 · Doppel-X-Duplikat §4 · Doppelstrich-Evidenz (→ Strang-Dekodierung) §3 · Drei Rollen (Tafel · Platte · Eigenhand) §2 · Duell-Ansicht §4 · Duell-Namen §4 · degenerierte Solves §3 · Degeneriewächter §3 · d_end (verworfen) §4 · Deploy-Warteschlange (`wait-turn`) §2 · Dice §4 · Dissektion §2 · doff §4 · dspan §4 · DTW §6 · dtw_xh §4 · Duktus §1 · Duktus-Prior §1 · Durchstoß-Kriterium §4
- **E** — Ebenen-Token §5 · Echtheitsfrage §4 · Ecke statt Bogen (→ Strang-Dekodierung) §3 · EDT §3 · Eigenhand-Buchführung §5 · Eigenhand-Erfassung §5 · Eigner-Regel (→ Apply-Guard) §2 · Eingabestufen (Streifen-Folger) §5 · Einrichtungs-Wizard §5 · Endblende (Laufform) §2 · Engagierter Besuch §2 · Entdrillung §4 · Entwurfsnetz des Wizards §5 · Ernte §2 · Ernte-Fixpunkt §4 · Erstbeleg-Quote (→ Bestandsbericht) §5 · extrapoliertes Landmark-Ziel §3
- **F** — Fassung (Eigenhand) §5 · Fleckenmaske §5 · Feder-Entfaltung §3 · Formglätte §3 · Federprobe §7 · Federtypen §1 · Federwinkel §1 · Fehler-Taxonomie §4 · Fehlerschicht (`apiErrorText`) §5 · Feinschliff §4 · Fenster-Versatz §4 · FID §6 · Fokusring (`focusRing`) §5 · Fixture-Wurzel §4 · Folger-Schalter der Ernte (`--follower`) §4 · Form-Abstand (Laufform) §2 · Frame-Gate (`frame_stale`) §4 · Freigabe-Maschine (geplant) §5 · Fremdtinte §3 · Frozen-Reference-Regel §4 · Fuge §1 · Fußwende §2 · Fußzeilen-Lift (`useFooterLift`) §5
- **G** — Gate-Status (geplant) §5 · Gauß-Verschiebung §3 · G1-/G2-Stetigkeit §6 · gefüllte Ringe §4 · gemessene Kopplungshöhe §3 · Geteilter Link §2 · gen_chamfer §4 · grid_step_crop_px §4 · Gewackel §4 · Girlande §2 · Glätte-Sensor §2 · Gleichzug §1 · Gleichzug-Audit §4 · glyph_key §2 · Gradientenzerlegung §4 · Grauwert-Stopp (→ Strang-Dekodierung) §3 · Grundstrich/Haarstrich §1 · Grundtafel §7 · Grundwortschatz (Eigenhand) §5 · gut (`G`) §4 · Gute-Fortsetzung §4
- **H** — H0–H5 §5 · Haken-Spitze (→ Strang-Dekodierung) §3 · Hand §2 · Hand-Stil-Kopplung §5 · Hand-Überschuss §4 · HTG §6 · HTR §6 · Huber-Kappung §3 · humanbench §4 · HWD §6
- **I** — IndexNow §2 · Ink gap §3 · Instance §2 · Isochronie §6 · Iterationsdeckel §3
- **J** — Junction-Pinch §4 · Junction-Verschiebung §3
- **K** — k0-Protokoll §4 · Karten-Abdrift §4 · Karten-Soll-Vollständigkeit §4 · Kettenfit §3 · Kill-Kriterium §3 · klassenbewusste Korrespondenz §3 · Klassenregel §2 · Knick §4 · Knick am Rand §4 · komplett daneben §4 · Komposition §2 · Komposition voller Länge §2 · Konnektor §2 · Kopf-Gate (Laufform) §2 · Kopplungshöhe §1 · Kopplungs-Stub §3 · Korb-Notiz §5 · Korrespondenz-Kappe §3 · Kreuzungs-Landmarke §3 · Kreuzungsflucht §4 · Kompromisswinkel §2 · Kringel-Exit §2 · Kringel-Landmarke §4 · Kurzglossar §5 · Kurzsehne (→ Bahn-Unstetigkeit) §4 · Kurztasten-Schalter §5
- **L** — Labs §4 · Landmarken-Auftrag §5 · Landmarken-Erkennung §5 · Landmarken-Linse §5 · Landmarken-Term §3 · Laufform §2 · Laufform-Lücke §2 · Laufform-Stand (geplant) §5 · Laufform-Topologie-Wächter §3 · Lineal-Soll-Budget §4 · Lotse (Arbeitstitel) §4 · laufform_dev_xh §4 · L-BFGS-B §6 · LDTW §6 · lebend §5 · Lese-Budget §5 · like-for-like Gate §3 · Lesart §1 · Lesart prüfen §7 · Lesart-Schlüsselversion §1 · Lese-Quiz §7 · Lesefalle §1 · Lesetafel §7 · Ligatur §1 · Lineatur §1 · loss §4
- **M** — M1–M4 (Kettenfit-Kennzahlen) §3 · M0–M7 (MVP-Meilensteine) §5 · M4-Fit §3 · MAD §4 · Marke §4 · Marken-Claim-Trennung §3 · Marken-endständige Assembly §4 · matched arc §3 · Maschinenlese-Zeile §2 · MDN §6 · meas §4 · Messboden §4 · Messjournal §5 · Mindestbelegung (Eigenhand) §5 · Mittellinien-Öffnungsweite (`D0`) §4
- **N** — Nachbarbindung §4 · Nachfahr-Liste §5 · Nachfahr-Stand §5 · Nachmessung (`pfad --messen`) §5 · Naht §3 · Naht-Anteil §3 · Nahtverhandlung (`seam_negotiation`) §2 · Naht-Winkel (`seam_deg`) §4 · Natürlichkeitsmetrik §4 · Negative Kurz-Speicherung (→ Statistik-Cache) §2 · Nib-gekoppelte Clearance §2 · Nicht-Hover-Regel §5 · Normalen-Fit (→ Strang-Dekodierung) §3 · Nullprobe §4
- **O** — Offen (Streifen-Kasten) §5 · Offenbacher §1 · Öffnungsweite (→ Mittellinien-Öffnungsweite) §4 · ohne Ort (Abzugs-Linse) §5 · Open-Core-Moat §2 · Origin-Geheimnis §2 · Ortsmarker §4 · Ortsprüfung §4 · Override §2
- **P** — Paar-Aggregat §2 · Paar-Editor §5 · paariger Blindvergleich §4 · pair_loss §4 · Papier-Strecke §4 · Papier-Umkehr §4 · Passmarken §5 · Pfad-Form (`/write/word/{text}`) §2 · Pfeilhöhe (Sagitta) §3 · Plateau-Anker §4 · Platte (→ Drei Rollen) §2 · Plattenmaßstab (→ Eingabestufen) §5 · Platten-Wächter §5 · Platzierungsschranke §3 · Postkarte (Federprobe) §7 · Prerender-Pfad (Crawler) §2 · Prior-Landerichtung §2 · Priming §6 · Produktions-Init (`connector_init`) §4 · Provenance §2 · Provenienz-Stempel §4 · Prüfstein §4
- **Q** — Quelle §2 · Query-String-Verlust (`no_query_string`) §2
- **R** — R1–R5 §5 · R-gate (→ Eingabestufen) §5 · R-split (→ Eingabestufen) §5 · Radierer §5 · Rastersuchlauf §3 · Ratsche (Ratschen-Budget) §3 · Re-Baseline §4 · Rechteck-Reparatur §5 · Referenzsatz (nachgefahren) §4 · Referenzwörter (Eigenhand) §5 · Registrierung §2 · Regel-Fix vor Override §5 · Render-Kontext §2 · Report-Only-Woche §2 · Report-Spalte §4 · reproduced §5 · Reservierungs-Veto §4 (→ Lineal-Soll-Budget) · Residualprofil §4 · Rückfahrt statt Absetzen (→ Strang-Dekodierung) §3 · resolution §5 · Restart-Klasse (`CAP_RESTART_BASES`) §2 · Retrace §1 · Retrace-Guard §3 · Retrace-Segment §4 · Rettungsweg §5 · Rohzahlen-Chip §5 · Rollen-Spalte (geplant) §5 · Rollen-Token §5 · Route G §4 · Roving-Liste §5 · Rückgabe an Autor §5 · Rückhaltemenge §4 · Rückhaltemenge (Eigenhand) §5
- **S** — Saat-Abstand §3 · Saat-Form §3 · Saat-Korrespondenz §3 · Saat-Rampe (→ Saat-Form) §3 · Saat-Registrierung, Streifen (→ Eingabestufen) §5 · Saat-Rest (→ Saat-Abstand) §3 · Saat-Überschuss (→ Saat-Abstand) §3 · Saat-Versatz (→ Saat-Abstand) §3 · Same-Hand-Disziplin §4 · Säulenabgang (`stem_depart`) §2 · Schienen-Auslauf §3 · Schlange (Folger) §3 · Schräglage §1 · Schreib-Karte §2 · Schreibtafel §7 · Schriftgrößen-Leiter §7 · Schriftkunde (Seite) §7 · Schleifenbereich §2 · Schleifen-Registrierung §2 · Schleifen-Schluss (→ Zwei-Züge-Modell) §4 · Schleifen-Sehne §4 · Strichart-Regel §5 · Strichtrennung (`stroke_separation`, → Zwei-Züge-Modell) §4 · Schnittband §5 · Schnittmarken §5 · Schwellzug §1 · Scope-Leiste §5 · Score §4 · Segment-Attribution §4 · Sehnen-Schwelle §3 · Sektion §2 · Selbstsprung (→ Strang-Dekodierung) §3 · Shaping §2 · Sichtbarkeitsschwelle §4 · Sieb-Disziplin (→ Siebung) §5 · Siebung §5 · Sigma-Lognormal §6 · Skelett §3 · Skip-Eintrag §5 · Slant-Spalte §4 · Slot §2 · Span-Herkunft §5 · Span-Zuordner §5 · Specimen §2 · Spike-Verhältnis §4 · Spitzfeder §1 · Spitzen-Lesung (→ Strang-Dekodierung) §3 · Spitzenregel §3 · Spline-Basis-Median §2 · Sprung-Beweis §2 · Sprung-Gate (Laufform) §2 · `stage` (work_items) §5 · Stamm-Rückpass §2 · Stand (Laufform, → Laufform-Stand) §5 · Stand-Block §5 · Statistik-Cache §2 · Statistik-Seite §7 · Status-Vokabular §5 · Stehendes Setup §5 · Streifen (Eigenhand) §5 · Streifen-Editor §5 · Streifenkartei §5 · Streifenplan §5 · Stiftmarke §5 · Streifen-Befund §5 · Streifen-Pfad §5 · St-Ligatur §1 · Strang §3 · Strang-Dekodierung §3 · Strichenden im Duktus-Fit (→ gemessene Kopplungshöhe) §3 · Stub §3 · Stummel-Filter (→ Strang-Dekodierung) §3 · Stufe-3-Tor (→ Eingabestufen) §5 · Stufen-Doktrin §5 · Style §2 · Subjekt-Stepper §5 · Sütterlin §1
- **T** — t-Brücke §3 · Tafel §2 · Tagesstreifen §7 · tail_adapt/head_adapt §3 · tail_stub_delta §3 · Template §2 · Tikhonov-Regularisierung §3 · Tintenabstand §4 · Tintenboden §7 · Tinten-Brücke (→ Strang-Dekodierung) §3 · Tinten-Evidenz-Maske §3 · Tintenfolger §3 · Tintenpfad (→ Strang-Dekodierung · Duell-Namen) §3 · Tintentreue §5 · Tintentreue-Kalibrierung §5 · Tintentreue-Verteilung (→ Tintentreue) §5 · Tinten-Klammer §3 · Tintenlücke §3 · Tinten-Soll §3 · Tinten-Zuweisung per Strecke §3 · Topologie-Reparatur §3 · Topologie-Verlust (Kringel) §4 · Topologie-Wächter §3 · tracebench §4 · Trainingsmenge (nachgefahrene Bahnen) §5 · Trainingssatz (Eigenhand) §5 · Trajektorien-Recovery §6 · Trefferfläche (`hitArea`) §5 · Triage-Pflicht §5 · Typo-Boden §5
- **U** — Umbruch der Federprobe §7 · Unantastbare Lineatur §7 · Unstetigkeits-Preis §3 · Unstetigkeits-Sensor §4 · Unteransicht (Eigenhand) §5 · Unvollständige Wortprobe §5
- **Ü** — Übergabekarte §5 · Übergang §2 · Übergangs-Generator §2 · Übergangsraum §5 · Überlappungsterm §3 · Übungsblatt §7 · understanding §5
- **V** — Variante §2 · Varianten-Band (geplant) §5 · Verbinder-Mitschnitt §4 · Vergleichsstreifen (geplant) §5 · Vereinfachungs-Gate §5 · Verfahrensseite §4 · verfehlte Ecke §4 · Vier Augen (geplant) §4 · Vereinigungsfenster §3 · Verlässlichkeitsschranke §4 · Verschmelzungs-Anzeiger §4 · Verworfen §5 · Vorkommensschranke §2 · Vorlage §2 · Vorregistrierung §4 · Vorschlag (Streifen-Befund) §5 · Vorschub-Kalibrierung §2 · Vorschrift §1
- **W** — W1–W6 §5 · Wachstumsschleife (Eigenhand) (geplant) §5 · Wächter-Ausgang §4 · Wackler §4 · Warp §3 · Wellen-Basis §3 · Werkbank §5 · wordbench/glyphbench/pairlab/chainbench §4 · work_items §5 · Wort-Ausschnitt (Eigenhand) §5 · Wortkasten (Admin-Redesign) §5 · Wort-Editor §5 · Wortrunde (humanbench) §4 · Wort-Tintenlücke §2 · Wort-Trace §2 · Wortvorrat §5 · Wurzel-Digest (`root_digest`) §4
- **X** — x-Höhe (`xh`) §1
- **Z** — Zeichenbreiten-Mittel (`AVG_ADVANCE_UNITS`) §7 · Zeilen-Gate (Laufform) §2 · Zeilenmarke §7 · Zelle einsetzen §5 · Ziehung (→ Rückhaltemenge (Eigenhand)) §5 · zirkuläres Kriterium §4 · zonale Rückweisung (`zonal`) §3 · „Zug um Zug“ §7 · Zwei Stillen (Leerzustands-Regel) §5 · Zwei-Drittel-Gesetz §6 · Zwei-Züge-Modell §4 · Zögling (geplant) §4

---

## §1 Schrift und Paläografie

**Duktus** *(ductus)* — die Art, wie ein Buchstabe *geschrieben* wird:
Reihenfolge der Striche, Richtung, wo die Feder abgesetzt wird. Nicht die
fertige Form auf dem Papier, sondern der Weg dorthin. Zwei Buchstaben
können identisch aussehen und einen völlig verschiedenen Duktus haben.
*Technisch:* deutsche Fließtext-Schreibung mit k (Duden), Code-Identifier
bleibt `ductus` → sprachregelung.md §2 · allgemein.md §3

**Duktus-Prior** — die zentrale Idee des Projekts: Weil aus einem Foto
nicht ablesbar ist, welcher Ast einer Kreuzung zu welchem Strich gehört
und was zuerst geschrieben wurde, gibt man dieses Wissen *vorher* vor —
als von Hand autorisierten Duktus je Buchstabe. „Prior“ ist der
statistische Begriff für Vorwissen, das man in eine Schätzung einbringt.
→ architektur.md §2

**Allograph** — zwei verschiedene Schreibformen desselben Buchstabens, die
beide korrekt sind, aber an verschiedenen Stellen stehen. Prominentestes
Beispiel: das lange ſ (im Wortinneren) und das runde s (am Wortende) sind
*verschiedene* Buchstabenformen mit verschiedenem Duktus, nicht dasselbe s
mit anderem Anschluss. Im Repo sind Allographe daher getrennte Glyphen
(`longs` vs. `s`), nicht Varianten. → architektur.md §3 ·
orthographie-regeln.md §1

**Lesart** — ein echtes Wort, das ein gelesenes Wort in der deutschen
Schreibschrift ebenso gut sein könnte: gleiche Länge, jeder abweichende
Buchstabe ein dokumentierter Verwechsler (Lesefalle) des gelesenen. Die
Lesart-Seite (`/lesen/vergleichen`) bietet sie zur Vermutung des Lesers
an, gereiht nach der Summe der Verwechsler-Abstände (ein dokumentiertes
Paar = 1), Bankwörter vor Wörterbuch. Kein Buchstabentausch ohne Wort
dahinter (Autor, 2026-08-30). Im Repo: `core/lesarten` (Schlüssel
`lesart_key` = jeder Buchstabe durch seine Verwechsler-Klasse ersetzt,
`rank_readings`), Tabelle `lesart_forms`, `GET /lesarten?text=`.

**Lesart-Schlüsselversion** *(key version)* — die Versionsnummer der
Verwechsler-Tabelle, mit der die Wörter in `lesart_forms` einsortiert
wurden. Ein Wort ist nur unter dem Schlüssel auffindbar, unter dem es
gespeichert wurde: Kommt ein Paar hinzu (zuletzt `g`/`p`, 2026-09-04),
liegen alle davon betroffenen Wörter der lebenden Generation im falschen
Eimer, bis das Wörterbuch neu geladen ist. Die Version erzwingt genau
das — sie geht in den Inhalts-Hash des Builds ein, den der Server gegen
den lebenden vergleicht, also ist derselbe Wortbestand unter geänderter
Tabelle ein *neuer* Build und wird nicht mehr als „schon live" (409)
abgewiesen. *Technisch:* `core/lesarten::LESART_KEY_VERSION` mit
`key_signature()` (Version + Tabelle, geht in den sha256 von
`tools.lesarten.sync`) und `key_marker()` (steht als eigenes Wort im
Quell-Label des Builds; `is_current_fold()` vergleicht es mit dem
eigenen, und die API meldet eine ältere Generation als `stale` in
`GET /lesarten/dictionary`). → Lesefalle §1 · orthographie-regeln.md §3

**Lesefalle** — ein Buchstabenpaar, das sich in der deutschen
Schreibschrift so ähnelt, dass Leseanfänger es regelmäßig vertauschen,
und das ein benennbares Merkmal trennt — meist ein einziges: n und u
nur der u-Bogen, e und n die Enge der Züge, i und j die Unterlänge,
g und p die geschlossene Schleife gegen den geraden Abstrich; bei
ſ und f sind es zwei: oben die Schleife des f gegen die Spitze des ſ,
dann der Querstrich, den nur das f hat;
dazu die Positionsregel des runden s (Silben-/Wortende) und die
Versalien-Cluster L/K/R, N/M, B/V, für die der Katalog kein einzelnes
Merkmal nennt. Im Repo: der Katalog `app/src/sections/quiz/lesefallen.ts`
(Sätze in `locales/de/quiz.ts`, `play.rules`), aus dem das Lese-Quiz nach
einem Fehlgriff die Regel zeigt — gezeigte Form gegen geratenen
Buchstaben, richtungsbewusst, und für Paare ohne dokumentiertes Merkmal
bewusst keine Erklärung. Die Schriftkunde-Seite führt dieselben Fallen
unter „Buchstaben-Besonderheiten“. → orthographie-regeln.md §1/§3 ·
vision.md Ziel 4

**Ligatur** — eine auf der Lehrtafel *als eigene Einheit gelehrte*
Buchstabenverbindung. Der geschlossene Satz im Projekt: `ch` · `ck` · `tz`
· `ſt` · `St` · `qu` · `ß`. Sie werden als eigene Glyphen mit eigenem Duktus
gespeichert („enumerieren, nicht generieren“) — im Gegensatz zu beliebigen
Buchstabenpaaren, deren Verbindung erzeugt wird. Fehlt der Canonical eines
Clusters, zerfällt der Slot beim Shaping in seine Einzelbuchstaben
(Rückfall, `ch` · `ck` · `tz` · `ſt` · `St` · `qu`); `ß` bleibt davon
ausgenommen und ATOMAR — sein ſs/ſz-Zerfall ist selbst eine
Allographen-Frage, und ein naiver Split schriebe mitten im Wort ſſ.
→ architektur.md §4 · write-api.md „Pipeline“ · „St-Ligatur“

**St-Ligatur** — das eine GROSS-Cluster des geschlossenen Ligatur-Satzes
(Korb #9, 2026-08-30): die 1922er Sütterlin-Vorlage schreibt das große S
ohne Absetzen in das kleine t weiter, während andere Groß-Paare (`Sc` …)
das S absetzen und an der Grundlinie neu ansetzen. Glyph-Key `St`; erkannt
wird exakt großes S vor kleinem t (`STEIN`/`sT` zerfallen nie, eine Fuge
dazwischen blockiert das Cluster). Bis der Autor die Tafel-Form im Wizard
nachgefahren hat, greift der Ligatur-Zerfall: der Slot schreibt sich als
S + t mit generiertem Übergang, exakt wie vor der Aufnahme in den Satz.
`core/shaping.py` (`_LIGATURES`) · TS-Zwilling `app/src/domain/glyphs.ts`
(`COMB`). → „Ligatur“ · architektur.md §4

**Fuge** *(morpheme boundary)* — die Nahtstelle in einem zusammengesetzten
Wort (Donners·tag, Aus·flug). Sie ist orthographisch relevant, weil dort
das runde s steht, obwohl es mitten im Wort sitzt. Da die volle Regel noch
nicht implementiert ist, gibt es einen manuellen Marker: ein `|` im
Eingabetext erzwingt das Schluss-s und verhindert, dass eine Ligatur über
die Fuge greift (`Donners|tag`).
*Technisch:* `core/shaping.py::FUGE`, Zwilling `app/src/domain/shaping.ts`
→ orthographie-regeln.md §1.2

**Lineatur** — das Liniensystem im Schulheft. Vier Linien mit deutschen
Namen, die im Repo (Code-Kommentare, UI, Docs) durchgängig gelten:
**Oberlinie · Mittellinie · Grundlinie · Unterlinie**; die drei Räume
dazwischen heißen **Oberlänge · Mittellänge · Unterlänge**. Das
Verhältnis der drei Zonen ist ein Schriftmerkmal (Sütterlin 1:1:1,
Offenbacher 2:3:2, Kurrent 2:1:2). → allgemein.md §1

**Vorschrift** — auf einem Übungsblatt die vorgeschriebene Musterzeile, die
der Lernende in den Leerzeilen darunter nachschreibt. Auf der Seite: der
Übungstext des Übungsblatts (`/schreiben/uebungsblatt`), zeilenweise in der
nachgeschriebenen Vorlage gesetzt — komponiert wie in der Federprobe
(`GET /write/word`), auf die Zeilen der gewählten Lineatur gelegt
(Mittelband = x-Höhe), darunter auf Wunsch eine graue Kopie zum Nachspuren
und Leerzeilen zum Nachschreiben; was nicht auf das Blatt passt, wird
benannt statt gezeichnet. *Technisch:*
`app/src/lib/uebungstext.ts` (`placeText`), Browser-Hälfte
`sections/worksheet/useWorksheetText.ts`.

**x-Höhe (`xh`)** — die Höhe der Mittellänge, also eines Buchstabens ohne
Ober- und Unterlänge (klassisch: die Höhe des x). Sie ist die
**Maßeinheit des ganzen Projekts**: Anker, Abstände, Toleranzen und fast
alle Kennzahlen stehen in x-Höhen, nicht in Pixeln — nur so sind
verschieden große Scans vergleichbar. „0,19 xh“ heißt: 19 % der
Mittellängenhöhe.

**Schräglage** *(slant)* — wie schräg die Schrift steht. **Messkonvention
im ganzen Repo: Winkel des Abstrichs zur Grundlinie, 90° = senkrecht.**
Sütterlin steht senkrecht (90°), Kurrent um 1900 bei 60–70°, die
Loth-Tafel von 1866 gemessen bei ~50°. Feld `slant_deg`. → allgemein.md §2

**Schwellzug** *(pressure-driven stroke-width modulation)* — das An- und
Abschwellen der Strichbreite bei der elastischen **Spitzfeder**: Druck
spreizt die Federzinken, der Abstrich wird dick, der Aufstrich bleibt
haarfein. Charakteristisch für Kurrent.

**Gleichzug** — das Gegenteil: gleichbleibende Strichstärke ohne
Druckwechsel, geschrieben mit einer Redis-/Gleichzugfeder.
Charakteristisch für Sütterlin — Ludwig Sütterlin wählte sie bewusst,
damit Kinder nicht auch noch Druck dosieren müssen.

**Grundstrich · Haarstrich** — Grundstrich (= Abstrich, abwärts) ist der
breite Hauptstrich, Haarstrich (= Aufstrich, aufwärts) die feine Linie.
Bei der Spitzfeder ist das ein Druck-, bei der Bandzugfeder ein
Richtungsunterschied. → allgemein.md §3

**Absetzen** *(pen lift)* — die Feder vom Papier abheben. Ein Buchstabe
kann aus mehreren Zügen bestehen (das u hat zwei Abstriche mit einem
Absetzen dazwischen); die Engine darf über ein Absetzen **nie** eine Linie
ziehen.
*Technisch:* flacher `raw_path` mit `pen_up`-Markern + `stroke_starts` in
`trace_meta`; Kanonisierung, Diagnose und Fit behandeln jeden Zug einzeln.

**Anstrich · Auslauf** — der kleine Zustrich, mit dem ein Buchstabe
*beginnt* (Anstrich), und der Ausläufer, mit dem er *endet* (Auslauf). Im
verbundenen Wort werden sie nicht gespeichert, sondern vom Composer aus
dem Slot-Kontext gesetzt — am Wortanfang bleibt der Anstrich stehen, in
der Wortmitte geht er im erzeugten Übergang auf. → architektur.md §3/§4

**Retrace** *(Rückzug)* — die Feder fährt auf derselben Linie zurück, die
sie gerade gezogen hat (typisch beim langen ſ, beim t, beim f). Für die
Bildanalyse ein Problemfall: zwei Striche liegen als eine Tintenspur
übereinander. → qualitaetsmetrik.md §5

**Kopplungshöhe** *(coupling)* — auf welcher Höhe ein Buchstabe an seinen
Nachbarn andockt: unten an der Grundlinie oder oben im Mittelband. Eine
Eigenschaft des Buchstabens, aber sie steht in der **Klassenregel**, nicht im
Template: `core/compose.py::HIGH_COUPLE_BASES` koppelt Rundkörper
(e/a/o/c/d/g/q) oben am Scheitel, Arkadenbuchstaben (n/m/i/u) unten über die
Grundlinien-Girlande. Das früher pro Glyph autorierte Feld
`entry/exit.coupling` wurde von nichts gelesen und ist entfernt.
→ architektur.md §3

**Federtypen** — **Spitzfeder** (elastisch, Breite kommt aus dem Druck →
Schwellzug, Kurrent) · **Bandzugfeder / Breitkantfeder** (breite,
schräg gehaltene Schneide, Breite kommt aus der *Richtung*, Offenbacher) ·
**Redisfeder / Gleichzugfeder** (runder Schreibkopf, Breite konstant,
Sütterlin). Im Code entscheidet der `width_resolver` des Stils, welches
Modell beim Rendern gilt. → federmodelle.md §1

**Federwinkel** *(nib angle, `alpha`)* — der Winkel, in dem die Schneide
einer Bandzugfeder zur Schreiblinie steht. Bei der Offenbacher lehrt Koch
konstante 15° — daraus folgt das ganze Breitengesetz der Schrift.
*Technisch:* `w(φ) = W·|sin(φ−α)| + t·|cos(φ−α)|` in
`core/widths.py::BroadNib`; `alpha` ist die gelehrte Konstante und wird
nie pro Quelle gefittet. → federmodelle.md §2

**Ausgangsschrift** — die an der Schule gelehrte Norm-Schreibschrift. Das
Projekt kennt drei: **Kurrent** (bis ~1900 gebräuchlich, schräg,
Spitzfeder) · **Sütterlin** (1911, senkrecht, Gleichzug, 1:1:1) ·
**Offenbacher** (Rudolf Koch 1927, Bandzugfeder, 2:3:2). Achtung
Begriffsfalle: „Sütterlin“ wird umgangssprachlich für *jede* alte deutsche
Schreibschrift benutzt. → schriftkunde/allgemein.md §5

---

## §2 Architektur und Datenmodell

**Analysis-by-Synthesis** — die Grundmethode: Statt aus dem Bild eine Form
*herauszulesen*, wird eine bekannte Form so lange an das Bild *angepasst*,
bis sie passt. Das Bild liefert Geometrie und Strichbreite, das
Duktus-Modell liefert Strichreihenfolge und Kreuzungsauflösung.
→ architektur.md §2

**Bibliothekseinheit** — der Schlüssel, unter dem eine kanonische Form
liegt: **`(style, glyph, variant)`**. Also: welche Schriftfamilie, welche
Glyphe, welche gelehrte Formvariante. Die Wortposition gehört seit dem
Positions-Rückbau (Redesign R2, Migration `0017`) **nicht** dazu — sie ist
Render-Kontext, keine eigene Zeile. → architektur.md §3

**Style** *(Grundvorlage / Schriftfamilie)* — Kurrent · Sütterlin ·
Offenbacher. Trägt die Voreinstellungen der Schrift: `width_resolver`,
`default_slant_deg`, `default_style_ratio`. Tabelle `styles`.

**Hand** — **ein Schreiber**. Die zentrale Trennlinie der Statistik: über
Hände wird **nie** gemittelt. Eine gerenderte Schrift hängt immer an genau
einer Hand; fremde Hände sind Vergleichsmaterial, nie Vorbild. Tabelle
`hands`, Referenzhand des Projekts: `suetterlin-1922-norm`.
→ handmodell-stufenplan.md §2/§5

**Quelle** *(source)* / **Vorlage** — die Herkunft der Bytes: eine
Lehrtafel (`kind: chart`) oder ein Manuskript. Im Admin heißt sie
„Vorlage“, und **alles im Admin gehört zu genau einer gewählten Vorlage**
— deshalb ist die Vorlagen-Auswahl der Eingangsschritt. Tabelle `sources`.

**Tafel · Chart · Chart-Zelle** — die gedruckte Buchstabentafel eines
Lehrbuchs (Loth 1866, Sütterlin-Leitfaden 1922, Koch 1928, Petzendorfer
1889) und die einzelne Zelle darin, aus der ein Buchstabe geschnitten
wird. „Chart-Zeile“/„Tafel-Form“ = die aus der Zelle autorisierte
Grundform (Variante 0), im Gegensatz zur gemessenen Laufform. Welche
Aufgabe eine Tafel gegenüber Platte und Eigenhand hat, steht unter
**Drei Rollen**.

**Drei Rollen (Tafel · Platte · Eigenhand)** — die Aufgabenteilung der
drei Sorten Schriftmaterial, mit denen das Projekt arbeitet
(Autor-Entscheid 2026-09-07). Die **Tafel** (gemeinfreie Lehrtafel: Loth
1866, Petzendorfer 1889, Sütterlin-Ausgangsschrift 1922, Koch 1928) ist
das Historische — sie liefert die Geometrie der kanonischen Templates
und die Belege der Schriftkunde. Die **Platte** ist der gedruckte Bogen
mit ganzen, geschriebenen WÖRTERN derselben Vorlage (Sütterlin 1922,
Abb. 19/20): Ground Truth fürs Nachfahren und der eingefrorene
Referenzsatz, gegen den optimiert wird — Maßstab, nicht Auslieferung.
Die **Eigenhand** ist die mit echter Feder geschriebene Hand des Autors;
sie wird die **ausgelieferte Schreibhand** der öffentlichen Seiten (Hero,
Federprobe, Übungsblatt; beim Lese-Quiz ist die didaktische Unterfrage
offen), sobald ihr Bestand Alphabet und Übergänge deckt — weil sie
hochauflösend, mit erfasstem Setup und **beliebig nachlieferbar** ist und
vollständig dem Autor gehört. Ob später noch historische Alltagsschriften
als vierte Sorte dazukommen, ist ausdrücklich offen.
*Technisch:* die Rollen sind keine Schema-Größe — Tafel und Platte sind
zwei Abbildungen DERSELBEN Quelle (`data/sources/suetterlin-1922/`, die
Wortvermessung als Sidecar `words.json`), die Eigenhand wird eine eigene
`hands`-Zeile (Stufe H5).
→ concepts/vision.md § „Drei Rollen: Tafel · Platte · Eigenhand“ ·
proposals/eigenhand-erfassung.md §2

**Bbox** — die Zuschnitt-Konfiguration einer Chart-Zelle: Rechteck,
Radierer-Striche, gemalte Tinte, Lineatur-Kalibrierung, eingesetzte
Spender-Zellen (`patches`), Anzahl der Anker, `locked`. Tabelle `bboxes`.
*Technisch:* `core/chart.py` ist das Lade- und Zuschnitt-Modul —
`crop_with_mask` komponiert den freihändigen Radierer (`mask_strokes`),
die eingesetzten Spender-Zellen (`patches`) und den manuellen
Tinte-Pinsel (`ink_strokes`) in den Ausschnitt.

**Template** — die kanonische Form einer Glyphe: **Anker** (die Stützpunkte
der Mittellinie), `half_widths` (das gemessene Breitenprofil),
`raw_path` (der von Hand gezeichnete Stylus-Pfad), `entry`/`exit`/`advance`.
Tabelle `templates`.

**Anker** *(anchors)* — die Stützpunkte, aus denen die Mittellinie eines
Buchstabens besteht (Voreinstellung ~120 pro Glyphe). Fast alle Messungen
des Projekts sind „pro Anker“ — Median pro Anker, MAD pro Anker,
Auslenkung pro Anker.

**Variante** *(variant)* — eine zweite, **von der Norm ebenfalls
sanktionierte** Form desselben Buchstabens (auf Lehrtafeln als „A = A“
notiert). Kein Fehler und keine Abweichung, sondern eine eigene
Template-Zeile. Reserviert: **Variante 100 = Laufform**.

**Laufform** — die aus echten Wortvorkommen *gemessene* Form eines
Buchstabens, wie er im fließenden Wort wirklich aussieht (breiter,
geneigter, verformter als die isolierte Tafelform). Sie liegt als
Template-Variante 100 und wird nur in fließenden Läufen benutzt.
*Technisch:* `LAUFFORM_VARIANT = 100` (`core/database/models.py`),
Composer-Zugriff über `laufform_by_key`; entsteht als **Ableitung** aus
den Aggregaten via `POST /hands/{id}/aggregates/apply-laufform`.
→ handmodell-stufenplan.md H1

**Laufform-Lücke** — der Zustand eines Glyphen OHNE gespeicherte
Laufform-Variante: die Komposition setzt die rohe Chart-Form ein, und
die Schicht, die per Architektur die Hand-Breite trägt, schweigt.
Stand `aug19`: 15 der 34 Fixture-Glyphen der Sütterlin-1922-Root
(alle Versalien, dazu ae · b · f · k · s · ue · v) — der `aug19`
diagnostizierte Haupt-Anteil der „Karten-Form-Decke" der Lotse-Route
(G-Kopf, W-Apexe, k-Kringel liegen alle in der Lücke). *Technisch:*
Glyph ohne `variant=100`-Zeile; Lücken-Schluss-Arm LF1 →
messjournal.md §14 („Laufform LF1")

**Endblende (Laufform)** — die Chart-Rückblendung an den FREIEN
STRICHENDEN einer Laufform-Zeile: über ein Bogen-Fenster W vom
Strichende blendet die Zeile zur Chart-Geometrie zurück, starr am
Fensterrand angehängt (eine rein verschobene Laufform bleibt
Fixpunkt). Zwei Modi: `full` (LF5, der ganze Rest) und `transverse`
(LF6, nur der Quer-Anteil zur Chart-Endrichtung — der Längs-Anteil ist
die Ausdehnung der Hand). Anlass: die gefitteten Endanker driften zur
Nachbar-Tinte (t-Anker 0 zum Kringel, K-Endanker auf den Anstrich des
u), und die Grammatik liest ihre Tangenten genau dort. **Beide Modi
am Wort-Lineal verworfen (`aug29`):** bei gut belegten Buchstaben sind
die Laufform-Enden die Hand, nicht Drift. *Technisch:*
`core/laufform.py::blend_stroke_ends`, Knopf `LAUFFORM_END_WINDOW`
(0 = aus), Stempel `trace_meta.laufform.end_window`/`end_mode`;
Kandidaten-Karten: `tools/laufform/endblend.py` → messjournal.md
§14 („Laufform LF5"/„LF6"), Rettungswege tintenfolger.md §7.9

**Prior-Landerichtung** — die Regel-Idee (Übergänge J1, `aug29`),
dass die Grammatik B's LANDErichtung (Klassen-Entscheidung
Align/Flanke/Sameslant/Ritt, Steigung der Pass-through-Linie) am
ersten Zug der CHART-Zeile misst, wenn ein Slot seine Laufform
rendert — die Geometrie bleibt Laufform, nur die Richtung kommt vom
Duktus-Prior. Gemessen (a) grün (−0,0010), aber die Zielstelle (n→t)
unverändert, weil die Kopplung das t nicht erreicht
(`ALIGN_MAX_ENTRY_Y`, Haken-Segment im Kandidaten-Scan) — nicht
adoptiert, wird in J2 („Anstrich-Verlängerung in den Schaft")
mitgemessen. → messjournal.md §14 („Übergänge J1"/„J2")

**Kopf-Gate (Laufform)** — die dritte Prüfung des Zeilen-Gates (§14
LF9, `aug29`): der KOPF einer Laufform-Zeile — die Landerichtung ihres
ersten Zugs über dasselbe Bogenfenster, mit dem die Übergangs-Grammatik
landet (`TANGENT_WINDOW_UNITS`), gemessen auf der GERENDERTEN
Mittellinie (die Anker-Polylinie liest die dichten, eingerollten
Kapitalen-Köpfe bis 33° falsch) — darf die Richtung der Tafelzeile um
höchstens `LAUFFORM_HEAD_DEVIATION_MAX` = 15° verlassen, kein Override.
τ ist aus der Doktrin abgeleitet, nicht aus den Daten: das halbe
Align-Band (25–55°) der Grammatik — ein Kopf, der weiter abdreht,
ändert die Übergangsklasse, die die Grammatik an der Landung
entscheidet (J1-Befund), und widerspricht dem, was die Kanonisierung
verspricht („the tangents stay": die Zeile trägt die Eintrittstangente
der Tafel als Metadatum). Gefunden am Korb-#7-t: Anker 0 der n=4-Zeile
liegt RECHTS von Anker 1, der Kopf startet mit 104° gegen 37° Tafel —
der Rückwärts-Schlenker im Wort, den das Sprung-Gate nicht sieht (t
2,11 < 2,95). Auf der Root vom 29.08.: t 46°, E 48°, K 41°, f 28°, v
27°, k 17° über τ (alle am 29.08. in Prod gelöscht), m mit 14,9° die
knappste vertraute Zeile darunter.
*Technisch:* `core/laufform.py` (`head_deviation`, `head_gate`),
Skip-Grund `head_deviation` mit `head_deviation`/`head_max`,
Inventar-Spalte `head°` → messjournal.md §14 („Laufform LF9")

**Glätte-Sensor** — die Kennzahl, die das Zittern einer Laufform-Zeile
zum ersten Mal benennt (§14 LF11, `sep02`): wie oft die GERENDERTE
Mittellinie ihre Krümmung umkehrt, je x-Höhe Bogenlänge. Jeder Zug wird
auf 0,02-xh-Schritte resampelt (ein Drittel des Nib-Radius), der
Drehwinkel je Schritt gebildet und jeder Vorzeichenwechsel gezählt, bei
dem mindestens eine der beiden Drehungen über 3° liegt — das trennt die
Zacke vom Rundungsrauschen. Federabsätze zählen nie, wie beim
Sprung-Gate. Der Sensor musste gebaut werden, weil KEIN eingefrorenes
Lineal die Größe sieht: Wort-Bench und Tintenfolger resampeln den
Zickzack weg, bevor sie werten — die Zeilen der Root zackten mit 6,9
gegen 0,2 der Tafel, ohne dass eine Zahl je darauf reagiert hätte.
Berichtsspalte, kein Gate. *Technisch:* `core/laufform.py`
(`zigzag_rate`, `smoothness_gap`, `ZIGZAG_STEP_UNITS`,
`ZIGZAG_TURN_MIN_DEG`), Inventar-Spalte `zig` →
messjournal.md §14 („Laufform LF11")

**Spline-Basis-Median** — die glatte Zwillingsform des Per-Anker-Medians
(§14 LF11, `sep02`): statt jeden der 120 Anker einzeln zu medianisieren
— wobei nichts im Modell Nachbarn koppelt und das Eigenrauschen des
Schätzers als Zickzack in die geschriebene Zeile durchschlägt — wird
jedes Vorkommen je Zug per kleinster Quadrate auf eine geklammerte
kubische B-Spline projiziert, der Median über die KONTROLLPUNKTE
genommen und an den Ankerparametern der Tafel zurück ausgewertet.
Gemeinsamer Parameter ist die Bogenlänge der TAFELZEILE (damit alle
Vorkommen auf dieselbe Basis projizieren), die Ecken des Duktus-Priors
werden Knoten der Vielfachheit 3 (damit eine Ecke Ecke bleibt), und ein
Zug ohne Platz für die Basis behält den Per-Anker-Median und sagt es.
Ein Knopf: der Knotenabstand Δs; gemessen auf {0,08 · 0,16 · 0,32} xh,
bestanden hat 0,16. *Technisch:*
`core/aggregate.py::spline_basis_median`, Kandidaten-Karten trocken über
`tools/laufform/smoothrow.py`; `aggregate_instances` bleibt bis zu einer
Adoption beim Per-Anker-Median → messjournal.md §14 („Laufform LF11")

**Schleifenbereich** — der Anker-Indexbereich `[start, end)`, über den
eine TAFELZEILE eine Schleife schließt: gelesen an den Selbstschnitten
ihrer gerenderten Mittellinie (der grobe Ankerzug übersieht eine
Schleife, die die gezeichnete Spline schließt) und über die Bogenlänge
auf die Anker zurückgerechnet — nicht über die Nähe, denn an einer
Kreuzung liegen die zwei Stränge nebeneinander und ein
Nächster-Punkt-Suchlauf verwechselt sie. Er wird an der TAFEL bestimmt,
aus demselben Grund, aus dem die Spline-Basis ihren Parameter dort
holt: nur ein vorkommens-UNABHÄNGIGER Bereich ist einer, auf dem ein
Median über den Stapel definiert ist. Ein zweimal gekreuztes Segment
begrenzt drei Gebiete, nicht zwei — das dritte ist der Kringel des `p`
—, überlappende Bereiche werden zur Hülle verschmolzen (eine Schleife,
eine Korrektur). *Technisch:* `core/aggregate.py::loop_ranges` →
messjournal.md §14 („Laufform LF13")

**Schleifen-Registrierung · schleifen-treue Zeile** — der Schritt vor
dem Median, der verhindert, dass Form gegen LAGE verrechnet wird (§14
LF13, `sep06`; Rettungsweg (5) der Kringel-Diagnose). Ein elementweiser
Median über Kurven, deren Schleifen sich uneins sind — wo sie sitzen,
wie groß sie sind, wo entlang der Schleife welcher Anker gelandet ist
—, liefert eine Schleife, die enger ist als jede einzelne. Die
Registrierung holt jedes Vorkommen je Schleifenbereich per ÄHNLICHKEIT
auf die Median-Schleife des Stapels (die Verschiebung auf den
Median-Schwerpunkt, der isotrope Faktor auf den Median-Radius), mit
Gewicht 1 auf der Schleife und linearem Auslauf über ein
Bogenlängen-Fenster daneben — die Form von `blend_stroke_ends`.
Median-Verschiebung 0 und Median-Faktor 1 per Konstruktion: die
Registrierung führt keinen freien Parameter und kein Ziel außerhalb des
Stapels ein, die Zeile bleibt, wo sie war, und die Schleife behält den
Median-RADIUS des Stapels. **Eine Schranke auf die ÖFFNUNGSWEITE ist das
nicht** — der Radius ist ein skalarer Stellvertreter, und der
nachfolgende punktweise Median kann bei anisotrop uneinigen Schleifen
ein Loch erzeugen, das weiter ist als jedes einzelne Vorkommen; auf der
`sep05`-Wurzel steht das `Z` 0,034 xh über seinem Vorkommens-Median, das
`w` 0,024, und den gespeicherten Zeilen passiert dasselbe. Es ist also
eine Eigenschaft des elementweisen Medians, nicht dieses Schritts.
**Gemessen
und NICHT adoptiert** (Gates (a) und (c) rot); Schalter
`LAUFFORM_LOOP_WINDOW`, Default 0 = aus und byte-gleich. *Technisch:*
`core/aggregate.py::align_loops` / `loop_faithful_median`,
Kandidaten-Karten über `tools/laufform/smoothrow.py --loop-window` →
messjournal.md §14 („Laufform LF13")

**Form-Abstand (Laufform)** — der vierte, GEMESSENE und (Stand
`sep01`) NICHT adoptierte Sensor der Zeilen-Gate-Familie (§14 LF10):
wie weit eine Laufform-Zeile die Bahn ihrer Tafelzeile verlässt, je
Anker in Nib-Radien der Tafel. Beide Zeilen werden mit dem Sample-Plan
der Tafel gerendert; je Anker der kürzeste Abstand zur gerenderten
Mittellinie DESSELBEN Zugs der Gegenseite, in beide Richtungen getrennt
(Zeile→Tafel, Tafel→Zeile — kein symmetrisches Mittel); Gate-Größe das
schlechtere p90 der beiden Richtungen (`form_p90`), Median und Maximum
als Empfindlichkeitsprüfungen, dazu der index-weise Abstand
|Zeile_i − Tafel_i| (er trägt den Längs-Anteil, den LF5/LF6 als Breite
der Hand bestätigt haben; der Linien-Abstand ist gegen Gleiten entlang
des Zugs blind, absichtlich). Gebaut für die Form-Drift OHNE Sprung
(v, E, P, k), die das Sprung-Gate durchlässt. Gemessen `sep01` auf dem
Neuexport: τ_form = 1,40 (w — die enger sitzende Schlussschleife, Breite
der Hand), die Referenzzeile P liegt mit 1,01 darunter — der Sensor
misst Geometrie treu, die Abweichung des P liegt im Band der vertrauten
Zeilen; was das Auge an P liest, ist kein Abstandsbetrag. Bleibt
Berichts-Spalte der Bestandsaufnahme, kein Schreibpfad liest sie.
*Technisch:* `core/laufform.py::form_distance`, Inventar-Spalten
`form`/`f-med`/`f-max` + τ_form, `--laufform DATEI.json` für
Kandidaten-Zeilen → messjournal.md §14 („Laufform LF10"),
tintenfolger.md §7.9

**Zeilen-Gate (Laufform)** — die drei Prüfungen, die eine
Laufform-Zeile bestehen muss, bevor sie in den Schreibweg kommt (§14
LF7/LF8/LF9, `aug29`), auf BEIDEN Schreibpfaden (manueller `PUT
…/laufform` wie `apply-laufform`): (1) der **Boden**
`LAUFFORM_MIN_OCCURRENCES` (n ≥ 3), nur durch die ausdrückliche
Autor-Aussage `?min_occurrences=N` in der Anfrage zu senken; (2) das
**Sprung-Gate**: die Sprung-Ratio der Zeile (`anchor_spike_ratio`,
„Anker im leeren Papier" — derselbe Detektor wie am Ernte-Gate, dort
auf dem Einzelfit) darf `LAUFFORM_SPIKE_RATIO_MAX` = 2,95 nicht
übersteigen, kein Override; (3) das **Kopf-Gate** (eigener Eintrag):
der Kopf der Zeile darf die Landerichtung der Tafel um höchstens 15°
verlassen. Doktrin-Satz dazu: ein Wort-Gewinn am
Pixel-Lineal ist KEIN Aufnahmekriterium für eine Zeile — so kam das
n=1-K in den Schreibweg. Vorher gemessen und verworfen: die
Natürlichkeits-Lücke N(Chart) − N(Zeile) über die §5-Terme (LF7 — sie
verfehlt das K, weil der Anker-Median-Jitter der vertrauten Zeilen den
Glätte-Term stärker trifft als große Wellen); sie bleibt Berichts-Spalte
der Bestandsaufnahme (`tools/laufform/inventory.py`). τ ist
datengetrieben: Maximum der vertrauten Zeilen (n ≥ 3) auf der Root,
aufgerundet — nie von Hand gesetzt. Der Boden galt bis `sep04` nur im
Moment des Schreibens: eine Karte durfte eine zu dünne Zeile bis vor den
PUT tragen, und eine Zeile, die einmal drin war, prüfte niemand nach.
Seit LF12 zieht ihn `tools/laufform/smoothrow.py --floor` schon beim
Bauen der Karte, und die Bestandsaufnahme flaggt ihn („unter dem Boden")
— gefunden hat die Lücke der Audit vom 2026-09-02 (Befund 35).
*Technisch:* `core/laufform.py`
(`anchor_spike_ratio`, `spike_gate`, `row_naturalness`), Skip-Grund
`anchor_spike` mit `spike_ratio`/`spike_max` → messjournal.md §14
(„Laufform LF7"/„LF8"/„LF12")

**Apply-Guard (Eigner-Regel)** — die Besitzfrage vor dem Zeilen-Gate:
WER eine Laufform-Zeile schreiben darf, während das Gate fragt, OB die
Zeile taugt. `templates` hängt am Stil und kennt keine Hand-Dimension —
der Schlüssel ist `(style_id, glyph_key, variant)` —, also schriebe der
Apply einer zweiten Hand die Zeilen der Platte um. Die Regel: eine Hand
schreibt die Laufform eines Stils nur, wenn sie die auf der **Tafel**
des Stils registrierte Hand ist (`sources.hand_id` einer Quelle mit
`kind='chart'`) **oder** der Stempel der bestehenden Zeile
(`trace_meta.laufform.hand_id`, den der Apply seit PR #260 setzt) sie
nennt. Eine Zeile OHNE Stempel — jede aus dem manuellen Ernte-`PUT`,
der nur `derived_from: "specimen-words"` schreibt — gehört der
registrierten Platten-Hand. Die beiden Klauseln greifen unabhängig: der
Stempel schützt OHNE jede Registrierung (eine aus Hand A abgeleitete
Zeile bleibt Hand As, auch solange `sources.hand_id` nirgends gesetzt
ist), die Registrierung fügt nur die Tafel-Klausel hinzu — mit der die
Platten-Hand eine von einer Zweithand gestempelte Zeile zurückholt.
Wirkungslos ist die Regel also für Zeilen ohne Stempel und für Zeilen
mit dem eigenen Stempel; auf dem Datenstand von 2026-09-18 ist sie
wirkungslos, weil es genau eine Hand gibt und sie die Stempel selbst
gesetzt hat — nicht, weil noch nichts registriert ist. Nur Tafeln
zählen als Registrierung, obwohl V22 „eine Quelle desselben Stils"
sagt: die Laufform wird aus der Tafel-Zeile abgeleitet, und die eigene
Quelle der Eigenhand (`kind='eigenhand'`, Q20) wäre sonst ihr eigener
Freibrief für das geteilte Band. Gemeldet wird die Regel im
Bericht-Idiom des Endpunkts — 200 mit einem Skip je Schlüssel, Grund
`foreign_hand`, Feld `owner_hand_id` — und nicht als Routen-Absage,
weil eine Hand einen Teil der Zeilen per Stempel besitzen kann und den
Rest nicht. Bewusst varianten-blind: bekommt jede Hand später ihr
eigenes Laufform-Band (`hands.laufform_variant`), schreibt sie in ihr
eigenes Band und die Frage beantwortet sich; die Regel bleibt die des
geteilten Bandes. *Technisch:*
`api/routers/aggregates.py::_may_write_laufform` /
`_laufform_stamp_hand` / `_laufform_owner`, Skip-Grund `foreign_hand`
mit `owner_hand_id` → Zeilen-Gate (Laufform); Hand;
proposals/handmodell-stufenplan.md H1

**Schreib-Karte** — die Laufform-Kandidaten-Karte in GENAU der
Gestalt, die ein DB-Write erzeugen würde: die zu schreibenden Zeilen
über der eingefrorenen Root, mit den Autor-Ausschlüssen (`aug26`:
h behält seine Zeile, W bekommt keine, G/h-Chart-Fallback heißt
„keine Zeile"), gemessen auf allen Gates, bevor eine Zeile die DB
sieht. Der Begriff trennt „die Karte, die gemessen wurde" (LF3b
`aug19`, nicht mehr auf der Platte) von „der Karte, die geschrieben
wird" — eine neu gerechnete Karte ist nicht automatisch die
freigegebene. *Technisch:* gepatchte Fixture-Root
(`templates_laufform.json` ersetzt, sonst byte-gleich) + Payload
`{glyph_key: {anchors, n_occurrences}}` für `PUT
…/templates/{key}/laufform` → messjournal.md §14 („Laufform
LF3b-W")

**Instance** *(Vorkommen / occurrence)* — **ein** beobachtetes Auftreten
einer Glyphe auf einer Vorlage, samt seinem Fit-Ergebnis. Die Rohdaten der
Statistik: viele Instanzen ergeben ein Aggregat. Tabelle `instances`;
Schwestern: `pair_instances` (ein sezierter Übergang) und `word_instances`
(ein nachgefahrenes ganzes Wort). Vorkommen wirken **nie** direkt auf das
Rendering.

**Aggregat** — die verdichtete Statistik **einer Hand** je
`(glyph_key, variant)`: Median-Anker (= die Laufform-Quelle), MAD-Hülle,
gepoolte Kennzahlen, `n_instances`. Tabelle `aggregates`, Rechenkern
`core/aggregate.py`, Neuaufbau über `POST /hands/{id}/aggregates/rebuild`.

**Vorkommensschranke** *(`LAUFFORM_MIN_OCCURRENCES` = 3)* — die Mindestzahl
an Vorkommen, aus denen ein Median in den **Schreibpfad** übernommen werden
darf. Keine Geschmacksgrenze, sondern die Stelle, ab der der Median
überhaupt arbeitet: bei n = 2 ist er das *Mittel* der beiden, ein einzelner
ausgerissener Fit-Anker landet also mit halber Amplitude in der
geschriebenen Form — genau so bekam das Sütterlin-`S` seinen Zacken oben
rechts. `apply-laufform` erzwingt die Schranke serverseitig (Skip-Grund
`below_min_occurrences`, absenkbar über `?min_occurrences=`); das *Sehen*
eines dünnen Medians bleibt erlaubt, dafür steht die Aggregat-Schranke
`min_n` getrennt daneben (Standard 1, Issue #273). Doktrin wie beim
**Auftragskorb-Protokoll**: eine Regel, die die API *durchsetzt*, statt sie
einem Client zu glauben. Spiegel im SPA: `LOW_N` in `laufformPreview.ts`.

**Paar-Aggregat** *(pair_aggregates)* — dasselbe eine Ebene höher, je
`(hand, left_key, right_key)`: Median-Versatz und per-Punkt-Median der
gemessenen Verbindungslinien plus gepoolte QC. **Bewusst ohne
Apply-Schritt** — die Paar-Statistik ist rein lesend, das Rendering rührt
sie nicht an. `kind` wird dabei **gepoolt**: ein Wort-Join (Abb. 19) und
ein Paar-Drill (Abb. 20) landen in EINER Aggregat-Zeile, weil beide
derselbe Übergang derselben Hand sind; das Wort-/Paar-Platten-Histogramm
bleibt in der gepoolten QC stehen, damit die Mischung sichtbar ist.
Migration `0023`. → handmodell-stufenplan.md H2

**glyph_key** — der Schlüssel einer Glyphe als bare Basis: `a`, `longs`,
`ch`. Seit Redesign R2 ohne Positions-Suffix (früher `a-medial`).

**Slot** — eine Position im komponierten Wort. Das Shaping wandelt Text in
eine geordnete Liste von Slots (je ein `glyph_key` plus Render-Kontext);
Vorkommen, Segment-Bewertungen und Übergänge werden über
`(specimen_id, slot)` zugeordnet.

**Shaping** — Text → geordnete Glyph-Schlüssel: Lang-s-/Rund-s-Regel,
Fugen-Marker, Ligatur-Erkennung, Positionszuweisung, Ziffern und
Satzzeichen als nicht verbindende Glyphen — dazu der **Ligatur-Zerfall**
als Rückfall, wenn der Canonical eines Clusters fehlt: die
Teilbuchstaben erben die Wortposition des Clusters (erster `initial`,
letzter `final`, dazwischen medial), `ß` bleibt atomar
(`core/shaping.py::decompose_ligature_slot` — nur noch Python, der
TS-Zwilling hat seinen Zerfall mit dem serverseitigen Compose-Umzug
abgegeben). Das Shaping existiert **zweimal** —
`core/shaping.py` (maßgeblich) und `app/src/domain/shaping.ts` (nur noch
fürs Quiz); ein gemeinsames Fixture hält beide synchron.

**Komposition** *(compose)* — Slots → fertiges Wort: Buchstaben auf die
Grundlinie setzen, Abstände wählen, Übergänge erzeugen, Diakritika
zurückstellen. `core/compose.py` ist die **einzige** Kompositionsquelle,
gepinnt durch das goldene Paritäts-Fixture `tests/fixtures/compose_golden.json.gz`.

**Wort-Tintenlücke** *(word ink gap)* — die Regel, dass der Abstand
zwischen zwei Wörtern zwischen der **Tinte** gemessen wird und nicht
zwischen den Ankern. Der Wortvorschub `SPACE_ADV` rückt nur den Cursor
(Ende des Endstrichs → Eintrittspunkt des nächsten Buchstabens) weiter;
mehrere Sütterlin-Majuskeln tragen ihren Bogen aber weit LINKS ihres
eigenen Ursprungs (K −1,64 · C −1,42 · F −1,16 · G/Q/O/A ≈ −0,8 ·
I −0,45 · X −0,18 xh, im Join-Band gemessen), und ein Wortende auf w/v
lässt seinen Bogen rechts des Cursors stehen. „Die Federprobe“ schrieb
das F deshalb IN das „Die“ hinein (Autorenmeldung 2026-09-05). Der
Composer nimmt am Wortanfang darum den weiter rechts liegenden der
beiden Werte: Anker-Vorschub oder Tintenboden. Der Boden 0,43 xh liegt
unter jeder Grenze, die der Anker-Vorschub heute schon breit genug
schreibt (die engste ist 0,4395 nach einem End-t, der Regelfall 0,4777)
— nur die Grenzen darunter bewegen sich.
*Technisch:* `core/compose.py::WORD_INK_GAP` neben `SPACE_ADV`,
Guards in `tests/test_compose_spacing.py`. → write-api.md

**Übergang · Konnektor** *(connector)* — der Verbindungsstrich zwischen
zwei Buchstaben. Doktrin: **„Übergänge sind Konsequenz, keine Daten“** —
sie werden aus `exit`-Tangente des linken und `entry`-Tangente des rechten
Buchstabens *erzeugt*, nicht gesammelt. Sonst bräuchte man eine
Bigramm-Datenbank für alle ~900 Buchstabenkombinationen.
→ architektur.md §4

**Übergangs-Generator (§4-Generator)** — die erzeugende Logik dahinter:
eine kubische Bézierkurve zwischen Austritt und Eintritt, mit
Klassenregeln für die Sonderfälle. Er ist und bleibt der **Default**.
*Technisch:* `CONNECT_SAMPLES = 24` Stützpunkte, Guards für hohe Exits,
Bogen-Exits, rückwärts zeigende Exits.

**Klassenregel** — eine Regel, die für eine ganze *Klasse* von Übergängen
gilt (alle d-Schleifen-Exits, alle Deckstrich-Bögen, alle r-Arme). Das
Leitprinzip der Optimierung: **eine Klassenregel hebt viele Paare, ein
Override repariert eine Stelle.** Die Klassen sind im Code als
Buchstabenmengen ausbuchstabiert, und diese Konstanten sind die Quelle —
die Liste hier ist ihr Inhaltsverzeichnis (`core/compose.py`, Stand
2026-09-04: 15 positive Mengen plus eine Ausschlussmenge):

| Klasse | Konstante | gilt für |
|---|---|---|
| Bowl-Exit-Tuck | `BOWL_EXIT_TUCK_BASES` | b · c · d · o |
| Arkaden-Eintritt | `ARCADE_ENTRY_BASES` | m · n |
| hohe Kopplung | `HIGH_COUPLE_BASES` | e · a · o · c · d · g · q · ae · oe |
| Oberlängen-Neigung | `ASCENDER_LEAN_BASES` | d |
| Schleifen-Exit | `LOOP_EXIT_BASES` | d · s |
| Säulenabgang (opt-in) | `STEM_DEPART_BASES` | d |
| Kringel-Exit | `KRINGEL_EXIT_BASES` | b · o · B |
| Arm-Fusion | `ARM_FUSE_BASES` | die hohe Kopplung + r · i |
| gleichschräge Kopplung | `SAMESLANT_COUPLE_BASES` | n · m · i · u |
| Unterlängen-Ritt | `DESCENDER_RIDE_BASES` | c · t |
| Bar-Exit | `BAR_EXIT_BASES` | t · f |
| Deckbogen-Austritt | `COVER_ARCADE_EXIT_BASES` | o · b · v · w |
| Deckbogen-Eintritt | `COVER_ARCADE_ENTRY_BASES` | n · m · i · r |
| Schleife in Rundform | `LOOP_ROUND_ENTRY_BASES` | e · a · o |
| Restart-Klasse | `CAP_RESTART_BASES` | S · O · K · P |
| Austritts-Trim (adoptiert `sep06`) | `EXIT_TRIM_EXCLUDED_BASES` *(Ausschluss)* | alle Basen AUSSER Schleifen-, Kringel- und Bar-Exit |

Dazu die Klassen ohne eigene Buchstabenmenge, weil ihre Bedingung
geometrisch ist: Girlande · Gabel-Join · Cusp-Connector ·
Kapital-Übergabe · Arkaden-Diagonale · **Apex-Übergabe**.

**Apex-Übergabe** *(`apex_handover`, `APEX_HANDOVER_MIN_RISE` /
`APEX_HANDOVER_MAX_APPROACH_DEG`)* — die Klassenregel für den langen
**ungeschlungenen Anstrich**: ein Buchstabe, dessen erster Zug in EINEM
Strich vom tiefen Fuß bis in die Oberlänge steigt, ohne dabei eine
Schleife zu schreiben, übergibt den Übergang in gebundener Stellung an
seinem **Scheitel** statt an seinem Anstrichfuß — der Verbinder ist die
Gerade dorthin, der gespeicherte Anstrich darunter fällt weg
(Centerline und Silhouette, über die `ENTRY_COUPLE_Y`-Maschinerie). Die
Klasse ist geometrisch und nicht als Buchstabenmenge ausbuchstabiert,
damit sie auf einer Laufform-Zeile und auf einer anderen Hand ebenso
greift: gemessen auf der Tafel 1922 fallen t, ſ, k **und ß** hinein
(Hub 1,171–1,296 gegen 0,467 für den größten Nichtmitglied-Anstrich;
Anlauf in den Scheitel ≤ 98° gegen ≥ 163° für die geschlungenen
Oberlängen h/l/b/f). Umsetzung des Autor-Entscheids A4 zu Befund 33 des
Audits — **gemessen `sep04` und verworfen** (Paar-Lineal +0,002420,
Verdopplungen 13 → 17); der Schalter steht standardmäßig aus, die
Zahlen und die Rettungswege stehen in `messjournal.md` §14 „Übergänge
J5". Nicht zu verwechseln mit der **Arm-Fusion**, die ebenfalls am
Scheitel koppelt, aber an dem des kurzen Deckstrich-Kamms.

**Säulenabgang** *(`stem_depart`, `STEM_DEPART_BASES`,
`STEM_DEPART_Y`)* — die Exit-Klasse des **d**, und die Umsetzung von
Weg (b) des Auslauf-Entscheids A4: der Übergang wird GENERIERT statt
gespeichert. Nach der Schleifenrückkehr hört der Übergang nicht an der
Selbstkreuzung auf (die die Tafel bei 1,17 schreibt), sondern reitet
die **Säule** des d — dessen eigene, schon geschriebene Tinte — bis auf
die gemessene Abgangshöhe 0,96 hinunter und startet dort. 0,96 ist der
Median der 17 von pairlab verfolgten Platten-Abgänge (Band 0,824–1,118,
elf verschiedene Folger; seit 2026-12-25 misst pairlab sie mit der
Registrierung des Worts und liest 0,851–1,137, Median 0,968); dass er über alle Folger konstant ist, ist
das Argument für den Generator und gegen eine Variantentrennung
verbunden/terminal — eine gespeicherte Bigramm-Tabelle müsste elf
Folger aufzählen, um dasselbe zu sagen. **Gemessen `sep04`: alle Gates
grün** (Wörter −0,000100 · Paare −0,001441, Abgangshöhe 10/10 und 8/8
im Platten-Band); der Schalter steht bis zum Autor-Ja trotzdem aus, weil
ein geänderter `compose_word`-Default jede öffentliche
`/write/word`-Antwort ändert. Was der Säulenabgang NICHT repariert: die
**Kreuzungshöhe** selbst (Platte gebunden 0,968, wortfinal 1,211; Tafel
starr 1,176) ist Buchstabenform und bleibt der Wizard-Fall.

**Restart-Klasse** *(`CAP_RESTART_BASES`)* — die Versalien, deren
Verbinder mit einem vorangestellten **Rückzug** beginnt: die Feder fährt
den eigenen Bogen zurück und setzt an der Grundlinie an wie zu einem
frischen Anstrich, statt vom Duktus-Ende aus weiterzulaufen. Tafelform
für S · O · K · P. Wer in der Klasse steckt, ist eine gemessene
Aussage über die Vorlage, keine Vereinfachung: das **B** hat sie
`aug30` verlassen, weil sein autorisierter Duktus auf Mittellinienhöhe
in einem steigenden Abgang endet — der Retrace lief diese Fortsetzung
sinnlos zurück (Korb #8). Die Naht-Winkel-Spalte zählt Verbinder dieser
Klasse aus und meldet sie getrennt, weil ihr „Abgang“ eine gewollte
180°-Kehre ist.
*Technisch:* `core/compose.py::CAP_RESTART_BASES`, `cap_retrace` in
`compose_word` → messjournal.md §14 „Übergänge Korb-Runde `aug30`“

**Vorschub-Kalibrierung** *(advance calibration)* — die Runde, in der
die Abstände zwischen zwei Buchstaben nicht mehr geraten, sondern aus
den **gemessenen** Joins der Platte nachgezogen wurden: 218 sezierte
Übergänge der Worttafel liefern je Klasse, wie weit die Hand vorschiebt,
und die Klassenregeln bekommen diese Werte statt gewählter Konstanten.
Adoptiert wurden vier Stücke (Bowl-Tuck · w/v-Rückwärts ·
longs-Ausnahme · Balken-Steigung) plus der align/nested-Floor der
Folgerunde; die „Arkaden-Luft“ fiel als Beleg-Varianz durch. Die Runde
ist der Grund, warum das Wort-Lineal von 0,110983 auf 0,108091 fiel —
der größte Einzelsprung der Kompositions-Arbeit.
*Technisch:* `core/compose.py` (Welle 2, PR #361/#363) →
messjournal.md §14 „Welle 2 · P1“ und „Welle 2 · P2“

**Girlande** — die tief durchhängende Verbindung, die von einem Exit in
den nächsten Arkaden-Eintritt (n, m, i, u) fällt — das rhythmische
Grundmuster der verbundenen Schrift.
*Technisch:* `GARLAND_*` in `core/compose.py`.

**Kringel-Exit** — die Klassenregel für Buchstaben, deren Bogen in der
kleinen Schluss-Schleife (dem Kringel) endet und deren Chartzelle daraus
noch einen steigenden Koppel-Stub herausschlägt (b, o) — Tafelform wie
t's langer Balken. Im gebundenen Kontext wird der Stub am Self-Crossing
der Schleife (dem Knoten, ~0,77 xh) gekappt — Mittellinie UND Silhouette —
und der Übergang verlässt den Kringel nahezu eben; ein Knoten-Abgang
zählt dabei **nicht** als r-Arm (keine Arm-Fusion). Wortfinal bleibt die
Chartform vollständig. Anlass: Korb #5 („Säbel" b→e — der Generator
setzte über dem Kringel einen zweiten Scheitel, den die Platte nie
schreibt).
*Technisch:* `KRINGEL_EXIT_BASES` + `_last_ink_crossing` in
`core/compose.py`.

**Austritts-Trim** *(`exit_trim`)* — die A-seitige Spiegelregel zum
`entry_trim`: der Sägezahn-Austritt von e/n/m/u/i behält in der Chartzelle
einen **Abschluss-Flick** (die letzten 0,05 xh drehen beim `e` von 45° auf
9° ab, beim `i` sogar nach unten), während der Composer seine
Austrittsrichtung über 0,12 xh liest und den Verbinder daran ausrichtet —
die Tinte am Saum läuft dadurch 13–42° flacher als der abgehende Strich
(Audit-Befund 19 vom 2026-09-02, sichtbar am **Naht-Winkel**). Die Regel
schneidet den Stummel von der Spitze her bis zu der Stelle zurück, an der
die Gerade zum **unveränderten** Kopplungspunkt die eigene Laufrichtung
des Stummels fortsetzt, und zeichnet den Übergang als eben diese Gerade —
Mittellinie UND Silhouette, Boden der Suche ist die **Fußwende**
(das letzte lokale y-Minimum des Zuges; der Buchstabenkörper wird nie
angeschnitten). Anders als Schleifen-, Kringel- und Balken-Exit greift sie
NACH der Platzierung, damit die Spationierung als experimentelle Kontrolle
unberührt bleibt. **Status: ADOPTIERT, Standard AN seit 2026-09-06**
(Autor-Entscheid A37) — der Weg dahin ging über beide Instrumente: am
Lineal fiel der Arm (`dconn` gegen die dissezierten Hand-Verbindungen sank
nur in 20 %, artefaktbereinigt 51 %, statt der geforderten 60 %; Gate (b)
rot, messjournal.md §14 „Übergänge J4/J4b"), und die blinde Wortrunde 5
entschied ihn mit 34 : 2 für den Trim (§14 „Übergänge J4 `sep06`"). Preis
und Nutzen sind beziffert: `seam_dep` +7,59° → −0,70° (absolut 12,67 →
2,30) gegen `word_loss` +0,000581, Paare byte-gleich. Ein Lauf mit
`--no-exit-trim` ist seither die pre-adoption Basis, ein Arm wie jeder
andere.
*Technisch:* `EXIT_TRIM_WINDOW`, `EXIT_TRIM_TOL_DEG`,
`EXIT_TRIM_MIN_KINK_DEG`, `_exit_trim_index`, `_cut_exit_stub` in
`core/compose.py`; Bench-Schalter `--no-exit-trim`.

**Fußwende** — das letzte lokale y-Minimum eines Zuges: die Stelle, an der
die Feder ihren Abstrich beendet und in den Austritts-Stummel hochdreht.
Strukturelle Untergrenze des **Austritts-Trims** — weiter zurück wird nie
geschnitten, sonst verlöre der Buchstabe seinen Körper statt seiner
Tafelform.
*Technisch:* `_foot_turn_index` in `core/compose.py` (nicht zu verwechseln
mit `_loop_return_foot`, dem Schleifenfuß des Schleifen-Exits).

**Nahtverhandlung** *(`seam_negotiation`, Übergänge J6)* — die Regel, die
den **Naht-Winkel** nicht mehr einer Seite überlässt: an jedem Ende eines
generierten Übergangs lesen Buchstabe und Verbinder ihre Richtung über
dieselben 0,05 xh und drehen beide auf den **Kompromisswinkel** zu — der
Buchstabe höchstens 8° über seine letzten bzw. ersten 0,3 xh, der Verbinder
den REST über höchstens 45 % seines eigenen Bogens. Beide zeigen danach über
dieses Fenster in dieselbe Richtung (beim Mittelwert, solange der Deckel die
halbe Uneinigkeit deckt, sonst bei der gedeckelten Richtung des Buchstabens);
gemeint ist also die Richtung auf der Augen-Skala, nicht die exakte
Endsegment-Tangente — was auf dieser feineren Skala übrig bleibt, misst Gate
(a1) des J6-Eintrags. Was der Deckel nicht deckt, trägt der Verbinder als
glatte Krümmung statt als Knick. Anlass ist die Autorenregel vom
2026-09-06 („in der letzten Kurve wird etwas weiter gedreht oder im
Eingang, so dass sich beide Seiten auf einen Kompromiss einigen"). Gedreht
wird als **ebener Twist um den Nahtpunkt** — Mittellinie und Silhouette
mit demselben Feld, weil eine über die Bogenlänge gerechnete Zuordnung die
Silhouette dort zerreißt, wo ein Zug seine eigene Tinte kreuzt (der
Schleifenfuß des `d`). Der Nahtpunkt selbst ist der Drehpunkt: keine
Kopplungshöhe und keine Platzierung bewegt sich, was diese Regel von den
gescheiterten P3-Eintrittsregeln unterscheidet. Über 45° Uneinigkeit hält
sie die Hände weg — das ist eine Kehre, die der Duktus schreibt.
**Status: opt-in, Standard aus, nicht adoptiert** (messjournal.md §14
„Übergänge J6").
*Technisch:* `SEAM_NEGOTIATE_WINDOW`, `SEAM_NEGOTIATE_CAP_DEG`,
`SEAM_NEGOTIATE_BLEND`, `SEAM_MAX_JUMP_DEG`, `SEAM_CONNECTOR_BLEND_RATIO`,
`_negotiate_seam`, `_seam_shares`, `_twist_about_seam` in
`core/compose.py`; Bench-Schalter `--seam-negotiation`
(+ `--seam-negotiation-max-jump` für den engeren Arm J6b), Runden-Schalter
gleichen Namens an `tools/humanbench/wordarm.py`.

**Kompromisswinkel** — der Winkel, auf den sich die beiden Enden an einer
Naht einigen: der zirkuläre Mittelwert der beiden Richtungen, die dort
zusammentreffen. Kann eine Seite sich nicht bewegen (ein Zug, der kürzer
ist als die Blendlänge, würde sonst sein anderes Ende wegschwenken; ein
Verbinder, der zu kurz ist, um eine Drehung zu tragen), nimmt die andere
den ganzen Betrag — gedeckelt bleibt nur der Buchstabe. Der Name ist
wörtlich der des Autors; sein Zusatz „ob es wirklich 30, 40 oder
vielleicht 35 Grad ist, ist nicht so wichtig" ist die Begründung dafür,
dass der Deckel eine Schranke und keine Kalibrierung ist.
*Technisch:* `_seam_shares` in `core/compose.py`.

**Bowl-Exit-Tuck** — die klassenbewusste Clearance nach einem
geschlossenen Rundkörper-Ausgang (b/c/d/o): die Hand rückt den
Folgebuchstaben an den Kessel heran (gemessen +0,20 xh Überschuss der
einheitlichen Clearance über 218 sezierte Joins, b +0,42 · o +0,30 ·
c +0,25 · d +0,12), die Klassen-Clearance erlaubt deshalb BERÜHRUNG
der Tintenspalten (0,0) — bewusst nicht die volle gemessene
Überlappung (−0,06), die im Wortkontext kollidierte (Welle 2 · P1,
`aug15`: der gebundene Tuck hält −0,018 `pair_loss` bei neutralen
Wörtern). Schwester-Befund, ehrlich NICHT adoptiert: die
Arkaden-Luft (n/m brauchen laut Dissektion +0,18 mehr Raum, die
Wordbench widerspricht).
*Technisch:* `BOWL_EXIT_TUCK_BASES`/`BOWL_EXIT_CLEARANCE` in
`core/compose.py`; Messung messjournal.md §14 „Welle 2 · P1".

**Nib-gekoppelte Clearance** — jede Tinten-Clearance der Platzierung
nicht als x-Höhen-Betrag gelesen, sondern in **Nib-Radien** der Feder,
die gerade schreibt: `scale = max(1; half / 0,07251)`, wobei 0,07251 die
chart-gepoolte Halbbreite ist, AN der jede dieser Konstanten kalibriert
wurde. Der Gedanke: eine schwerere Feder füllt denselben Skelett-Abstand
mit mehr Tinte, ein fester x-Höhen-Betrag schrumpft also in Nib-Radien,
sobald die Feder wächst. Die Klemmung nach unten ist Absicht — was eine
LEICHTERE Feder mit dem Abstandsrhythmus der Hand tun sollte, hat nie
jemand gemessen. **Vorregistriert, gemessen und NICHT adoptiert**
(`sep05`): bei Halbbreite 0,097 bleiben die Gleichzug-Verdopplungen bei
21, weil acht der neun neuen Stellen der Deckungs-Join NEBEN dem Körper
sind, in den er landet — Platzierung verschiebt beide gemeinsam —, und
die neunte eine gewollte Arm-Fusion ist, die unter jeder Clearance liegt. Bleibt als
ausgeschalteter Schalter stehen, weil die Regel für einen künftigen
Feder-Wechsel die richtige Form hat.
*Technisch:* `CLEARANCE_REF_HALF` + `_clearance_scale` und der Parameter
`nib_clearance` von `compose_word` (`core/compose.py`), Schalter
`--nib-clearance` an `tools/humanbench/wordarm.py`; Messung
messjournal.md §14 „Ink-Clearance an die Feder `sep05`".

**Stamm-Rückpass (versetzt)** — die generierte Brücke, mit der die
Komposition den t-Deckstrich OHNE Absetzen anschließt (Welle 1 · K1b,
`aug15`): vom Stammfuß zurück hinauf zum Balkenstart, um 0,06 xh nach
rechts ausgebuchtet, damit die Strukturzähler ZWEI Pässe sehen — wie
die Hand, deren Aufstrich 0,05–0,07 xh rechts des Abstrichs liegt.
Nur Mittellinie, keine Silhouette (das `cap_retrace`-Muster); auf dem
outline-gestützten Render-Pfad bleibt die gedruckte Tinte dadurch
unverändert. Der Balkenstrich verliert seinen Lift; der Auslauf
durchsticht Abstrich UND Rückpass, womit `unter`/`mit` ihre
Hand-Zählungen erreichen.
*Technisch:* `BAR_RETRACE_BULGE_UNITS` (+ `_MAX_DX`/`_MIN_RISE`) in
`core/compose.py`; Messung messjournal.md §14 „Welle 1 · K1b".

**Override** *(Paar-Override, `glyph_pairs`)* — eine für genau *ein*
Buchstabenpaar hinterlegte, wörtlich übernommene Verbindung, die den
Generator für dieses Paar ersetzt. Bewusst die **sparsame Ausnahme**: nur
`approved`-Zeilen erreichen den Composer, links-nach-rechts-Vorrang, und
der Regel-Fix geht immer vor. Migration `0018` (Redesign R3).

**Provenance** *(Herkunft einer Zeile)* — woher eine gespeicherte
Geometrie stammt: `harvested` (vom Ernte-Werkzeug aus einer Vorlage
gezogen) · `authored` (vom Menschen von Hand gezeichnet/nachgefahren) ·
`traced` (von der Engine automatisch nachgefahren). Wichtige Regel: eine
`authored`-Zeile wird von einer neuen Ernte **nie** überschrieben. Dasselbe
Wort trägt seit 2026-09-18 dieselbe Regel beim **Streifen-Pfad**, nur eine
Stufe schärfer: `word_instances` überspringt die Zeile und meldet sie
(`skipped`), der Streifen-Pfad weist den ganzen Push ab (409), weil seine
Antwort keinen solchen Kanal hat und der Schreibweg eine volle Ersetzung
ist.

**Specimen** — eine konkrete Wort- oder Paar-Probe auf einer Vorlage, mit
der gemessen wird. Für Sütterlin: die 63 Wörter der Abb. 19, die 33
Buchstabenpaare der Abb. 20 und — als eigenes Kontext-Set, andere Hand! —
die 106 Wörter der Abb. 22. Vermessen im committeten Sidecar
`data/sources/suetterlin-1922/words.json` (Rechteck + aus der Tinte
gemessene Grund-/Mittellinie je Zeile).

**Registrierung** *(registration)* — das Aufeinanderlegen von gemessenem
Ausschnitt und gerechneter Geometrie: Skala aus der gemessenen Lineatur,
Translation begrenzt gewählt. Bewusst **begrenzt**, damit sich ein
Experiment nicht durch Verschieben besser rechnen kann.

**Render-Kontext** *(render context)* — alles, was ein Render einer Quelle
auflöst, **bevor** es zeichnet: Stil, Lineatur-Verhältnis, Schräglage,
`width_resolver`, der quellen-gepoolte Gleichzug-Nib und die gepoolte
Feder. Seit dem Nib-Präzisions-Umbau als eigener admin-gegateter Read
verfügbar — `GET /sources/{id}/render-context`, unrundet, wo die
öffentlichen `/write`-Payloads dieselben Zahlen auf vier Dezimalen gerundet
tragen. Sein einziger Zweck: ein serviertes Payload **bit-genau** offline
reproduzieren zu können (der Fixture-Nachbau, `fetch_fixtures.py`); das
Manifest-Feld `nib_precision` (`"exact"` · `"4dp-readback"` · `"none"`)
sagt, welche Nib-Quelle ein Fixture-Root bekam, und das Verify-Gate zieht
seine Toleranz daraus. Sein Laufform-Zwilling `laufform_precision`
(`"stored"` · `"reconstructed"`) sagt, ob der Root die gespeicherten
Variante-100-Zeilen wortwörtlich trägt (Einzeltemplate-GET mit
`?variant=`, Issue #311) oder den Aggregat-Nachbau, auf den ein älteres
Deployment erkennbar zurückfällt. → write-api.md

**Ernte** *(harvest)* — der Lauf, der aus den eingefrorenen Vorlagen
Messergebnisse macht und sie als **Entwürfe** über die admin-gegatete API
schreibt: `tools/laufform/harvest.py` (Buchstaben-Vorkommen + Laufformen +
Wortspuren), `tools/pairlab/harvest.py` (Paar-Overrides + `pair_instances`).
Ohne `--apply` entsteht nur ein Report — die Freigabe bleibt Menschensache.

**Sektion · Dissektion** — das Auseinandernehmen eines echten Vorkommens
in seine Bestandteile: beide Buchstaben unabhängig eingepasst, der echte
Verbindungszug aus dem Skelett verfolgt, Platzierungsfehler von Formfehler
getrennt. Werkzeug: `tools/pairlab`.

**Wort-Trace** — die nachgefahrene Schreibspur eines ganzen Specimen-Worts
im Registrierungs-Rahmen dieses Worts, plus Slot-Labels. Zusammen mit dem
Ausschnitt die vollständige „Lern-Schablone“. Tabelle `word_instances`.

**Open-Core-Moat** — die bewusste Trennung: **Code ist MIT, die gelernten
Daten sind es nicht.** Autorisierte Duktus-Templates, Laufformen und
Vorkommens-Statistik (= der DB-Inhalt) sind außerhalb der Lizenz
reserviert. Technisch durchgesetzt: Bench-Fixtures gitignored,
Ernte-Artefakte nie committet, und seit 2026-08-28 JEDER API-Read, der
den Bestand trägt, admin-gegatet — Templates, Vorkommen, Bboxen,
Paar-Overrides, Hände, Statistik-Schicht, Eigenhand; die Trennlinie
öffentlich/reserviert hält `tests/test_api_public_surface.py` für jede
GET-Route fest. Die Crawler-Politik der Seite ist davon unabhängig offen
(`ai-train=yes`): Der Moat ist die Datenbank, nicht die Webseite.
→ quellen-und-rechte.md §5, crawler-richtlinie.md §2

**Komposition voller Länge** — die Einheit, in der der ENGE Token-Bucket vor
`/write/word` seit dem 2026-09-04 zählt (`composition_cost`,
`api/rate_limit.py`): Ein Token kauft **160 komponierte Zeichen** — die
Obergrenze der Route selbst —, ein kürzerer Text kostet anteilig weniger,
mindestens ein Achtel Token. Die konfigurierten Zahlen bleiben (60/min, Burst
20), sie lesen sich nur nicht mehr als „60 Anfragen": Was 2026-09-01 gemessen
wurde (0,80 s TTFB, 1,65 MB für 155 Zeichen), skaliert mit dem TEXT, nicht mit
der Anfrage — dieselbe Zeile kostet gleich viel, ob sie am Stück oder in vier
Teilen kommt. Sichtbar wurde das an der → Postkarte (Federprobe): Sie bricht in
bis zu ~57 geschriebene Zeilen um, jede eine eigene Kompositionsanfrage, und
sprengte pro Anfrage gezählt mit EINEM Seitenaufruf den Burst; nach Länge
gezählt kostet sie 3 bis 7 Token (die Untergrenze greift, sobald eine Zeile
unter 20 Zeichen fällt). Der Missbrauchsfall bleibt unberührt (eine Anfrage
voller Länge kostet weiter genau ein Token), die ANZAHL der Anfragen begrenzt
weiterhin der weite Bucket.
write-api.md „Ratenbegrenzung“.

**Pfad-Form (`/write/word/{text}`)** — die beiden Wort-Reads der Write-API
ein zweites Mal, mit dem Text als letztem Pfadsegment statt als
`?text=`-Parameter: `GET /sources/{id}/write/word/{text}` (JSON) und
`…/write/word/{text}.svg` (SVG), seit 2026-09-18 neben der unveränderten
Query-Form. Sie existiert, weil Query-Strings zwischen Agent und API
verloren gehen — → Query-String-Verlust —, und ein Pfad das übersteht.
Gleicher Eingabevertrag, gleiche Antwort, gleicher enger Bucket
(`WORD_PATHS` fängt sie, `composition_cost` liest den Text vom Pfad), und
die Maschinenlese-Zeile führt sie unter denselben Routennamen wie die
Query-Form (`word`, `word_svg`) — den Text schreibt sie nie. Ein
Text mit Schrägstrich oder auf `.svg` endend bleibt der Query-Form
vorbehalten — `.svg` am Ende ist in der Pfad-Form immer die Bildform.
→ write-api.md „Endpunkte“, `api/routers/write.py`

**Query-String-Verlust (`no_query_string`)** — der benannte Fehlmodus, gegen
den die → Pfad-Form gebaut ist: Ein strenger Fetch-Client (Claudes
`web_fetch`, beobachtet 2026-09-18) normalisiert eine ungesehene URL auf die
nächste schon gesehene und wirft den Query-String weg — `lesarten?text=Nuhme`
antwortete mit dem Körper von `Muhme`, `write/word?text=Haus` mit 422, weil
`text` beim Server nie ankam. Cache-Key-Normalisierung und Firmen-Proxys tun
dasselbe. Der Server hat recht (422, `text` fehlt), aber der Client zeigt
dem Modell nur den Status, nie den Körper, und `.svg`-Antworten liest er
gar nicht — der Fehler bleibt stumm. Seit 2026-09-18 formuliert die API
diesen EINEN Validierungsfall selbst (`api/http.py::no_query_string_body`,
Handler in `api/main.py`): kommt eine Anfrage GANZ ohne Query-String an und
sind alle gemeldeten Probleme fehlende Query-Parameter, antwortet der 422
mit `"error": "no_query_string"`, den fehlenden Namen und dem Hinweis auf
die Pfad-Form; jeder andere Validierungsfehler behält FastAPIs
`detail`-Liste. llms.txt trägt den Satz dazu, weil Agenten sie VOR der API
lesen.
→ write-api.md „Endpunkte“, `tests/test_api_http.py`

**Origin-Geheimnis** — der gemeinsame Wert zwischen dem Cloudflare-Edge und
dem API-Dienst, der die direkte `*.run.app`-Adresse zumacht. Beide
Cloud-Run-Dienste stehen mit `ingress=all` im Netz (kein Load Balancer — er
kostete mehr im Monat als das Projekt), die API antwortete also auf zwei
Adressen: über Cloudflare und daran vorbei. Alles, was am Edge durchgesetzt
wird — Rate-Limiting-Regel, WAF, Cache —, war damit über eine URL umgehbar.
Eine **Transform-Rule** stempelt seit 2026-09-02 den Header
`X-Origin-Secret` auf jeden Request, den Cloudflare für
`api.kurrentschrift.ink` weiterreicht; alles ohne ihn bekommt **403** —
vor dem Limiter, vor `require_admin`, vor jeder DB-Abfrage. Es ist
**keine Authentifizierung**: der Header sagt „durch die Vordertür", nicht
wer da kommt. **Eine Ausnahme, gemessen beim Rollout:** ein
Worker-Subrequest an einen Host DERSELBEN Zone läuft an den Transform-Rules
vorbei, deshalb stempelt der Apex-Worker vor dem Admin-Weg selbst
(`infra/cloudflare/`). Ohne gesetzte `ORIGIN_SECRET`-Env ist die Prüfung aus,
und genau das ist der Rollback (Env entfernen **und** die neue Revision
promoten); ausgenommen bleiben `/health` (der Deploy-Smoke probt die
`run.app`-Tag-URL) und `/seo-proxy/…` (Crawler-Pfad). `/health`
meldet als `origin_gate` das Urteil für den fragenden Request (`off` ·
`off-seen` · `ok` · `missing` · `mismatch`, nie den Wert); `off-seen` heißt
„Header kommt an, Prüfung noch aus" und ist das Messmittel, mit dem jeder Weg
in den Dienst bestätigt wird, bevor scharf geschaltet wird — es ist der
Grund, warum der Worker-Befund vor und nicht nach dem Scharfschalten auffiel.
**Zweite Tür, seit 2026-09-04 im Repo (noch aus):** Der App-Dienst steht
ebenso offen und reicht auf der `run.app`-URL jeden Crawler-UA über
`@seo_proxy` an die API weiter, wo der Edge rechtmäßig stempelt — das
API-Gate kann den Umweg also gar nicht sehen. `app/origin-gate.conf.template`
ist dieselbe Mechanik in nginx (`map`-Ketten → `$origin_gate_status`,
`if ($origin_gate_deny) { return 421; }` → eigene 403-Seite); ausgenommen ist
allein `/_health`, das das Urteil im Header `X-Origin-Gate` meldet. Der Worker
braucht dort nichts, weil er jeden Pfad an den API-Host schickt.
*Technisch:* `api/origin_gate.py`, `core/config.py::origin_secret`,
`infra/cloudflare/kurrentschrift-api-proxy.js`,
`app/origin-gate.conf.template`, `tests/test_app_origin_gate.py`.
→ frontend-stack.md §5, quellen-und-rechte.md §5, infra/cloudflare/README.md

**Deploy-Warteschlange (`wait-turn`)** *(deploy queue)* — sorgt dafür, dass
nach zwei schnellen Merges der neuere Stand live ist: Je Dienst (API, Website)
läuft immer nur ein Deploy, der älteste zuerst, die anderen warten. Vorher
gewann der Build, der zuletzt fertig wurde. Es gibt keine Sperre, die ein
abgebrochener Build liegen lassen könnte; die Reihenfolge ist die
Erstellungszeit der Builds. *Technisch:* Schritt `wait-turn` in
`api/cloudbuild.yaml` und `app/cloudbuild.yaml`,
`infra/cloudbuild/wait_turn.py`, `tests/test_deploy_queue.py`.
→ frontend-stack.md §6

**Body-Grenze (`body_limit`)** — die Schranke für jeden Request-Body, VOR dem
Router (seit 2026-12-10, nach anyplots `api/body_limit.py`, #13172/#13178).
FastAPI liest und parst den Body einer Route mit Body-Modell, bevor eine
Dependency läuft — `require_admin` eingeschlossen —, jede Größenprüfung in
Route oder Gate kam also zu spät: Ein anonymer 30-MB-Body hob den Prozess vor
der 401 von 168 auf 413 MB, auf EINER Instanz mit 512 MiB. Jeder Body darf
**64 KiB**; ein erklärtes `Content-Length` darüber bekommt **413 ungelesen**,
ein Body ohne Länge wird beim Lesen gezählt und an der Grenze abgebrochen (die
App erfährt „Client weg", ihr eigener 400 geht nirgendwohin). **Mehr nur mit
Admin-Credential** — die bewusste Abweichung von anyplot, dessen große Routen
öffentlich sind und deshalb nur wenige große Bodies zugleich nehmen: Hier ist
jede Route mit größerer Grenze admin-gegatet, und JSON billigster Form
(`[[],[],…]`) kostet geparst ~24-mal seine Größe, eine anonym gewährte
Megabyte-Grenze gäbe also einer einzigen Anfrage den ganzen Speicherspielraum.
Die Middleware fragt deshalb dieselbe Entscheidung wie das Gate
(`api.auth.admin_refusal`), bevor sie mehr als 64 KiB zulässt. Zwei Arten von
Grenzen: **hergeleitet**, wo das Schema das eine wachsende Feld deckelt
(Streifen: `MAX_STRIP_BYTES` als Base64; Lesart-Wortladung: 20 000 Wörter ×
`WORD_MAX` Zeichen außerhalb der BMP, je zwei `\uXXXX`; Laufform: 4096
Anker), je plus 64 KiB für den Rest; **offen**, wo es die Größe offen lässt
(Ernte-Batches, Bbox, Trace, Eigenhand-Sync, -Bogen, -Pfade, Übergangsraum):
32 MiB, die Grenze von Cloud Run selbst — eine kleinere wäre für die
Ernten und den Sync, die ihren Batch in EINER Anfrage nach eigenen Writes
schicken, ein neuer Abbruch mitten im Lauf; die Werkzeuge messen ihre
Batches deshalb vor dem ersten Schreiben. Die echten Bodies lagen am
2026-12-10 weit darunter (Wort-Traces 1,7 MB). Jede Nicht-GET-Route
braucht eine ausdrückliche Entscheidung (`tests/test_api_body_limit.py`).
*Technisch:* `api/body_limit.py`, `api/body_bounds.py`,
`api/auth.py::admin_refusal`.
→ frontend-stack.md §5 „Body-Grenze“

**Report-Only-Woche** — die Woche, in der eine neue
Content-Security-Policy als `Content-Security-Policy-Report-Only`
ausgeliefert wird: Sie **blockiert nichts**, sondern lässt den Browser jede
Quelle melden, die sie verboten hätte. Danach wird sie scharf geschaltet,
indem der Header-Name um `-Report-Only` gekürzt wird — eine Zeile.
Der Umweg ist kein Zögern, sondern die Antwort auf eine Asymmetrie: Eine zu
enge Policy fällt auf der öffentlichen Seite sofort auf, in der **Werkbank**
aber erst dem Autor — und die kann kein automatischer Durchgang öffnen, weil
sie hinter Cloudflare Access liegt. Die Woche ist nur so viel wert wie die
Meldungen, die sie erzeugt: Ziel der Meldung ist `POST /csp-report` auf dem
API-Host, der zählt und loggt und **nichts** schreibt; jede gemeldete
Verletzung ist ein Befund, der vor dem Scharfschalten in die Policy gehört
(oder abgestellt wird). Gemeldet wird per `report-uri`, und **nur** so: Die
naheliegende Fassung deklariert daneben `report-to` (Reporting-API) — und
genau das ließ Chromium im Durchgang vom 2026-09-02 `report-uri` ignorieren
und dann gar nichts liefern. *Für diese Seite ist sie vorbei:* Sie lief vom
2026-09-02 bis zum 2026-09-05 (davon rund 30 Stunden auf dem Nonce-Pfad), erzeugte
keine Meldung aus dem eigenen Code, und die Policy ist seit dem 2026-09-05
scharf — `report-uri` blieb stehen, das Feld `disposition` trennt seither
`report` von `enforce`.
*Technisch:*
`app/security-headers.conf`, `api/routers/csp.py`,
`tests/test_csp_policy.py`. → frontend-stack.md §6

**`add_header`-Vererbungsfalle** — nginx vererbt Antwort-Header **nicht über
Ebenen hinweg**: Sobald ein `location`-Block einen eigenen `add_header` setzt
(und sei es nur ein `Cache-Control`), fallen sämtliche auf Server-Ebene
gesetzten Header für diesen Block still weg. Kein Fehler, keine Warnung —
nur eine URL, die als einzige ohne CSP und ohne `nosniff` ausgeliefert wird.
Deshalb stehen die Header dieses Projekts in einer eigenen Datei, die im
Server-Block **und** in jedem `location` mit eigenem `add_header` per
`include` gezogen wird; wer irgendwo einen `add_header` ergänzt, ergänzt die
`include`-Zeile daneben. *Technisch:* `app/security-headers.conf`,
`app/nginx.conf`; gehalten von
`tests/test_csp_policy.py::test_every_nginx_location_with_its_own_header_reincludes_the_snippet`.
→ frontend-stack.md §6

**Prerender-Pfad (Crawler)** — Crawler und KI-Agenten (kein JavaScript)
bekommen je öffentliche Route eine zur Build-Zeit aus dem Locale-Katalog
gerenderte HTML-Seite statt der leeren SPA-Hülle; Menschen bekommen
unter derselben URL die App. Erkannt am User-Agent (`$is_bot`-Map in
`app/nginx.conf`, wortgleich mit anyplot; ein Eintrag nennt den
Vorschau-Fetcher einer App, nie die App, denn deren In-App-Browser trägt
den App-Namen auch und gehört einem Menschen), bedient vom API-Host
(`/seo-proxy/{route}` liest `app/prerender/*.html`). Jede Seite trägt
Head (Canonical, OG, JSON-LD), den Text in DOM-Reihenfolge, die
Site-Nav, Stand (Sitemap-`lastmod`) und den Rechtehinweis in-band; erste
Zeile ist der Marker `<!-- kurrentschrift.ink prerender -->`. Löste am
2026-08-28 den *Markdown-Spiegel* der Schriftkunde (`/schriftkunde.md`,
2026-08-27, eine Seite) ab. *Technisch:* `app/src/lib/seo/prerender.ts`
(Renderer) + `app/scripts/build-prerender.mjs` (prebuild) +
`api/routers/seo.py`; Wächter `prerender.test.ts`,
`tests/test_api_seo_proxy.py`, `tests/test_app_crawler_path.py` (die Map
gegen In-App-Browser und Vorschau-Fetcher) und täglich
`.github/workflows/bot-serving-check.yml`. → frontend-stack.md §6,
crawler-richtlinie.md §3

**IndexNow** — das freie, offene Push-Protokoll von Bing und Yandex
(mitgenutzt von Seznam, Naver, Yep): Statt auf den nächsten Crawl zu
warten, meldet die Seite geänderte URLs per POST an `api.indexnow.org`;
Google nimmt nicht teil und liest weiter die Sitemap. Der Nachweis, dass
die Meldung vom Host stammt, ist eine öffentliche Schlüsseldatei
`app/public/kurrentschrift-indexnow-….txt` (nginx liefert sie wie die
anderen Maschinendateien direkt aus). Gemeldet wird bei jedem Push auf
`main`, der `app/**` berührt — dieselben Pfade wie der Cloud-Build-Trigger
`deploy-app` — die komplette Sitemap (zehn URLs), weil bei zehn Seiten die
Sitemap die natürliche Einheit ist. Seit 2026-09-02, auf Empfehlung der
Bing Webmaster Tools. *Technisch:*
`.github/workflows/indexnow-submit.yml`. → crawler-richtlinie.md §3

**Bot-Site (`bot_fetch`)** *(abgelöst 2026-12-19)* — **abgelöst durch die
Maschinenlese-Zeile:** die Site sah nachweislich fast nichts (18 Events in
14 Tagen, Plausible verwirft Rechenzentrums-Adressen), bekam die
Crawler-IP und schickte mit `asset_fetch.key` den angefragten Worttext an
einen Dritten. Der Code ist entfernt (`track_bot_fetch`,
`track_asset_fetch`, `classify_asset`, `visitor_ip`,
`plausible_bots_domain`, `BOT_ANALYTICS`), die Historie ohne Export
aufgegeben (Eigner); die Site selbst löscht der Eigner (Plan §9 S10). Bis
dahin galt: die zweite Plausible-Site
`bots.kurrentschrift.ink`, auf der die Seitenabrufe von Crawlern und
KI-Assistenten landen — nie auf der Besucher-Site, weil jedes
Plausible-Event einen „Besucher" erzeugt und die menschlichen Zahlen
sonst aufblähen würde (anyplots Befund: ~40 % zu viel). Ein Event
`bot_fetch` je Abruf auf dem Prerender-Pfad, serverseitig aus der
API-Middleware, mit den Eigenschaften `assistant` (Anbieter: claude,
chatgpt, gemini, google …), `kind` (**warum** abgerufen wurde —
`user_directed` = ein Mensch hat seinen Assistenten gebeten, die Seite
zu öffnen, also ein Leser; `index`, `search`, `training`, `inspection`
und seit 2026-12-10 `seo` (die Crawler der SEO-Werkzeuge) =
Maschinen bauen einen Korpus), `path` und `status` (der Abruf wird
aufgezeichnet, nicht der erfolgreiche Lesevorgang — eine 404 ist ein
Signal, kein Seitenaufruf). Dazu seit 2026-08-28 das Event
`asset_fetch` für die Einzel-Abrufe der API — Buchstabe oder Wort als
SVG/JSON, Tafel-Ausschnitt — mit `asset`, `source` und `key`
(glyph_key bzw. angefragter Text): welche Buchstaben und Wörter
Assistenten zeigen wollten. Drei Fallen, die die Events schweigend
verschwinden lassen: ein Bot-User-Agent (→ Events laufen unter dem
neutralen `kurrentschrift-server/1.0`, die Identität steckt in den
Props), eine Hosting-IP als Besucher — Plausible verwirft
Google-Cloud-Adressen, und genau die ist auf dem Crawler-Pfad
`cf-connecting-ip` (→ nginx reicht den Crawler in `X-Forwarded-For`
durch, `visitor_ip` nimmt die ERSTE gültige weitergeleitete Adresse) —
und der Edge-Cache (→ `/seo-proxy` antwortet `no-store`, sonst zählt
nur der erste Abruf). Taxonomie `AI_AGENTS` wortgleich mit
anyplot. *Technisch, bis 2026-12-19:* `api/analytics.py`,
`api/request_context.py`, die Middleware `record_bot_fetch` in
`api/main.py`; aktiv nur in Produktion (`BOT_ANALYTICS` überschreibt). Von
alledem bleibt nur `AI_AGENTS`, jetzt die Anbieter-Tabelle der
Maschinenlese-Zeile. → frontend-stack.md §6, crawler-richtlinie.md §3

**Cloudflare-Urteil** *(verified bot category)* — ob Cloudflare
einen Abrufer als den Bot bestätigt hat, der er zu sein behauptet (IP/ASN
und User-Agent oder Signatur), und in welche Kategorie es ihn einordnet.
**Verifiziert** ist eine Bestätigung; **nicht verifiziert** ist kein Urteil
gegen den Abruf — WhatsApp und Signal holen eine Link-Vorschau vom Telefon
des Absenders, das kann niemand bestätigen. Ein Etikett, kein Filter.
Werte: Cloudflares 17 Kategorien, `verified` (das Free-Plan-Regelpaar
setzt keinen Kategorie-Namen; die Publikums-Faltung fällt dann auf `kind`
zurück) und `other` für einen Kategorie-String, den Cloudflare später
einführt. *Technisch:* die Transform-Rule `verified-bot-category` setzt
`X-Verified-Bot-Category` aus `cf.verified_bot_category` (S2, seit
2026-12-19); nginx kopiert es auf dem Crawler-Sprung in
`X-Prerender-Bot-Category`, aber nur neben einem `live`-Abruf
(`$hop_bot_category`, geschlossen über `$machine_category`; abseits der
Kante schreibt der Aufrufer den Header selbst) und neben dem
Sprung-Beweis; der gespiegelte Apex-Worker löscht die Urteils- und
Sprung-Header (wirksam nach S4). Gelesen von `api/verdict.py`
(`verified_category`) für die Maschinenlese-Zeile. → proposals/statistik-seite.md §3,
frontend-stack.md §6

**Sprung-Beweis** *(hop proof)* — der Header
`X-Prerender-Proof`, den nginx auf seinem Crawler-Sprung zur API mitschickt,
gefüllt aus dem eigenen Geheimnis `SEO_HOP_SECRET`. Nur mit ihm glaubt die
API die Sprung-Header `X-Prerender-Bot-Category` und `X-Prerender-Source`;
ohne ihn gilt ein `/seo-proxy`-Abruf als `synthetic` und zählt nie
öffentlich. Nötig, weil `/seo-proxy` vom Origin-Gate ausgenommen ist; das
Origin-Geheimnis taugt nicht, die Kante stempelt es auf jede Anfrage. anyplot
hat ihn nicht. *Technisch:* gesendet seit 2026-12-19 (`app/nginx.conf`
`@seo_proxy`, Wert aus `app/seo-hop.conf.template` als `$seo_hop_proof`,
ohne Geheimnis kein Header); geprüft von `api/verdict.py` (`hop_proven`,
zeitkonstant über `secret_matches()`; ein leeres oder fehlendes
Geheimnis passt nie, ein Byte ≥ 0x80 im Header macht `synthetic`, keine
500). Der Wert steht in keiner Zeile und keinem Log.
→ proposals/statistik-seite.md §3, frontend-stack.md §6

**Maschinenlese-Zeile** *(machine read line)* — eine
inhaltsfreie JSON-Zeile je Anfrage eines Crawlers oder KI-Assistenten,
geschrieben von der API oder von nginx (wer antwortet, schreibt): Anbieter,
Art (`kind`), Cloudflare-Urteil, Fläche, geschlossener Routenname, Status,
Herkunft (`live`/`synthetic`), auf einer bedienten Antwort die
geschlossenen Ids `source_id` und `glyph_key` — nie IP, User-Agent, Query,
Roh-Pfad oder das angefragte Wort. Einen HEAD-Vorabruf schreibt keiner.
Sie löst die Bot-Site ab. Öffentlich zählen (ab PR 5) nur `live`,
verifizierte, bediente Seiten-, Hüllen- und Asset-Abrufe in drei Publika,
dazu eine Zahl „nicht verifiziert". *Technisch (seit 2026-12-19):*
`api/machine_reads.py` (Modell `MachineRead`, Logger, `AUDIENCE_SQL`) mit
der Middleware `record_machine_read` in `api/main.py`, nur in Produktion;
`log_format machine_read` und die Maps `$machine_*` in `app/nginx.conf`;
anyplots Kette — stdout → Senke `machine-reads` → Log-Bucket (3650 Tage)
→ BigQuery `kurrentschrift.machine_reads_logs` → Views
`api/telemetry/views/` (S8). Gelesen (seit 2026-12-20, PR 5) von
`api/machine_reads_query.py` über BigQuerys REST-Weg, dedupliziert wie
die Basis-View (nginx' Zeile zuerst), für `GET /stats/machine-readers` und
die Anbieter-Matrix in `GET /stats/detail` (→ Statistik-Cache).
→ proposals/statistik-seite.md §4, frontend-stack.md §6

**Geteilter Link** *(link share)* — ein ausgeliefertes
Vorschaubild, das ein Messenger oder soziales Netz holt, wenn jemand einen
Link auf die Seite teilt; gezählt je Tag, Plattform (geschlossene Liste),
Cloudflare-Urteil, Seite und Herkunft. KI-Abrufer zählen als
Maschinenleser, nicht als Teilung; ein HEAD-Vorabruf zählt nicht, eine
304 schon. Öffentlich zählen nur `live`-Abrufe, nie die eigenen Proben
über den Roh-Origin. *Technisch (seit 2026-12-19, PR 4a):*
`https://api.kurrentschrift.ink/og/{page}.png` (`api/routers/og.py`,
`page` ein **Seiten-Schlüssel** aus `OG_PAGES` — `home`, `vergleichen`
für `/lesen/vergleichen` usw., kein Pfad) mit `Cache-Control: private,
no-store`, Tabelle `link_shares` (Migration `0033`, Modell `LinkShare`),
`api/shared_links.py` (`share_platform`, `record_share`; anyplot #13055).
Seit PR 4b (2026-12-20) zeigt `og:image` darauf: jede vorgerenderte Seite
auf ihren Schlüssel (`OG_PAGES` in `app/src/lib/seo/prerender.ts`, vom
Test gegen die Python-Tabelle gehalten), die SPA-Hülle auf `home`;
Impressum und 404 behalten das ungezählte `/og.png` des Apex. Gelesen
(seit 2026-12-20, PR 5) von `GET /stats/shared-links`: Hauptzahl sind die
verifizierten Abrufe, die unverifizierten stehen in einer eigenen Zahl und
werden nie hineingerechnet; `other` und `synthetic` nur in
`GET /stats/detail`. → proposals/statistik-seite.md §5

**Statistik-Cache** *(stats cache)* — wie lange die Zahlen der
Statistik-Routen gehalten werden, an zwei Stellen. An der Kante und im
Browser `STATS_CACHE` (`public, max-age=300,
stale-while-revalidate=3600`, `api/http.py`), aber nur auf einer
`ok`-Antwort; `not_configured` und `unavailable` gehen `private, no-store`
hinaus. Im Prozess `api/stats_cache.py` (Port von anyplots
`get_or_set_cache`): eine Kachel 1 h, danach die alte Antwort sofort und
eine Erneuerung im Hintergrund, nach 6 h verfallen; das Admin-Detail
600 s; je Schlüssel eine Abfrage zugleich, auf die ein kalter Abruf
höchstens 5 s wartet (`WAIT_S`); ein neuer UTC-Tag erneuert im
Hintergrund wie eine abgelaufene Stunde. Dazu die **negative
Kurz-Speicherung**: ein Fehler wird 45 s gemerkt (`RETRY_AFTER_S`, eine
nicht fertig gewordene BigQuery-Abfrage 5 min, ein von Plausible
abgewiesene Anfrage — 4xx außer 408 — 10 min, eine Ratenbremse so lange
`Retry-After` sagt),
so lange antwortet jeder Abruf `unavailable`, ohne BigQuery, Plausible
oder die Datenbank erneut zu fragen — anyplot merkt sich keinen Fehler.
Die Besuche-Kachel erneuert am neuen Tag der Plausible-Site-Zeitzone statt
am UTC-Tag.
→ proposals/statistik-seite.md §7, frontend-stack.md §6

**Engagierter Besuch** *(engaged visitor)* — ein Besucher, der
zehn Sekunden mit der Seite im Vordergrund war UND etwas getan hat (Maus
bewegt, gedrückt, geklickt, berührt, getippt, Mausrad), in beliebiger
Reihenfolge. Gezählt wird ja/nein und die Art, nie Inhalt. *Technisch:*
Plausible-Event `stayed_10s` mit `input=yes|no` und `actions`,
nicht-interaktiv, gesendet von `app/src/lib/analytics/plausible.ts` mit
`stay.ts`/`useStay.ts` aus anyplot (#13100, #13277); nichts auf `/admin*`.
Gelesen (seit 2026-12-20, PR 6) von `GET /stats/visitors`
(`api/plausible_visitors.py`): je Tag der Plausible-Site-Zeitzone die
eindeutigen Besucher mit `input=yes`, höchstens die Tagesbesucher. Ein Tag
vor `ENGAGED_SINCE` (2026-12-20, der erste volle Tag des Events) ist
**nicht gezählt** (`engaged: null`, nicht 0), ebenso jeder Tag, wenn die
Abfrage scheitert; die Summen zählen nur gezählte Tage
(`totals.counted_days`). Gezeigt (seit 2026-12-20, PR 7) in der
Besuche-Kachel der Statistik-Seite (§7), in endgültiger Form vom ersten Tag
an. → proposals/statistik-seite.md §6, frontend-stack.md §6

---

## §3 Mess- und Fit-Vokabular

**Pfeilhöhe** *(sagitta)* — wie weit ein Zug von der geraden Verbindung
seiner Endpunkte abweicht: der größte Abstand eines Punktes des Zuges zu
seiner **Sehne**, in x-Höhen. Das Verhältnis Pfeilhöhe/Sehne ist damit ein
maßstabsfreies Maß für „wie gebogen“ — 0 heißt Lineal-Strich. Zwei Stellen
im Projekt beziffern sie — beide von Hand, **kein Code rechnet sie**: die
Dissektion der Tafelzellen für den konkaven Anstrich der Apex-Klasse (t 0,180 ·
ſ 0,136 · k 0,187 · ß 0,175 xh; die Werte stehen als gemessene Zahlen im
Kommentarblock über `APEX_HANDOVER_MIN_RISE` in `core/compose.py` — die
Konstante selbst prüft den ANSTIEG des Zuges, nicht seine Pfeilhöhe), und die
humanbench-Wortrunde `sep05`, die damit beziffert hat, was das Auge an der
**Apex-Übergabe** verworfen hat (die erzeugte Übergabe kommt auf 0,001–0,002 xh
bei 1,67–1,84 xh Sehne). Seit `sep06` rechnet sie auch Code: als `bow_median` /
`bow_join` des **Unstetigkeits-Sensors**, über einer Sehne von zwei
Federbreiten — der Rettungsweg 2 der Runde 6 (`tintenfolger.md` §7.9),
gegangen.

**M4-Fit** — die elastische Anpassung eines Templates an echte Tinte:
Das kanonische Template wird auf das Skelett eines Vorkommens *gewarpt*,
wobei Strichstruktur und Ecken erhalten bleiben. Heißt so nach dem
Meilenstein M4 der MVP-Roadmap, in dem die Routine entstand — **nicht** zu
verwechseln mit der Kettenfit-Kennzahl M4 (unten).
*Technisch:* `core/fit.py::fit_template_to_instance` /
`fit_glyph_to_crop`, Tikhonov-regularisiert, L-BFGS-B mit analytischem
Gradienten.

**Tikhonov-Regularisierung** — der mathematische Trick, der einen Fit
davon abhält, sich beliebig zu verbiegen: zur Datenanpassung wird ein
Strafterm addiert, der große Abweichungen von der Ausgangsform bestraft.
Der Fit „darf sich anschmiegen, aber nicht verwandeln“. (Anderswo:
Ridge-Regression, L2-Regularisierung.)
*Technisch:* `REFINE_LAMBDA_REG` in `core/fit.py`.

**Skelett** *(skeleton)* — die auf ein Pixel Breite ausgedünnte Mittellinie
der Tinte (`skimage.skeletonize`). Zusammen mit der **EDT**
(*euclidean distance transform*, `distance_transform_edt`), die an jedem
Punkt den Abstand zum nächsten weißen Pixel = die halbe Strichbreite
liefert, sind das die beiden Kanäle, aus denen jede Messung kommt.

**Deckung** *(coverage)* — die Gegenrichtung des Fits: Nicht nur „liegt
mein Template auf Tinte?“ (das ist die Geometrie-Richtung), sondern „ist
jede Tinte von meinem Template erklärt?“. Ohne Deckungsterm kann ein Fit
sich auf einen Teilstrich zurückziehen und dort perfekt sitzen.
*Technisch:* Energien `e_geo` (Template → Skelett), `e_cov` (Skelett →
Template) und `e_wid` (Breiten); Konvergenz-Schwellen
`core/fit.py::CONVERGED_GEO_RMSE_UNITS` (0,08 xh) und
`CONVERGED_COVERAGE_RMSE_UNITS` (0,10 xh); Punktbudget
`MAX_COVERAGE_POINTS` (300 pro Glyphe).

**Deckungslücke** — der **Abzug**, den die Sütterlin-Natürlichkeitsmetrik
aus dem Deckungs-Gate bildet: `components.coverage = 1 − gate`. Höher =
schlechter, genau umgekehrt zur → Deckung und zum `gate` selbst.
**Wichtig für die Deutung:** Das Gate ist ein Produkt aus drei Faktoren
(`gate = dice · q_chamfer · q_geo`), die Lücke also ein
**zusammengesetzter** Abzug aus Überlappung (Dice), Randabstand
(Chamfer) und Mittellinien-Lage (Geo-RMSE) — **nicht** allein der Anteil
verfehlter Tinte. Ein hoher Wert sagt „das Tor ist zu", nicht welcher
der drei Faktoren es zugezogen hat; dafür stehen die Einzelmaße im
Diagnose-Block. Der eigene Name
(Autor-Entscheid 2026-09-03) löst eine Falle in der Werkbank auf: Im
Diagnose-Block standen „Deckung (IoU): 0.105“, „Deckungs-Gate: 0.01“ und
„Deckung 0.99“ drei Zeilen auseinander — dieselbe Größe einmal positiv
und einmal als Abzug, unter einem Wort; die 0.99 las sich wie eine
hervorragende Deckung und war der maximal mögliche Abzug. Seither heißt
**nur der Abzug** „Deckungslücke“; „Deckung (IoU)“ und „Deckungs-Gate“
behalten ihr Wort, weil sie die positive Richtung messen. Die Kurzform
auf den Buchstabenkarten trägt zusätzlich das Präfix „Abzüge:“, damit die
Zahlenreihe auch ohne die Balkenlegende ihre Richtung nennt.
*Technisch:* `core/quality_suetterlin.py` (`gate` → `components.coverage`);
Beschriftung `app/src/locales/de/wizard.ts` (`optimize.cat.coverage`),
Kurzform `app/src/sections/admin/quality/scoreParts.tsx`
(`ScoreBreakdownInline`). → qualitaetsmetrik.md §5

**Warp** — das elastische Verbiegen einer Form beim Fit (im Gegensatz zum
bloßen Verschieben). Merksatz aus der Ernte: **„shapes, not placements“**
— gespeichert werden zentrierte *Formen*; wo ein Buchstabe stand, ist ein
eigener, unregularisierter Parameterblock und darf nicht als Formfehler
bestraft werden.

**Rastersuchlauf · Platzierungsschranke** — vor dem elastischen Fit wird
ein Buchstabe durch eine begrenzte Gittersuche grob auf die Tinte
geschoben (±0,6 xh horizontal, ±0,20 xh vertikal:
`FIT_DX_UNITS`/`FIT_DY_UNITS` in `tools/pairlab/analyze.py`). Landet das
Optimum *auf* dem Rand dieses Fensters (`at_bound`), ist das ein
Warnzeichen: die richtige Stelle lag vermutlich außerhalb.

**Saat-Abstand · Saat-Versatz · Saat-Rest · Saat-Überschuss** *(seed
gap)* — wie weit die SAAT des Kettenfits von der Tinte der Platte
entfernt startet. Saat ist die komponierte Wortbahn nach der
Registrierung (die Chart-Anker an der komponierten Platzierung,
`chain._letter_spec`), und der Abstand zerfällt in zwei Hälften mit
verschiedenen Heilungen: der **Saat-Versatz** ist die
ganze-Buchstaben-Verschiebung, die der **Rastersuchlauf** für diesen
Buchstaben findet — ein reiner Platzierungsfehler, den der Slot-Block
des Lösers absorbieren kann, soweit `FIT_DX_UNITS`/`FIT_DY_UNITS`
reichen —, der **Saat-Rest** ist der Anker-Abstand, der nach dieser
besten Verschiebung bleibt: die Form des komponierten Buchstabens
gegen die Form der Hand, die keine Platzierung wegnimmt (das
komponierte `e` 1,32 xh breit gegen 0,65 xh der Hand). Anker, deren
Saat-Rest `core.fit.MAX_ANCHOR_DELTA` (0,75 xh) übersteigt, sind der
**Saat-Überschuss** — der Fehler, den der Löser formal nicht mehr
fahren kann. Berichts-Sensor, an kein Gate gebunden.
*Technisch:* `tools/pairlab/seedgap.py`
→ messjournal.md §14 („Kette K-G Saat-Registrierung `sep09`",
„Kette K-C `aug20`" Befund (d)) · proposals/tintenfolger.md §7.2

**t-Brücke** *(bar bridge, Nachtschleife `sep10`)* — die Kette plant ihre
Federzüge aus den Strichgrenzen der Buchstaben-Vorlage, und dort ist der
t-Balken ein eigener Strich; der Composer schreibt ihn seit Juli OHNE
Absetzen (`BAR_RETRACE_*`: Stamm vom Fuß zurück zum Balkenansatz). Bis zur
Nachtschleife setzte deshalb jede gefahrene Bahn am t-Fuß ab und begann
den Balken als neuen Zug (fechten: zwei Züge für ein Wort, das die Platte
in einem schreibt) — der Autor sah es zuerst („wieso startet beim t
überhaupt ein neuer Strich"). `chain._bridge_bar_strokes` fügt die
Brückenanker des Composers in den Plan ein, streicht den Strichbeginn und
macht Fuß und Balkenansatz zu Umkehrpunkten. Schalter `--bar-bridge`,
Vorgabe AUS.

**Saat-Form · Saat-Rampe** *(seed form, seed ramp)* — die zweite Hälfte
der Saat-Registrierung (→ Saat-Abstand): `--chain-seed grid-scale` sucht
je Slot nicht nur den Ort, sondern auch die x-BREITE des komponierten
Buchstabens (0,5–1,5, um seinen Eintritt skaliert), mit symmetrischem
Maß — Abstand der Proben zum Skelett PLUS Abstand der dem Buchstaben
gehörenden Skelettpixel zur nächsten Probe, damit ein Buchstabe nicht
auf einen Nachbarstamm zusammenfallen kann. Die Skalierung verschiebt
den Austritt, der komponierte Verbinder begann aber am alten — beim
Verschweißen entstand eine gerade **Sehne** durchs Papier, die der
Umkehr-Sensor nicht sieht (→ Papier-Strecke). Die **Saat-Rampe**
(`--seed-ramp`) lässt den Verbinder den Austritts-Versatz mitnehmen und
rampt ihn bis zum Eintritt des nächsten Buchstabens auf null.

**Saat-Korrespondenz** *(seed correspondence)* — die Zuordnung
Bahn → Tafelzeilen-ANKER, die die Strang-Dekodierung (→ Strang-Dekodierung)
ohnehin mitführt, und damit der Weg von einer dekodierten BAHN zu einem
Laufform-Vorkommen, ohne etwas über die Bogenlänge zu verteilen. Vier
Glieder: jeder Dekoder-Zustand kennt seine **Saat-Probe**; jede Saat-Probe
kennt ihr komponiertes Item und ihre Bruchteil-Stelle darin (`Seed.item`,
`Seed.pos` — die exakte Umkehr der Neuabtastung); jede Stelle im Item ist
eine Stelle in der 240er-Abtastung der Tafelzeile; und jeder Anker hat dort
seinen Sehnenlängen-Parameter (`core.template.SamplePlan`). Nur das dritte
Glied führt `core/compose.py` nicht Buch — es schneidet, verlängert und
verformt die Mittellinie — und wird deshalb nicht geschätzt, sondern je
Punkt BEWIESEN: das Item muss in einem lokalen Fenster das exakte affine
Bild seines Abtast-Stücks sein (`SLICE_TOL` 1e-6). Ein Anker ohne Beweis
oder ohne Saat auf der Tinte heißt **ungedeckt**; ein Slot mit einem
ungedeckten Anker wird als `tintenpfad_gap` verworfen statt halb gemessen.
*Technisch:* `tools/laufform/saatkorrespondenz.py`,
`tools.laufform.harvest --occurrences tintenpfad` (Messarm, Vorgabe `fit`,
nicht schreibbar) → messjournal.md §14 („Laufform A48 `sep13`"),
tintenfolger.md §7.11 (Weg 1 der Zeile „Vorkommen aus der
Tintenpfad-Bahn").

**Tinten-Klammer** *(ink clamp)* — ein zweiter, steiler quadratischer
Hinge auf demselben geglätteten Abstandsfeld wie `e_geo`, der erst jenseits
einer Federbreite vom Skelett greift (`--paper-weight W --paper-target
0,1`): eine Stützstelle IN der Tinte zahlt nichts, ein Ausflug ins Papier
weit mehr, als die Tikhonov-Zugkraft hält. Kein neues Datum, keine neue
Zuordnung, nur ein Preis. Allein wirkungslos, solange der Topologie-Wächter
die Runde verwirft (→ Tinten-Soll).

**Tinten-Soll** *(ink soll, `--soll-source ink`)* — die dritte Soll-Quelle
des Topologie-Wächters neben `init` und `composition`: eine Kreuzung, die
die Komposition zeichnet, zählt nur, wenn das Skelett der Tinte innerhalb
von 0,35 xh einen Verzweigungspunkt hat. Der Befund dahinter: das Tafel-e
bringt eine Schleife und damit eine Kreuzung mit, das e dieser Hand ist
eine Haarnadel ohne — und der Wächter mit Kompositions-Soll wies jede
Runde zurück, die die Bahn auf die Haarnadel legte, weil sie eine
Kreuzung „verlor", die die Tinte nie hatte. Retrace, Berührung und
Überlappung behalten das Kompositions-Soll; dazu kann die Tinte nichts
sagen.

**Unstetigkeits-Preis** *(kink price, `--kink-weight W --kink-cos 0,3`)*
— der Wahrnehmungs-Leitsatz des Autors (2026-09-06: unnatürlich ist ein
plötzlicher Richtungswechsel dort, wo der Duktus kein Ereignis hat) als
Term im Ziel: zwei aufeinanderfolgende Proben-Richtungen innerhalb eines
Federzuges, deren Kosinus unter `kink_cos` fällt, zahlen einen
quadratischen Hinge; die Umkehrpunkte der Vorlage, ihre Nachbarn und die
Absetzer sind ausgenommen. Dimensionslos, Gradient exakt durch beide
Segmente. Nimmt das Hin-und-Her heraus, das die Klammer in die Tinte
faltet. Die Sensor-Seite derselben Aussage ist der Unstetigkeits-Sensor
(§4).

**Formglätte** *(letter smoothness, `--letter-smooth W`)* — zweite
Differenzen der VERSCHIEBUNG eines Buchstabens gegen seine Saat, je
Federzug, als Term (`lsmooth`): die eigene Krümmung kostet nichts, nur das
Zittern, das der Löser hinzufügt. Gemessen in der Nachtschleife `sep11`
als **ehrliches Negativ**: etwas weniger Zittern in der Tinte (142 → 124
Tinten-Umkehren über zwölf Wörter), dafür mehr Bahn im Papier (24 → 34
Papier-Umkehren) — der Term ist ein zweiter Form-Prior, denn wer einen
Buchstaben auf anders geformte Tinte legt, muss genau die zweiten
Differenzen ändern, die er bestraft. Schalter bleibt AUS; Rettungsweg ist
weniger Freiheit statt mehr Strafe (ein Affin-Block je Buchstabe).

**Gauß-Verschiebung** *(affine registration seed, `--chain-seed affine`)* —
die Saat-Registrierung als Bildregistrierung, nach dem Bild des Autors
(2026-09-11: zwei Signale so lange übereinander schieben, bis die Differenz
minimal wird, in 2D, weil der Gleichzug-Strich der Platte eine Breite hat).
Je Buchstaben-Slot ist die komponierte Bahn das bewegliche Signal, die
eingefrorene Tintenmaske das feste; beide durch eine Gauß-Glocke fallender
Breite gelesen (4 → 2 → 1 px), und je Stufe wird eine Affinität um den
Eintrittspunkt — Schub, Dehnung x/y, Drehung, Scherung — mit Powell
gesucht. Symmetrisches Maß (Proben auf Tinte, Tintenpixel im Fenster nahe
einer Probe) plus weicher Prior auf die Einheit. `tools/pairlab/affinereg.py`;
die Kette säht dann `p' = Eintritt + A·(p − Eintritt) + t`, die Saat-Rampe
trägt den verschobenen Austritt in den Verbinder. Die erste Saat, mit der
fechten und unter ohne einen Papier-Ausflug auf der Tinte liegen.

**Kettenfit** *(chain fit)* — die Idee, **Buchstabe → Verbinder →
Buchstabe als EINE durchlaufende Feder** zu fitten statt als zwei
unabhängige Buchstaben plus nachträglich zerlegten Verbindungsstrich.
Motiv: Wo zwei Buchstaben sich berühren, liefert die nachträgliche
Zerlegung *gar nichts* — genau dort, wo verbundene Schrift am
verbundensten ist. Stufe A (Paar-Maßstab) ist gebaut und gemessen; Stufe B
(Wort-Maßstab) ist freigegeben. **Reine Messschicht, ändert kein
Rendering.** Auf der Duell-Seite trägt seit 2026-08-16 die GEWACHTE
Variante (Struktur-Wächter, Arm ⑨) das Label **Kette** — Owner-
Entscheid: fit-erfundene Kreuzungen sind nie richtig (→ Duell-Namen).
*Technisch:* `tools/pairlab/chain.py` + `chainbench.py`
→ uebergaenge-befund.md §5c · Issue #278

**Tintenfolger** *(ink follower)* — die Verfeinerungsstufe ÜBER
dem Kettenfit: der Kettenfit liefert Topologie, Strichfolge und
Kreuzungsauflösung als Initialisierung, dann wird die Form-Regularisierung
Richtung Vorlage GELÖST (der Tikhonov-Term wird im Rebuild zum
Proximal-Term relativ zum Chain-Optimum, kein Chart-Prior mehr) und die
Bahn dicht auf das gemessene Skelett gezogen — „Geometrie ganz aus der
Tinte, Ordnung ganz aus dem Prior“. Maßstab ist der nachgefahrene
**Referenzsatz** (§4), nie das eigene Residual. Kein neues System, kein
GPU, kein Fremdmodell; Ausgabe ist eine Wortbahn (Inspektionsschicht),
nie eine Messung. *Technisch:* `tools/pairlab/follow.py`
(`follow_word_chain`/`follow_case`, Gewichte PROVISORISCH bis zur
§14-Arm-Kalibrierung) — gebaut, heute die Route Kette; Standard-Folger der
Kampagne ist seit A45 (2026-09-12) der Tintenpfad (→ Duell-Namen)
→ proposals/tintenfolger.md · bildsynthese-und-stiftbahn.md §6

**Strang** *(strand)* — eine maximale glatte Kette des Skeletts, ohne
Prior: die Kanten des Skelettgraphen (`core.skeleton_graph`) nach dem
Ausdünnen der Sporne (Grad-1-Kanten kürzer als 0,15 xh), an jedem Knoten
durch die **glatteste Fortsetzung** gepaart — die Paarung der Kantenenden,
die Σ(1 + cos) über die Paare plus einen Stopp-Preis je ungepaartem Ende
minimiert (Brute Force über ≤ 8 Enden) — und entlang der Paarungen zu
Ketten gelaufen. Ein X, das zu zwei T's ausgedünnt ist, findet beide
Geradeaus-Paare an ihrem eigenen T; ein Haken (cos = 1) wird nie gepaart,
darum bleibt eine Spitze zwei Stränge, und die Bahn fährt zu ihrem Ende
und steigt per Brücke um. Mit `rail=subpixel` sitzt jeder Strangpixel
sub-pixel-genau auf der Strichachse: die EDT entlang der Normalen ist ein
ZELT (sie ist ein Abstand), sein Scheitel `(f(+1) − f(−1)) / 2` — eine
Lesung der Tinte, keine Glättung der Bahn. Gemessen (13 Schleifen-Zeilen,
Wurzel ccb036a5eb20): 3–16 Stränge je Wort, 49 Sporne, 0 zu dichte
Knoten. *Technisch:* `tools/pairlab/tintenpfad.py` (`strands_of`,
`best_matching`, `subpixel_rail`); der Strangsatz der Wurzel ist in
`tests/test_pairlab_tintenpfad.py` gepinnt

**Strang-Dekodierung** *(strand decode, `python -m tools.pairlab.tintenpfad`)*
— der **Tintenpfad**-Folger, Tinte zuerst, Buchstaben danach: die
komponierte Saat (je Slot Gauß-verschoben) wird in Schreibreihenfolge
abgetastet und per Viterbi durch die Stränge dekodiert. Zustände sind
Strangpixel × Laufrichtung plus PAPIER; die Emission bepreist Abstand und
Tangentenabweichung; die Übergänge eine monotone Fahrt je Pixel (nie ein
Pixel doppelt gelegt), einen Haken auf demselben Strang einmal, einen
Sprung auf einen anderen Strang innerhalb 0,35 xh nach Lücke und Drehung,
jedes Ein- und Aussteigen ins Papier (die Wurmloch-Schließung: ohne den
Preis lässt sich ein Strang durchs Papier teleportieren, gemessen an
`das`). Hin-und-zurück-Sprünge (Strang verlassen und binnen 12 Proben
ohne Nettoweg wieder betreten) werden nach jedem Durchgang verboten und
neu dekodiert (Hysterese). Jeder emittierte Pixel erbt den Slot der
Saat-Probe, die ihn dekodiert hat — die Buchstabenzuordnung IST die
Ausrichtung (`meta.letter_spans`, danach gegen eine monotone DTW geprüft:
`label_agreement`). Es gibt keine Anker und kein Verschiebungsfeld: die
einzigen freien Größen sind diskret — welcher Strang, welche Richtung, wo
abgesetzt wird — und jede bewegt einen ganzen Strang. Ausgabe: die
Strangpixel als Schiene, tangentenstetige Hermite-Brücken an Sprüngen
(seitlich UND über die Enden hinaus gekappt), bogenlängen-gleich neu
abgetastet; die Sensoren je Wort in `meta.tintenpfad`. *Technisch:*
`decode`, `decode_with_hysteresis`, `assemble`, `TintenpfadWeights`
(eingefroren, `asdict` im Artefakt; `--legacy-p5` = die Prototyp-Zeile)
→ werkzeuge.md; erstes Artefakt unter `temp/wellen-sep11/` (kein
§14-Eintrag, keine Adoption). *Arme der Runde `sep11`* (je `--weight`,
Vorgabe AUS, Artefakte unter `temp/tintenpfad-sep11/`): `tip_read=1` —
die **Spitzen-Lesung**, ein freies Laufende wird den Strang entlang und
dann auf dem EDT-Kamm weitergelesen, bis die eingefrorene Tintenmaske
endet (kein fester Betrag, die Maske ist der Stopp); `rail=tentfit` mit
`edt_upsample=4` — der **Normalen-Fit**, ein Kleinste-Quadrate-Zelt über
±2 px auf einem vierfach feineren Raster derselben Distanztransformation,
Bewegung nur entlang der Normalen, kein Tiefpass; `ink_bridge_xh=1.0` —
die **Tinten-Brücke**, ein Dekoder-Absetzer wird nur dort zur Sehne, wo der
Grauwert über die Lücke blasse Tinte unter Papierniveau liest. Gemessen
und AUS geblieben: `stub_xh` (Stummel-Filter, bewegt keinen Strich) und
die Doppelstrich-Evidenz am ß-Stamm (`ride_back_ink_ratio`, feuert auf
der Tafel nie: Stämme lesen 1,0–1,3 Federbreiten). *Arme der Ecken-Runde
(`sep12`, dieselbe Regel, Artefakte unter `temp/tintenpfad-sep11/ecken/`):*
`hairpin_tip=1` — die **Haken-Spitze**, an jedem Haken auf einem Strang
wird die Spitze wie ein Laufende gelesen, Strangrest und Kamm-Walk bis zum
Maskenende, hin und zurück (die abgeschnittene Ecke am Umkehrpunkt war die
Ausdünnung, die eine halbe Feder vor der Tintenspitze endet); `ride_back=1`
— **Rückfahrt statt Absetzen**, ein Saat-Absetzer, dessen Landung hinter
der Feder auf ihrem eigenen Strang liegt, wird über dieselbe Schiene
zurückgefahren (der ß-Stamm hinunter und hinauf, wie die Hand schreibt;
ohne Tinten-Evidenz eine reine Dekoder-Regel); `tip_grey_stop=1` — der
**Grauwert-Stopp**, jeder Spitzen-Walk (Laufenden und Haken) endet einen
Schritt, bevor der Grauwert des Crops Papier liest, der Papier-Test des
Umkehr-Sensors als zweite Lesung neben der Maske; `self_jump=1` — der
**Selbstsprung**, der Dekoder darf einen Knoten passieren, den sein Strang
zweimal besucht (die zwei Absetzer des Normalen-Fits in `will` und
`Galoppieren`). Gemessen auf eigenem Zweig (`tintenpfad-ecken-ecke-statt-bogen`)
und NICHT ausgeliefert: **Ecke statt Bogen** (eine Ecke statt einer
Hermite-Schlaufe bei gegenläufigen Tangenten) feuert auf der Tafel nie,
die schärfste Übergangs-Kosinus ist −0,43 — die gesehenen Schlaufen waren
abgeschnittene Haken. Seit `sep11` eine eigene
Route mit Verfahrensseite (→ Duell-Namen, verfahren-tintenpfad.md).
**Stand seit dem Autor-Entscheid A45 (2026-09-12): adoptiert** — die
erklärte Acht-Schalter-Konfiguration (`tip_read` · `rail=tentfit` ·
`edt_upsample=4` · `ink_bridge_xh=1.0` · `hairpin_tip` · `ride_back` ·
`tip_grey_stop` · `self_jump`) ist die VORGABE von `TintenpfadWeights`
und der Tintenpfad der Standard-Folger der Kampagne; der Stand, gegen den
die Arme von `sep11`/`sep12` gemessen wurden, bleibt als GANZE
Konfiguration reproduzierbar (`--legacy-p6`, die Prototyp-Zeile
`--legacy-p5`) — §14 „Welle `sep11`", „Tintenpfad-Arme `sep11`" und
„Tintenpfad-Adoption `sep12`"

**Spitzenregel** *(tip rule, `python -m tools.pairlab.tip_rule`)* — die Stufe
NACH dem Folger, die den Weg an Spitzen und Kreuzungen neu legt. Dort
laufen zwei Striche ineinander, und die Mittelachse der Tinte, die der
Tintenpfad fährt, ist nicht mehr der Weg der Feder: An der Spitze kehrt sie
zu früh um, an der Kreuzung zieht sie beide Striche zueinander. Die Regel
misstraut dem Weg nahe an Verzweigungen des Skeletts, wo die Tinte breiter
als die Feder ist und an abgerundeten Ecken, und legt diese Stellen aus den
sauberen Strichen daneben neu, glatt durch eine Kreuzung oder mit einer Ecke
eine halbe Federbreite vor dem Tintenende. Gewählt wird die Linie, deren
federbreiter Strich die Tinte am besten trifft. Reihenfolge und Absetzer
bleiben die des Folgers, und keine neue Linie darf ein Stück Papier auf der
anderen Seite passieren. Was sie nicht kann: eigene Fehler erkennen,
ausgelassene Striche ergänzen, zugelaufene Schlaufen öffnen. Auf der Platte
bestanden (2027-01-02), auf der eigenen Hand ungeprüft. *Technisch:*
`TipRuleWeights`, `relay_word`, `passes_other_side`; liest eine
Kandidaten-Datei und schreibt eine neue → messjournal.md §14 „Spitzenregel
`jan02`"

**Wellen-Basis** *(wave basis, `--wave-spacing`)* — die Physik-Bedingung
des Autors („die Punkte können sich nur wie eine Welle zusammenhängend
verschieben", 2026-09-11) als PARAMETERRAUM statt als Preis: im
Kettenlöser werden die freien Anker-Deltas als `deltas = B @ c` neu
parametrisiert, B eine geklemmte kubische B-Spline-Entwurfsmatrix über die
Bogenlänge der Saat, ein Block je Pen-Zug, stetig über eine Buchstaben-Naht
AUSSER bei einem Retrace-Buchstaben (dem t-Balken): dessen Schlusszug endet
seinen eigenen Block an der Naht, und der Block, der danach weiterläuft,
ist an dieselbe Naht zurückverankert; sonst geschnitten nur an
buchstaben-internen `stroke_starts` (Knoten alle Δs 0,25 xh, Leiter
0,16/0,35). Nur `unpack`/`_pack` ändern sich, jeder
Energieterm und Wächter liest weiter je Anker, der Gradient ist die exakte
Kettenregel Bᵀg — ein Ein-Anker-Zacken ist damit nicht darstellbar, kein
Strafterm bepreist ihn. Hook A der Welle-Runde; gemessen `sep11` als
**ehrliches Teil-Negativ**: Zacken −78 %, Papier-Strecke −54 %, aber
Tinten-Umkehren +23 % und `das` +0,0782 — ein kohärentes Feld repariert
eine falsche Saat nicht punktweise. Trägt auch die Bogenlängen-Variante
`--wave-arc seed` (Anker über der Kette-Saat statt über der laufend
gedehnten aktuellen Bahn — repariert die Rundenkomposition der Dehnung,
nicht die Umkehrungen). *Technisch:* im Repo seit `sep13` als Baustein
(kein Zweig mehr — der Autor will das Verfahren behalten, nicht
adoptieren), `tools/pairlab/chain.py`
(`_wave_basis`/`_wave_block_rows`/`_wave_column_bounds`/`wave_report`/
`pin_free_anchors`, `build_chain_problem(wave_spacing=…,
wave_arc_anchors=…)`, `_ChainProblem.unpack`/`_pack`),
`tools/pairlab/follow.py` (`--wave-spacing`/`--wave-arc`/`--wave-report`);
**Vorgabe AUS** (`wave_spacing=0.0`), die Kette bleibt bei
Standardaufrufen byte-identisch. Der Vorfahr im Repo ist der
Spline-Basis-Median von LF11 (`core/aggregate.py`) → messjournal.md §14
„Welle `sep11`", research/wellen-recherche.md §2

**Schlange** *(snake follower, `tools/pairlab/schlange.py`)* — der
Folger als elastische Kurve NEBEN der Kette (Hook B der Welle-Runde): jeder
Stift-unten-Lauf wird nach der Assembler-Regel zu EINER Kurve
verschweißt, bei h 0,8 px abgetastet (Duktus-Ecken als Bruchknoten) und
mit dem semi-impliziten Schritt `x += τ·(I + ℓ⁴·D2ᵀD2)⁻¹·(F_img + F_cov +
F_home + F_bend)` über eine σ-Leiter 2 → 1 px entwickelt. Die Kohärenz
kommt aus drei Mechanismen: dem Sobolev-/Metrik-Schritt (eine METRIK, die
den Weg ändert, nicht die Fixpunkte — Kass–Witkin–Terzopoulos,
Sundaramoorthi), der Bogenlängen-Reparametrisierung und der
Biege-Energie β_e mit freier Eckenzeile. Gemessen `sep11` als **ehrliches
Teil-Negativ**: Zickzack je xh 3,718 → 0,009 (der beste Physik-Wert der
Runde, Ablation: die Metrik ist der Mechanismus), Papier-Umkehr 18 → 0,
aber das Lineal verloren (dev-19 0,045881 → 0,051445, 6 : 13) an drei
benannten Klassen (das-Becken, muß/ß, Kapitale/W); 18 gestrandete
Diakritika. *Technisch:* seit `sep12` im Repo unter `tools/pairlab/schlange.py`
als eigenständiger Baustein (Zweig `wellen-schlange`, unadoptiert, kein
Schalter im bestehenden Code) — **die Zahlen oben sind Geschichte, nicht das
eingecheckte Modul**: die Review-Runde hat danach einen echten Ecken-Index-Fehler
in `seed_curve` behoben (geteilte und ungeteilte Naht hatten ihre
Bogenlängen-Versätze vertauscht), weshalb der Stand im Repo sie nicht mehr
reproduziert (`das` 625 statt der gemessenen 600 Strichpunkte) und ein
Nachmessen aussteht;
Aufruf `OPENBLAS_NUM_THREADS=1
OMP_NUM_THREADS=1 uv run python -m tools.pairlab.schlange --set words --jobs 2
--candidate-out <dir>/cand.json --json <dir>/schlange.json --expect-root
<digest> <wort …>`; erklärte Einstellung ℓ 7 · β_e 64 (regelkonform wäre 16) ·
`cov_soft_k 4` als Schalter → messjournal.md §14 „Welle `sep11`",
research/wellen-recherche.md §3

**Fremdtinte** *(foreign ink)* — Tinte im Wort-Crop, die das Wort nie
geschrieben hat und die die eingefrorene Binarisierung trotzdem behält:
Papierflecken, **Durchschein** der Rückseite (Galoppieren: sechs
Fragmente, halb so dunkel wie die Schrift), Reste der Nachbarzeile.
Für den Kettenfit/Folger ist jede solche Komponente zugleich Zugfeld-
Magnet und Coverage-Ziel — die Nadeln „ins Papier" (zwei w-Fuß,
Galoppieren) enden messbar darauf. Gemessener Fund (2026-08-20, 90
Nicht-Haupt-Komponenten der 63 Fixtures): FLÄCHE trennt Fremdtinte nicht
von echten Marken, DUNKELHEIT trennt vollständig (rel 0,74–0,92 gegen
0,01–0,38). Nicht zu verwechseln mit der **eigenen Marke** als Magnet
(die-2: der i-Punkt zieht die Körperbahn) — dunkel, echt, und vom
Darkness-Filter bewusst behalten. **Satzzeichen der Platte sind
derselbe Fall am LINEAL statt am Fit:** ein Komma hinter dem Wort ist
Tinte, die kein Buchstabe erzeugen kann, und wandert per `exclude` aus
der Referenz — für `regieren` seit `aug31` (§15), für `Gewehr`,
`Zügel`, `streiten` und `a22-dank` seit `sep07` (messjournal.md §14
„Komma-Ausschluss `sep07`"). Nachbarwort, Unterlänge der Zeile darüber
und der eigene Anstrich bleiben: messbarer Zusammenhang bzw. Tinte,
die der Renderer ohnehin erzeugt. *Technisch:*
`tools/pairlab/ink_evidence.py` (Fit) ·
`core/word_metric.py::clear_excluded` (Lineal) → messjournal.md §14
„Kette K-C" / „Komma-Ausschluss `sep07`"

**Tinten-Evidenz-Maske** *(ink-evidence mask, Kette K-C)* — die Maßnahme
gegen Fremdtinte: vor Seed-Fenstern und Solve wird jede Nicht-Haupt-
Komponente der Maske, deren Median-Grau näher am Papier als an der
Haupttinte liegt (`paper_fraction` 0,5 = Mitte der gemessenen Lücke, kein
Knopf), aus `skel` und `width_map` des Falls gelöscht; die größte
Komponente ist das Wort und bleibt immer. Aus — oder nichts zu droppen —
heißt derselbe `WordCase` (Identität), darum sind Wörter ohne Fremdtinte
byte-identisch. Ändert NUR, was den Fit zieht; das Bench-Lineal
(`ref_mask`, AIoU, Zähler) bleibt eingefroren — die Torpfosten stehen.
Nach dem aug20-Sechs-Gates-Pass und dem Autor-Go als **Kette v4**
adoptiert (`aug21`): `FollowWeights.ink_evidence` und
`HarvestOptions.ink_evidence` sind seither DEFAULT an (auch im
`chain`-Provider des Tracebench); Archäologie-Pfad `--no-ink-evidence`
bzw. `ink_evidence=False` = der Vor-v4-Stand, byte-identisch.
Drop-Liste je Wort in `meta.ink_evidence`. *Technisch:*
`tools/pairlab/ink_evidence.py`, Einsatz in `follow_derived` und
`harvest.chain_word_strokes` → messjournal.md §14 „Kette K-C"
(Messung) + „Kette v4" (Re-Baseline)

**Tinten-Zuweisung per Strecke** *(per-stroke ink assignment, Kette
K-E)* — der Autor-Ansatz nach K-C: nicht WELCHE Tinte zieht, sondern
WEN sie ziehen darf. Heute sehen alle Samples eines Ketten-Runs EIN
Distanzfeld und EINEN Coverage-Topf — jede Tinte zieht das nächste
Sample, egal zu welcher Strecke (Strich) es gehört; so zieht in
die-2 der eigene i-Punkt die d-Schleife (die V-Nadel), und dasselbe
plattgezogen ist der Verdacht hinter den verbliebenen unechten
Retrace-Zonen an kleinen Kringeln. Stufe 1 = Marken-Claim-Trennung
(eindeutige Zuweisung per Duktus); Stufe 2 = Kringel (braucht den
Duktus-Prior als Verbrauchs-Zuordnung: jeder Tinten-Punkt wird von
genau einer Strecke verbraucht), nur bei haltender Stufe 1.
*Gemessen `aug21` (K-E1 + Ein-Faktor-Konversion K-E2): beide per
aiou-Gate verworfen* — die benannten Ziele heilen (die-2s V-Nadel
weg), aber vier diffuse Körper-Deckungs-Risse hängen an denselben
Kanälen wie die Heilung; Stufe 2 nicht eröffnet, Wege §7.9
(humanbench · Distanzfeld-NUR-Claim). *Technisch:*
`tools/pairlab/chain.py` (Feld-Aufbau in
`fit_word_chain`/`_prepare_fields`) → messjournal.md §14
„Kette K-E"/„Kette K-E2", tintenfolger.md §7.3 A9/K-E

**Marken-Claim-Trennung** *(mark-claim separation, K-E Stufe 1)* —
die eindeutige Hälfte der Tinten-Zuweisung per Strecke: eine
Marken-Strecke (Strich eines Buchstaben-Segments, dessen Init das
Assembler-Kriterium `diacritic_stroke_units` erfüllt — i-Punkt,
u-Bogen; der t-Querbalken nicht) CLAIMT die dunkle
Nicht-Haupt-Komponente im 0,6-xh-Marken-Radius des Lineals. Ein
Claim schaltet beide Zug-Kanäle um: die Komponente verlässt Feld und
Coverage-Topf der Körper-Samples, die Marken-Samples lesen
ausschließlich ihre Komponente. Ohne Claim ändert sich nichts —
Marken ohne Tinte suchen wie heute, Körper-Bruchstücke bleiben
Körper-Evidenz. EIN Knopf `mark_claim` (`--mark-claim`), nach den
`aug21`-Messungen (K-E1 · K-E2) declared-off geblieben — verworfen
per aiou-Gate bei spektakulärer die-2-Heilung; der Code trägt die
K-E2-Form (Breitenfelder ungeteilt). *Technisch:*
`tools/pairlab/chain.py`, Knopf in `FollowWeights`/`HarvestOptions`
→ messjournal.md §14 „Kette K-E"/„Kette K-E2"

**Topologie-Wächter** *(structure guard)* — Arm ⑨ des Tintenfolgers:
eine Runden-AKZEPTANZREGEL statt einer Kraft. Vor der ersten Runde
wird das Struktur-Budget der Initialisierung gemessen (die
v2.1-Klassenzählung Kreuzungen · Retrace-Zonen · Berührungen ·
Überlagerungen, mit den Zählern des Lineals auf der assemblierten
Bahn); eine gelöste Runde wird nur akzeptiert, wenn keine Klassenzahl
ihr Budget übersteigt — sonst wird sie mit halbierten Reisebudgets neu
gelöst (höchstens zweimal) und danach auf die Vorrunden-Geometrie
zurückgewiesen (`structure_rejected`). Trennt die Distanz-Gewinne des
Form-Release von seinen Struktur-Erfindungen, statt beide gemeinsam am
Veto scheitern zu lassen; der Owner-Satz dahinter: Kringel, Kreuzungen
und Retraces sind duktus-fix. *Technisch:*
`tools/pairlab/follow.py::structure_class_counts` +
`FollowWeights.structure_guard` (default False = byte-identisch),
`STRUCTURE_GUARD_MAX_RETRIES` → messjournal.md §14 (Arm ⑨).
Nicht zu verwechseln mit dem **Laufform-Topologie-Wächter** (unten) —
gleicher Geist (Duktus-Topologie ist unantastbar), andere Schicht.

**zonale Rückweisung** *(`zonal`, K0-Z)* — die Reparatur des
Topologie-Wächters an seiner teuersten Eigenschaft: er verwirft eine
Runde **atomar**. Eine Runde bündelt aber oft eine erlaubte
Soll-Reparatur mit einer verbotenen Erfindung, und beim Voll-Revert
fällt die Reparatur mit. Die zonale Rückweisung lokalisiert stattdessen
die Verletzungen (Positions-Diff gegen die Vorrunde), pinnt die Anker im
Radius **0,55 xh** um jede und löst EINMAL nach — der Rest der Runde
bleibt. `guard_outcome` protokolliert je Wort, was passierte
(`accept` · `zonal` · `revert-init`), und genau daran ist die Wirkung
belegt: 26 der 31 bewegten Wörter waren unter dem alten Wächter ein
Runde-1-Rollback auf den Init. Radius 0 reproduziert das alte
Verhalten byte-identisch. *Technisch:*
`tools/pairlab/follow.py`, `--structure-guard-zone <xh>`,
`FollowWeights.structure_guard_zone_units` (Default 0,55 seit Kette v5)
→ messjournal.md §14 „Kette K0-Z `aug20`“ und „Kette v5 `aug26`“

**Ratsche** *(Ratschen-Budget, `structure_guard_ratchet`, K0-Z-R)* —
die zweite Reparatur derselben Schicht: das Struktur-Budget des
Wächters bleibt nicht auf dem Stand der Initialisierung stehen, sondern
**zieht nach jeder akzeptierten Runde Richtung Soll nach** — wie eine
Ratsche, die nur in eine Richtung greift. Ohne sie darf eine Runde eine
Klassenzahl beliebig oft wieder verschlechtern, solange sie unter dem
alten Init-Budget bleibt; mit ihr ist jeder erreichte Struktur-Gewinn
die neue Obergrenze. Zusammen mit der zonalen Rückweisung und dem
Kompositions-Soll bildet sie den Wächter-Stack, der seit Kette v5
(`aug26`) der Default ist. *Technisch:*
`tools/pairlab/follow.py`, `--no-structure-guard-ratchet` schaltet sie
ab → messjournal.md §14 „Kette K0-Z-R `aug20`“ und „Kette K0-S
`aug21`“

**Schienen-Auslauf** *(tail runout)* — die erste adoptierte Konstante
der Route Lotse und ein Owner-Fund, kein geplanter Arm: am ENDE eines
Wortes hört die Tinte auf, aber die Karte läuft weiter; ohne Deckel
folgt der Ritt der Karte ins Leere und schleppt einen Schwanz hinter
sich her. Der Auslauf begrenzt, wie weit der Ritt nach dem letzten
Tinten-Sample noch der Karte folgen darf. Adoptiert bei **1,0** —
er allein senkte den dtw-Median der Route von 0,119 auf 0,101 und ein
Einzelwort von 0,343 auf 0,087. *Technisch:*
`tools/inkpilot/pilot.py::TAIL_RUNOUT_MAX_UNITS` →
messjournal.md §14 „Route Lotse `aug16`“, Ledger:
verfahren-lotse.md

**Laufform-Topologie-Wächter** *(LF2)* — die Schichtungs-Regel auf der
Laufform-Ebene: eine Laufform-Zeile, die eine GEZÄHLTE Chart-Kreuzung
ihres Glyphen löscht, überschreibt den Duktus-Prior statt ihn zu
weiten und wird nicht komponiert (Fallback rohe Chart-Form). Der
`aug19`-Sweep fand genau zwei gespeicherte Verlierer (h: 2 → 0 in
jedem Slot · p: 1 → 0) und der LF1-Lauf einen frischen (G-Draft) —
der rohe Anker-Median bügelt Schleifenschlüsse glatt
(„Median-Verengung": der Annäherungs-Spalt der Schenkel schrumpft,
und der v2.1-Retrace-Filter kippt das tangentiale X). Als
Voll-Entfernung gemessen und verworfen (Tinten-Preis, Marken-Kipp);
als WRITE-PATH-Prinzip bleibt er stehen. → messjournal.md §14
(„Laufform LF2"), Nachfolger: Topologie-Reparatur (LF3)

**Topologie-Reparatur** *(Chart-Rückblendung, LF3)* — die Konversion
des Laufform-Topologie-Wächters von Filter zu Konstruktion: verliert
eine Laufform-Form (gespeicherte Zeile oder Lücken-Draft) eine
gezählte Chart-Kreuzung, blenden die Anker im festen 0,5-xh-Fenster
um die verlorene Kreuzung minimal zur Chart-Geometrie zurück —
`t` per Bisektion als kleinstes t ∈ [0, 1], das die Zählung
wiederherstellt (linearer Falloff, deterministisch); scheitert auch
t = 1, fällt das Glyph auf die Chart-Form zurück. Breite bleibt
Laufform, Topologie bleibt Chart. → messjournal.md §14
(„Laufform LF3")

**Junction-Verschiebung** *(junction displacement)* — der dokumentierte
Fehler des Skelett-Branch-Points als Kreuzungs-Marke: Thinning
verschiebt ihn um bis zu die lokale Strichbreite (±2–4 px bei xh ≈ 30)
und spaltet eine echte Kreuzung oft in ZWEI Y-Junctions, deren Brücke
1,2–1,7 Strichbreiten lang ist (auf den Dev-Wörtern gemessen). Ein Term,
der eine Bahn-Kreuzung auf den rohen Branch-Point zieht, zieht sie
deshalb an die falsche Stelle. → das extrapolierte Landmark-Ziel.

**extrapoliertes Landmark-Ziel** — die Korrektur der
Junction-Verschiebung im Tintenfolger: Um den Branch-Point werden die
einlaufenden Skelett-Äste GEODÄTISCH verfolgt (Dijkstra auf dem
Skelett, Junction-Cluster absorbiert, Konfluenzen blockiert statt
verschweißt — die euklidische Annulus-Variante verschweißt auf
kursiver Tinte die Schenkel), der junction-verzerrte Kern (2×
Halbbreite) ausgeschlossen, je Ast eine TLS-Richtung gefittet, Äste
per Gute-Fortsetzung gepaart (Krümmungs-basierte Toleranz) und der
Schnittpunkt der Fortsetzungen als Ziel genommen — mit isotroper
Unsicherheit ≈ lokale Halbbreite als 1/σ²-Gewicht (Pre-Whitening des
bestehenden Operators, kein neuer Term). Verweigert ehrlich:
Touch-Points (2 Schenkel) und T-Junctions (3) sind BY DESIGN keine
Kreuzungsziele — auf den Dev-Wörtern sind das 12 von 21
Korrespondenzen (→ die Korrespondenz-Kappe), die Kappe jedes
Landmark-Effekts, solange die Korrespondenz nicht klassenbewusst wird.
*Technisch:* `tools/pairlab/follow.py::extrapolated_targets`
→ messjournal.md §14 (Arm ⑥)

**Korrespondenz-Kappe** — der Befund, der die Arme ⑤/⑥ des
Tintenfolgers überragt: 12 der 21 Landmark-Korrespondenzen der
Dev-Wörter zeigen auf Tinte, die GAR KEINE Kreuzung trägt (5
Touch-Points, 7 T-Junctions) — die BAHN kreuzt sich dort, die Tinte
berührt sich nur. Solange die Korrespondenz diese Klassen nicht kennt,
zieht jeder Landmark-Zug an der Hälfte der Ziele in eine Struktur, die
es nicht gibt; das deckelt jeden möglichen Effekt des Terms, wie stark
er auch gewichtet wird. → die klassenbewusste Korrespondenz.
*Technisch:* messjournal.md §14 (Arme ⑤+⑥, `aug14`)

**klassenbewusste Korrespondenz** — die vorregistrierte Antwort auf die
Korrespondenz-Kappe (Arm ⑥b): die Landmark-Korrespondenz kennt die
KLASSE ihres Tinten-Ziels. Zeilen, deren Verfeinerungsgrund eine
By-Design-Nichtkreuzung der Tinte ist (`touch_point` · `t_junction`),
bekommen Gewicht 0 über das bestehende Pre-Whitening (√w skaliert
Operator-Zeile UND Ziel — die Zeile zieht nichts und kostet nichts),
statt weiter am rohen Branch-Point zu ziehen; die 1/σ²-Gewichte der
überlebenden Zeilen renormieren auf Mittel 1. Die Walk-Fehlschläge
(`few_branches` · `no_continuation_pair` · …) bleiben Ziele — dort KANN
die Tinte eine Kreuzung tragen. Folger-seitig; `chain.py` und die
eingefrorene `landmarks.py` bleiben unberührt. *Technisch:*
`tools/pairlab/follow.py::classed_targets` (Modus
`extrapolated_classed`), `LANDMARK_NONCROSSING_REASONS`
→ messjournal.md §14 (Arm ⑥b)

**Retrace-Guard** — die Ausnahme im Tintenfolger, die dessen blinden
Fleck deckt: Über doppelt beschriebener Tinte belohnen BEIDE Datenterme
den Kollaps zweier Pässe auf eine Linie (Reverse-Coverage ist von einem
Pass befriedigt, der Ridge-Pull von beiden auf dem Grat), und das
Einzige, was sie unterscheidet, ist der Form-Prior — den die Stufe
gerade löst. Der Guard erkennt Retrace-Zonen deshalb auf der
INIT-Bahn (derselbe Detektor wie der tracebench-Zähler) und lässt die
betroffenen Anker ihr VOLLES Chain-λ behalten, als per-Anker-
Reg-Gewicht statt als Bound — nur so koexistiert λ_prox = 0 (die erste
Sprosse von Arm ①) mit stehendem Guard. `--no-retrace-guard` existiert,
um den Guard selbst zu MESSEN, nie als Betriebsmodus. *Technisch:*
`tools/pairlab/follow.py::apply_retrace_guard` →
proposals/tintenfolger.md §3

**Iterationsdeckel** *(iteration cap)* — die Obergrenze, wie viele
Optimierungsschritte ein Fit machen darf, bevor er abgebrochen wird. Klingt
nach einer Sicherheitsleine, ist aber eine stille Falle: Wird der Deckel
erreicht, *meldet* der Optimierer trotzdem ein Ergebnis — nur ist es eine
Momentaufnahme eines noch laufenden Abstiegs, kein konvergiertes Resultat.
Solche Zwischenstände fallen durch das Konvergenz-Gate, ihr Vorkommen wird
verworfen, und **wo genau der Abbruch landet, verschiebt sich mit dem
Startwert** — daher waren Ernten über eine Init-Änderung hinweg nicht
reproduzierbar. Lehre: Ein Fit-Ergebnis ist erst dann eines, wenn man weiß,
*warum* der Solver aufgehört hat.
Merkregel: Ein Deckel, der überhaupt bindet, ist der falsche Knopf — der
Solver hört ohnehin bei seinem eigenen Kriterium auf, also kostet ein hoher
Deckel nur dort etwas, wo er gebraucht wird.
*Technisch:* der Kettenfit hat mit `CHAIN_MAX_ITER` (Default 8100) ein
EIGENES Budget statt `core.fit.DEFAULT_MAX_ITER` (300) — 300 ist ein
Pro-Glyph-Budget, eine Wortkette trägt ~820 freie Parameter. Gemessen
(Median 1211 Iterationen, p90 2518, Maximum 4215): bei 300 war der Deckel in
91 % der Solves der bindende Stopp, bei 2700 in 10 %, bei 8100 in keinem —
für +5 % Rechenzeit, ohne dass sich ein einziges Gate-Urteil ändert.
`fit_meta["hit_iteration_cap"]` und die Spalte im `--diag-csv` machen den
Zustand lesbar; `KS_CHAIN_MAX_ITER` sweept ihn.

**Überlappungsterm** *(overlap term, Exklusivität)* — der Energieterm des
Kettenfits, der die physikalische Aussage kodiert: **eine Feder schreibt
denselben Zug nicht zweimal.** Nötig wurde er durch einen Befund der
Runde 2: Das Objektiv prüfte die *Vereinigung* aller Segmente gegen die
*Vereinigung* der Tinte und war für die **Zuordnung** blind — ein Buchstabe,
der die Tinte des Verbinders schluckt, und ein Verbinder, der den
Buchstabenstrich nachfährt, sahen beide nach guter Deckung aus. Die
Beckensonde bewies: die gestapelte Lösung war in *jedem* Term billiger
(5/5 Fälle). Der Term bestraft Sample-Paare **verschiedener** Segmente, die
näher beieinander liegen als ein Haarstrich breit ist; ausgenommen sind nur
die Nahtbänder benachbarter Segmente (die gemessene Stub-Zone, in der die
Hand wirklich Tinte teilt) — Buchstabe-auf-Buchstabe ist nie ausgenommen.
Wirkung, gemessen im vorregistrierten A/B: die vier Grenzfall-Flags des
Konnektor-Wächters heilen mechanisch (der Naht-Anteil verschwindet aus der
Lösung selbst), +4 Vorkommen, null neue Flags.
*Technisch:* `tools/pairlab/chain.py` — `CHAIN_OVERLAP_RADIUS_UNITS` (0,15),
`CHAIN_OVERLAP_SEAM_EXEMPT_UNITS` (0,4, aus der Init-Geometrie, damit der
Gradient exakt bleibt), `CHAIN_OVERLAP_WEIGHT` (0,2, per Sweep + A/B;
`KS_CHAIN_OVERLAP_WEIGHT` überschreibt). Paarmenge pro Evaluation per
KD-Baum, stückweise konstant in den Parametern — dieselbe f.ü.-exakte
Behandlung wie die Deckungszuordnung.

**Binnenflächen-Bedingung** *(counter constraint, R3c)* — dasselbe
Zwei-Züge-Modell, aber als **Term IM Solve** statt als Nachbearbeitung
dahinter. Die Aussage ist unverändert: keine Stützstelle darf näher als
`w_pen` an einer Binnenfläche stehen, die die Platte offen hält. Der
Unterschied ist, wo sie steht — ein quadratischer Hinge auf dem
**vorzeichenbehafteten** Abstandsfeld dieser Binnenflächen, den der
Folger in jeder Runde sieht, normiert wie der Tinten-Term (`e_geo`) und
über den Sampling-Operator auf die viel dünner besetzten **Anker**
zurückgefaltet. Der Anlass ist gemessen: R3 und R3b haben die punktweise
Fassung ausgemessen und gezeigt, dass ihre Treffgenauigkeit und ihre
Glätte an EINER Blendenlänge hängen — eine Nachbearbeitung kann per
Konstruktion nicht glatter sein als ihr Raster, ein Solver rechnet den
Ausgleich. Zwei Bestandteile des Vorgängers entfallen deshalb
ausdrücklich: **keine Blende** (die Anker sind die Glättung) und **keine
Abnahmeregel „Schleifen-Schluss"** (der Topologie-Wächter weist eine
Runde, die eine Init-Kreuzung verliert, ohnehin zurück). Der
Geltungsbereich bleibt dagegen R3s — `offen` × `klein`/`mittel` —, und
ein Kalibrierlauf sagt warum: eine GROSSE Schleife der Kette ist genauso
zu eng wie eine kleine, die Bedingung bindet dort also am stärksten und
kauft trotzdem nichts, weil drei Viertel eines großen Lochs jede Feder
überleben. Innerhalb der Binnenfläche läuft
das Feld negativ weiter, wo der Schub verweigern musste: eine
Stützstelle im Loch bekommt eine wohldefinierte Kraft nach außen statt
einer Verweigerung.
*Technisch:* `tools/pairlab/counterfield.py` (Feld + Geltungsbereich über
das Slot-Lineal von `zweizuege.catalogue_targets`), Term
`counter_weight`/`counter_smooth`/`counter_target_px` in
`tools/pairlab/chain.py`, Schalter `--counter-constraint`
(`FollowWeights.counter_constraint`, Vorgabe AUS). Er tritt NUR in den
Folger-Runden ein — `fit_word_chain` bleibt unberührt, also ist jeder
andere Verbraucher der Kette byte-gleich.
→ messjournal.md §14 („Kette R3c Binnenflächen-Bedingung im Solve
`sep07`“) · → Zwei-Züge-Modell

**Feder-Entfaltung** *(pen deconvolution, R4)* — dieselbe Aussage über
die Tinte ein drittes Mal, und diesmal an der EVIDENZ statt an der Bahn
(Zwei-Züge-Modell) oder am Objektiv (Binnenflächen-Bedingung). Der
Tinten-Term des Folgers ist die Distanztransformation des **Skeletts**
der eingefrorenen Maske, das Skelett ist also der Attraktor jeder
Stützstelle — und um eine kleine Binnenfläche ist es nicht der Federweg,
sondern die Klumpenachse zweier verschmolzener Kapseln
(→ Verschmelzungs-Anzeiger). Die Entfaltung räumt genau diese Achse aus
dem Attraktor: **jedes Skelettpixel, das näher als `w_pen` an einer
`offen`-Binnenfläche des Katalogs liegt, fällt weg**, und an seine Stelle
tritt die **Niveaulinie `w_pen + 0,5 px`** desselben Loch-Abstandsfeldes,
auf die Tinte beschnitten und nur so weit um das Loch herum, wie die
weggefallenen Pixel reichten (der *radiale Schatten*). Das ist eine
Konstruktion und keine Anpassung — jeder Punkt der Niveaulinie liegt eine
Federhalbbreite vom Loch entfernt, also trägt die korrigierte Schleife die
Erwartung `Loch + 2·w_pen` per Bauart, und es gibt **keine Blendenlänge zu
wählen, weil der Solver glättet**.

Drei Verweigerungen statt Knöpfe: **keine Tinte erfinden** (die
Niveaulinie wird auf die Maske beschnitten, der Schnitt wird gezählt);
**die Schleife nie verlieren** (umschließt das korrigierte Skelett die
Binnenfläche nicht mehr, wird DIESE Schleife zurückgenommen — R3s
Abnahmeregel, auf die Evidenz verlegt, wo sie eine Schleife kostet und
nicht eine Runde); **nichts weiten, was schon stimmt**. Voraus ging die
**Raster-Diagnose** (`sep07`): der Fixture-Ausschnitt ist ein
unskalierter Schnitt der Platte (30–33 px je x-Höhe) und der zweite
committete Scan derselben Platte trägt für sie ~5 % weniger, eine globale
50-%-Niveaulinie liest bei 1× dieselbe Binnenfläche wie die adaptive
Maske und bei 4× bikubischem Grau eine kleinere, und der
Verschmelzungs-Anzeiger überlebt die schärfere Lesung — die Verschmelzung
ist **Tinte, kein Raster**, und deshalb ist die Entfaltung der Weg und
nicht ein schärferes Bild.
*Technisch:* `tools/pairlab/counterevidence.py`
(`unfold_pen_at_counter` · `counter_evidence_case`), Schalter
`--counter-evidence` (`FollowWeights.counter_evidence`, Vorgabe AUS). Sie
ersetzt das Skelett des Falls an derselben Stelle wie die
Tinten-Evidenz-Maske (K-C), damit Saatfenster, Solve-Felder und
Deckungsziele EINE Evidenz lesen; das eingefrorene `ref_mask`/`ref_skel`
des Lineals bleibt unberührt.
→ messjournal.md §14 („Kette R4 Feder-Entfaltung `sep07`“) ·
→ Binnenflächen-Bedingung · → Zwei-Züge-Modell · → Verschmelzungs-Anzeiger

**Kreuzungs-Landmarke** *(crossing landmark)* — eine **Selbstkreuzung** der
Buchstaben-Ankerlinie, die als *Ortsmarke der Struktur* taugt: zwei
Sehnen, die sich unter mindestens 15° schneiden und (innerhalb desselben
Federzugs) mindestens 0,35 xh Bogenlänge auseinander liegen. 26 der 34
eingefrorenen v0-Zeilen tragen zusammen 43 solcher Landmarken. Der Sinn:
Ein Buchstabe hat eine feste Struktur (Kringel, Kreuzung, Schale in fester
Reihenfolge), und was je Vorkommen und je Übergang wandert, ist deren
**Lage** — beim Sütterlin-`d` sitzt die Tinten-Kreuzung mit
Folgebuchstaben 0,243 xh tiefer als am Wortende.
*Technisch:* `core/landmarks.py` — `landmark_crossings`
(`LANDMARK_MIN_ANGLE_DEG`, `LANDMARK_MIN_ARC_SEPARATION_UNITS`,
`LANDMARK_MERGE_RADIUS_UNITS`), von `tools/pairlab/landmarks.py`
unverändert re-exportiert; ausdrücklich nicht
`core.geometry.detect_crossing_passages`, das dieselbe Erscheinung für die
**Breiten**-Kontaminationsliste vermisst und keinen Schnittpunkt liefert
→ qualitaetsmetrik.md §13a

**Landmarken-Term** *(landmark correspondence term)* — der Energieterm, der
eine solche Landmarke auf ihr **Tinten-Gegenstück** zieht: den nächsten
Verzweigungspunkt des Skeletts (ein Skelettpixel mit ≥ 3 Nachbarn im
8er-Umfeld, benachbarte zu einem Schwerpunkt verschmolzen). Er ist der
erste **Daten**-Term dieser Zielfunktion — *dieser Punkt gehört auf jenen
Punkt* — und damit kein fünfter Anlauf der vier verworfenen Terme (§7
Biegeenergie, §8 Scharnier, §10 Eckanker, §11d Nachbarbindung), die alle
einen **Stellvertreter** (Krümmung, Abstand, Steifigkeit) auf einer
zuordnungsblinden Zielfunktion bepreisten. Linearisiert wie jeder andere
Operator der Kette: Sehnenpaar und Sehnenparameter werden am Startzustand
**eingefroren**, die gefittete Kreuzung ist dann der Mittelwert der beiden
Zweigpunkte und damit linear in vier Ankern (exakter Gradient). Eine
Zuordnung, die nicht entscheidbar ist, wird **verworfen statt geraten**
(kein Kandidat im Radius, oder der zweitnächste liegt innerhalb der
Eindeutigkeitsmarge).
*Technisch:* `tools/pairlab/chain.py` — `CHAIN_LANDMARK_WEIGHT`
(**Standard 0,0**, byte-identisch; `KS_CHAIN_LANDMARK_WEIGHT`),
`CHAIN_LANDMARK_TARGET_RADIUS_UNITS` (0,55), …`_MARGIN_UNITS` (0,25),
Energie `e_landmark`, Gradientenanteil `landmark`; Sonde
`tools/pairlab/landmarklab.py` (Skalen-Kalibrierung + Wirkungsmessung)

**Naht** *(seam)* — die Stelle, an der im Kettenfit ein Buchstabe endet und
der Verbinder beginnt. Kunstgriff: Sie ist **kein Strafterm, sondern ein
geteilter Ankerindex** — der letzte Anker des Buchstabens und der erste
des Verbinders *sind dieselben Parameter*. Damit gilt Stetigkeit per
Konstruktion, und die Schnittstelle sitzt überall am gleichen Index statt
an einer pro Vorkommen verschiedenen Tintenlücke.
**Naht-Anteil (seam tail/head share)** = wie viel Bogenlänge des
Buchstabenendes der Verbinder für sich beansprucht; muss im gemessenen
Band von 0,2–0,4 xh bleiben, sonst ist die Segmentierung eine Eigenschaft
des Lösers statt der Hand.

**Vereinigungsfenster vs. buchstabenlokales Fenster** — *woran* gemessen
wird. Das buchstabenlokale Fenster ist der x-Bereich eines Buchstabens
plus Rand (`TRACE_WINDOW_MARGIN` 0,15 xh); das Vereinigungsfenster ist die
Vereinigung beider Buchstabenfenster **mit geschlossenem Loch dazwischen**
— es enthält also die Verbinder-Tinte. Der Kettenfit *rechnet* im
Vereinigungsfenster (das ist sein Zweck), wird aber *benotet* im
buchstabenlokalen (das ist der Maßstab, den der unabhängige Fit schon
immer hatte).

**like-for-like Gate** *(„gleichnamig messen“)* — die Forderung, zwei
Verfahren am **selben** Maßstab zu beurteilen. Konkreter Anlass: Stufe A
verglich eine Kette, die gegen Verbinder-Tinte benotet wurde, mit einer
Basislinie, die diese Tinte nie sah — der Rückstand war teilweise ein
Benotungsartefakt. Erst gleichnamig gemessen wird eine Zahl belastbar.

**matched arc · bogengleich** — dasselbe Prinzip für Formvergleiche: Zwei
Kurven dürfen nur auf dem **gemeinsamen Bogen** verglichen werden. Der
Kettenverbinder besitzt konstruktionsbedingt die Stub-Zonen, der aus der
Tinte gelesene beginnt erst an der Tintenlücke — schneidet man beide auf
dasselbe x-Intervall, schrumpfte der Abstand um rund drei Viertel
(0,046 → 0,011 xh). „Ein Teil der Distanz ist definitorisch, nicht
Formfehler.“

**Ink gap · Tintenlücke** — der tintenfreie Spalt zwischen den
Tintensäulen zweier Buchstaben. Historisch das Kriterium, wo ein
Buchstabe aufhört und der Verbinder anfängt — mit der bekannten Schwäche:
bei Berührung ist es **undefiniert** (Median-Lücke 0,251 xh, aber in
38 von 248 Vorkommen gar keine).
*Technisch:* `tools/pairlab/analyze.py::_ink_extent_x` / `_real_join`.

**Stub · Kopplungs-Stub** — die kurzen An- und Absatzstriche, die auf der
Lehrtafel an jeder isolierten Buchstabenzelle stehen (Entry-Stub:
Anstrich von halber Höhe; Exit-Stub: Grundlinienfuß nach oben). Im
verbundenen Wort existieren sie **nicht** — die echte Feder verlässt die
Form am letzten Strukturpunkt. Wer über die Stub-Spitzen hinweg verbindet,
baut ein „Shelf“ ins Wortbild. Gemessene Ersatzlänge 0,2–0,4 xh je Seite.
→ uebergaenge-befund.md §5

**tail_adapt · head_adapt** — wie weit die *echte* Feder die Glyphe selbst
für den Übergang umschreibt: die Bogenlänge (in xh) ab der Verbindung, über
die der letzte Strich von A bzw. der erste Strich von B von der
Template-Form abweicht (Schwelle 0,12 xh). Die Zahl beantwortet die Frage
„ist der Fehler im Verbinder oder schon im Buchstabenende?“. 0 heißt: Die
Feder hat die Form behalten — das ist ein Messwert, keine Lücke. Seit
2026-12-25 je Vorkommen gespeichert (`pair_instances.measurements`) und je
Paar als Median gepoolt; der Admin schreibt „Für den Übergang umgeformt“.

**Gemessene Kopplungshöhe** *(`real_depart_y` · `real_arrive_y`)* — auf
welcher Höhe über der Grundlinie die *echte* Feder den linken Buchstaben
verlässt (Abgang) und den rechten erreicht (Ankunft), in xh, gelesen aus der
Tinte im Spalt zwischen den beiden. Das Gegenstück zur Kopplungshöhe der
Klassenregel (§1): dort steht, was der Generator schreibt, hier, was die Hand
tat. Berühren sich die Buchstaben, gibt es keinen Spalt und keinen Wert.
Daneben stehen die **Strichenden im Duktus-Fit** (`target_exit_y` ·
`target_entry_y`): wo der letzte Strich des eingepassten linken Buchstabens
endet und der erste des rechten beginnt. Sie zählen nur, wenn der Fit DIESES
Buchstabens konvergiert ist, und sind **nur dort eine Kopplungshöhe, wo der
Übergang am Strichende ansetzt**. Beim langen ſ endet der letzte Strich unten
in der Unterlänge, beim S oben im Zierstrich; der Übergang geht anderswo ab,
und die beiden Zeilen klaffen auseinander, ohne dass am Fit etwas falsch wäre.
Erst wo diese Erklärung ausfällt, liegt der Fit neben der Tinte, oder die
Säulengrenze schneidet den Strich nicht dort, wo der Buchstabe endet.
*Technisch:* `tools/pairlab/harvest.py::COUPLING_KEYS`, gepoolt von
`core/aggregate.py::_coupling_stats` als Median, MAD und eigene Fallzahl.

**tail_stub_delta** — die Kennzahl des zugehörigen Kill-Kriteriums: wächst
dieser Wert unter einem neuen Verfahren systematisch, zieht das Verfahren
die Buchstaben-Auslauf-Enden mit — dann ist die gemeinsame Optimierung
das Problem statt die Lösung. (Gemessen wurde das Gegenteil: −0,006 xh.)

**Huber-Kappung** — ein robustes Fehlermaß: kleine Abweichungen zählen
quadratisch, große nur noch linear. Wirkung: ein Tintenklecks oder eine
fremde Spur im Messfenster kann den Fit nicht mehr beliebig ziehen.
*Technisch:* `CHAIN_COVERAGE_CAP_UNITS = 0.30` xh in `tools/pairlab/chain.py`.

**Bézier-Handle-Floor** — ein konkreter Bug-Fund, der zur stehenden
Redewendung wurde. Der Verbinder-Generator berechnet die Länge seiner
Bézier-*Griffe* (die Kontrollpunkt-Hebel, die die Kurvenform bestimmen) als
`handle = max(0.05, min(0.4·Sehne, 0.5·Δx))` — mit einer **Untergrenze von
0,05 xh**. Diese Untergrenze („floor“) ist im Rendering harmlos. Sitzen
zwei Buchstaben aber fast aufeinander, überschreibt sie den eigenen
Entwurfswert `0,4·Sehne`: die Kubik greift weiter aus, als die Sehne lang
ist, und **kehrt um**.
*Technisch:* `tools/pairlab/analyze.py::_generate_connector`
→ uebergaenge-befund.md §5c „Nachtrag: degenerierte Solves“

**Cusp-Connector** — das Ergebnis dieses Handle-Floors: ein Verbinder, der
in einer **Spitzkehre** (engl. *cusp* — eine Stelle, an der eine Kurve
umkehrt statt weiterzulaufen) zusammenfällt. Alle 24 Stützpunkte liegen
dann in ~0,05 xh Bogenlänge, benachbarte Punkte 8·10⁻⁵ xh auseinander.
Als *Bild* egal, als *Startwert für einen Optimierer* fatal (siehe
degenerierte Solves).

**degenerierte Solves** — Optimierungsläufe, die formal durchlaufen, aber
das Falsche optimieren. Konkret: Der Glättungsterm skaliert mit `1/ds²`
(ds = Ankerabstand); bei einem Cusp-Connector geht der Verbinder-Block
damit rund **10⁷-fach steifer** in die Hesse-Matrix ein als bei einem
normalen Übergang. Ergebnis: 24 von 248 Vorkommen verbrauchten ihr ganzes
Iterationsbudget auf das Geraderichten des Verbinders — **die Buchstaben
bewegten sich überhaupt nicht**. Sichtbar wurde es erst, als der Bench die
Abbruchmeldung des Optimierers wirklich exportierte (er hatte bis dahin
einen Schlüssel gelesen, den niemand schrieb).
Reparatur: `chain.regularise_connector_anchors` — eine
**Diskretisierungs**-Korrektur, keine Form-Korrektur.

**Sehnen-Schwelle** *(chord threshold)* — die Grenze, unterhalb derer ein
Verbinder neu diskretisiert wird: `CHAIN_CONNECTOR_MIN_SPAN_UNITS = 0.20`
xh. Sie liegt in einem messbar **leeren Band** — alle 24 betroffenen
Vorkommen hatten eine Sehne ≤ 0,187 xh, alle 224 gesunden ≥ 0,205 xh. Ein
sauberer Diskriminator, kein getunter Schwellwert.

**Degeneriewächter** *(connector QC)* — die nachgelagerte Prüfung, ob ein
gefitteter Ketten-Verbinder plausibel eine Schreibbewegung ist, statt quer
durch beide Buchstaben zu laufen (der zweite Degenerationstyp: formal
konvergiert, QC grün, aber eine lange gerade Diagonale). Vier reine
Geometrie-Signale — Naht-Anteil, Vorwärts-Verhältnis (`net_dx / arc`),
Bogen-zu-Lücke, Geradheit×Länge — hinter einer Mindest-Sehne, kalibriert
an den 11 bekannten Drill-Fällen (11/11 erkannt, ein nachweisbarer
Fehlalarm auf 179 belabelbaren Wortzeilen). Solange dieser Wächter nicht
auf beiden Sets fehlalarmfrei sitzt, bleibt `pair_aggregates` für
Ketten-Verbinder gesperrt.
*Technisch:* `tools/pairlab/connector_qc.py::connector_degenerate`,
Spalte `chain_conn_degenerate` im chainbench-Report.

**Kill-Kriterium** — ein *vorab* festgelegtes Ergebnis, bei dem ein
Vorhaben abgebrochen wird. Für Stufe A des Kettenfits waren es drei:
wachsende `tail_stub_delta`, Divergenz auf den Versalien und eine
Naht, die aus dem gemessenen Band läuft. Keines schlug an. Der Zweck ist
Disziplin: Man legt die Abbruchbedingung fest, **bevor** man die Zahlen
sieht.

**M1 · M2 · M3 · M4 (die vier Kettenfit-Kennzahlen)** — die Stufe-A-Prüfung
von Issue #278. Sie tragen dieselben Buchstaben wie die MVP-Meilensteine
(§5) und wie der „M4-Fit“, meinen aber etwas anderes — im Zweifel den
Kontext prüfen.

- **M1 — Konvergenz.** *Frage:* Konvergiert der Kettenfit pro Buchstabe
  mindestens so oft wie zwei unabhängige Fits? *Berechnung:* Anteil der
  Buchstabensegmente, die beide Konvergenz-Tore von `core/fit.py`
  bestehen, gemessen im buchstabenlokalen Fenster (like-for-like).
  *Stand:* Basislinie 0,746 · Kette **0,754** über 248 Vorkommen —
  **erfüllt**, nachdem die degenerierten Solves repariert waren (vorher
  0,690). Untergrenze für Stufe B: 0,754.
- **M2 — heute unmessbare Übergänge.** *Frage:* Wie viele Verbindungen,
  bei denen die heutige Zerlegung *nichts* liefert (weil die Buchstaben
  sich berühren), macht die Kette messbar? *Berechnung:* Anteil der
  Vorkommen mit leerem `_real_join`, für die die Kette einen
  konvergierten, mit Tinte belegten Verbinder liefert. *Stand:* **33 von
  38 = 87 % — erfüllt.** Das ist das stärkste Einzelargument des Verfahrens.
- **M3 — Verbinderform.** *Frage:* Liegt der Ketten-Verbinder so nah an
  dem aus der Tinte gelesenen Zug wie der erzeugte? *Berechnung:* `dconn`
  (§4) zwischen den beiden Mittellinien, **bogengleich** beschnitten.
  *Stand:* erzeugt 0,028 xh · Kette 0,040 xh (n = 193) — wörtlich
  **verfehlt**, aber nur noch um 0,011 statt 0,046 xh, und der Rest sitzt
  in **einer** Klasse: dem Schleifen-Exit (d, ſ) mit +0,17 xh. Deshalb
  bleibt der Bann, dass Ketten-Verbinder nicht in `pair_aggregates`
  fließen dürfen — `gen_chamfer` lebt davon, unkontaminiert zu sein.
- **M4 — Buchstabenform gegen das Rauschen.** *Frage:* Verbiegt die Kette
  die Buchstaben stärker, als die Hand ohnehin streut? *Berechnung:*
  mittlere Ankerabweichung Kette ↔ unabhängiger Trace, verglichen mit dem
  **MAD-Boden** aus den H1-Aggregaten derselben Hand. *Stand:* 0,0269 xh
  gegen einen Boden von 0,0112 xh — knapp **verfehlt**, aber ohne
  Verzerrungssignal: gegenüber der Chart-Zeile verformt die Kette
  *weniger* (0,0140 vs. 0,0170 xh). Sie verbiegt die Buchstaben nicht
  stärker, sie stellt sie anders hin.

---

## §4 Metriken und Benchmarks

**Score · loss · `bench_loss`** — Ein **Score** geht von 0 bis 100 (100 =
perfekt), **`loss = 1 − score/100`** ist dieselbe Information in der
Loop-Konvention „kleiner ist besser“. **`bench_loss`** ist der
*Mittelwert* der Einzel-Losses über alle Fixtures — bewusst Mittelwert
statt Median, damit eine einzelne verschlechterte Glyphe die Kopfzahl
sichtbar bewegt. Ein Absturz zählt als 1,0. → qualitaetsmetrik.md §1

**`pair_loss`** — dieselbe Kopfzahl für das getrennte Set der isolierten
Buchstabenpaare (Abb. 20). Wörter und Paare bekommen eigene Headlines und
werden **nie** gemittelt. Der aktuelle Stand steht bewusst **nicht hier**:
eine Zahl in zwei Docs veraltet in einem davon (dieser Satz nannte bis
2026-09-02 noch den Lauf `aug02`). Er wohnt im Status-Blockquote von
qualitaetsmetrik.md, seine Historie samt Fixture-Wurzeln im
Headline-Ledger am Kopf von §14. → qualitaetsmetrik.md §6 ·
messjournal.md §14

**Chamfer-Distanz** — ein Standardmaß für „wie weit sind zwei Formen
auseinander“: für jeden Punkt der einen Form der Abstand zum nächsten
Punkt der anderen, gemittelt. Symmetrisch (beide Richtungen) oder
gerichtet („Vorwärts-Chamfer“). Kommt in fast jeder Kennzahl dieses
Projekts vor.

**Dice** — das Flächenmaß daneben: doppelte Überlappung geteilt durch die
Summe beider Flächen (1 = deckungsgleich). Beantwortet „sieht es aus wie
der Ausschnitt“, während Chamfer „liegt die Kante auf der Kante“ misst.

**Öffnungsweite · Mittellinien-Öffnungsweite (`D0`)** — wie weit ein
„Kringel“ innen offen ist, gemessen als Durchmesser des größten Kreises,
der in das Loch passt. Zwei Lesarten, die sauber auseinandergehalten
gehören: die **Öffnungsweite** der fertigen TINTE (das, was man sieht) und
`D0`, die Öffnungsweite der MITTELLINIEN-Schleife, also des Gebiets, das
die Stiftbahn selbst umschließt. Weil eine Gleichzug-Feder der Halbbreite
`h` die Kapsel-Union malt, ist das Tintenloch exakt die Erosion des
Mittellinien-Lochs um `h`, und beide hängen über **`Öffnungsweite = D0 −
2h`** zusammen. Der Nutzen von `D0`: es ist federunabhängig und macht
Platte, Skelett, Kettenfit und gespeicherte Zeile in EINER Zahl
vergleichbar. Fällt `D0` unter `2h`, verschwindet die Binnenfläche —
genau der Effekt, den der Federwechsel auf 0,097 auslöst. →
messjournal.md §14 „Ink-Clearance an die Feder `sep05`“ ·
notes/kringel-binnenflaechen-2026-09-06.md

**verfehlte Ecke** *(missed corner, `python -m tools.tracebench.corners`)* —
eine Spitze oder ein Umkehrpunkt der Handspur, an dem eine Bahn weiter als
eine halbe Federbreite vorbeigeht: Der federbreite Strich deckt die Stelle
nicht mehr, an der die Feder gewendet hat. Weil eine Spitze zu erreichen nicht
heißt, sie an die richtige Stelle zu setzen, stehen drei Zähler daneben: die
**getroffene Ecke** (die Bahn hat dort selbst eine Ecke), die **Ecke neben der
Handspur** (eine Ecke der Bahn weiter als eine halbe Feder von der Spur, also
zu weit hinausgeschoben) und die **fremde Ecke** (die Hand hat im Umkreis von
0,2 xh keine). `dtw_xh` bewegt sich an diesem Fehler mit, sagt aber nicht, wo er
sitzt; die Ampel sieht ihn gar nicht. *Technisch:* Wende über 95° zwischen den
Sehnen 0,15 xh davor und danach (`CORNER_MIN_TURN_DEG`, `CHORD_STEPS`), Zähler
`missed` · `matched` · `off` · `foreign`, nur auf nachgefahrenen Wörtern; kein
Teil des Lineals → messjournal.md §14 „Spitzenregel `jan02`"

**Kringel-Landmarke** — die Erwartung „diese Schleife muss offen bleiben"
als Eigenschaft JE BUCHSTABE und JE SCHLEIFE statt als eine Schwelle für
die ganze Hand (Autor-Entwurf 2026-09-06). Jede Schleife der Tafel trägt
zwei Etiketten, beide von der Platte abgelesen und im eingefrorenen
**Kringel-Katalog** (`tools/tracebench/kringel_catalogue.json`)
festgeschrieben:

* die **Größenklasse**, gezählt in Breiten der PLATTENFEDER
  (`W = 2·0,0968 = 0,1936 xh`), weil die Feder das Mittellinien-Loch um
  genau `W` erodiert und die Klasse damit eine Eigenschaft des
  Schreibgeräts ist, nicht der Stichprobe: **klein** `D0 < 2W`
  (weniger als eine Federbreite Loch bleibt — ob sie offen ist,
  entscheidet das Gerät), **mittel** `2W ≤ D0 < 4W`, **groß** `D0 ≥ 4W`;
* der **Zustand**, aus dem Anteil der Vorkommen, in denen die Platte
  überhaupt ein Loch zeigt: **offen** (≥ 80 %), **wechselnd** (dazwischen
  — „je nach Tinte mal zu und mal offen"), **Punktkringel** (≤ 20 %; der
  Kringel ist bauartbedingt ein Punkt und kann nie ein Verlust sein).
  `unbelegt` ist die vierte Marke: die Platte antwortet an dieser
  Schleife in keinem Vorkommen, also bekommt sie keine Erwartung.

Nur eine geschlossene **offen**-Schleife ist ein Defekt. Der Sensor
(`tools/tracebench/kringel.py`, Spalte `kringel_lost` im
Tintenfolger-Report) ist **reine Report-Spalte** wie der
Verschmelzungs-Anzeiger.
*Technisch:* `size_class` / `loop_state` / `loop_apertures` in
`core/landmarks.py` (von `tools/tracebench/kringel.py` re-exportiert;
der Katalog selbst bleibt eine Datei des Messwerkzeugs und wird
per Pfad gelesen), Katalogbau
`tools/tracebench/kringelcat.py`; der raster-freie Zwilling des
Schleifenfinders ist `core/aggregate.py::loop_ranges`
(→ **Schleifenbereich**). → messjournal.md §14 („Kringel-Landmarke
`sep06`“) · notes/kringel-binnenflaechen-2026-09-06.md

**Topologie-Verlust (Kringel)** — der schwerere Nachbar der zu engen
Schleife: die Komposition zeichnet an einer Stelle GAR KEINE Schleife,
wo die Platte eine Binnenfläche hält. Gemessen als Platten-Binnenfläche,
die keine Schleife ihres eigenen Slots für sich beanspruchen kann; sie
geht nie in eine Öffnungsweite ein, sondern wird je Buchstabe gezählt
(`topology_losses_per_glyph` im Katalogkopf). Davon zu trennen ist der
**Splitter**: eine komponierte Schleife unter 0,05 xh — entweder
Rasterrauschen oder eine auf nichts zusammengefallene Schleife
(`collapsed_loops_per_glyph`). → messjournal.md §14 („Kringel-Landmarke
`sep06`“)

**Zwei-Züge-Modell** — die Antwort auf den Verschmelzungs-Anzeiger:
statt den Klumpen zu skelettieren, wird die FEDER herausgerechnet. Wo
zwei Federzüge um eine kleine Binnenfläche verschmelzen, ist die Tinte
die Vereinigung zweier Kapseln von bekannter Halbbreite `w_pen`, und ein
Punkt der Binnenfläche ist genau dann eingefärbt, wenn irgendeine
Stützstelle näher als `w_pen` an ihm steht. Daraus wird eine harte
Aussage über die Bahn — **keine Stützstelle darf näher als `w_pen` an
einer Binnenfläche stehen, die die Platte offen hält** —, und die
Korrektur schiebt jede Stützstelle, die das verletzt, entlang des
Abstandsfeldes der Binnenfläche genau so weit hinaus. Wo die Bahn heute
der Klumpenachse folgt, trennt das die beiden Durchgänge auf
`2·w_pen` — die Trennung, die eine Zwei-Kapsel-Union mit überlebendem
Loch braucht.

Drei Regeln machen daraus einen Mechanismus statt eines Knopfes:
**Geltungsbereich** — nur Katalogschleifen im Zustand `offen` und in den
Größenklassen `klein`/`mittel`, und nur wo die Platte im SELBEN Vorkommen
ein Loch zeigt; **Blende** — die Verschiebung wird an beiden Enden ihres
Laufs über eine halbe Feder Bogenlänge glatt (C¹) ausgeblendet, damit die
Naht dem Unstetigkeits-Sensor keinen Knick liefert; **Abnahme
(„Schleifen-Schluss")** — das Auseinanderschieben der beiden Äste kann
die Selbst-Kreuzung aufziehen, die die Schleife überhaupt schließt, und
eine Weitung, die ihren Gegenstand zerstört, wird ZURÜCKGENOMMEN statt
gemeldet (dieselbe Bauart wie der Topologie-Wächter: eine Abnahmeregel,
kein weiterer Term). Ohne Loch bleibt nur die **Strichtrennung**
(`stroke_separation` = Klumpenbreite − `2·w_pen`) als Messgröße: ihr
Vorzeichen sagt, ob die Tinte überhaupt von zwei Durchgängen stammen
kann — der Arm korrigiert dort nicht, weil nichts sagt, auf welcher
Seite welcher Durchgang lief.
*Technisch:* `tools/pairlab/zweizuege.py`, Schalter `--zwei-zuege`
(`FollowWeights.zwei_zuege`, Vorgabe AUS) im Tintenfolger.
→ messjournal.md §14 („Kette R3 Zwei-Züge-Modell `sep07`“) ·
notes/kringel-binnenflaechen-2026-09-06.md (Rettungsweg R3)

**Verschmelzungs-Anzeiger** — die Warnung davor, das Skelett für den
Federweg zu halten. Wo zwei Federzüge um eine enge Binnenfläche herum
zusammenfließen, gibt `skeletonize` die Mittelachse des VERSCHMOLZENEN
Klumpens statt der zwei Bahnen, und die liegt näher am Loch. Als Zahl:
die Halbbreite, die der Klumpen um die Binnenfläche trägt
(`(D0 des Skeletts − Öffnungsweite der Tinte) / 2`), geteilt durch die
gemessene Federhalbbreite. **1,0 ist die Erwartung des Kapsel-MODELLS**, in
dem beide einbeschriebenen Kreise denselben Mittelpunkt haben und die
Strichbreite lokal konstant ist — real streut das Verhältnis auch ohne
Verschmelzung, weshalb der Anzeiger vor jeder Verwendung an Stellen ohne
Verschmelzung geeicht werden muss. Deutlich darunter heißt „hier ist die
Mittelachse kein Federweg". Über die 202 gemessenen Binnenflächen der
Wortplatten steht das Verhältnis bei 0,0667 zu 0,0968, also bei rund 0,69.
**Gebaut und geeicht am `sep06`** (§14 LF13, Rettungsweg (7) der Zeile
„Ink-Clearance an die Feder" in tintenfolger.md §7.9): die Eichung ist
kein Schwellwert, sondern eine KURVE — je weiter die Binnenfläche, desto
weniger Platz hatten die zwei Züge zu verschmelzen, und über sechs
Bänder steigt der Anzeiger monoton 0,609 → 0,646 → 0,646 → 0,733 →
0,795 → 0,878 (das `S` einzeln bei 0,970). Er bleibt **reine
Report-Spalte**: kein Öffnungs-Term wandert in einen Fit-Loss, bevor er
eingefroren ist. → messjournal.md §14 („Laufform LF13"),
notes/kringel-binnenflaechen-2026-09-06.md

**Tintenabstand** *(`ink_max` / `ink_mean`)* — Abstand der gefitteten
Mittellinie zur **gemessenen Tinte** (Skelett der Platte), in x-Höhen.
Das Bodenwahrheitsmaß eines Fits, und zwar **in beide Richtungen**: das
Maximum bepreist den Fehler (ein Stück Linie im leeren Papier), der
Mittelwert bepreist, ob eine Verbesserung des Maximums damit erkauft
wurde, dass die ganze Kette von der Tinte wegwandert. Beide zusammen sind
die Pflichtprüfung für jeden Regularisierer am M4-Fit — **Formmaße allein
genügen nie** (siehe **Anker im leeren Papier**).
→ qualitaetsmetrik.md §7

**Anker im leeren Papier** — die benannte Fehlerform des M4-Fits: ein
*einzelner* Anker verlässt den Strich und kehrt im nächsten Schritt
zurück. Physikalisch unmöglich — eine Feder schreibt Bögen und Geraden —,
für die Zielfunktion aber unsichtbar, weil dort alles Mittelwerte sind.
Ein solcher Anker vergiftet über den Vorkommens-Median die Laufform.
Gegenmittel in drei Stufen: die **Vorkommensschranke** verhindert, dass
ein einzelner ihn in den Schreibpfad trägt; das **Spike-Gate**
(`anchor_spike`) verwirft die unbrauchbare Messung an der Quelle; und seit
`aug11` wird der Ausflug in ANGENOMMENEN Vorkommen **repariert** —
Interpolation der Nachbarn im eigenen Federzug, protokolliert in
`measurements.repaired_anchors`, das Gate urteilt weiter über die
unreparierte Geometrie. Vier Fit-Terme dagegen (Biegeenergie, Scharnier,
Eckanker-Stützung, **Nachbarbindung**) wurden gemessen und **verworfen**.
→ qualitaetsmetrik.md §7, §8, §11d, §11e

**Schleifen-Sehne** *(`LOOP_AWARE_REPAIR`, `tools/pairlab/anchors.py`)* —
die benannte Kehrseite der Reparatur des **Ankers im leeren Papier**: wo
der Duktus eine **Binnenfläche** schreibt, passt die Beschreibung des
Detektors („ein Anker, dessen beide Schritte dreimal so lang sind wie der
Median-Schritt seines Strichs") auch auf die *Spitze der Schleife* — die
Anker biegen dort über kurze Bogenlänge stark ab. Die Reparatur ersetzt
die Spitze dann durch die **Sehne** zwischen ihren Nachbarn, und weil
diese Nachbarn auf den beiden Strängen der Schleife liegen, zieht die
Sehne quer durchs Loch: die Binnenfläche schließt. Gemessen am
`sep05`-Bestand: von 235 angenommenen Vorkommen werden 20 repariert, 12
davon tragen eine messbare Binnenfläche — und die VIER, deren Reparatur
innerhalb eines Schleifenbereichs landet, verlieren alle vier
Öffnungsweite (Median 0,0410 xh, schlimmstenfalls 0,1068 beim `g` in
„Sprünge"), während die acht außerhalb um höchstens 0,0021 bewegen.
Gegenmittel ist der Schalter `LOOP_AWARE_REPAIR` (Default AUS):
ein markierter Anker innerhalb eines Schleifenbereichs der CHART-Zeile
(`core.aggregate.loop_ranges`) bleibt stehen. Der Preis ist benannt und
gewollt eng — ein echter Ausflug, der zufällig in einer Binnenfläche
landet, überlebt jetzt ins Vorkommen.
→ messjournal.md §14 „Laufform LF14 `sep06`"

**Ernte-Fixpunkt** — die Frage, ob die Ernte auf ihrer eigenen Ausgabe
stehen bleibt. Die Ernte ist eine Abbildung „Laufform-Zeilen →
Laufform-Zeilen": `derive_word` komponiert das Wort AUS den Zeilen, der
Kettenlöser startet auf dieser Komposition, und die gefitteten Anker
werden zu den neuen Zeilen — **die Ernte liest also die Zeilen, die sie
ersetzen wird.** Eine Karte heißt Fixpunkt, wenn zwischen zwei
aufeinander folgenden Ernten KEINE Zeile um mehr als 0,002 xh wandert
(die Zeilen sind auf 4 Nachkommastellen gerundet, ein echter Fixpunkt ist
also byte-gleich). Mit der heutigen Saat ist sie es nicht und wird es
auch nicht: gemessen `sep06` wandert die Iteration in jedem Schritt um
0,005–0,063 xh weiter, und die Zahl der angenommenen Vorkommen wandert
235 → 232 → 239 mit. Das ist keine Nichtreproduzierbarkeit (derselbe
Befehl gibt zweimal dieselbe Karte), sondern eine Rückkopplung, und die
praktische Folge steht in `werkzeuge.md`: eine Re-Harvest-Karte gehört
gegen eine KONTROLLKARTE aus demselben Lauf gehalten, nie nur gegen den
Bestand — sonst wird die Iteration als Arm-Effekt gebucht. Seit A38
(2026-09-07) ist die **Chart-Saat** der Ernte-Default, die Ernte also ein
Fixpunkt; der Doppellauf bleibt als Selbstprüfung stehen, deren Ausgang
jetzt vorhergesagt ist (byte-gleich) und deren Abweichung ein Befund
wäre.
→ messjournal.md §14 „Laufform LF14/LF15 `sep06`", „Laufform LF16 `sep07`", werkzeuge.md

**Chart-Saat** *(`chain_seed="chart"`, `tools/laufform/harvest.py`)* — die
Saat, die die Rückkopplung durchschneidet, und damit der Arm gegen den
fehlenden **Ernte-Fixpunkt**. Die Kette baut ihre Segmente ohnehin aus
den CHART-Ankern; von den Laufform-Zeilen hängen nur Platzierung,
Deckungsfenster und Registrierung ab, und alle drei kommen aus
`derive_word`. Die Chart-Saat lässt den Kettenlauf deshalb auf einer
Komposition OHNE Laufform-Zeilen aufsetzen — auf dem Duktus-Prior, den
keine Ernte schreibt —, während Fit, Gates, Reparatur und Median
unverändert gegen die Tinte laufen. Die Karte ist damit eine Funktion von
Tinte und Prior allein und in EINEM Schritt Fixpunkt (gemessen
byte-gleich, Vorkommen eingeschlossen). **Default der Ernte seit dem
Autor-Entscheid A38 (2026-09-07)**; `--chain-seed composed` reproduziert
jede Runde davor, und Trace-Bench wie Folger behalten `composed`, weil
ihr `chain`-Kandidat die eingefrorene Basis jedes gemessenen Arms ist.
Der Preis steht neben dem Gewinn im §14-Eintrag (`sep07`: 227 statt 234
angenommene Vorkommen, an `connector_degenerate`, nicht an der Fitgüte).
→ messjournal.md §14 „Laufform LF15 `sep06`", „Laufform LF16 `sep07`"

**Folger-Schalter der Ernte** *(`--follower`, `HarvestOptions.follower`,
`tools/laufform/harvest.py`)* — welcher Folger die GESPEICHERTE Wortbahn
legt. `tintenpfad` ist die Vorgabe seit dem Autor-Entscheid A45
(2026-09-12): das Wort-Record trägt die Bahn der Strang-Dekodierung und
deren Buchstabengrenzen (`letter_spans`), `chain` ist der Stand davor und
bleibt byte-gleich. Der Schalter bewegt, was die Ernte ZEIGT, und sonst
nichts — die Vorkommen, die Mediane und jedes Gate werden weiter am
Buchstabenfit abgelesen; eine Laufform-Zeile ist ein ANKERSATZ, der
Tintenpfad dekodiert eine BAHN, und die Anker-Zuordnung dazwischen ist
bisher nur ein nicht schreibbarer Messarm (→ Saat-Korrespondenz,
`--occurrences tintenpfad`, A48 `sep13`: ehrliches Negativ an der Deckung;
offener Arm „Vorkommen aus der Tintenpfad-Bahn",
proposals/tintenfolger.md §7.11). Das ist dasselbe Muster wie K-A/K-B/A1:
erst ändern, was die Bahn zeigt, dann, was die Ernte misst. Ein
`--apply`-Lauf muss seinen Folger ausdrücklich nennen — ein bewegter
Default darf keine geänderte Bahn in die Produktion tragen.
→ messjournal.md §14 „Tintenpfad-Adoption `sep12`"

**Spike-Verhältnis** *(`anchor_spike_ratio`, Gate `anchor_spike`)* — die
Kennzahl hinter dem **Anker im leeren Papier**: größter Schritt zwischen
benachbarten Ankern, gemessen am Median-Schritt **seines eigenen
Strichs**, maximiert über die Striche. Absetzer zählen nie (eine
Strichgrenze ist die Hand, die neu ansetzt). Je Strich statt gepoolt,
weil ein langer Körperstrich sonst den Nenner aufbläht und einen Zacken
im kurzen Umlautstrich verdeckt. Ab `MAX_ANCHOR_SPIKE_RATIO` = 8,0
verwirft die Ernte das Vorkommen — nicht als Reparatur, sondern als
Aussage: eine Kette mit einer Unstetigkeit hat die Hand nie gemessen.
→ qualitaetsmetrik.md §8

**`gen_chamfer`** — **die Auditzahl „gemessen vs. komponiert“.** Abstand
zwischen dem *erzeugten* Übergang und dem an derselben Stelle aus der
Vorlage *gemessenen*. Sie sagt, wo und wie weit der Generator danebenliegt
— und ist damit die Grundlage jeder Entscheidung über eine Klassenregel.
Genau deshalb darf sie nie von Geometrie gespeist werden, die selbst vom
Generator abstammt (Prior-Kontamination).

**`doff`** — *Platzierung*: der **horizontale** Versatz zwischen
komponierter und gemessener Verbindung, abgelesen im **Körper-Rahmen**
(vom Ende der letzten Nicht-Diakritikum-Spur des linken Glyphs zum Anfang
der ersten des rechten). Nur x, weil die y-Komponente der Messung
konstruktionsbedingt keine Vorlagen-Information trägt. Nulllinie: Wörter
0,135 · Paare 0,192 xh.

**`dconn`** — *Form*: mittlerer punktweiser Abstand der beiden
Verbindungs-Mittellinien, beide bogenlängen-gleichmäßig auf
`core.aggregate.PAIR_CONNECTOR_POINTS` (24) resampelt und auf ihren
eigenen ersten Punkt gelegt. **Start-aligniert, also translationsfrei** —
die Platzierung ist allein Sache von `doff`. Kein kalibrierter
Absolutabstand, sondern ein monotones Signal: gleiche Verbindung, kleinere
Zahl = näher an der Vorlage.

**`dspan`** *(ausdehnungs-normierte Formdistanz,
`tools/pairlab/spanmeas.py`, seit `sep04`)* — `dconn`s Antwort auf seinen
eigenen blinden Fleck. `dconn` legt beide Verbinder auf ihren START; wenn
eine Regel die Grenze zwischen Buchstabe und Verbinder verschiebt (der
Austritts-Trim von Arm J4), wird der komponierte Verbinder am KOPF länger,
ohne dass sich seine Form ändert — und `dconn` bucht die Verlängerung als
Formunterschied. `dspan` misst stattdessen den **gemeinsamen Abschnitt**:
beide Kurven enden am selben Ereignis, der Ankunft des Stifts auf B, also
werden sie von dort um dieselbe Bogenlänge `min(arc)` zurückgeschnitten
(Schnittpunkt interpoliert), auf dieselben 24 Punkte abgetastet und je auf
ihren eigenen ersten Punkt gelegt. Der Anker muss dafür der ECHTE sein:
die komponierte Seite ist `spanmeas.drawn_join` — der gezeichnete Zug
ohne seine zwei Tinten-Zugaben (die `CONNECT_OVERLAP`-Verlängerung über
beide Enden hinaus und der Rücklauf-Präfix einer Majuskel), aber MIT
jeder Änderung, die die Komposition an der Naht selbst vorgenommen hat.
Damit ist `dspan` **blind gegen eine reine Kopf-Verlängerung** — genau
der Artefakt, der bei J4 zwei Drittel des gemessenen Anstiegs ausmachte —
und weiter translationsfrei. Abnahme an J4 (§14 „Übergänge S1"): Δ
+0,0036 gegen +0,0615 bei Start-Ausrichtung derselben Kurven; die
Fallquote steigt von 19,8 % (Bench-`dconn`) über 31,4 % (bereinigt, aber
start-ausgerichtet) auf 48,8 % und landet damit bei der Handbereinigung
des Eintrags (51 %), die dafür einen Basislauf brauchte. Report-only wie
`doff`/`dconn`; ersetzt `dconn` nicht, sondern beantwortet die engere
Frage, ob das gemeinsame Stück dieselbe Form hat.

**Verbinder-Mitschnitt** *(`tools/pairlab/prodconn.py`, `JoinCall`, seit
`sep04`)* — wie eine Messschicht den Produktions-Verbinder an einer
Platzierung aufruft, die der Komponist nie gewählt hat, ohne seine
Grammatik zu kopieren: `recording()` tauscht
`core.compose._connector_centerline` für die Dauer EINER Komposition gegen
einen weiterreichenden Mitschneider (die Komposition bleibt dabei Item für
Item dieselbe), `replay()` ruft dieselbe Funktion mit den
mitgeschnittenen Argumenten erneut auf und verschiebt nur die Geometrie —
A's Austritt und die zwei Wort-Koordinaten-Flaggen `fork_line`/
`stem_launch` um A's Fit, B's Anlauf um B's (y auf der Linie, x auf `dx`).
Der Grund für den Mitschnitt statt einer Rekonstruktion: zwei Eingaben
sind in der Komposition nicht ablesbar — `first_line` ist B's
UNGETRIMMTER erster Zug (das emittierte Item ist schon um `entry_trim`
gekürzt, auf 35 % der Nähte), und der Austritt einer Majuskel ist der
Ornament-Rücklaufpunkt. Gegenbegriff: der **eingefrorene Spiegel**
(`analyze._generate_connector`), die taute Einzel-Kubik vom 2026-07-11,
die heute nur noch der Kettenfit-Init und der Paritätstest benutzen.

**Produktions-Init** *(`connector_init`, `chain._connector_spec`, Arm
K-F `sep04`)* — WELCHER Generator den START PUNKT des Kettenfit-
Verbinders zeichnet. `"mirror"` ist der historische Init: der
eingefrorene Spiegel, aus den beiden Körper-Endpunkten neu gezogen;
`"production"` nimmt die Kurve, die `core.compose._connector_centerline`
beim Komponieren DIESES Wortes zurückgegeben hat (Verbinder-Mitschnitt,
`prodconn.joins_for`) — mit Girlande, Gabel und Absatz-Ritt, die der
Spiegel nie bekommen hat. Warum das nur ein Startpunkt ist und keine
Zielfunktion: der Verbinder trägt `reg_w` = 0 (kein Tikhonov-Term,
bindende Bedingung 3 von `chain.py`), seine beiden Endanker gehören per
`_seam_ownership` den Nachbarbuchstaben, und der Glättungsterm misst
Krümmungs-ÄNDERUNG, nicht Abstand zur erzeugten Bézier. Was der Init
mitbewegt und was darum in jedem Vergleich mitgenannt wird: die
Anker-ANZAHL des Verbinder-Blocks und damit seine Diskretisierung
(`_second_difference_operator` friert seine `ds` am Start ein) — dieselbe
Eigenschaft hat der Spiegel, sie ist keine Zielfunktions-Änderung. Der
Ernte-Pfad (`laufform.harvest --path chain`) behält seinen eigenen
Default, damit keine gespeicherte Bahn sich still mitbewegt. **Gemessen
und verworfen** (§14 „Kette K-F `sep04`"): `"mirror"` bleibt Default.
Der bleibende Befund ist dabei nicht der Verbinder, sondern der
Prüfstand — für 23 der 63 Wörter weicht das Anker-Array der beiden
Inits um höchstens 1,8·10⁻¹⁵ ab, und auf dieser Null-Änderung kippen
neun Wächter-Verdikte mit aiou-Ausschlägen bis +0,0800; das
0,003-Gate der Kettenarme entscheidet auf dieser Ebene also nichts
mehr.

**Anker · Sample · Schritt** — die drei Sorten Punkt, die im Fit alle wie
Punkte aussehen und ständig verwechselt werden. **Anker** sind die
Stützpunkte der Spline, also die Freiheitsgrade des Fits (120 je Buchstabe,
`templates.anchors`). **Samples** liegen auf der Spline zwischen ihnen — und
NUR dort liest die Zielfunktion die Tinte ab (~180 je Buchstabe); kein Anker
wird je selbst befragt. **Schritt** ist der Abstand zweier benachbarter Anker,
worauf `anchor_spike_ratio` misst. Ein Anker wirkt also nur mittelbar, über
die ein bis zwei Samples in seiner Umgebung; wer die Rückstellkraft am
Ankerort misst, beziffert eine Kraft, die in der Rechnung nicht vorkommt —
was einmal eine Fehldiagnose gekostet hat. Achtung auch beim Zeichnen:
`fitted_polyline_px` ist die SAMPLE-Reihe, nicht die Ankerreihe.

**Nachbarbindung** *(`core.fit.DEFAULT_SMOOTH_WEIGHT`,
`chain.CHAIN_LETTER_BIND_WEIGHT`)* — der Fit-Term gegen den **Anker im leeren
Papier**: die zweite Differenz der **Verschiebungen** je Federzug. Eine
Verschiebung des ganzen Strichs kostet exakt nichts, ein einzelner Anker, der
seine Nachbarn verlässt, quadratisch. Das unterscheidet ihn von den beiden
verworfenen Vorläufern: der **Biegeterm** (§7) nahm die zweite Differenz der
ANKER und bepreiste damit die Krümmung, aus der eine Schrift besteht; das
**Scharnier** (§8) bepreiste den Abstand („ein Sprung auf nahe Tinte ist immer
noch ein Sprung"). Existiert zweimal, weil es zwei Fit-Pfade gibt — im
Einzelbuchstaben-Fit und in den BUCHSTABENBLÖCKEN der Kette, wo alle
gespeicherten Vorkommen herkommen; nicht zu verwechseln mit
`CHAIN_CONNECTOR_SMOOTH_WEIGHT`, der die ANKER eines frei erfundenen Verbinders
glättet. **Gemessen und verworfen** (§11d): der Term wirkt — gestrandete Anker
−58 %, Spike-Verhältnis −45 % — und verschiebt trotzdem 18 % **mehr** Anker aus
der Tinte heraus, weil ein gebremster Anker seine Nachbarn mitnimmt. Aus einem
Anker im leeren Papier werden drei. Beide Gewichte bleiben auf 0.
→ qualitaetsmetrik.md §7, §8, §11a, §11d

**Zirkuläres Kriterium** — der Fehlschluss, einen Eingriff an einer Kennzahl zu
messen, die er selbst bestraft. Zweimal gemessen dokumentiert: die
**Nachbarbindung** senkt `anchor_spike_ratio` per Konstruktion, und weil das
Ernte-Gate denselben Grund führt, sah ihr Mehr-Ertrag (209 → 218 angenommene
Vorkommen, McNemar p = 0,021) wie ein Produktgewinn aus — **jeder** Gewinn war
ein zuvor mit `anchor_spike` abgelehntes Vorkommen, während die echte
Konvergenz schlechter wurde. Gegenmittel und Pflicht jeder Vorregistrierung:
ein Kriterium, das **weder in der Zielfunktion noch im Gate** steht (hier der
Abstand des gespeicherten Ankers zur Tinte). → qualitaetsmetrik.md §11b, §11d

**Gradientenzerlegung** *(`chain.gradient_decomposition`, `tools/pairlab/gradlab.py`)*
— die Diagnose, die vor jedem neuen Fit-Term steht: die Kraft **je Term und
je Anker** am gefundenen Optimum. Ein Optimum ist ein Punkt, an dem sich die
Kräfte aufheben; welcher Term einen Defekt festhält, ist damit eine
**Messfrage**, keine Vermutung. Bauregel — und der Grund für den Namen:
die Terme werden einzeln gerechnet und ihre **Summe gegen den echten
Gradienten geprüft** (`GRADIENT_SUM_RTOL`), sonst beschreibt die Diagnostik
eine andere Zielfunktion als die, der der Löser gefolgt ist. Gelesen wird
immer gegen eine **Kontrollpopulation** (dieselben Terme an den unauffälligen
Ankern derselben Lösung): ein Term, der am Defekt genauso stark zieht wie
überall, erklärt ihn nicht. → qualitaetsmetrik.md §11
*Technisch:* `core/fit.py::_sampling_operator`,
`core/template.py::build_sample_plan` → vom-scan-zum-schreiben.md Schritt 4

**`d_end`** *(verworfen)* — Abstand des Kettenendes eines gefitteten
Buchstabens zur nächsten Tinte, in x-Höhen; gedacht als „Nahtstellen-Kennzahl"
für die Fehlerart `E` („Knick nur am Rand"). Sie hat ihr vorregistriertes
Bestätigungskriterium auf der Rückhaltemenge **bestanden** (AUC 0,764,
p = 0,012) und wird trotzdem **nicht geführt**: gegen die anderen Fehlerarten
trennt sie auf Zufallsniveau (`E` gegen `W`/`B` 0,539), ist also nicht
nahtspezifisch, und sie bleibt hinter dem längst berechneten `peak` zurück
(0,888 für „irgendein Mangel" gegen „gut"). Der Eintrag steht hier, weil der
Name in §9/§10 vorkommt und weil „bestätigt, aber unbrauchbar" die Lehre der
Runde ist. *Technisch:* qualitaetsmetrik.md §10

**`meas`** *(Report-Spalte)* — die Zeile, die `doff` und `dconn` je
komponierter Verbindung im Wordbench-Report ausweist, plus Blockmediane
und `meas_excluded`. Ausgeschlossen (gezählt, nie stillschweigend): Zeilen,
deren Dissektion die Ernte selbst verworfen hat (`fit_ok`), und
Verbindungen, die aus einem freigegebenen Override gerendert wurden — ein
Override misst gegen sein eigenes Quell-Specimen konstruktionsbedingt ~0.
*Technisch:* `tools/wordbench/pairmeas.py`

**Report-Spalte** — eine Zahl, die **nie in den Loss eingeht**. Bauweise
im Repo streng festgelegt: eigener try/except, angehängt *nach* dem
stabilen Block, und der **Headline-Nachweis ist Pflicht** — ein Lauf vor
und nach der Einführung muss bis zur letzten Stelle identisch sein. Die
Linie dieser Spalten: Slant (R5) → Gleichzug (`jul30`) → `meas` (`aug02`)
→ Naht-Winkel (`sep02`) → Unstetigkeit (`sep06`).

**Slant-Spalte** — Report-Spalte, die die gemessene Schräglage der Vorlage
gegen die der komponierten Zeile stellt (90° = senkrecht), aus dem
Spaltenprofil. `tools/wordbench/slant.py`.

**Gleichzug-Audit** — Report-Spalten für zwei physikalische Invarianten
einer Gleichzug-Schrift: **(a) EIN FLUSS** — aufeinanderfolgende
Pen-down-Elemente müssen Ende-an-Anfang schließen (eine Lücke heißt: der
Stift ist gesprungen); **(b) EINE STRICHBREITE** — zwei fast parallele
Pfadstücke in einem bestimmten Abstandsband lesen sich als doppelt breiter
Strich („Doppelung“). Exaktes Nachfahren (Retrace) und transversales
Kreuzen sind erlaubt. `tools/wordbench/gleichzug.py`.

**Naht-Winkel** *(`seam_deg`)* — wie stark die Feder an der **Naht**
abknickt, also dort, wo ein generierter Verbinder den Buchstaben verlässt
(`dep`, Abgang) und den nächsten erreicht (`arr`, Ankunft). Gemessen wird
die Richtungsdifferenz **Abgehend minus Ankommend in Schreibrichtung**, in
Grad, positiv = die Feder dreht gegen den Uhrzeigersinn; das Fenster ist
mit 0,05 xh Bogenlänge bewusst *kleiner* als die 0,12 xh, auf die der
Composer seine Verbinder-Tangenten ausrichtet — auf dem Fenster der
Konstruktion selbst gemessen wäre der Restknick per Definition null. Auf
der eingefrorenen 1922er Worttafel geht der Verbinder im Median **+11,87°**
steiler ab, als der Buchstabe zuletzt lief, und kommt **−3,26°** flacher
an (Prüfung 2026-09-02, 206 von 214 Joins). Ausgeschlossen und gezählt:
Verbinder mit vorangestelltem Versal-Rückzug (deren „Abgang“ ist eine
gewollte 180°-Kehre). Echte Kehren (ſ/w/r/v) bleiben drin — Duktus, kein
Defekt. Report-Spalte, nie Teil des Loss.
*Technisch:* `tools/wordbench/seam.py::seam_angles`, `SEAM_WINDOW`;
Blockzeilen `seam_dep_median` / `seam_arr_median` (vorzeichenbehaftet) und
`seam_*_abs_median`. → tools/wordbench/README.md

**Unstetigkeits-Sensor** *(Report-Spalten `cont_*`, seit `sep06`)* — der
Sensor, der als erster die Größe misst, die der Autor tatsächlich sieht:
nicht wie WEIT die komponierte Mittellinie von einer Referenz liegt,
sondern ob sie mit sich selbst **stetig** ist. Anlass ist sein Leitsatz
vom 2026-09-06 — auffällig sind „die plötzlichen Änderungen an Stellen, wo
sie nichts zu suchen haben, weil da kein Richtungswechsel ist", während
der genaue Radius eines Bogens egal ist. Genau umgekehrt messen alle
Lineale, die ein komponiertes WORT beurteilen: `bench_loss`, `dtw_xh`,
`dconn`/`dspan` sind Abstände, und ein Knick und ein glatter Bogen durch
dieselben Endpunkte bekommen dieselbe Zahl. Referenzfreie Formterme hat
die **Natürlichkeitsmetrik** (Glätte · Eckenschärfe · Kollinearität) —
aber am einzelnen Buchstaben; dieser Sensor ist ihr Wort-Verwandter, nimmt
die Duktus-Ereignisse aus und liest Unstetigkeit statt Oszillation.
Gemessen wird auf den komponierten Federzügen an
jedem Punkt, der KEINE Landmarke ist (Federabsetzen, durchstoßende
Kreuzung, Retrace-Zone, Umkehrecke — je eine Feder Radius, alle vier
gezählt): **Knick**, **Wackler**, **Pfeilhöhe** (`bow_median` über das
ganze Wort, `bow_join` in der Umgebung der generierten Verbinder) und
`curv_loss`, die tiefste flache Stelle, die auf beiden Seiten eine
Wölbung hat. Die Fenster sind aus der FEDER abgeleitet, nicht aus einer
Runde: halbe Feder (0,0725 xh) für die Richtung, eine Feder (0,145) als
Rand und Landmarken-Radius, zwei Federn (0,29) als Sehne. Report-Spalten,
nie Teil des Loss. *Technisch:*
`tools/wordbench/continuity.py::continuity`, `KINK_WINDOW_UNITS` ·
`BOW_CHORD_UNITS` · `LANDMARK_RADIUS_UNITS` · `KINK_THRESHOLD_DEG` →
messjournal.md §14 („Übergänge S2")

**Bahn-Unstetigkeit · Kurzsehne** *(vorregistriert `sep24b`, nur
berichtend)* — der Unstetigkeits-Sensor auf einer GEFOLGTEN Bahn statt auf
der komponierten Mittellinie: die Größe, die das Blindurteil der
Folger-Eingabe-Leiter an der besten Sprosse fand und die kein Lineal sah —
feines Sägezahn-Zittern entlang der Schäfte und kurze Sehnen über das Weiß
zwischen parallelen Schäften. **Bahn-Unstetigkeit:** die ausgelieferte Bahn,
ungeglättet (der Treppenstufen-Verlauf ist, was das Auge sieht), durch die
gedruckte x-Höhe in Einheiten gebracht und mit der eingefrorenen Arithmetik
von `core/continuity.py` gelesen; Duktus-Ereignisse sind die Zugenden und die
Umkehrecken der Bahn selbst (Probe der Ableitung, ≥ 75°), je eine Feder
Radius, nicht die Saat — die bewegt der Arm. Gelesen: **Knick-Dichte**
(Knick-Ereignisse je x-Höhe Bahnlänge) und **Wackler** (RMS in Grad).
**Kurzsehne:** eine Strecke eines Zuges mehr als 1,5 px neben der Tinte,
0,05–0,2 xh lang — genau die Sehnen, die das `chords`-Maß der Leiter unter
seiner 0,2-xh-Schwelle nicht zählt. Beide entscheiden in `sep24b` nichts;
ob sie dem Auge folgen, zeigt erst der Vergleich mit dem Blindlauf.
→ Unstetigkeits-Sensor; Knick; Wackler; messjournal.md §14 „Stufe 3
gezielt: R-gate + R-split `sep24b`"

**Knick** *(`kink_max_deg`, `kink_count`)* — eine Richtungsänderung, die
an EINEM Punkt sitzt, obwohl dort kein Duktus-Ereignis ist: der Weg läuft
gerade, springt von 30° auf 40° Steigung und läuft gerade weiter. Gemessen
als die am Punkt KONZENTRIERTE Drehung, `|2·turn(W₁) − turn(2·W₁)|` über
die rückwärtige und vorwärtige Sehne — für einen Kreisbogen jedes Radius
exakt 0, für eine Ecke zwischen zwei Geraden exakt der Knickwinkel. Damit
misst die Zahl Unstetigkeit, nicht Krümmung, und ein enger Bogen des
Alphabets löst sie nicht aus. Gezählt wird ab **θ = arcsin(0,2) =
11,537°** — der Winkel, bei dem der Weg seine glatte Fortsetzung um ein
Zehntel der Strichbreite verlässt; das Verhältnis ist federunabhängig,
weil das Lesefenster die halbe Federbreite ist. Nicht zu verwechseln mit
**Knick am Rand** (`E`), der humanbench-Fehlerklasse, die derselben
Erscheinung mit dem Auge begegnet. *Technisch:*
`tools/wordbench/continuity.py`

**Wackler** *(`wobble`)* — das Zittern MITTEN im Zug: die Laufrichtung
schwankt hin und her, statt einem Trend zu folgen. Gemessen als Hochpass
auf das Richtungsprofil — die Richtung über die halbe Feder, entfaltet,
minus ihrem bogenlängen-gewichteten gleitenden Mittel über die Sehne —,
gemeldet als RMS in Grad. Gerade und sauberer Kreisbogen lesen beide ~0,
also zählt nur die Oszillation. Der geometrische Zwilling der
humanbench-Fehlerklasse **Gewackel** (`W`) und der Wort-Nachbar des
**Glätte-Sensors**, der dieselbe Größe auf einer einzelnen
Laufform-Zeile zählt. *Technisch:* `tools/wordbench/continuity.py`

**Natürlichkeitsmetrik (Sütterlin)** — die zweite, *referenzfreie* Metrik:
Weil Sütterlin einen pixeligen Scan mit konstanter Strichbreite hat, wäre
Pixeltreue das falsche Ziel. Stattdessen `score = 100 · Tor^0,5 ·
Natürlichkeit` — die **Deckung ist nur das Tor** (eine glatte Glyphe am
falschen Ort kann nicht hoch scoren), entschieden wird über fünf Terme am
gerenderten Verlauf: Glätte · Vertikalität · Eckenschärfe · Kollinearität
· Rückzug-Treue. **Zwei Metriken, eine pro Schrift** — ein kombinierter
`bench_loss` über Schwellzug und Gleichzug wäre bedeutungslos.
`core/quality_suetterlin.py` → qualitaetsmetrik.md §5

**Kreuzungsflucht** — der Anzeigename des Kollinearitäts-Abzugs
(`components.collinearity`): Läuft ein gerader Strich durch eine Kreuzung,
sollen die Gerade davor und die dahinter EINE Flucht bilden (Winkel `δθ`,
Versatz `δd`). Bisher trug die Kategorie in der Oberfläche das Wort
„Kreuzung“ (`optimize.cat.collinearity`) — genau wie die Kreuzungs-Marke
der Landmarken-Linse auf derselben Seite, ein Wort für zwei Dinge
(Autor-Entscheid 2026-09-23, mit der → Abzugs-Linse; seit deren Oberfläche
steht überall, wo die Kategorie beschriftet ist — Liste, Karten, Diagnose,
Wizard —, „Kreuzungsflucht"). Die Umbenennung trifft nur die Abzugs-Kategorie;
die Landmarke bleibt „Kreuzung“, und „Doppelzug“ kollidiert nicht (die
Landmarke heißt „Retrace-Zone“). → qualitaetsmetrik.md §5

**Messboden** — die Erkenntnis, dass 100 nicht erreichbar ist: runde
Federkappen gegen eckige Balkenenden, ±0,5 px Binarisierungs-Unsicherheit
an jeder Kante eines Drucks von 1866. Praktisch heißt das: **hohe 80er /
niedrige 90er ≈ im Rahmen der Messbarkeit perfekt.**

**Frozen-Reference-Regel** — die Torpfosten stehen fest. Eingefroren sind
Maske, Skelett, EDT, die geshapten Slots, die Template-Zeilen, der
gepoolte Nib und (seit `aug02`) `pair_instances.json`. Ein Experiment kann
die Metrik nicht dadurch „verbessern“, dass es die Binarisierung
verschiebt oder das Ziel neu exportiert. Während eines
Optimierungs-Loops sind zusätzlich Metrik-Module und Tests eingefroren:
geändert wird der Composer, nie das Lineal.

**Re-Baseline** — der bewusste, menschlich entschiedene Neu-Export dieser
Referenzen. **Zahlen über eine Re-Baseline hinweg sind nicht
vergleichbar** und werden im Journal ausdrücklich als solche markiert.

**Wurzel-Digest** *(`root_digest`)* — der Fingerabdruck einer
Fixture-Wurzel, damit man einer Kennzahl ansieht, **worauf** sie gemessen
wurde: SHA-256 über die *sortierte* Liste aus (relativem Pfad, Größe,
SHA-256 der Bytes) aller Dateien der Wurzel. Deterministisch (die
Sortierung ist die einzige Reihenfolge), blind für DATEISYSTEM-Zeitstempel
und Rechte (eine kopierte Wurzel behält ihre Identität), empfindlich schon
gegen ein einzelnes gekipptes Byte oder eine bloß hinzugefügte Datei.
**Der Digest identifiziert damit einen EXPORT, nicht einen DB-Stand**
(Befund `sep02`, §14 „Laufform LF11 — humanbench-Wortrunde"): das
`exported_at` im `manifest.json` ist Inhalt und geht mit ein, also
bekommen zwei Exporte derselben unveränderten Daten verschiedene Digests
und messen trotzdem identisch. Zu zitieren ist der Digest der Wurzel, auf
der wirklich gemessen wurde; ein Neu-Export verlangt einen neuen Digest,
ohne dass sich eine Zahl bewegt. Weil die
Wurzeln gitignored sind, hinterlässt ein Neu-Export sonst keine Spur — die
Prüfung vom 2026-09-02 fand ein Zahlenpaar, dessen Grundlage niemand mehr
rekonstruieren konnte (die **undeklarierte Re-Baseline**). Hausregel:
**jede genannte Headline nennt `exported_at` + die ersten 12 Hex daneben**;
`--expect-root <Präfix>` macht die erwartete Grundlage zur Vorbedingung und
bricht *vor* dem Messen ab.
*Technisch:* `tools/wordbench/roots.py` — EINE Umsetzung für alle, die ihn
tragen (`root_digest`, `check_expected_roots`, `announce_roots`, der Flag-Helfer
`add_expect_root_argument`), Kopfzeilen `root:` / `digest=`, volle Digests
im `--json`-Report unter `roots`; im Wordbench prüft derselbe Vorspann
zusätzlich das `page_sha256` des Manifests gegen die Tafel-Bytes.
Neben `tools.wordbench.run` trägt den Sensor seit `sep05` jeder Einstieg
in `tools/tracebench` und `tools/pairlab`, der eine Fixture-Wurzel liest —
vorher maßen die Duell-Werkzeuge stumm gegen die Wurzel, die gerade auf
der Platte lag —, dazu `tools.laufform.harvest` und
`tools.eigenhand.spans --check`. Wer ihn **nicht** trägt, steht in
werkzeuge.md, „Die Wurzel-Angabe“ (`--expect-root`).
Dazu die zweite Hälfte, `check_compared_roots`: der Kopf nagelt den Lauf
fest, nicht das, wogegen verglichen wird — `--compare`, `--rows` und
`--base` lesen darum den `roots`-Block der gespeicherten Datei und
verweigern eine fremde Basis, bevor gemessen wird (eine Datei ohne
`roots` bekommt eine Warnung statt einer Verweigerung).
→ tools/wordbench/README.md

**MAD** *(median absolute deviation)* — die robuste Streuung: Median der
absoluten Abweichungen vom Median. Anders als die Standardabweichung
verzieht ein einzelner Ausreißer sie nicht. Im Projekt die Streuungsangabe
schlechthin (MAD-Hülle je Anker, MAD-Whisker am Versatz). Hausregel:
**bei fehlender MAD wird kein „± 0,00“ gedruckt** — und bei n = 1 gibt es
keine.

**`laufform_dev_xh`** *(der Prüfstein)* — die Antwort auf „ist das, was die
Engine schreibt, noch das, was die Statistik sagt?“: der Abstand zwischen
dem aus den Vorkommen rekonstruierten Median und der aktuell gespeicherten
Laufform-Zeile. 0 = aktuell; ein Wert > 0 = veraltet. Wird auch schon beim
reinen *Lesen* der Aggregate mitgeliefert, damit die Frage ohne einen
Neuaufbau beantwortbar ist. `core/aggregate.py::laufform_deviation`

**Prüfstein** — allgemein: eine Bedingung, an der eine ganze Stufe geprüft
wird und die bindend über alle Stufen gilt (z. B. „nie über Hände mitteln“,
„Duktus bleibt Prior“, „Same-Hand-Headline unangetastet“).
→ handmodell-stufenplan.md §5

**Same-Hand-Disziplin** — Kopfzahlen werden nur gegen Vorlagen **derselben
Hand** gebildet. Die Abb.-22-Schülerschrift ist ein anderer Schreiber und
läuft als eigenes Set mit eigener Zahl, nie in der Headline. Fremde Hände
sind Kontext, nie Maßstab.

**Segment-Attribution** — die Zerlegung eines Wort-Losses auf seine Teile:
welcher Buchstabe und welcher Übergang trägt wie viel. Erst damit ist ein
Score handlungsfähig („der zweite n-Bogen kostet 0,11“ statt „das Wort ist
0,19“). `core/word_metric.py::score_word_segments`

**glyphbench · wordbench · pairlab · chainbench · glyphlab · wordlab** —
die Werkzeugfamilie. **Benches** *messen* (glyphbench: einzelne Buchstaben
gegen eingefrorene Referenzen; wordbench: komponierte Wörter und Paare
gegen echte Wortproben; chainbench: die beiden Fit-Pfade gegeneinander).
**Labs** *zeigen*: matplotlib-Overlays, aus denen man sieht, **warum** eine
Zahl schlecht ist (glyphlab: die Ableitung eines Buchstabens; wordlab: ein
komponiertes Wort über seiner Vorlage mit Penalty-Callouts; pairlab: die
Sektion eines Übergangs). Daneben steht als dritte Gattung **humanbench**,
das nicht rechnet, sondern *fragt*: es baut den blinden
**Bewertungsdurchgang** und wertet dessen Urteile aus. Merksatz aus den
Läufen: **die Skizzen des Autors waren das Messinstrument, der Bench der
Regressionswächter.** → werkzeuge.md

**Fixture-Wurzel** — das eingefrorene Eingabepaket eines Bench-Sets
(Crops, Masken, Skelette, Slots, Template-Zeilen, Laufform-Zeilen,
`pair_instances.json`, `word_instances.json`). Gitignored
(Open-Core-Moat), neu erzeugbar über
`tools/wordbench/export_fixtures.py` (DB-Pfad) oder `fetch_fixtures.py`
(API-Pfad, für Sitzungen ohne DB-Zugang).

**Referenzsatz (nachgefahren)** — die manuell per S-Pen nachgefahrenen
Wortbahnen (`word_instances`, Provenienz `authored`), an denen jeder
automatische Wortbahn-Kandidat gemessen wird. Der **Entwicklungssatz**
(Tuning) sind heute die 10 am 2026-08-13 nachgefahrenen Abb.-19-Wörter
(die · laden · linken · mit · muß · und · unter · Wer · will · zwei),
committete Konstante; jedes SPÄTER nachgefahrene Wort ist per Definition
**Rückhaltemenge** (Bestätigungssatz). Die tragende Invariante: Bewegung
gibt es nur BLIND und vorregistriert in Richtung Entwicklungssatz, nie
zurück — ein Wort, auf dem je getunt oder dessen Zahl je gelesen wurde,
kann nie wieder Prüfmaterial werden. Seit der **Split-Neuziehung**
(tintenfolger.md §2.5, vorregistriert 2026-08-16) ist die Rückhaltemenge
zweigeteilt: **Bestätigung A** (offen für vorregistrierte
Bestätigungsmessungen) und **Bestätigung B** (VERSIEGELT, öffnet erst
für die großen Adoptionsentscheidungen); der Entwicklungssatz wächst bei
Vollausbau der 63 Wörter deklariert um Galoppieren + das (12 Wörter /
19 Vorkommen). Ein Kandidat kann nie sein eigener Maßstab sein: die
`traced`-Ernte-Fits sind Ausgaben des Kandidaten, nicht seine Wahrheit.
*Technisch:* `word_instances.json` je Fixture-Wurzel;
`tools/tracebench/sets.py::TRACEBENCH_DEV_IDS`
→ proposals/tintenfolger.md §1 + §2.5

**Frame-Gate (`frame_stale`)** — der Maschinencheck, dass die
Registrierung einer gespeicherten Wortbahn noch die eingefrorene
Rect/Lineatur beschreibt, über deren Crop sie gezeichnet wird:
`|baseline_row+ty − (baseline_y−y0)| ≤ 4 px` (der vertikale Suchbereich
des Score-Gitters) und `|xh_px − (baseline_y−midband_y)| ≤ 0,51 px`
(halbes Pixel über ganzzahliger Lineatur). Fehlschlag STEMPELT die Zeile
(`frame_stale` mit Grund), droppt sie nie — Konsumenten zählen-und-
schließen-aus. Generalisiert die #334/#336-Fehlerklasse (Rect unter
gespeicherter Bahn editiert); beim `--only`-Refill prüft es gegen die
eingefrorenen `word.json` der Wurzel, beim Voll-Export gegen das Sidecar.
*Technisch:* `tools/wordbench/export_fixtures.py::_frame_stale_reason`

**tracebench** — der dritte Bench neben glyphbench (Buchstabe) und
wordbench (komponiertes Wort): er misst WORTBAHN-Kandidaten (Kettenfit,
Tintenfolger, InkSight, später Fusion) gegen den nachgefahrenen
Referenzsatz — Punktdistanz (`dtw_xh`), papertreues AIoU gegen die
Tintenmaske, Richtungs-Chamfer, Fehlerzähler an Kreuzungen/Marken/
Retraces. Ein Kandidat ist wörtlich eine `word_instances`-Zeile; die
Kriterien sind vorregistriert (messjournal.md §14), ein
Strukturdefekt vetot jeden Distanzgewinn. *Technisch:* die Mess-Module
`tools/tracebench/{metric,frames,counters,sets}.py` (Stufe B); Harness +
Provider folgen als Stufe C → proposals/tintenfolger.md §2

**k0-Protokoll** — die referenzfreie 63er-Auswertung der Ketten-Arme
(seit K0-Z `aug20`), das Gegenstück zum dev-19-Scoring: je Wort der
**Soll-Abstand** |Kreuzungen − Kompositions-Soll| + |Retrace-Zonen −
Zonen-Soll| (Soll aus `ductus_soll`, seit K0-S die EINE Soll-Pipeline
mit dem Wächter) plus `aiou` gegen die eingefrorene Maske; gepaart
über eine Basis mit Strich-Identitäts-Klassen (welche Zeilen sich
zwischen zwei Kandidaten überhaupt bewegten — verglichen werden die
geparsten Strichzüge, nicht die Datei-Bytes; in den §14-Einträgen
bis `aug21` „byte-identisch“ genannt — die Grundlage der
Identitäts- und Konstruktions-Vorhersage-Gates). Die stehende
aiou-Verlierer-Schwelle je Wort ist −0,003 (Messrauschen). Bis
`aug21` je Runde als Scratch-Skript neu gebaut, seither
`tools/tracebench/k0eval.py`. *Technisch:* Zähler aus
`tools/tracebench/counters.py`, Soll aus `soll.py` →
messjournal.md §14 „Kette K0-Z" (Erstform), `/verify-trace`
(Mess-Liturgie), werkzeuge.md (Werkzeug-Inventar)

**`dtw_xh`** — die Headline-Distanz des tracebench: unconstrained DTW
(euklidisch, in xh, symmetric-1-Schritte, beide Enden verankert, kein
Band), normalisiert durch die Länge T des optimalen Warping-Pfads (die
LDTW-Normalisierung, §6), beide Bahnen vorher arc-length-uniform
resampelt. **Nur vorwärts** — die Richtung ist Duktus-Wahrheit, ein
rückwärts besser passender Kandidat ist ein Duktus-Fehler
(Report-Spalte `dtw_reversed_better`, nie verrechnet). Eigener Name,
bewusst nicht „LDTW": Resampling + xh-Einheit machen die Zahl mit
publizierten Werten unvergleichbar. QC-Begleiter `dtw_max_absorption`
(max. Punkte einer Seite auf EIN Sample der anderen — der
Singularitäts-Wächter). *Technisch:* `tools/tracebench/metric.py::dtw`

**Marke** *(mark)* — die Strichklasse, die der tracebench VOR dem
Body-Vergleich herauslöst und separat zählt: ein nicht-erster Strich,
der komplett über `DIACRITIC_MIN_Y` (= 1 xh) schwebt und die
**Bogen-Kappe** nicht überschreitet — i-Punkt/-Strich, Umlautzeichen
und der u-Deckstrich. Letzterer erst seit `aug26`: bis dahin machte
ihn die Kappe zum Body, entgegen dieser Aufzählung und entgegen der
Erwartungstabelle `MARKS_PER_KEY` (→ **Bogen-Kappe**).
Der t-Querstrich kreuzt das Mittelband und bleibt Body (ihn zählt der
Kreuzungszähler). Gematcht per Zentroid mit Refusal; **fehlende Marken
sind Co-Primär-Gate**, mit gutem Body-`dtw_xh` nicht rückkaufbar — der
verschluckte i-Punkt ist der dokumentierte Fehlermodus des ganzen
Felds, den keine publizierte Metrik erfasst. *Technisch:*
`tools/tracebench/frames.py::classify_strokes`/`match_marks`

**Bogen-Kappe** *(arc cap)* — die dritte Bedingung der Marken-Klasse
(`MARK_MAX_ARC_UNITS`): ein schwebender Strich zählt nur bis zu dieser
Bogenlänge als **Marke**, darüber als Body. Sie hält aus der
Marken-Klasse heraus, was nur zufällig in der Oberlänge bleibt — ein
abgesetztes Versalien-Ornament, eine Oberlängenschleife, ein
Fit-Defekt, dessen Bahn die Tinte verlässt: solche Striche würden sonst
zur Marke erklärt und verschwänden damit aus dem Primärmaß.
Steht seit `aug26` bei **1,5 xh**, davor bei 0,8 — und 0,8 lag
INNERHALB der Marken-Population statt zwischen Marke und Body: auf der
eingefrorenen Referenz enden Punkte und Umlaute bei 0,652 xh, die
u-Bögen beginnen bei 1,039 xh. Die Höhe ist aus dem Breitenmodell
begründet (ein Kleinbuchstabe ist eine x-Höhe breit, ein Diakritikum
steht über EINEM Buchstaben), nicht aus der Verteilung; **angehoben und
nicht gestrichen**, weil die Kappe sonst ihren eigentlichen Zweck
verlöre. `--mark-arc-cap` reproduziert jeden alten Wert. *Technisch:*
`tools/tracebench/frames.py`. Der Marken-Nachfit hat seit `aug26` eine
EIGENE Kappe (`tools/pairlab/marks.py::MARK_MAX_INK_ARC_UNITS`, 1,6) —
früher davon abgeleitet, entkoppelt, damit eine Lineal-Änderung nicht
still die Kandidatenseite mitbewegt.
→ messjournal.md §14 „Lineal L-U"

**Retrace-Segment** — zweimal beschriebene Tinte als GEZÄHLTE Zone:
zusammenhängende antiparallele Sample-Paare (Detektor
`core.geometry.detect_retrace_pairs`, prox 0,15 xh, ≥ 3 Samples auf
gemeinsamem 0,02-xh-Raster), wobei Hin- und Rückschenkel EINER
Aus-und-zurück-Bewegung zu einer Zone fusionieren (über die
Partner-Indizes des Detektors — sonst verweigert das Zentroid-Matching
eine Bahn gegen sich selbst, und das authored-Identitäts-Gate schlüge
auf jedem Deckstrich-Wort an). Seit den Struktur-Zählern v2
(messjournal §14 `aug16`) zählt ein Pass nur als Retrace, wenn
sein Partner BOGEN-NAH liegt (Lücke ≤ 1,0 xh) und der Pass keine
Spitzen-Graze ist (Arc ≥ 0,30 xh); ferne Antiparallel-Nähe ist eine
→ Berührung, ein Partner im anderen Strich eine Überlagerung.
Robusteste Vergleichszahl ist das Bogen-Verhältnis
`retrace_arc_ratio`, die Zonen-Counts sind die Ortsdiagnose.
*Technisch:* `tools/tracebench/counters.py::count_retraces`

**Junction-Pinch** — der `aug17` benannte Verlustmechanismus der
Lotse-Route an Schleifenschlüssen: Der Viterbi-Ritt routet beide
Pässe eines Selbstschnitts über dieselben 1–3 Korridor-Pixel des
Skelett-Knotens; statt eines transversalen X entstehen zwei
tangentiale Y-Zusammenläufe, die das Durchstoß-Kriterium zu Recht
nicht zählt. Zwei Unterklassen mit verschiedenen Heilmitteln: der
PUNKT-Pinch (der spätere Pass belegt Korridor-Pixel erneut —
erreichbar über die Zonen-Ausweitung der Kartenfahrt, v0.7) und die
SCHLEIFEN-Klasse (der Aufwärts-Pass boardet die verschmolzene
Schiene genau auf Kreuzungshöhe, es gibt keine Wiederbelegung —
erreichbar nur über Karten-Vorfahrt an Karten-Selbstschnitten,
v0.8/v0.9). *Technisch:* `tools/inkpilot/pilot.py`
(`RIDE_DOUBLE_ZONE_MARGIN_UNITS`, `MAP_CROSSING_WINDOW_UNITS`,
`MAP_CROSSING_PIN`) → messjournal.md §14 „Lotse v0.7–v0.9",
proposals/tintenfolger.md §7.10

**Absprung** *(Lotse)* — ein maximaler Lauf von mindestens zwei
Punkten der Lotse-Bahn, die AUSSERHALB des Tintenkörpers liegen.
Der Körper ist die Vereinigung der Scheiben mit Radius
`width_map[p]` um jedes Skelettpixel `p`; in der
Medialachsen-Näherung ist der Abstand davon `slack = edt −
width_map[nächstes]`, negativ in der Tinte, positiv daneben, gemessen
in x-Höhen. Weil der Ritt das Skelett per Konstruktion fährt, ist
jeder Absprung von einem benannten Mechanismus gesetzt. Die
`sep04`-Forensik misst auf dev-19: **keines** der 3 350
Karten-Samples hat eine leere Bord-Umgebung (je Sample erhoben,
unabhängig vom Ursachen-Label — Fenster-Samples werden per
Konstruktion in den Brücken-Zustand gezwungen), der Schienen-Auslauf
liegt in 201 Punkten nie daneben, der gewöhnliche Ritt in 2 von
6 872 — was danebenliegt, ist **Karten-Vorfahrt**, und die
Ritt-Doppelzone in 49,5 % ihrer Punkte. Zwei Klassen tragen ihn:
Karten-Abdrift und Fenster-Versatz (beide unten). *Technisch:*
`tools/inkpilot/forensics.py` (`ink_slack_field`, `jump_events`,
`traced_pilot_word`, `blame`) → messjournal.md §14 „Lotse
Absprung-Forensik `sep04`"

**Karten-Abdrift** — die `sep04` benannte GEERBTE Absprung-Klasse der
Lotse-Route: In einer Ritt-Doppelzone gilt Karten-Vorfahrt
(`RIDE_DOUBLE_MAP_PRIORITY` seit v0.5, ausgeweitet um
`RIDE_DOUBLE_ZONE_MARGIN_UNITS` seit v0.7), und weil
`MAP_RUN_PIN_KNOTS` seit v0.16 auf „bridges" steht, wird der Lauf
NICHT an die Tinte zurückgepinnt — der Folger reicht die komponierte
Karte wörtlich durch. Messbar daran, dass der Überschuss des Stifts
über die Karte im Median exakt **+0,0000** ist: der Lotse fügt nichts
hinzu. Die Klasse trägt die tiefsten (bis 0,269 xh) und längsten
(Bogen bis 0,84 xh) Absprünge, ist aber KEIN Knotenphänomen: nur 5 der
11 sitzen an einem Skelettknoten vom Grad ≥ 3 (Lokalitäts-Schranke
0,35 xh), 5 haben gar keinen Knoten so nah — sie ist ein Lauf entlang
der Zone. **Ihre Ursache liegt in der
PLATZIERUNG der Komposition, nicht im Folger** — der Lotse macht sie
nur sichtbar; die Rettungswege stehen darum bei den Platzierungs-Armen
(§7.9). *Technisch:* `tools/inkpilot/pilot.py`
(`RIDE_DOUBLE_MAP_PRIORITY`, `RIDE_DOUBLE_ZONE_MARGIN_UNITS`,
`_assemble_ride`s `map_mask`) → messjournal.md §14 „Lotse
Absprung-Forensik `sep04`", proposals/tintenfolger.md §7.9

**Fenster-Versatz** — die `sep04` benannte SELBST GEMACHTE
Absprung-Klasse der Lotse-Route und der einzige Mechanismus, mit dem
die Route die Tinte aus eigenem Antrieb verlässt: In einem gepinnten
Kreuzungs-Fenster wird die Kandidatenmenge des Viterbi auf den
Karten-Zustand allein reduziert (`states[k] = [(None, 0.0)]`), und
`_pin_map_runs`/`_pin_forced_runs` verschieben den Lauf danach STARR,
bis seine Enden die Bord-Punkte treffen — der Bauch des Laufs wird
dabei mit hinausgetragen. In 11 von 15 Ereignissen lag die Karte
selbst auf der Tinte; Median-Überschuss über die Karte **+0,0928 xh**,
maximal +0,2146. Zweischneidig und darum lange unsichtbar: in 12
weiteren Fenstern zieht dieselbe Pinnung um −0,0165 xh ZURÜCK zur
Tinte, sodass die Summe unauffällig bleibt und die v0.9/v0.11-Gates
bestanden wurden. Benannte Konversionen: formtreue statt starrer
Pinnung, und `map_slack_xh` als Nie-schlechter-als-die-Karte-Budget.
*Technisch:* `tools/inkpilot/pilot.py` (`MAP_CROSSING_WINDOW_UNITS`,
`MAP_CROSSING_PIN`, `_pin_map_runs`, `_pin_forced_runs`) →
messjournal.md §14 „Lotse Absprung-Forensik `sep04`",
proposals/tintenfolger.md §7.9

**Plateau-Anker** — der `aug19` adoptierte Pinnungs-Mechanismus der
Lotse-Route (v0.11, L1e): Jeder Karten-Selbstschnitt in einem
Fenster-Lauf erhält einen ANKER (Offset = nächster
Skelett-Verzweigungsknoten − Schnittpunkt, Suchradius 1,0 xh), und
das Offset wirkt als starres PLATEAU von ±0,35 xh statt als
Punkt-Knoten — eine Kreuzung überlebt eine lokal konstante
Verschiebung exakt (beide Pässe verschieben sich gleich, das X
wandert starr auf den Tinten-Knoten), während Punkt-Knoten das
Offset-Feld an genau der Kreuzung scheren, die sie sichern sollen
(das gemessene v0.10-Negativ: Merge/Oskulation in dichten Clustern).
Plateaus, die sich entlang IRGENDEINES beteiligten Passes
überlappen, verschmelzen GLOBAL (Union-Find über die
Anker-Identitäten) zu einem Cluster mit einem gemeinsamen
Mittel-Offset — der dichte Cluster verschiebt sich als Ganzes.
*Technisch:* `tools/inkpilot/pilot.py` (`MAP_RUN_PIN_KNOTS`,
`PIN_KNOT_PLATEAU_UNITS`, `map_crossing_knots`, `_pin_map_runs`) →
messjournal.md §14 „Lotse v0.10/v0.11 `aug19`"

**Marken-endständige Assembly** — die `aug19` als **Kette v2**
adoptierte Formulierungsänderung (K-A): der Ketten-Kandidat emittiert
die Diakritika-Striche eines Wortes (Assembler-Kriterium: alle
Samples über `DIACRITIC_MIN_Y`) NACH allen Körper-Strichen, in der
komponierten Engine-Ordnung, die auch die Hand schreibt — die
v1-Assembly setzte sie je RUN zwischen die Läufe, und das
ordnungstreue forward-DTW zahlte die Sequenz-Inversion als die
gesamte unter/muß-Kollaps-Klasse (unter 0,4503 → 0,0854 bei
byte-identischer Geometrie; Kette-p90 0,236 → 0,099). Eine reine
ORDNUNGS-Änderung der Strichliste; ihre Adoption war die erste
datierte Re-Baseline eines Duell-Kandidaten (alle gepaarten
Vergleiche rechnen seither gegen v2). *Technisch:*
`tools/laufform/harvest.py` (`HarvestOptions.marks_last`,
`chain_word_strokes`), `tools/pairlab/trace.py::
diacritic_stroke_units` → messjournal.md §14 „Kette K-A `aug19`"

**Entdrillung** *(untwist)* — der `aug19` adoptierte
Lotse-Mechanismus (v0.13, `UNTWIST_WINDOW_UNITS` = 0,5) gegen die
GEWEBE-Form der Doppel-X-Duplikate: Die Duplikat-Orte tragen mehrere
Roh-Schnitt-Ereignisse desselben Pass-Paars in kleinem Fenster
(3/5/6 Ereignisse, wo die Hand 1/1/0-mal kreuzt), Entfernen muss
darum PAARWEISE geschehen, damit die Parität die topologisch nötige
Kreuzung stehen lässt (die v0.12-Sehne entfernte alle und das X
mit). Je Ereignis-Paar wird der Wiggle-Bogen (die Seite mit der
größeren Sehnen-Abweichung) an der Sehne der beiden Schnittpunkte
GESPIEGELT — richtungserhaltend, lokal, geloggt. Gemessene Grenzen:
Geometrie allein trennt ein Gewebe nicht von einem echten ENGEN
Doppel (mits t-Paar, 0,07 xh — das 0,8-Fenster tötete es), und die
Paar-Entfernung ist PARITÄT-BLIND — die `aug20`-Autopsie zeigt sie
am Galoppieren-G-Kopf das echte X mitsamt seinem Duplikat fressen
(2 → 0, wo die Hand 1 schreibt); der benannte Diskriminator ist das
Lineal-Soll-Budget (eigener Eintrag). *Technisch:*
`tools/inkpilot/pilot.py::untwist_strokes` → messjournal.md §14
„Lotse v0.13/v0.14 `aug19`", „G-Kopf-Ritt-Autopsie `aug20`"

**Lineal-Soll-Budget** *(ruler-soll budget)* — die `aug20`-Korrektur
der soll-budgetierten Entdrillung (v0.15/v0.16): Ein Entdrillungs-Paar
darf nur fallen, wo die Ereignis-Nachbarschaft danach nicht unter ihr
Karten-Soll rutscht — und das Soll zählt der GEFRORENE
Kreuzungs-Detektor des Lineals selbst (`crossing_points` auf der
xh-skalierten Karte: Durchstoß-Kriterium, Arc-Floor, Merge) statt
roher Segment-Schnitte. Die Autopsie fand die rohe Zählung jeden
Karten-Schnitt ~doppelt listen (will: 10 roh gegen 4 gezählt) — exakt
wills falsches v0.15-Veto; mit Lineal-Zählung löst sich das Veto, das
G-Kopf-Veto feuert korrekt, mits echtes t-Doppel bleibt geschützt.
Gehört zur v0.16-Leiter der selektiven Pinn-Stufen (`bridges` ·
`zones`; bridges ∪ zones = all). Seit v0.17 arbeitet das Veto als
**Reservierungs-Veto**: das Soll wird je Entdrillungs-Pass
eins-zu-eins auf die Ereignisse gematcht, reservierte Ereignisse
sind unpaarbar — jede ZÄHL-Variante (Radius wie Delta) fällt in
dichten Clustern als Commons-Problem (unters 12 Events über
1 Soll: jede Einzelentfernung findet einen Ersatz-Matcher, die
Kaskade räumt die Stelle trotzdem leer). *Technisch:*
`tools/inkpilot/pilot.py::map_self_intersections` (Soll-Quelle),
`::pin_run_mask` (Stufen), `UNTWIST_SOLL_BUDGET` ·
`UNTWIST_SOLL_MATCHING` →
messjournal.md §14 „Lotse v0.16/v0.17 `aug20`"

**Karten-Soll-Vollständigkeit** — die `aug20` gestellte Frage
nach den Kreuzungen, die die Karte GAR NICHT führt (Wächter
können nur schützen, was das Soll kennt) — **noch am selben Tag
GEMESSEN beantwortet: die Karte ist vollständig.** Die
Platzierungskarte auf der ROHEN komponierten Karte matcht
**41 von 41** Hand-X des Dev-Satzes (Ortsfehler median
0,159 xh); die vermeintliche Lücke (unters t-Stamm-Doppel:
Abstieg + 0,07-xh-versetzter Rückpass, der K1b-Befund) war die
0,12-xh-ABTASTUNG von Soll-Quelle und Ritt-Bahn — eine
Auflösungs-Grenze (v0.18), keine Kompositions-Lücke. Was
karten-seitig bleibt, sind Soll-X ohne Hand-Partner (mit-2,
linken: die Karte kreuzt, wo DIESE Hand nicht kreuzt) —
Beleg-Varianz, kein Fehler. *Technisch:* messjournal.md §14
„Karten-Soll-Autopsie"/„t-Stamm-Ritt-Autopsie `aug20`",
tintenfolger.md §7.9

**Doppel-X-Duplikat** — die seit Lotse v0.11 dominante
Rest-Spurious-Klasse des Kreuzungszählers (4 der 6 Zählungen):
Dieselbe Hand-Kreuzung wird vom Kandidaten ZWEIMAL gezeichnet, weil
die gepinnten Fenster-Pässe doppelt durch die Knoten-Nachbarschaft
wackeln — zwei nah beieinanderliegende Kreuzungs-ORTE, von denen
einer matcht und der andere als unecht zählt. Kein
Topologie-Erfindungs-Fehler (das X ist real, nur doppelt); benannter
nächster Mechanismus: EIN X je Knoten-Cluster (Begradigung der
Fenster-Teilbahn je Pass durch den Knoten). *Technisch:*
messjournal.md §14 „Lotse v0.11 `aug19`",
proposals/tintenfolger.md §7.9

**Durchstoß-Kriterium** *(pierce test)* — die v2-Definition der
gezählten Schleifenkreuzung (Owner-Spezifikation aus dem manuellen
Audit): Eine Kreuzung existiert nur, wo eine Linie die andere
DURCHBRICHT — eindeutig auf einer Seite herein, auf der anderen
heraus, beidseitig geprüft. Formal: TLS-Gerade durch das
±0,25-xh-Fenster jedes Passes; die Fensterenden des anderen Passes
müssen auf entgegengesetzten Seiten liegen, beide ≥ 0,05 xh
(≈ halbe Strichbreite) heraus. Ersetzt die 15°-Winkel-Schwelle: eine
Retrace-Ablösung ist keine Kreuzung, wie spitz ihr Winkel auch sei,
und ein flacher Schleifen-Schluss ist eine, wie flach er auch sei
(impliziter Konditionierungs-Boden arcsin(0,05/0,25) ≈ 11,5° — darunter
beantwortet die Tinte die Frage selbst nicht). Seit v2.1 zusätzlich
RETRACE-INTERN verweigert: Ein Ring, dessen beide Chords einander
Antiparallel-Partner des Retrace-Detektors sind, ist der beiläufige
Selbstschnitt eines Hin-und-zurück-mit-Ablösung, keine
Struktur-Kreuzung; für antiparallel-benachbarte Paare liegt der
effektive Boden damit bei der Detektor-Toleranz 25°. Gezählt werden
Kreuzungs-ORTE, nicht -Ereignisse. *Technisch:*
`core/landmarks.py::_pierces` (von `tools/tracebench/counters.py`
re-exportiert), Konstanten
`PIERCE_WINDOW_UNITS`/`PIERCE_MARGIN_UNITS`/`CROSS_PARTNER_NEAR_UNITS`
→ messjournal.md §14 (Struktur-Zähler v2 + Nachtrag v2.1)

**Berührung (Struktur-Zähler)** *(touch)* — Vorbeischreiben statt
Retrace: zwei Passagen derselben Bahn laufen nahe und entgegengesetzt
(der Retrace-Detektor flaggt sie), aber zwischen ihnen liegt entlang
des Wegs mehr als 1,0 xh — die Feder kam später wieder vorbei, sie
fuhr nicht zurück. Eigene gezählte und berichtete Klasse neben
Retrace und Überlagerung (Partner im anderen Strich), nie Teil eines
Loss; auf der Duell-Seite gepunktet gezeichnet. Die v1-„erfundenen
Retraces" der Kette waren überwiegend erfundene Berührungen — die
Komposition schreibt Buchstaben zu eng aneinander vorbei.
*Technisch:* `core/landmarks.py::structure_zones` (von
`tools/tracebench/counters.py` re-exportiert),
`RETRACE_MAX_PARTNER_GAP_UNITS`
→ messjournal.md §14 (Struktur-Zähler v2)

**Hand-Überschuss** *(excess over the hand)* — die Tinten-Umkehrungen
eines Kandidaten MINUS die der handgespurten Referenz derselben Zeilen,
statt der Rohzahl: die Hand schreibt auf dev-19 selbst 47
Tinten-Umkehrungen (Sütterlin-Spitzen, Retraces), der Tintenpfad 79, der
Defekt ist also der Überschuss +32 und nicht die 93 der Kopfzeile. Der
Nebenbefund des Stummel-Filters (`sep11`), der die Hypothese „93 statt 74
= Preis der kleinen Stummel" an der Quelle widerlegte; laut Prüfer der
wertvollste Ertrag der Runde und Kandidat für den nächsten
Umkehr-Sensor (Pre-Reg auf ≤ +20, kein Wort mehr als 1 schlechter).
*Technisch:* Sonde `probes/stummel_hand_rev.py` unter
`temp/tintenpfad-sep11/stummel/`, noch keine Spalte in
`tools.tracebench.reversals` → messjournal.md §14 „Tintenpfad-Arme `sep11`"

**Papier-Strecke** *(paper length)* — die Länge der gefahrenen Bahn über
PAPIER-Pixeln, in x-Höhen je Wort, mit demselben Papier-Test wie die
Papier-Umkehr (Grau-Mittelwert des Crops, oder `--paper mask` die
eingefrorene Maske; `tools.tracebench.reversals`, Spalte `paper_len_xh`).
Der zweite
Sensor der Nachtschleife `sep10`, weil der erste blind ist: eine gerade
Sehne durchs Papier kehrt nirgends um und zählt als Papier-Umkehr null,
misst aber Strecke. Beide zusammen lesen: Umkehr = Kritzel, Strecke =
Sehne oder Ausflug.

**Papier-Umkehr** *(paper reversal)* — der Zickzack, den das Auge als
Defekt liest, getrennt vom Zickzack, der Duktus ist. Eine **Umkehr**
ist ein Vertex der Kandidaten-eigenen Polylinie, dessen beide
anliegenden Segmente (nach Ausdünnen auf ≥ 0,5 Bildpunkt)
`cos < −0,7` einschließen; sie ist eine **Papier**-Umkehr, wenn ihr
Bildpunkt Papier ist (Grauwert oberhalb der Mitte zwischen Tinten- und
Papierniveau DIESES Ausschnitts, wahlweise die eingefrorene
`ref_mask`). Die Trennung ist die Lehre der Runde 9: eine Umkehr IN
der Tinte ist ein Feder-Ereignis — `Galoppieren` trägt 24 davon und
sieht gut aus —, und der erste, duktus-blinde Zähler derselben Runde
wurde auf den Einspruch des Autors zurückgezogen (dieselbe Lehre wie
beim **Kringel-Katalog**: ein Sensor ohne Landmarken-Bewusstsein misst
den Duktus statt des Defekts). Nicht resampelt, weil das
Lineal-Resampling genau das kurze Hin und Her löscht, das gezählt
wird. Berichts-Sensor, an kein Gate gebunden und in keinem
`bench_loss`. *Technisch:* `tools/tracebench/reversals.py`,
`MIN_SEGMENT_PX` · `COS_MAX`
→ messjournal.md §14 („Kette K-E `sep09`", „Kette K-G
Saat-Registrierung `sep09`")

**Duell-Ansicht** — die Sichtbarmachung des Tintenfolger-Duells: ein
selbst-enthaltenes HTML, das je Wort ALLE Bahn-Kandidaten als
schaltbare Ebenen über dem echten Crop zeigt, die Hand-Nachfahrung
immer als grüne Referenz, plus die Schreib-Animation — ein Play-Knopf
animiert alle sichtbaren Bahnen synchron in Schreibreihenfolge
(`stroke-dashoffset`, konstante Stiftgeschwindigkeit in xh, Absetzen
als echte Lücke). Finale Form UND Entstehung, nebeneinander statt als
Zahlenzeile. *Technisch:* `tools/tracebench/view.py`
→ proposals/tintenfolger.md §4c

**Residualprofil** — die Kurve unter jedem Wort der Duell-Ansicht, die
je Verfahren zeigt, WO die Kopfzahl `dtw_xh` herkommt: x = Bogenlänge
entlang der Hand-Nachfahrung (nur Tinte, Absetzer als gestrichelte
Marker), y = Abstand der Kandidaten-Bahn in x-Höhen. Kein naives
Punkt-n-gegen-Punkt-n bei gleicher Punktzahl (das verschöbe nach der
ersten Extraschleife alles Folgende zum Phantomfehler), sondern der
per-Sample-Abstand ENTLANG der optimalen DTW-Zuordnung, die auch die
Kopfzahl mittelt — deshalb ist der Mittelwert über alle
Zuordnungspaare exakt `dtw_xh`, und das Profil kann der Zahl nie
widersprechen. Flach nahe 0 = sauber, Berge = daneben; Marken bleiben
wie in der Kopfzahl außen vor; die Anzeige-Dezimierung behält je
Fenster das SCHLECHTESTE Sample (ein Ausreißer kann nicht
weggeglättet werden), und Hover setzt eine Sonde an die entsprechende
Wortstelle. *Technisch:* `tools/tracebench/view.py::residual_values`
(über den Warping-Pfad `metric.DtwResult.pairs` — Anzeige-Zugang zur
Zuordnung, zahlenneutral) → reference/messjournal.md §14

**Chronik (tracebench)** — die create-only Rundenhistorie des Duells:
jeder Optimierungs-/Mess-Lauf wird als zeitgestempeltes Verzeichnis
NEBEN dem privaten Archiv-Klon abgelegt (Artefakte + Duell-HTML +
INDEX-Zeile), nach der dbsnapshot-Disziplin — nie löschen, nie
überschreiben, leere Snapshots verweigert, nichts davon im Repo
(Bahndaten sind gelernter Datensatz, Open-Core-Regel). So bleibt der
Fortschritt über die Folger-Runden browsebar; die spätere öffentliche
Methoden-Seite bedient sich HIER, als bewusste
Produkt-Flächen-Entscheidung. *Technisch:*
`tools/tracebench/chronik.py` (`KS_CHRONIK_ROOT` ·
`$KURRENTSCHRIFT_ARCHIVE`-Nachbar) → proposals/tintenfolger.md §4c

**Route G** *(prior-free control)* — der Kontrollkandidat des
Tintenfolger-Duells: gewinnt eine Schreibreihenfolge AUS DER TINTE
ALLEIN — Skelett → Segmentgraph → Greedy-Traversierung per
Gute-Fortsetzung — und macht damit erstmals messbar, was der
Duktus-Prior wirklich kauft (die Differenz zu Kettenfit/Folger auf
denselben 10 Dev-Wörtern). Ausdrücklich KEIN Konkurrent: Schlägt der
Kettenfit ihn nicht klar, ist das ein Befund erster Güte. Er trifft
genau drei Entscheidungen — linkester Endpunkt als Startpunkt, ein
Skalarprodukt am Knoten, Absetzen bei Sackgasse — und lehnt jeden
gelernten Anteil ab (auch den Startpunkt-Prior des Referenz-Codes, der
auf Unterschriften gefittet ist). Der publizierte MATLAB-Code (Diaz et
al. 2022, MIT) läuft hier nicht und ist deshalb die *Spezifikation*, nicht
die Abhängigkeit. *Technisch:* `tools/routeg` (`graph.py` baut,
`recover.py` läuft, `to_candidate.py` rahmt um; Kandidaten-Label
`routeg-graph`, nie `routeg-wor`). *Anzeige-Name auf der Duell-Seite
seit 2026-08-16:* **Nullprobe** (→ Duell-Namen).
→ proposals/tintenfolger.md §4b, messjournal.md §14

**Duell-Namen** *(display names of the tracing duel)* — die lesbaren
Verfahrensnamen der Duell-Seite und der späteren öffentlichen
Methoden-Seite (Owner-Entscheid 2026-08-16), je ↔ technischer Name:
**Hand** (die eigene S-Pen-Nachfahrung, die Referenz) · **Tintenpfad**
(die Strang-Dekodierung, `tools/pairlab/tintenpfad`: Tinte zuerst,
Buchstaben danach; der Begriff war der Name, bevor er Anzeigename wurde —
**seit dem Autor-Entscheid A45 vom 2026-09-12 der Standard-Folger der
Kampagne**, eigene Seite verfahren-tintenpfad.md, §14
„Tintenpfad-Adoption `sep12`") · **Kette** (der
Kettenfit MIT Struktur-Wächter — seit A45 Baustein und messbare Route,
aber nicht mehr die Duell-Basis; seit dem Entscheid von 2026-08-16 die EINZIGE Kette:
fit-erfundene Kreuzungen sind nie richtig, join-gebildete stecken im
Soll-Budget; seit Kette v5 `aug26` ist der ganze Wächter-Stack —
Kompositions-Soll, Ratsche, Zone 0,55 — der Default von
`pairlab.follow`, ein Lauf ohne Flags IST die Kette; der Folger OHNE
Wächter heißt **Kette-frei** und ist ein Diagnose-Arm, nie Duell-
Kandidat, weil er Tinte deckt, indem er Struktur zerstört) · **InkSight** (Small-p, derender-Prompt; der text-Prompt
war Diagnose und ist von der Seite genommen) · **Nullprobe** (die
prior-freie Kontrolle, technisch Route G/`tools/routeg` — die Probe
ohne Wirkstoff) · **Lotse** (Arbeitstitel: Skelett direkt fahren, Duktus
als Karte an Abzweigungen; `tools/inkpilot`, eigene Seite
verfahren-lotse.md). Geplant: **Zögling** (eigenes Trajektorien-Modell auf
Engine-Paaren, Route B2) · **Vier Augen** (Fusion beider Routen) ·
**Chor** (ordnungs-bewusste Auswahl unter Varianten). **Feinschliff**
(Natürlichkeitsfilter als zweite Stufe) ist als Mess-Arm verworfen (§14
„Lotse v0.6" `aug16`, als Kandidaten-Knopf `aug20` geschlossen) und nur
noch der Schalter „Feinschliff (nur Anzeige)" der Duell-Ansicht. Was der
Tintenpfad als STANDARD-FOLGER mitbringt (A45, `sep12`): seine erklärte
Acht-Schalter-Konfiguration ist die Vorgabe des Werkzeugs, neue Arme
werden gegen ihn gemessen, und die Kette wird zum Baustein. Technische
Namen bleiben in Code und datierten §14-Einträgen unverändert — dieser
Eintrag ist die Übersetzungstabelle. *Technisch:* Label-Marker in
`tools/tracebench/view.py` (`CHAIN_MARKERS`/`CONTROL_MARKERS`)
→ proposals/tintenfolger.md §7.8

**Wächter-Ausgang** *(guard outcome)* — was der Struktur-Wächter mit
EINEM Wort getan hat, aus den Runden-Protokollen des Folgers gelesen
und seit `aug26` eine Spalte des k0-Protokolls: `clean` (jede Runde
im ersten Anlauf angenommen) · `halved` (angenommen nach halbiertem
`max_delta`) · `zonal` (angenommen erst nach der zonalen Neu-Lösung
mit gepinnten Ankern) · `revert-r<n>` (spätere Runde verworfen, das
Wort behält Runde n) · `revert-init` (Runde 1 verworfen — das Wort
behält den Ketten-Init und wurde GAR NICHT gefolgt). Die Stufen der
v5-Autopsie: gegen den rundenatomaren Soll-Wächter waren 26 von 31
bewegten Wörtern `revert-init`, v5 macht daraus `zonal`. Daneben der
**Stack-Sensor**: `k0eval` liest die Wächter-Flags beider Dateien und
warnt bei Abweichung — zweimal in zwei Tagen wurde sonst gegen den
falschen Folger gemessen. *Technisch:*
`tools/tracebench/k0eval.py::guard_outcome`/`guard_stack`
→ messjournal.md §14 „Kette v5"

**Verfahrensseite** — die Register-Seite eines Duell-Verfahrens unter
`docs/reference/` (`verfahren-kette.md` · `verfahren-lotse.md` ·
`verfahren-inksight.md` · `verfahren-nullprobe.md` · seit 2026-09-11
`verfahren-tintenpfad.md`; dazu seit A43 vom 2026-09-09
`verfahren-uebergaenge.md` für die Route Übergänge, die selbst nicht im
Duell antritt): Steckbrief
(Anzeige-Name, Code-Heimat, aktuell adoptierte Konstanten) plus
Versions-/Arm-Ledger mit Verdikt und §14-Anker. Die Konvention (eine
Versionsnummer je vorregistriertem Arm; Stand = Menge der adoptierten
Mechanismen; keine rückwirkende Umnummerierung; die Nullprobe bewusst
unversioniert) steht in der Übersicht. Register, keine zweite
Wahrheit: jede Zahl dort ist ein datiertes Zitat, der Beleg wohnt in
messjournal.md §14. *Technisch:*
`docs/reference/verfahren.md` (Übersicht + Konvention),
Nachzieh-Pflicht in docs/dokument-status.md
→ reference/verfahren.md

**Gute-Fortsetzung** *(good continuation)* — die Gestalt-Regel, mit der
ein prior-freies Verfahren an einer Kreuzung entscheidet, welcher Ast
weiterläuft: der, dessen Richtung die einlaufende am besten fortsetzt.
In Route G ein einziges Skalarprodukt über ein 5-Punkt-Fenster; im
Referenzverfahren eine gewichtete Summe `π_ij` aus Außenwinkeln,
Innenwinkeln und Krümmung plus Dijkstra durch den Cluster. Die
Kreuzung ist in JEDER zitierten Arbeit der benannte harte Fall — die
Regel ist das Beste, was ohne Duktus-Wissen zu haben ist, und ihre
Lücke gegenüber dem Prior ist genau das, was Route G beziffert.
*Technisch:* `tools/routeg/recover.py::_walk` (`DIRECTION_WINDOW`)
→ proposals/tintenfolger.md §4b

**grid_step_crop_px** — der Präzisionsboden einer InkSight-Bahn: das
Modell quantisiert seine Ausgabe auf ein 225-Stufen-Gitter über dem auf
Langseite 224 skalierten, weiß gepaddeten Eingabebild, also beträgt ein
Gitterschritt `max(Langseite/224, 1)` Crop-Pixel — bei unseren 154–310 px
breiten Wort-Crops bis ~1,4 px. Die Spalte wird je Wort mitreportet,
damit dieser Anteil des gemessenen Fehlers nie stillschweigend dem
Kandidaten zugerechnet wird. *Technisch:*
`tools/inksight/prepare.py` (`frames.json`) → proposals/tintenfolger.md §4

**Bewertungsdurchgang** *(labelling round)* — eine Runde, in der ein Mensch
gefittete Buchstaben **blind** beurteilt: je Bildschirm ein Ausschnitt der
Vorlage mit der gezeichneten Mittellinie darüber, dazu eine Kategorie der
**Fehler-Taxonomie**, ein **Ortsmarker** und, wenn er mag, ein freier Satz.
Anlass ist die Lücke zwischen Geometrie und Wahrnehmung: `geo_rmse`,
`cov_rmse_local` und `anchor_spike_ratio` messen Abstände, keine davon
misst, ob eine Abweichung *stört*. Der Durchgang beantwortet genau eine
Frage — **welche Fehlerart sieht welche Kennzahl überhaupt?** — und liefert
ausdrücklich keine Schwellwerte, keinen Detektor und keine Note „wie gut
sind die Fits“.
*Technisch:* `tools/humanbench` (`build.py` baut, `page.py` rendert,
`analyse.py` rechnet in der vorregistrierten Reihenfolge)
→ menschliche-bewertung.md

**Gefüllte Ringe** — der Anzeigefehler, den die Vorbereitung der ersten
humanbench-WORT-Runde (`sep02`) zutage förderte, und seither eine Konstruktionsregel
(`menschliche-bewertung.md` §3.6b): die Silhouette eines Federzugs ist
ein Außenring PLUS die Ringe seiner Binnenflächen, und die Urteilsseite
füllte jeden Ring einzeln statt die Gruppe als EINEN Pfad mit
`fill-rule: evenodd`. Folge: jede Schleife läuft zu (das `Z` von „Zorn"
als massiver Tropfen). Tückisch ist nicht die Hässlichkeit, sondern die
RICHTUNG des Schadens — zugefüllt sehen beide Arme genau an den
Merkmalen gleich aus, über die geurteilt werden soll (Schleifenweite,
Binnenraum, Bogenrundung), also antwortet der Beurteiler ehrlich „kein
Unterschied". Ein Anzeigefehler dieser Art rauscht nicht, er **zieht zur
Mitte** und redet jeden Kandidaten klein — vorhergesagt aus dem
Mechanismus; wie groß der Effekt ist, hat noch keine Runde sauber
gemessen (dazu bräuchte es dieselben Bilder unter beiden Fassungen).
Behoben in PR #492. Ob der Fehler außerdem Urteile erreicht hat, ist
offen: der Bestand sagt nein (die Payloads tragen das erst mit #492
eingeführte Format), das Sitzungsprotokoll der LF11-Runde sagt, die
ersten 27 Bildschirme seien noch auf der alten Anzeige gelaufen — eine
vorher geöffnete Browser-Seite erklärt beides und hinterlässt keine
Datei (§14 „Laufform LF11 — humanbench-Wortrunde").
Regel daraus: vor der ersten Runde eine Form mit Binnenfläche
gegenprüfen — und falls eine Anzeige doch mitten in einer Runde repariert
wird, teilt das die Runde: die Grenze liegt im Zeitstempel, die
bereinigte Menge wird nach demselben Auswerteplan gezählt (Wiederholungen
stimmen nie mit) und trägt unter sechs vollständigen Paaren keinen
Adoptionsanspruch; berichtet werden beide Lesarten.
→ menschliche-bewertung.md §3.6b, messjournal.md §14 („Laufform
LF11 — humanbench-Wortrunde")

**Fehler-Taxonomie** — die sechs Kategorien, in denen ein
Bewertungsdurchgang urteilt, plus ein Modifikator. Sie sind die
Schnittstelle zwischen Auge und Zahl — jede spätere Kennzahl wird gegen sie
gebaut —, deshalb steht ihre operative Definition ausführlich in der
Methodendoku und nicht nur als Knopfbeschriftung im Code. `G` und `K`
beantworten die Frage **allein**, die Fehlerarten **addieren sich**, `U`
kombiniert mit allem. Beurteilt wird die Mittellinie gegen die Tinte
**ihres eigenen** Buchstabens; die Strichbreite kommt nicht vor.

- **`G` — gut.** Keine Stelle, die man markieren würde. Zugleich die
  billigste Probe darauf, dass die Regel verstanden wurde: `G` darf in der
  Auswertung **nie** zusammen mit einer Fehlerart auftauchen — wer zögert,
  setzt die Fehlerart plus `U`.
- **`A` — Ausreißer.** *Eine* Stelle springt aus der Kette, die
  unmittelbaren Nachbarn sitzen richtig; der Fehler ist ein **Punkt** (mit
  dem Daumen abgedeckt, ist der Buchstabe in Ordnung). Das menschliche
  Gegenstück zum **Anker im leeren Papier**.
- **`W` — Gewackel.** Die Linie folgt der Tinte im Groben, zittert aber um
  ihren Sollverlauf, oder eine Rundung läuft als Vieleck statt als Bogen.
  Kein einzelner Übeltäter, sondern **Unruhe**. Trägt bis auf Weiteres auch
  die eckig gelaufene kleine Schleife („der Kringel ist eher ein Quadrat als
  ein Kreis“), für die eine eigene Kategorie `R` vorgesehen ist.
- **`B` — Bereich daneben.** Ein **zusammenhängendes Stück** der Kette liegt
  neben seiner Tinte, für sich glatt und plausibel, nur am falschen Ort.
  Gegen `A` die Ausdehnung, gegen `W` die Glätte, gegen `K` der Rest des
  Buchstabens.
- **`E` — Knick am Rand.** Die Beanstandung sitzt **ausschließlich** im
  ersten oder letzten Stück der Ankerkette; definierend ist der **Ort, nicht
  die Form**. Dahinter steckt überwiegend ein **abgeschnittener Anstrich**:
  der Fit beginnt zu spät, das erste Stück Tinte bleibt unbedeckt, der Knick
  ist nur dessen sichtbarer Rest. Eine andere Krankheit als ein Ausreißer
  mittendrin — dort ist Tinte da und der Fit verlässt sie trotzdem.
- **`K` — komplett daneben.** Kein Schweregrad, sondern ein **Ausschluss**:
  der Fit gehört nicht zu diesem Buchstaben, es gibt nichts zu markieren.
  Solche Vorkommen fliegen aus der Bewertung *aller* anderen Kategorien —
  ein Totalausfall wäre sonst überall ein Positiv und höbe jede AUC, ohne
  dass eine Kennzahl irgendetwas Spezifisches gesehen hätte.
- **`U` — unsicher** *(Modifikator)*: Das Urteil steht, der Beurteiler steht
  nicht dafür ein. Gerechnet wird zweimal, mit und ohne — weichen die
  Zahlen auseinander, ist das ein Befund über die Kategorie, nicht über die
  Kennzahl.

*Technisch:* `tools/humanbench/page.py::CATEGORIES`
→ menschliche-bewertung.md §2 · qualitaetsmetrik.md §9

**Vorregistrierung** *(pre-registration)* — der Auswerteplan wird
geschrieben, **bevor** die Zahlen da sind: Reihenfolge der Auswertung,
Ausschlüsse, Mindestbesetzung, die Auflösung, die die Daten überhaupt
tragen, falsifizierbare Erwartungen und was ein Ergebnis auslösen darf.
Ohne ihn passt man die Auswertung hinterher an die Daten an — bei sechs
Kategorien und acht Kennzahlen findet sich immer eine Zelle, die etwas
zeigt, und niemand weiß hinterher, ob sie gesucht oder gefunden war.
Bindend wird der Plan erst durch seinen Zusatz: **Was nicht im Plan steht,
ist eine nachträgliche Idee und wird als solche gekennzeichnet** — mit
Datum und Anlass, als eigener Nachtrag, ohne eine vorregistrierte
Auswertung zu ersetzen. Ein Nachtrag *nach* den Labels ist keine
Vorregistrierung mehr, sondern eine Hypothese für die nächste Runde.
Dieselbe Disziplin wie das **Kill-Kriterium** (§3) und das vorregistrierte
A/B vor jeder rendernden Änderung. → menschliche-bewertung.md §4

**Verlässlichkeitsschranke · blinde Wiederholung** *(test–retest)* — ein
Teil der Bildschirme zeigt ein bereits beurteiltes Vorkommen ein zweites
Mal, ohne es als Wiederholung kenntlich zu machen. Aus der
Selbst-Übereinstimmung folgt die Obergrenze dessen, was eine Kennzahl je
erreichen kann: Wer sich in einer Kategorie nur in 6 von 12 Fällen selbst
bestätigt, für den kommt auch ein *perfekter* Detektor nicht wesentlich
darüber hinaus — und der Satz „unsere Kennzahl ist blind für X“ wäre
**unfalsifizierbar**. Deshalb wird jede AUC mit dieser Schranke berichtet,
und unter einer vorher genannten Übereinstimmung wird für die Kategorie
*keine* Blindheit behauptet. Gemessene Lehre: zufällig gezogene
Wiederholungen messen **seltene** Kategorien nicht — bei 10 % Prävalenz
enthalten 12 Paare je etwa ein Ja, die Übereinstimmung kommt fast ganz aus
Einigkeit über die Neins. Wiederholungen sind nach Kategorie zu schichten.
*Technisch:* `tools/humanbench/build.py::pick_repeats` mit
`REPEAT_MIN_GLYPH_COUNT`/`REPEAT_JITTER`, Auswertung
`analyse.py::reliability` → menschliche-bewertung.md §3.2

**Abdeckungsmatrix** *(coverage matrix)* — die Kopf-Ausgabe eines
Bewertungsdurchgangs: je **Kategorie × Kennzahl** eine AUC gegen „Kategorie
gesetzt / nicht gesetzt“ (AUC = die Wahrscheinlichkeit, dass die Kennzahl
ein zufälliges Vorkommen *mit* der Fehlerart höher bewertet als eines
*ohne*; 0,5 = blind, 1,0 = perfekte Trennung), `K` ausgeschlossen und je
Zeile mit ihrer **Verlässlichkeitsschranke** daneben. Sie wird **grob**
gelesen — „sichtbar überhaupt?“, also deutlich über ~0,7 —, nie fein: bei
10–15 Positiven je Kategorie liegt der Standardfehler bei ≈ 0,09, ein
Unterschied von 0,04 ist auf solchen Daten nicht auflösbar und wird nicht
neu verhandelt.
*Technisch:* `tools/humanbench/analyse.py::coverage_matrix`,
Standardfehler nach Hanley-McNeil → menschliche-bewertung.md §1

**Rückhaltemenge** *(hold-out)* — der Teil der Stichprobe, der bewusst
**ungelabelt** bleibt (`reserve.json`, durch dieselbe Austeilung
bandbalanciert wie der gelabelte Teil). Regel: **entwickeln auf dem
gelabelten Satz, bestätigen auf der Rückhaltemenge.** Eine Kennzahl, die
gebaut wird, um zu sehen, was dieser Durchgang gefunden hat, wäre sonst auf
denselben Labels abgestimmt *und* bestätigt — also gar nicht bestätigt;
ohne den zweiten Durchgang gilt sie als unbestätigt und darf keine
Entscheidung tragen. *Technisch:* `tools/humanbench/build.py`, `--n-label`
→ menschliche-bewertung.md §3.3

**Provenienz-Stempel** *(`provenance.json`)* — was der Builder ungefragt
neben jede Runde schreibt: Runde, Modus, Bauzeit, Quelle, Saat, Bänder,
Zoom, Rand, Wiederholungsregeln, **Code-Commit und -Branch**, die
verwendeten Eingaben und alle Zählungen. Grund: Ein Urteil gilt gegen
**einen** Stand des Fits. Ändert sich der Algorithmus — und genau das ist
der Zweck der Übung —, werden die Urteile nicht wertlos, sondern zum
**Vorher-Zustand**; aber nur, wenn festgehalten ist, worauf sie sich
bezogen haben. Fehlt der Stempel, ist die zweite Runde keine Fortsetzung,
sondern eine neue, unvergleichbare Messung — und die erste damit verloren.
Aus demselben Grund ist das Instrument ein **Werkzeug im Repo** und kein
Skript je Runde. Nicht zu verwechseln mit der **Provenance** einer
gespeicherten Geometrie (§2): Jene sagt, wer eine Zeile gezeichnet hat,
dieser, gegen welchen Stand geurteilt wurde.
*Technisch:* `tools/humanbench/build.py::provenance`
→ menschliche-bewertung.md §7

**paariger Blindvergleich** *(paired comparison)* — der
Vorher/Nachher-Durchgang: dasselbe Vorkommen **zweimal gerechnet**,
nebeneinander auf **einem** Ausschnitt, eine einzige Frage — „welche Linie
folgt der Tinte besser?“ — und drei gleichwertige Antworten: links ·
rechts · **kein Unterschied erkennbar** (das ist ein Ergebnis, keine
Ausrede — der Streit liegt dann unter der Sichtbarkeit). Er tritt an die
Stelle eines zweiten Kategorien-Durchgangs, weil „gut“ kein absoluter
Maßstab ist: Zwischen zwei Sitzungen verschiebt sich die Latte um einen
unbekannten Betrag, und nach Runde eins weiß der Beurteiler, wonach er
sucht. Die Seitenzuordnung steht ausschließlich im Schlüssel, die Seiten
werden je Bildschirm aus der Saat gezogen, Wiederholungen werden
**gespiegelt** gezeigt. Er misst die **Richtung** („ist es besser
geworden?“) auf denselben Vorkommen — nicht die Prävalenz je Fehlerart und
keine Fehlerrate. *Technisch:* `tools/humanbench/build.py::build_paired`
→ menschliche-bewertung.md §8

**Echtheitsfrage** *(authenticity question)* — die zweite der beiden Fragen,
die ein **paariger Blindvergleich** stellen kann: **„welche sieht echter
geschrieben aus?“** statt „welche Linie folgt der Tinte besser?“. Sie löst die
Genauigkeitsfrage ab, sobald beide Linien gleich gut auf der Tinte liegen —
dann misst jene nichts mehr (zwei genaue Linien sind beide genau). Gefragt
wird nach dem Schriftbild, nicht nach der Nähe zur Vorlage; die beiden können
einander sogar zuwiderlaufen, weil eine Linie, die jeden Skelett-Zacken
mitnimmt, genauer ist und weniger geschrieben aussieht. Weil sie etwas anderes
misst, sind ihre Runden mit denen der Genauigkeitsfrage **nicht vergleichbar**
— das Instrument trägt die gestellte Frage deshalb in die Kopfzeile des
Ergebnistextes (`ECHTHEIT/n` gegen `VERGLEICH/n`), damit ein Text auch ohne
seinen Plan zuzuordnen bleibt. *Technisch:*
`tools/humanbench/page.py::QUESTIONS` (`--question ink | authentic`),
Auswertung `analyse.py::analyse_paired`
→ menschliche-bewertung.md §8, §8a

**Wortrunde** *(word round)* — der dritte Modus des Bewertungsdurchgangs und
der einzige, der die drei sichtbarsten Defekte des Geschriebenen überhaupt
zeigt: den **Anker-Median-Zickzack** einer Laufform-Zeile, den **zu dünnen
Strich** und den **Knick an der Naht**. Jedes eingefrorene Lineal ist für sie
blind (das Resampling schluckt den Zickzack, keine Kennzahl trägt die Breite,
der Knick sitzt unter dem Messfenster) und der Kategorien-Durchgang ebenfalls,
weil er einen *Buchstaben* zeigt und eine *Mittellinie* zeichnet. Die
Wortrunde zeigt stattdessen ein ganzes Specimen-Wort mit **zwei Kompositionen
als Tinte** darüber — gefüllte Silhouetten und Verbinder-Kapseln ihrer eigenen
Breite — und stellt die **Echtheitsfrage**. Vorregistriert entschieden wird
sie bei **≥ 60 % Kandidat unter den entschiedenen Bildschirmen und ≤ 25 % „kein
Unterschied“ über alle**, und nur, wenn die gespiegelten Wiederholungen zeigen,
dass nicht nach Position geantwortet wurde. *Technisch:*
`tools/humanbench/build.py --word-arms` (`build_word`), Erzeuger
`tools/humanbench/wordarm.py`, Auswertung `analyse.py::analyse_paired` mit
`ADOPT_CANDIDATE_SHARE`/`ADOPT_MAX_TIE_SHARE`
→ menschliche-bewertung.md §8a

**Sichtbarkeitsschwelle** *(visibility floor)* — der Betrag, um den ein Arm
die Zeichnung bewegen muss, damit eine **Wortrunde** ihn überhaupt entscheiden
KANN; abgelesen am `arm_gap` (dem symmetrischen Tintenversatz je Wort, in
x-Höhen). Sie ist eine Eigenschaft des Instruments und **keine Schranke**:
gemessen wird sie an Runden, die dieselbe Achse geschnitten haben — Runde 5
mit einer starken Klasse ab 0,1186 xh und 9,7 % Unentschiedenen, Runde 7 mit
einer starken Klasse ab 0,0221 xh und 34,5 % (innerhalb der Runde 7 tragen die
entschiedenen Bildschirme 0,0311 xh gegen 0,0146 der unentschiedenen, innerhalb
der starken Klasse trennt der Versatz aber kaum noch). Ein Mindest-`arm_gap`
als Adoptionsgate wäre dasselbe Nachstimmen, das die Vorregistrierungs-Praxis
verhindert; was folgt, ist eine **Bau-Auflage**: wer eine Klasse „sichtbar“
nennt, nennt in der Vorregistrierung den Versatz, bei dem er das behauptet.
Der andere Ausweg ist nicht die Schranke, sondern der Rahmen — ein Ausschnitt
je Naht statt je Wort, also eine Änderung am Instrument.
→ menschliche-bewertung.md §8a („Der Auswerteplan“), messjournal.md §14
(„Übergänge J6 `sep08`“)

**Arm-Datei** *(arm file)* — die Eingabe einer **Wortrunde**: je Seite eine
JSON-Datei mit einer Komposition je Fixture-Wort — Registrierung plus
`strokes` (Punkte in x-Höhen, y nach oben von der Grundlinie, mit
Strichbreite) und `fills` (Silhouetten) —, also wörtlich das, was
`compose_word` liefert. Der Builder komponiert **nichts** selbst: ein
Instrument, das seinen eigenen Kandidaten rechnete, könnte von dem Lineal
wegdriften, das ihn bestätigen soll. Zwei Größen daraus wandern in den
Schlüssel: der **`arm_gap`** (wie weit die beiden Arme auf diesem Wort
auseinanderlaufen, symmetrisch, in x-Höhen — die Schwere-Achse, an der die
Bänder geschnitten werden) und die **Verdachtsklasse** (`--strata`, die
deklarierte Fehlerklasse eines Wortes, über die die Wiederholungen ausgeteilt
werden). *Technisch:* Vertrag im Kopf von `tools/humanbench/build.py`,
Referenz-Erzeuger `tools/humanbench/wordarm.py`, Prüfsumme je Arm im
Provenienz-Stempel → menschliche-bewertung.md §8a

**Bahn-Arm** *(trace arm)* — eine **Arm-Datei**, deren Inhalt keine
Komposition ist, sondern eine **gefolgte Bahn**: die Mittellinie, die der
Tintenfolger über der Tinte der Platte gefahren ist, aus einer
`tools.tracebench`-Kandidatendatei in den Rahmen des Fixture-Eintrags
gerechnet (`tools/humanbench/tracearm.py`, `sep07`, Runde 9 zur
K-E-Claim-Trennung). Er trägt weder `fills` noch Strichbreiten, und daran
hängen zwei Folgen, die niemand einstellt: die Seite zeichnet ihn als
**gecaste Mittellinie über der unverblassten Platte** statt als Tinte auf
verblasstem Grund, und die Runde stellt die **Genauigkeitsfrage**
(`VERGLEICH`) statt der Echtheitsfrage — „echter geschrieben" hat an einer
Mittellinie nichts zu greifen. Eine Bahn-Runde ist mit einer
Kompositions-Wortrunde deshalb nicht vergleichbar. *Technisch:*
`build.py::draws_ink` liest die Frage an den Armen ab und schreibt sie in
Umschlag und Stempel → menschliche-bewertung.md §8a

**Ortsmarker · Ortsprüfung** — der eine Punkt, den der Beurteiler je Bild in
den Ausschnitt klickt (die auffälligste Stelle, nicht alle), und die
Auswertung darüber. Sein Wert liegt darin, dass er **unabhängig von der
eigenen Rechnung** ist: Eine Ortsaussage, die aus dem selbst berechneten
Maximum stammt, ist zirkulär und belegt nichts — daran ist die frühere Zahl
„die Gate-Ablehnungen sitzen an Strichgrenzen“ zerbrochen. Zwei vorab
festgelegte Auswerteregeln: **ein fehlender Marker ist kein Datum** (nicht
markiert heißt „nicht markiert“, nie „dort ist kein Fehler“; die
**Markerquote** wird mitberichtet, denn sinkt sie über die Sequenz, ist das
Ermüdung und keine Aussage über die Bilder), und **Bilder mit mehreren
Kategorien zählen nur in die Gesamtfrage**, weil bei einem Punkt nicht
entscheidbar ist, welcher Fehlerart er gilt.
*Technisch:* `tools/humanbench/analyse.py::place_check`; die Koordinaten
stehen im Panel-Pixelrahmen und werden über den Schlüssel auf Ankerindex
bzw. Strichgrenze zurückgerechnet → menschliche-bewertung.md §3.7

---

## §5 Werkbank und Prozess

**Werkbank** — die Admin-Oberfläche als **eine** Arbeitsfläche statt
fragmentierter Tabs. Seit dem Redesign „aus einem Guss“ (2026-08) ist der
ganze Admin die Werkbank: eine **Vorlagen-Auswahl** und darunter drei
Ansichten — **Buchstaben · Übergänge · Wörter** —, jede nach dem Muster
Übersicht ⇄ Detail, mit dem Subjekt in der URL, sodass jeder Quersprung
ein normaler Link ist. **Jede Ebene nimmt frei eingetippte Ziele an:** eine
Kombination oder ein Wort, das keine Vorlage je geschrieben hat, muss
trotzdem richtig aussehen und bemängelbar sein.
→ optimierungs-werkbank.md

**Stufen-Doktrin** — die bindende Rollenverteilung, wer welche Stufe
liefert. Grundregel: **Manuell hinzufügen nur, wo Ground Truth entsteht,
die das System nicht selbst herleiten kann. Alles Generierte wird
bemängelt.** Also: Tafel-Duktus und das Nachfahren eines misslungenen
Worts sind Menschenarbeit; Laufform, Übergangs-Grammatik und Komposition
sind Algorithmus-Territorium und werden reklamiert, nicht von Hand
gepatcht. Begründung: **„Ein Mangel schärft die Regel für alle Wörter, ein
manueller Eingriff repariert genau eine Stelle.“** → optimierungs-werkbank.md §3

**Abstandsprofil (Werkbank)** — die Kurve unter einer Wort-Karte der
Werkbank (`/admin/woerter`, Detail): je Punkt der gespeicherten
Nachfahrung der NÄCHSTE Abstand zur Engine-Komposition, in x-Höhen,
über der Bogenlänge der Nachfahrung — flach nahe 0 = deckungsgleich,
Berge = daneben; Hover setzt eine Sonde an die Stelle im
Platten-Ausschnitt. Ein **Anzeige-Maß der Werkbank**, bewusst NICHT
das Residualprofil der Duell-Seite (→ §4): Nachfahrung und Komposition
segmentieren ihre Striche verschieden (generierte Verbinder,
aufgeschobene Marken), eine Schreibreihenfolge-Zuordnung (DTW) würde
dort Segmentierung als Fehler melden — deshalb nächster Abstand statt
Zuordnung, und deshalb nie mit `dtw_xh` zu verwechseln. Eine Richtung
(Nachfahrung → Engine): überschüssige Engine-Tinte zeigt die
Overlay-Ansicht, nicht diese Kurve. *Technisch:*
`app/src/sections/admin/words/distanceProfile.ts` +
`DistanceProfileChart.tsx` → proposals/optimierungs-werkbank.md

**Auftragskorb** *(`work_items`)* — statt Screenshots eine Tabelle: Der
Autor markiert in der Werkbank einen Buchstaben, ein Paar oder ein Wort
(⚑) und legt daraus einen Auftrag ab — Ebene, Ziel-Schlüssel, wo gesehen,
freie Notiz. Mehr ist von der Mensch-Seite nicht gefordert; die Ebene heißt
**„wo gesehen“, nicht „wo verursacht“**. Migration `0020`/`0022`.

**Korb-Notiz** *(`work_items.kind = "note"`)* — die vierte, zielfreie Ebene
des Auftragskorbs: eine allgemeine Kleinigkeit ohne Buchstabe, Paar oder
Wort — eine Admin-UI-Falte, ein schiefes Wort in der Oberfläche —, für die
sich ein GitHub-Issue nicht lohnt. Ihr ganzer Inhalt ist der Notiztext (das
einzige Pflichtfeld), angelegt direkt im Korb statt über ⚑, das immer etwas
Bestimmtes markiert. Läuft dasselbe Protokoll, nur ohne Pflicht-`stage`:
das Stufen-Vokabular benennt Stufen des Schreibwegs. →
optimierungs-werkbank.md §5

**Landmarken-Linse** — die Ebene der Buchstaben-Ansicht, die zeigt, WAS die
Struktur-Erkennung in einem Buchstaben sieht, und zwar auf der
geschriebenen Form statt in einer Tabelle: Kreuzung als Ring, Retrace-Zone
als Band entlang der Bahn, Absetzen als Strich, Umkehrecke als Quadrat,
Kringel als Kreis im Maß seiner **Öffnungsweite `D0`**, Verschmelzung als
schraffiertes Band. Grund für die Fläche (Autor-Wunsch 2026-09-07): Die
Landmarken tragen den Duktus-Soll, den Tintenfolger-Zähler und den
Kringel-Katalog — und waren bis dahin nur im Messlauf sichtbar. Wer den
Duktus autort, konnte nicht sehen, ob die Erkennung ihn richtig liest.
Gezeichnet werden **dieselben Erkenner**, mit denen die Bench misst; der
einzige Griff der Linse ist ⚑ (→ **Landmarken-Auftrag**), denn die
Landmarken-Ebene ist GENERIERT und fällt damit unter „nur bemängeln“ der
Stufen-Doktrin.
*Technisch:* `core/landmarks.py` (die gemeinsame Heimat der Erkenner, aus
`tools/pairlab/landmarks.py`, `tools/tracebench/counters.py` und
`tools/tracebench/kringel.py` hierher gezogen, weil `api/` nicht `tools/`
importieren darf), Route `GET
/sources/{id}/templates/{glyph_key}/landmarks`, SPA
`sections/admin/letters/LandmarkPanel.tsx` + `LandmarkOverlay.tsx`.
→ optimierungs-werkbank.md §8

**Landmarken-Auftrag** *(`work_items.kind = "landmark"`)* — die fünfte
Korb-Ebene: eine Beschwerde über EINE erkannte Struktur eines Buchstabens
(„hier fehlt eine Kreuzung“, „der Kringel ist falsch klassiert“, „hier ist
keine Ecke“). Sie trägt den `glyph_key` wie ein Buchstaben-Auftrag — die
Landmarken-Ebene ist aus genau dieser Zeile abgeleitet, eine zweite
Schlüsselspalte wäre ein zweiter Name für dasselbe —, und WELCHE Landmarke
mit welchen Zahlen gemeint ist, schreibt die Linse selbst in die ersten
zwei Zeilen der Notiz: Zeile 1 die Identität (`Landmarke: Kringel #1
(loop#1) · d · Tafel-Duktus (Variante 0)`), Zeile 2 die gemessenen Werte.
Darunter steht, was der Autor sieht. Die **Stelle ohne Marke** ist der
Sonderfall ohne Index: ein Klick ins Leere meldet, dass an dieser Stelle
eine Marke FEHLT — die Beschwerde, die eine reine Marker-Fläche nicht
annehmen könnte. → optimierungs-werkbank.md §8

**Landmarken-Erkennung** *(`stage = "landmark_detector"`)* — die einzige
Stufe des Korb-Vokabulars, die KEINEN Schritt des Schreibwegs benennt: der
Buchstabe war richtig, der Erkenner falsch. Sie steht in der Triage-Reihe
zuletzt vor `not_reproducible`, weil die Reihenfolge auch hier gilt — erst
fragen, ob der autorierte Duktus stimmt, dann den Sensor verdächtigen, der
ihn liest. → optimierungs-werkbank.md §8

**Abzugs-Linse** — die Auskunft, WO die Gleichzug-Metrik einem Buchstaben
seine Punkte abzieht, statt nur die Zeile „Abzüge: Deckungslücke 0,18 ·
Ecken 0,17 …“ zu nennen. Verortet wird im **Tafel-Ausschnitt**, nicht auf
der geschriebenen Form — dort hat das Lineal gemessen, und die
Fluent-Weitung verschiebt a/e/o/u zur Renderzeit. Nur die Tafelzeile (V0)
und nur Gleichzug: eine Laufform-Zeile wurde nie gegen einen Ausschnitt
gemessen, und die Kurrent-Metrik kennt keine Abzugs-Kategorien. Die sechs
Kategorien und ihre Metrik-Terme: Glätte (`smoothness`), Senkrechte
(`verticality`), Ecken (`corner`), → **Kreuzungsflucht** (`collinearity`),
Doppelzug (`retrace`), → **Deckungslücke** (`coverage`). Gerechnet wird
live mit dem heutigen Lineal, nicht der Stempel; weicht der gespeicherte
Listenwert um mehr als 0,005 ab, steht er als „gespeichert: …" daneben.
In der Buchstaben-Ansicht ist sie der Schalter **Abzüge** unter
„Landmarken" (Autor-Entscheid 2026-09-23): der gedimmte Ausschnitt mit der
gemessenen Mittellinie, je Kategorie eine eigene Markenform in EINEM
Farbton (→ Abzugs-Token), Legenden-Chips als Kopfzeile und Filter, die
Pins ①–⑤ im Bild und als Liste daneben, beidseitig wählbar. ⚑ legt einen
gewöhnlichen Buchstaben-Auftrag (`kind = "letter"`) ab, denn die
Beschwerde trifft den Duktus oder die Ableitung — ein Streit mit dem Lineal
selbst ist ein Proposal samt Re-Baseline, kein Korb-Fix; Untertitel „Wo
das Lineal abzieht — kein Fehlerbefund.“
*Technisch:* `core/quality_localize.py` (ruft
`suetterlin_quality_metrics` unverändert und baut die Stellen aus dessen
Bausteinen nach), Route `GET
/sources/{id}/templates/{glyph_key}/penalty-sites`, Schema
`PenaltySitesOut`; Oberfläche `sections/admin/letters/PenaltyPanel.tsx`,
`PenaltyOverlay.tsx`, `penaltyLens.ts`. → qualitaetsmetrik.md §5,
proposals/optimierungs-werkbank.md §9

**Abzugsstelle** — ein verorteter Abzug der → **Abzugs-Linse**: eine Ecke,
ein Senkrechtlauf, ein gewerteter Glätte-Abschnitt, eine Kreuzung, eine
Gruppe fehlender oder überschüssiger Pixel, ein Randstück, ein Stück
Mittellinie neben dem Skelett. Jede trägt ihren Teil der gezeigten
Kategoriezahl, und **die Teile einer Kategorie summieren sich auf diese
Zahl bis zur vierten Stelle**. „Term“ heißt: der Teil ist der Term selbst
(Ecken, Kreuzungsflucht, Doppelzug); „Anteil“ heißt: der Abzug läuft durch
ein `exp`, ein Produkt oder eine Wurzel und ist proportional verteilt
(Glätte, Senkrechte, Deckungslücke). Pixel, die je Achse höchstens drei
Pixel auseinander liegen, sind eine Stelle, nicht zwei, und das kettet sich
fort — jedes Pixel wird um eine `RIM_PX`-Scheibe gedehnt (praktisch ein
3×3-Block), und gedehnte Pixel, die sich berühren, gehören zusammen. Die
linearisierten Punkte (`points_est`) reihen die fünf teuersten Stellen als
Pins (Rang 1–5, in der Oberfläche ①–⑤) — eine Reihung, nie die Hauptzahl.
*Technisch:* `PenaltySite` in `core/quality_localize.py`; die Ecken-Stelle
trägt ihre Ankernummer (`numbers.anchor`), und über DIE verbindet sie sich
mit der Umkehrecke der Landmarken-Linse, nicht über den Index.
→ qualitaetsmetrik.md §5

**ohne Ort** *(Abzugs-Linse)* — der Teil eines Abzugs, der zählt, aber
keine Stelle hat: in der Antwort eine Stelle mit `x`/`y = null`, in der
Oberfläche eine eigene Zeile „ohne Ort" ohne Marke, und im Legenden-Chip
als Summe („0.0658 ohne Ort"). Vor
allem zwei Fälle: Dice-Fehlpixel im Saum von `RIM_PX = 2 · DEAD_BAND_PX` =
1,5 px um die andere Maske — die Kantenquantisierung, im Median 91 % des
Dice-Anteils der Deckungslücke — und eine ganze Kategorie, deren
Nachrechnung von der Metrik abwiche (nach einem Re-Baseline, dem die Linse
nicht gefolgt ist): dann bleibt die Zahl stehen, und die Karte fällt samt
ihrem Kontext (Kennzahlen, Eckfenster, Zone) weg. Dazu, im Grenzfall einer
leeren Randlinie oder eines leeren Skeletts, der ganze Chamfer- bzw.
Geo-Anteil. → qualitaetsmetrik.md §5

**Auftragskorb-Protokoll** — der Rest ist Protokoll, und die API
**erzwingt** es (`check_transition`, 422 bei unvollständigem Abschluss):

- **`understanding`** — die Beschwerde in eigenen Worten zurückgespiegelt,
  **bevor** irgendetwas geändert wird. Drei Sätze: was ich als Beschwerde
  verstehe · was ich beim Nachprüfen gesehen habe · welche Stufe ich zuerst
  verdächtige.
- **`reproduced`** — `yes`/`partly`/`no`: ist die Beschwerde überhaupt
  aufgetreten? („Nachprüfen, nicht nacherzählen.“)
- **`stage`** — die *diagnostizierte* Stufe aus einem geschlossenen
  Vokabular: `chart_ductus` · `laufform` · `join_rule` · `composition` ·
  `pair_override` · `word_trace` · `landmark_detector` ·
  `not_reproducible`. Ein geschlossenes Vokabular macht aus dem Archiv eine
  Abfrage statt einer Lesearbeit.
- **`resolution`** — Stufe, Änderung, PR, Messstand, bei `done` nach
  `yes`/`partly` auch `Test:`. Querverweis-Regel: die PR-Beschreibung nennt
  `Korb #<id>`.

**Triage-Pflicht · Regel-Fix vor Override** — die Reihenfolge, in der ein
Auftrag geprüft wird: Tafel-Duktus falsch? → Laufform/Fit? → Klassenregel?
→ Platzierung? → **erst zuletzt** ein Paar-Override. Ein Override ohne
vorherige Regel-Prüfung ist ein Doktrin-Verstoß.

**Rückgabe an Autor** *(`returned`)* — der ehrliche Ausgang, wenn die
Triage eine **Ground-Truth-Lücke** ergibt (der Tafel-Duktus ist falsch,
der Fit ist ohne manuelles Nachfahren unmöglich). Statt `done` wird
`returned` gesetzt, und die `resolution` nennt den konkret benötigten
manuellen Schritt. Die Zeile bleibt im Korb sichtbar — **sie wartet auf den
Autor, nicht auf den Algorithmus.**

**Einrichtungs-Wizard** — die einzige Bearbeitungsfläche für den
Tafel-Duktus, in Schritten: **Ausschluss** (Radierer · Tinte-Pinsel ·
„Lücken füllen“ · „Zelle einsetzen“) → **Lineatur** (inkl. Schräglagen-
Linien) → **Weg** (den Duktus als Stiftzüge aufnehmen; jedes Absetzen
beginnt einen neuen Zug, „Anpassen“ erlaubt Warp-Ziehen zum Ausbügeln) →
**Übersicht/Freigabe**.

**Radierer · Tinte · Lücken füllen · Zelle einsetzen** — die vier
Ausschluss-Werkzeuge über einer Chart-Zelle: freihändig Tinte *entfernen* ·
freihändig Tinte *hinzufügen* · kleine Sprenkel automatisch schließen
(farbcodiert in der Maskenvorschau, damit sichtbar ist, was verschluckt
wurde) · Tinte aus einer *anderen* Zelle derselben Tafel einkopieren
(`bboxes.patches` — so entsteht ein ü aus u-Basis + ä-Umlaut, obwohl es
keine eigene ü-Zelle gibt).
*Technisch:* Alle drei Tinten-Eingriffe komponiert
`core/chart.py::crop_with_mask` **vor** der Binarisierung in den
Ausschnitt — sie ändern also, was die Maske überhaupt sieht;
`crop_mask_to_png_bytes` rendert daraus die binarisierte Vorschau
(„Maske zeigen“) mit farbcodierter Auto-Füllung.

**Bahn** — die gefolgte oder nachgefahrene Linie **eines Wortes**,
beidseitig: die des Folgers wie die von Hand gezogene. Die Zähleinheit im
Kopf des Wort-Details („n Bahnen“) und bewusst **nicht** „Beleg“ — der
zählt im Bestandsbericht der Eigenhand die angenommenen Fassungen eines
Items, und ein Wort kann mehrere Bahnen tragen, ohne einen einzigen Beleg
zu sein (Autor-Entscheid 2026-09-18, Q8 a; Vokabular-Tabelle
`proposals/admin-redesign.md` §5.0). Gezählt wird nur die Platten-Hand
selbst; die Proben der Abb.-22-Schülerhand stehen daneben unter eigenem
Etikett (→ V4). Seit Q8 (b) ist „Bahn" das EINE Substantiv der Linie in
jeder deutschen Admin-Zeichenkette, auf der Platte wie auf dem Streifen —
vorher hieß dieselbe Linie je nach Fläche „Pfad", „Spur", „Nachfahrung"
oder „Bahn". Die beiden Ebenen-Knöpfe des Wort-Details heißen darum „Bahn"
und „Bewegung": sie zeigen dieselbe Linie, der zweite benannt nach dem, was
er hinzufügt. Ihre Herkunft trägt ein Chip: „automatisch (Tintenpfad)" oder
„von Hand" auf dem Streifen, wo die Zeile ihr `verfahren` selbst führt, und
nur „automatisch" auf der Platte, wo `word_instances` keinen Folger notiert
— ein Verfahren dort zu nennen wäre eine Behauptung, die die Zeile nicht
deckt. Ein unbekanntes `verfahren` wird roh gezeigt, nie umbenannt. Der
Chip verschwindet erst, wenn die VERFAHREN selbst auseinandergehen:
verschiedene Tage allein tun es nicht — ein Wort, dem später noch einmal
gefolgt wurde, sagt nichts darüber, WIE die Bahnen entstanden sind, also
behält die Fassung ihre eine ehrliche Herkunft, und die verschiedenen Läufe
stehen in der Bildunterschrift samt Herkunft je Wort im Tooltip.
*Technisch:* `word_instances.strokes` und `eigenhand_strips.pfade[]`, Chip
`words.traceCount` und Schalter `eigenhand.pfadShow` („Bahn zeigen") in
`locales/de/admin.ts`; beschriftet wird die Herkunft von der reinen
`sections/admin/eigenhand/pfadHerkunft.ts::verfahrenLabel`, die ihre Wörter
als Argument bekommt und selbst kein Deutsch trägt, und ob überhaupt eine zu
nennen ist, entscheidet `herkunftChipLabel` daneben — am `verfahren`, nie am
Datum;
`locales/de/admin.vocabulary.test.ts` hält die Regel gegen das
Zurückrutschen.
→ proposals/admin-redesign.md §5.0 · Beleg (Eigenhand) · Bahn-Deckung
(geplant) · Streifen-Pfad

**Wort-Editor · Paar-Editor** — die beiden manuellen Ground-Truth-Flächen:
der Wort-Editor lässt ein misslungenes automatisches Nachfahren von Hand
über dem Ausschnitt neu ziehen (→ `authored`, wird von keiner Neu-Ernte
überschrieben); der Paar-Editor zeichnet einen Verbinder für genau ein Paar
und gibt ihn frei (→ `glyph_pairs`, die sparsame Ausnahme). Seit Phase 0 des
Admin-Redesigns öffnet der Wort-Editor auch für eine Wortprobe, die noch
gar keine gespeicherte Bahn trägt: er bekommt dann eine geseedete
Ausgangszeile (Identität und Rahmen aus dem Sidecar, Slot-Labels aus der
Formung, keine Züge), damit der geprüfte Schreibweg aufgerufen und nicht
umgebaut wird. *Technisch:* `seedWordInstance`, `shell/model.ts`.

**Nachfahr-Stand** *(`traceStatusOf`, `shell/model.ts`)* — der dreiwertige
Stand einer Wortprobe im manuellen Nachfahr-Durchgang, hinter dem
Status-Filter der Wörter-Übersicht (Alle · Offen · Nachgefahren ·
Unvollständig): **nachgefahren** = eine gespeicherte `authored`-Bahn
liegt vor (ein automatischer Fit zählt **nicht** — er ist genau das, was
der Durchgang ersetzt) · **unvollständig** = die Probe ist als
angeschnitten markiert, das Nachfahren geht also nie · **offen** = alles
übrige, und damit die Arbeitsliste. „Offen" ist der Filter, den es
gibt, damit „was fehlt noch?" eine Auswahl ist und keine Scrollarbeit.

**Unvollständige Wortprobe** *(`incomplete`, words.json)* — eine
Wortprobe, deren EIGENE Tinte angeschnitten ist: der i-Punkt fehlt, der
letzte Buchstabe läuft aus dem Rechteck. Sie lässt sich nicht von Hand
nachfahren und ist darum weder Arbeit noch Versäumnis — markiert mit
`"incomplete": true` (Grund im `note` daneben) an ihrer Zeile im
committeten Sidecar `data/sources/<id>/words.json`, fällt sie aus der
Arbeitsliste **und** aus dem Nenner des Nachfahr-Zählers heraus und wird
als eigene Zahl ausgewiesen. **Beleg bleibt sie**: der heile Teil ist
weiter messbar. Nicht zu verwechseln mit **Fremdtinte** (§3) — die
stammt aus einer Nachbarzeile und wird per `exclude` weiß gemalt; hier
fehlt Tinte des Wortes selbst. **Die Marke ist das zweite Mittel, nicht
das erste** (Autor, 2026-08-31): schneidet nur das RECHTECK die Tinte
ab, wird das Rechteck repariert (→ Rechteck-Reparatur) — angeschnittene
Wörter bringen nichts, und das eingefrorene Fixture ist ein Grund für
ein angekündigtes Re-Baseline, keiner, den Mangel stehen zu lassen.
`incomplete` bleibt für das, was kein Rechteck einfangen kann: Tinte,
die auf der Platte selbst endet.

**Rechteck-Reparatur** *(`tools/wordbench/repair_boxes.py`)* — das
Nachziehen einer Wortproben-Kante, die die eigene Tinte anschneidet.
Gemessen wird auf der ROHEN binarisierten Platte, weil der
Standardschnitt auf der despeckelten misst und ein dünner i-Strich
unter dieser Schwelle liegt. Was eigene Tinte ist, entscheidet die
**Lineatur der Zeile**: außerhalb ±1,35 xh liegt die Nachbarzeile,
Interpunktion hängt ganz unter der Mittellinie und kommt nie herein,
blasser Durchschlag fällt am Schwärze-Vergleich aus. Über 2 x-Höhen
Wachstum wird gemeldet statt angewandt (Rückfallebene, bewusst locker:
bei einer x-Höhe verweigerte sie `regieren`, dessen letztes `n` wirklich
angeschnitten war). Die `exclude`-Boxen wandern mit — neu eingeschlossene
Fremdtinte bekommt eine, eine die nur noch eigene Tinte verdeckt fällt
weg. Zwei weitere Dinge wandern mit: die CROP-lokalen
Registrierungen gespeicherter Bahnen (`shift_registrations.py`, reiner
Ursprungs-Versatz, kein Nachfahren — die verschobene Zeile bekommt den
Ursprung, auf den sie sich bezieht, als `rect_origin` mitgestempelt, sonst
ist ein Lauf auf der x-Achse nicht wiederholbar) und die Fixture-Roots
(Re-Export + datierter §15-Eintrag).

**H0–H5 · R1–R5 · W1–W6 · M0–M7** — die vier Nummerierungen der
Arbeitspläne, bewusst getrennt gehalten:
**H** = Handmodell-Stufenplan (H0 Bench-Anschluss der Laufformen · H1
Vorkommen + Aggregate · H2 Paar-Statistik · H3 Konstanten → Hand-Parameter
· H4 zweite historische Hand · H5 die eigene Hand; H0–H2 ausgeliefert).
**R** = Schreibsystem-Redesign (R1 Paar-Matrix · R2 Positions-Rückbau ·
R3 geerntete Paar-Overrides · R4 Platzierungsrest · R5 Schräglage; alle
umgesetzt).
**W** = Werkbank (W1 Backend · W2 Seite · W3 Wort-Editor · W4 Protokoll ·
W5 Stufen-Einsicht · W6 Nachfahr-Stand; alle umgesetzt).
**M** = MVP-Roadmap (M0 Toolchain … **M4 Fit-Routine** … M7 abgespeckte
Animation) — daher „M4-Fit“. Nicht zu verwechseln mit den vier
Kettenfit-Kennzahlen M1–M4 (§3).

**Vereinfachungs-Gate** — die Regel aus H3: Ein Parameter darf nur dann aus
dem Code in die Statistik wandern, wenn (a) die Bench sich nicht
verschlechtert **und** (b) netto Code entfällt oder ein Sonderfall
verschwindet. Antwort auf die Sorge „das ganze wird immer besser, aber der
Code auch immer komplexer“: **Vereinfachung ist ein Gate, kein
Nebeneffekt.**

**Verworfen** — Abschnitte mit dieser Überschrift sind **geschlossene**
Entscheidungen mitsamt Begründung. Sie werden beim Überarbeiten eines Docs
nicht geschwächt oder gelöscht; neue Argumente gehen nach
`docs/proposals/`. Der Zweck: dieselbe Sackgasse nicht zweimal laufen.

**Rettungsweg** *(conversion path)* — die beim VERWERFEN einer Maßnahme
benannte Idee, die sie doch noch ins Ziel bringen könnte (Owner-Direktive
2026-08-16). Jeder §14-Ergebnis-Eintrag eines ehrlichen Negativs schließt
mit seinen Rettungswegen (oder explizit „keiner benannt"); die zentrale
stehende Liste ist proposals/tintenfolger.md §7.9. Ein Rettungsweg ist immer ein
NEUER Mechanismus, neue Evidenz (Bestätigungssatz) oder ein neuer Sensor
(z. B. der blinde Menschvergleich als Tie-Breaker) mit frischer
Vorregistrierung — nie derselbe Knopf mit weicheren Gates. Verhältnis zu
„Verworfen": das Verdikt bleibt geschlossen; der Rettungsweg ist die
separat vorregistrierte NÄCHSTE Hypothese, nicht seine Wiedereröffnung.
→ proposals/tintenfolger.md §7.9 · messjournal.md §14

**Status-Vokabular der Docs** — jedes Doc trägt unter der Überschrift einen
Status mit absolutem Datum: **bindend** (entschieden) · **lebend**
(beschreibt den Ist-Stand und trägt eine benannte Nachzieh-Pflicht) ·
**teil-umgesetzt** · **umgesetzt-historisch** · **offen** ·
**Befund-Journal** (datierte Momentaufnahme, wird nie fortgeschrieben, nur
abgelöst) · **statisch** (quellenbelegtes Nachschlagematerial). Ab rund
10 000 Token wird der Kopf zum **Stand-Block**: bis zu 40 datierte Zeilen,
die sagen, was gilt, was offen ist und wo der Rest steht — jeder Satz mit
dem Anker seiner Quelle.
→ docs/dokument-status.md

**Messjournal** *(measurement journal)* — die Datei
[`messjournal.md`](messjournal.md), seit 2026-09-04 die Heimat von §14, dem
Kampagnen-Journal: 131 datierte Abschnitte (Stand `sep13`), je einer pro Mess-Runde, mit
Vorregistrierung, gemessenen Zahlen und Verdikt. Vorher stand die Sektion in
`qualitaetsmetrik.md` und machte dort zwei Drittel der Datei aus, sodass jede
Frage nach einer Metrik-REGEL das ganze Journal mitlud; der Umzug ist Wort für
Wort und lässt Überschriften wie Anker unangetastet, weshalb die Nummer **§14**
als Zitierschlüssel bleibt (rund 350 Zitate im Repo). Einstieg ist das
**Register** im Kopf: eine Zeile je Abschnitt mit Datum, Route, Typ · Verdikt
und Befund — erst der Sprung aus dem Register lädt einen Abschnitt. Ein
abgeschlossener Arm zieht in
[`messjournal-archiv.md`](messjournal-archiv.md) (Verdikt gebucht ·
Rettungswege eingetragen · ≥ 4 Wochen unberührt), behält dabei seinen Anker,
und seine Registerzeile bekommt nur den Dateinamen vor das `#`-Fragment.
*Technisch:* `tools/docs_register` (`JOURNAL`, `ARCHIVE_PAGE`, `METRIC`),
CI-Job „Docs-Register“. → messjournal.md · qualitaetsmetrik.md

**Kurzglossar** *(short glossary)* — die Datei
[`kurzglossar.md`](kurzglossar.md) (seit 2026-09-04): Kurzeinträge zu je ein
bis zwei Sätzen, je mit dem Sprung in den Themenblock dieses Glossars.
Ausgewählt in zwei nachvollziehbaren Schritten: **gezählt** — ein
Eintragstitel wird Kandidat, wenn er mit Wortgrenzen in mindestens zwei von
drei Quellen vorkommt (Code in `core/`, `api/`, `tools/`, `alembic/`,
`app/src/`; die Agenten-Dateien; die letzten 40 gemergten PR-Beschreibungen)
— das ergab 92 Kandidaten —, und daraus **ausgeschlossen** entlang dreier
benannter Klassen: Wortfalle (der Treffer stammt aus gewöhnlicher Prosa),
schon abgedeckt (der Inhalt steht dort unter einem anderen Eintrag) und
Ein-Arm-Etikett (ein Messname, den genau ein §14-Abschnitt benutzt). Die
Klassen mit ihren Titeln stehen im Kopf des Kurzglossars; 77 bleiben. Grund:
dieses Glossar kostete am 2026-09-04 über 56 000 Token und stand damit als
Pflichtlektüre in `CLAUDE.md`; die Kurzfassung ist die Pflichtlektüre, das
volle Glossar bleibt die Nachschlage-Instanz und behält seinen Schnellindex.
→ kurzglossar.md · glossar.md

**Lese-Budget** *(reading budget)* — die Obergrenze dessen, was eine Sitzung
laden muss, **bevor** sie mit der eigentlichen Aufgabe anfängt: die
Pflichtlektüre aus `CLAUDE.md` und jeder dort benannte Lesepfad haben je eine
Zahl, gemessen am 2026-09-04 plus 10 % Luft. Das Gate dazu ist
`uv run python -m tools.docs_budget check` (CI-Job „Docs-Budget“); es liest
die Pflichtliste **aus `CLAUDE.md`**, statt sie abzuschreiben, also hebt ein
neuer Listenpunkt die gemessene Summe und fällt auf. Gezählt wird ohne
Tokenizer, mit einem eigenen deterministischen **Proxy** (Wortstücke, lange
Komposita geteilt, mal einem Kalibrierungsfaktor) — die Budgets stehen in
Proxy-Einheiten, damit Gleiches mit Gleichem verglichen wird; der Abgleich
gegen `tiktoken` `o200k_base` steht im Modul-Docstring. Ein Budget wird
bewusst gehoben, mit Begründung im PR, nie stillschweigend. Dasselbe Gate
prüft die Form der Stand-Blöcke, die eine Zeile je Datei in der Karte und
jeden Anker — das **Alter** eines Stand-Blocks seit 2026-12-10 nicht mehr
(→ Stand-Block).
*Technisch:* `tools/docs_budget` (`BUDGETS`, `PATHS`, `proxy_tokens`).
→ werkzeuge.md § docs_budget · docs/index.md

**Stand-Block** *(standing block)* — der erweiterte Status-Blockquote eines
großen Docs (ab rund 10 000 Token): bis zu 40 datierte Zeilen, die sagen,
**was gilt**, **was offen ist** und **wo der Rest steht** — jeder
zusammenfassende Satz mit dem Anker seines Abschnitts. Er ist das, was eine
KI-Sitzung liest, statt die Datei zu laden; Muster sind
`proposals/tintenfolger.md` und `reference/qualitaetsmetrik.md`. Nicht zu
verwechseln mit dem gewöhnlichen Status-Kopf, den jedes Doc trägt.
Zwei Pflichten hängen an ihm, und sie werden an zwei Orten geprüft. Die
**Form** — datiert, 12 bis 40 Zeilen — ist eine Eigenschaft des Diffs und
bleibt im PR-Gate (→ Lese-Budget). Das **Alter** — bei einem `lebend`-Doc
höchstens 30 Tage — ist eine Eigenschaft des Kalenders; solange das
PR-Gate es prüfte, stand dieses nach der Pause ab 2026-09-25 vom
2026-10-05 an auf jeder PR rot, auch auf denen von Dependabot, über Docs,
die keine davon berührt hatte. Seit dem Autor-Entscheid vom 2026-12-10
fragt ein wöchentlicher Lauf das Alter ab
(`.github/workflows/docs-freshness.yml`, lokal
`uv run python -m tools.docs_budget fresh`) und führt **ein** Issue mit den
fälligen Docs, das sich schließt, sobald keines mehr fällig ist. Fällig
heißt: gegen den Code nachlesen, berichtigen, **dann** neu datieren — ein
nur hochgesetztes Datum macht die Prüfung wertlos.
*Technisch:* `tools/docs_budget` (`check_stand_blocks` für die Form,
`stand_block_dates` · `stale_stand_blocks` für das Alter,
`STAND_BLOCK_MAX_AGE_DAYS`).
→ docs/dokument-status.md · werkzeuge.md § docs_budget · `/write-docs`

**Boot-Smoke** *(`app/scripts/boot-smoke.mjs`)* — die Prüfung, ob die GEBAUTE
Seite in einem echten Browser startet. Alle anderen Prüfungen lesen den Build
als Text, und nginx liefert die Hülle mit leerem `#root` auch dann mit 200 aus,
wenn das Bundle in der ersten Zeile wirft. Bestanden ist eine Seite erst mit
Titel und h1 ihres Prerenders: Die Hülle trägt schon den Titel der Startseite,
und die Fehlerseite (`RouteError`) hat Kopf, Fuß und h1, „irgendetwas
gerendert" beweist also nichts. *Technisch:* `expectedPages` liest die
Erwartung aus `app/prerender/`, `judge` urteilt je Seite, `importEveryChunk`
wertet jeden JS-Chunk einmal aus. Läuft im CI-Job `app-image` (`--no-api`) und
nach jedem `app/`-Deploy gegen die Live-Seite. → frontend-stack.md §6

**Changelog-Fragment** *(`changelog.d/<slug>.md`)* — der Changelog-Beitrag
einer PR als EIGENE Datei statt als Bullet unter `[Unreleased]` der
geteilten `CHANGELOG.md` (seit 2026-08-30). Format = das der CHANGELOG
selbst (`### Category` über fett betitelten englischen Bullets), damit der
Release-Schnitt (`tools.changelog release`) die Fragmente unverändert unter
die neue Versionsüberschrift faltet — neueste zuerst je Kategorie, nach dem
Commit, der sie anlegte — und sie danach löscht. Grund: die eine geteilte
Stelle war der Ort, an dem jeder Geschwister-Merge die anderen PRs in den
Konflikt schickte (Audit-Serie 2026-08-29/30); der Union-Merge-Treiber
heilte nur den lokalen Rebase, GitHubs eigene Mergebarkeitsprüfung
ignoriert ihn. Der CI-Job „Changelog (fragment)" verlangt je PR ein
Fragment (Ausnahmen: reine `data/`-PRs, Label `skip-changelog`, PRs von
Dependabot) und weist direkt in `[Unreleased]` HINZUGEFÜGTE Bullets ab —
hinzugefügt, nicht bloß verändert: ein Bullet wird über seinen fetten Titel
identifiziert (seit 2026-09-04), also darf der Wortlaut eines dort schon
stehenden Eintrags korrigiert werden, und nur ein NEUER Titel (oder eine
weitere Kopie eines vorhandenen) ist ein hinzugefügtes Bullet. Ebenfalls
abgewiesen: der unausgefüllte Platzhalter `(#NNN)` — die PR-Nummer bleibt
optional, der Platzhalter nicht. *Technisch:*
`tools/changelog/__init__.py` — `parse_entries` (ein Parser für Fragmente
und `[Unreleased]`), `bullet_title`/`_added_bullets` (die Titel-Identität),
`check_placeholder`, `check_pr` (die PR-Regel), `plan_release`/`apply_release`
(der Schnitt); CI-Job `changelog` in `.github/workflows/ci.yml`.
→ werkzeuge.md § Der Changelog-Schnitt · `changelog.d/README.md`

**Fehlerschicht (`apiErrorText`)** — die deutsche Antwort der Werkbank
auf einen fehlgeschlagenen API-Aufruf: aus dem HTTP-Status wird **ein
Satz, der den nächsten Schritt nennt** („Diese Glyphe ist gesperrt — erst
in der Tafel entsperren"), und die englische Rohzeile des Servers bleibt
darunter in einem zugeklappten `<details>` („Technische Meldung") stehen.
Beides zusammen ist der Punkt: Vorher renderten alle achtzehn Admin-Stellen
`String(err)` wörtlich, also stand „Error: 423 Locked: glyph 'longs' is
locked; pass force=true to overwrite" mitten in deutscher Oberfläche und
sagte nichts darüber, was zu tun ist; bloßes Übersetzen hätte die einzige
Diagnose weggeworfen, die es gibt. **Der Satz antwortet, das Detail
beweist.** Der Rückgabewert trägt zusätzlich den `status`, damit
Aufrufer einen Sonderfall (404 = „noch nicht angelegt", kein Fehler) am
Typ erkennen statt die Meldung nach „404" zu durchsuchen.
Der **Name** ist englisch, die **Ausgabe** deutsch — und das bleibt so,
auch seit sprachregelung.md §5 (2026-09-20) deutsche Fachbegriffe **ohne**
etablierte englische Entsprechung als Bezeichner zulässt: „error text" ist
genau so eine etablierte Entsprechung, also greift der Ja-Fall aus §5.1
und der Bezeichner bleibt englisch. Der Begriff „Fehlerschicht" steht
darum hier im Glossar, nicht im Code.
*Technisch:* `app/src/sections/admin/shell/apiErrorText.ts` +
`ErrorText.tsx`; die Sätze in `app/src/locales/de/admin.ts` (`admin.errors`).
Liegt bewusst unter `sections/admin/` und nicht bei `lib/api/`: der
Katalog darf das öffentliche Bundle nicht erreichen (`no-restricted-imports`).

**Entwurfsnetz des Wizards** — die Rettungskopie des gezeichneten Wegs.
Der Weg ist der **einzige** Zustand des Einrichten-Wizards, der nicht
live committet wird (Ausschluss, Tinte, Lineatur und Schräglage schreiben
sofort), und zugleich der Schritt, an dem Handarbeit Ground Truth erzeugt
(→ Stufen-Doktrin). Deshalb zwei Schichten: Escape, Backdrop-Klick und
„Schließen" laufen alle über **eine** Rückfrage, die benennt, was
verloren ginge und was nicht; und selbst das bewusste „Verwerfen" legt
die Striche unter `kurrentschrift.wizard.<sourceId>.<glyphKey>` in den
`sessionStorage`, sodass das nächste Öffnen sie zum Wiederherstellen
anbietet statt sie stillschweigend zurückzumalen.
*Technisch:* `useWizard.ts` (`dirty`, `discardAndClose`, `draft`),
`SetupWizard.tsx` (`requestClose`).

**Zwei Stillen (Leerzustands-Regel)** — ein Leerzustand muss die Ursache
nennen, die tatsächlich vorliegt, nicht die nächstbeste. Konkret in der
Werkbank: `no-occurrences` („Noch keine Vorkommen geerntet") gegen
`no-hand` („Keine Hand an den Vorkommen hinterlegt"). Die Hand wird **aus**
den Vorkommen abgeleitet — gibt es keine, kann keine eine Hand nennen,
und der Hand-Satz benennt eine Ursache, die es noch gar nicht geben kann;
genau das stand vor 2026-09 auf jeder Karte einer frisch geseedeten
Vorlage. Dieselbe Regel gilt eine Ebene höher schon für die Aggregate
(„kein Neuaufbau" vs. „unter der Mindest-Vorkommenszahl").
*Technisch:* `StatsStatus` in `LensStats.tsx`, abgeleitet in
`WorkbenchData.tsx::statsContextOf` und `pairMeasurement.ts::aggregateLayerState`;
im Auftragskorb-Schubfach `KorbPanel.tsx::emptyText` über
`korbFilter.ts::korbArchiveHides` — dort sind es drei Stillen (unberührter Korb ·
kein Treffer · Archiv hinter dem Schalter), und der Hinweis auf den Schalter
erscheint nur, wenn das Umlegen wirklich eine Zeile zurückholt.

**Typo-Boden** — die bindende Untergrenze der Schriftgrößen des öffentlichen
Auftritts: Fließtext ≥ 19 px, Caption ≥ 14 px, ohne Ad-hoc-Größen (design-system.md
§9). „Boden" statt „Richtwert", weil er MESSBAR ist: `app/scripts/type-floor.mjs`
fährt alle öffentlichen Routen in einem echten Browser an, liest die *berechnete*
Schriftgröße jedes Elements mit eigenem Text und schlägt unter 14 px fehl. Genau
eine Ausnahme ist sanktioniert, der 13-px-`overline` der Typo-Leiter (§3). Der
Boden wurde am 02.09.2026 an 17 Stellen unterschritten — durchweg
MUI-`size="small"`-Vorgaben und Ad-hoc-`fontSize`-Werte, keine Absicht; deshalb
sitzt die Korrektur im Theme und die Kontrolle im Skript.
→ concepts/design-system.md §9 · `app/scripts/type-floor.mjs`

**Fokusring** *(`focusRing`)* — der EINE sichtbare Tastaturfokus der Seite:
2 px `viridian` mit 2 px Abstand, exportiert aus
`app/src/styles/focusRing.ts` und von `theme/components.ts` in seine drei
MUI-Regeln (`MuiButtonBase`, `MuiChip`, `MuiLink`) hineingereicht. Er war bis
zum Nicht-Hover-Durchgang eine modul-private Konstante im Theme — was jedes
selbstgebaute fokussierbare Element ohne Ring ließ, weil MUIs `ButtonBase`
selbst `outline: 0` setzt und ein nacktes `<button>` mit `appearance: none`
(die Deckungs-Zellen der Eigenhand) gar nichts zeigt. Seit dem Export nimmt so
ein Element `focusRingSx` statt eines handgeschriebenen `outline`; ein zweites
Literal mit denselben Zahlen ist genau die Drift, gegen die der Export
geschrieben ist (`app/src/styles/focusRing.test.ts` prüft die IDENTITÄT der
Objekte, nicht ihre Gleichheit). Geschwister-Token: → Trefferfläche.
→ concepts/design-system.md §9.1 · `app/src/styles/focusRing.ts`

**Nicht-Hover-Regel** — kein entscheidungstragender Zustand lebt nur im Hover
(Vorgabe V25 des Admin-Redesigns). Ein `Tooltip` darf ein Bedienelement
BENENNEN; ein Zustand, ein Grund, eine Zahl oder eine Anweisung gehört in
sichtbaren Text oder hinter einen → `InfoHint`, der ein echter Knopf mit
Fokusring und 44-px-Fläche ist und darum auf Tastatur UND Finger reagiert. Die
Prüffrage ist mechanisch: Ist das Kind des Tooltips fokussierbar? MUI setzt
selbst kein `tabIndex`, also ist ein Tooltip über einem nicht klickbaren `Chip`,
einer `Typography` oder dem `<span>` um ein deaktiviertes Bedienelement reine
Maus-Ausstattung. Der Gegenreflex ist ebenfalls verboten: ein selbstgebautes
`tabIndex={0}` auf einem nicht-interaktiven Element erzeugt einen Tab-Stopp, der
nichts tut und (mangels Fokus-Regel auf `Typography`) nichts zeigt — die
Buchstaben-Arbeitsliste trug davon bis zu 72 je Listenseite. Höchstens EIN
`InfoHint` je Zeile UND Gegenstand: die Erklärung gehört dem Gegenstand, nicht
jeder Zahl darin — verboten ist der eine Gegenstand in N Marken, nicht die
zweite Erklärung einer Zeile, die wirklich zwei Dinge zeigt.
→ concepts/design-system.md §9.4 · proposals/admin-redesign.md §12.4 (V25)

**Trefferfläche** *(`hitArea`)* — die unsichtbare Vergrößerung eines
Bedienelements auf das 44-px-Touch-Ziel, ohne seine Optik anzufassen: ein
zentriertes `::after` mit `max(100%, 44px)` in beiden Kanten
(`app/src/styles/hitArea.ts`). Sie ist die Antwort auf den Konflikt zwischen
Plattformempfehlung (Apple HIG 44 pt, Material 48 dp) und einem Entwurf, dessen
kleine Marken — das Wiederholen-↻ über der Tinte, das Kurrent-i des `InfoHint`,
das leise „beenden" — absichtlich leise sind: **eine unsichtbare Trefferfläche
statt einer kleineren Wahrheit.** WCAG 2.2 SC 2.5.8 (24 × 24 px) hielt die Seite
schon vorher über die Abstandsausnahme; die 44-px-Regel geht bewusst darüber
hinaus und ist seit dem **Entscheid des Autors vom 03.09.2026 bindend**
(design-system.md §9.3, bis dahin als Vorschlag notiert). Nachgeprüft wird sie
nicht an der berechneten Größe, sondern an der echten Trefferfläche:
`npm run touch-targets` fragt per `elementFromPoint` in 22 px Abstand vom
Mittelpunkt nach — das fängt den stillen Bruch, bei dem ein `overflow: hidden`
das Pseudo-Element beschneidet und das Ziel bei unveränderter Zeichnung
zurückschrumpft. Seit 2026-12-10 fragt ein zweiter Durchgang am Seitenende
außerdem, ob eine schwebende Ebene ein Ziel verdeckt (→ Fußzeilen-Lift).
→ concepts/design-system.md §9.3 · `app/src/styles/hitArea.ts` ·
`app/scripts/touch-targets.mjs`

**Fußzeilen-Lift** *(footer lift, `useFooterLift`)* — das Anheben der
schwebenden Rückkehr an den Seitenanfang (`BackToTop`) über den Footer, sobald
er ins Bild kommt: Der Knopf hebt sich um die Strecke, die der Footer in den
Viewport reicht, abzüglich des Safe-Area-Insets, das der Footer schon trägt,
und steht so 16 px über dessen Haarlinie statt auf der Linkzeile. Anlass war
die Messung vom 2026-12-10: Bei 390 px verdeckte der Knopf am Seitenende 40 der
73 px des Impressum-Links samt Mitte, ein Tipp darauf scrollte nach oben; eine
Teilüberdeckung reichte bis rund 1304 px Breite. Übernommen aus anyplot (PR
#11843), dort mit einer 600-px-Schwelle, die hier entfällt, weil die Linkzeile
bei jeder Breite in der Ecke des Knopfs endet. Kein Gate hatte den Fehler
gesehen — der Touch-Sweep misst synchron, bevor die erst beim Scrollen
erscheinende Ebene sichtbar ist; seither prüft er jeden Bildschirmzustand
zusätzlich am Seitenende auf schwebende Verdeckung.
*Technisch:* `app/src/hooks/useFooterLift.ts` (gemessen per
`requestAnimationFrame` auf `scroll`/`resize` und per `ResizeObserver` auf
`#root`, ersatzweise `body` — nicht auf `body` allein: `index.html` setzt
ihn auf `height: 100%`, seine Box wächst mit dem Inhalt nicht mit), angewandt in `components/BackToTop` als
`translateY(min(0px, env(safe-area-inset-bottom) - …px))`; der Durchgang am
Seitenende ist `END_SWEEP` in `app/scripts/touch-targets.mjs`.
→ concepts/design-system.md §7 · §9.3

### Eigenhand-Erfassung

**Eigenhand-Erfassung** — die Werkzeugkette, mit der der Autor seine
eigene Hand als Trainingsdaten erfasst: Wortvorrat → Streifenplan →
Bogen drucken → mit echter Feder schreiben → einlesen → Siebung →
Fassungen in der Streifenkartei → Bestandsbericht → nächster Bogen.
*Technisch:* `tools/eigenhand/`, Datenwurzel `data/samples/own-hand/`
(gitignored, Archiv via `tools/eigenhand/snapshot.py`).
→ proposals/eigenhand-erfassung.md

**Wortvorrat** — der committete, kuratierte, in Wellen wachsende Bestand
ECHTER Wörter der Eigenhand-Erfassung (alt und modern, hauptsächlich
Deutsch, Englisch getaggt); Kurationsschichten per Tag (`mvp9` ·
`bench-abb19` · `quizbank` · `rare-join` · `haeufig` · `everyday` ·
`english` · `zeichen` · `pin`).
Trainingsdaten, kein Mess-Satz — keine Bench-Kopfzahl liest daraus.
*Technisch:* `tools/eigenhand/corpus.py::pool_entries`.
→ proposals/eigenhand-erfassung.md §4

**Grundwortschatz (Eigenhand)** — die Kurationsschicht `everyday`: die
Wörter, aus denen Alltagstext tatsächlich besteht (`ich`, `ist`, `nicht`,
`in`, `auf`), nach Wortart gruppiert und je Gruppe mit einem **Boden** —
einer Mindestzahl an Einplanungen, die der Plan ihnen schuldet. Nötig
geworden, weil die Auswahl ein Wort an den Übergängen misst, die es
bringt, und Übergänge mit der Wortlänge wachsen: `Schwindsucht` schlägt
`ist` in jeder Runde, und die häufigsten Wörter der Sprache blieben
durch 188 Streifen ungeplant. Der Boden läuft als Phase A0 ZUERST (hinter
der Deckung verhungerte er) und ist auf einen Anteil der Welle gedeckelt.
Nicht zu verwechseln mit `haeufig`, das Übergangs-LÜCKEN jagte.
*Technisch:* `tools/eigenhand/corpus.py::EVERYDAY_WORDS` +
`everyday_floors`, `tools/eigenhand/pool.py::EVERYDAY_WAVE_SHARE`.
→ proposals/eigenhand-erfassung.md §4

**Alltagswelle** — die angehängte Welle, die den Grundwortschatz auf
Streifen bringt, und der Planblock `everyday`, in den sie sich einträgt.
Anders als eine Anheftung wird sie GEPACKT (vier bis sechs kurze Wörter
je Zeile, statt ein Wort je Streifen) und sie führt die Planreihenfolge
NICHT an, sondern **verschränkt** sich mit den eingefrorenen Streifen:
fünf Alltagszeilen, zwei eingefrorene, sodass jeder Bogen beides trägt
(Autor-Entscheid 2026-09-21). Additiv wie `pins` — das Plan-Format bleibt
2. *Technisch:* `python -m tools.eigenhand.pool everyday`,
`core/eigenhand/plan.py::EVERYDAY_PATTERN` + `ordered_strips`.
→ proposals/eigenhand-erfassung.md §4

**Streifen (Eigenhand)** — die stabile Inhaltseinheit der
Eigenhand-Erfassung: eine feste Wortgruppe, die genau eine Bogenzeile
füllt. Einmal vergeben, nie umnummeriert (append-never); Aufnahmen sind
Fassungen. *Technisch:* IDs `S0037`; Wächter
`tools/eigenhand/pool.py::verify_immutable`.
→ proposals/eigenhand-erfassung.md §4

**Streifenplan** — das committete, append-only Verzeichnis
Streifen → Wörter, deterministisch gebaut (Phase A0 Grundwortschatz-Boden
vorweg, Phase A gewichtetes Set-Cover für die Startdeckung, Phase B
defizitgetriebener Ausbau mit
Wiederholungs-Dämpfung `REPEAT_DAMPING`). Seit Format 2 trägt er neben
den Streifen die Tabelle `forms` (Wort → Fugen-Form), damit auch ein
Leser ohne die Kurationsquelle richtig formen kann — der Server tut
genau das. *Technisch:* `core/eigenhand/streifen.json`, Builder
`tools/eigenhand/pool.py`, Leser `core/eigenhand/plan.py`.
→ proposals/eigenhand-erfassung.md §4

**Anheftung** — der einzige Weg an einem eingefrorenen Streifenplan
vorbei: ein Wort, das der Autor JETZT geschrieben haben will, bekommt
einen eigenen angehängten Streifen, und dieser Streifen führt fortan die
Planreihenfolge an. Kein Streifen wird dafür umgeschrieben (append-never
bleibt), keine Geometrie bewegt sich; angeheftete Wörter zählen in
Bestand und Deckung wie jedes andere Wort und verlassen die Spitze der
Warteschlange auf dem normalen Weg — indem sie belegt sind. Begründet
wird eine Anheftung nicht mit Deckung, sondern damit, was das Wort ist.
*Technisch:* Wortliste `tools/eigenhand/corpus.py::PINNED_FIRST` (Tag
`pin`), Befehl `python -m tools.eigenhand.pool pin`, Block `pins` im
Plan, gelesen von `core/eigenhand/plan.py::ordered_strips`.
→ proposals/eigenhand-erfassung.md §4

**Referenzwörter (Eigenhand)** — die 14 Wörter, an denen sich das
Vorhaben misst und die deshalb früh einen eigenen Streifen der Eigenhand
bekommen. Zwölf davon sind die WORTTEXTE des eingefrorenen
Entwicklungssatzes dev-19 (dessen Kennungen tragen die Vorkommensnummer
eines wiederholten Belegs, `und-3`, die kein eigenes Wort ist) — sie
liegen damit DREIFACH vor: als Platten-Beleg, als eigener Streifen und
als Systemrendering. Die zwei übrigen sind §9-Wörter aus architektur.md,
die die Platte von 1922 nicht schreibt: `lesen` (mit `das`, das selbst
zum Entwicklungssatz gehört, das Pflicht-Anker-Paar) und `denen` (das
Generalisierungs-Wort, kein Anker) — sie liegen zweifach vor, als
Streifen und als Systemrendering. Nicht zu
verwechseln mit dem **Referenzsatz (nachgefahren)**, dem Maßstab der
Folger-Messung: die Referenzwörter sind Trainingsmenge, keine
Bench-Kopfzahl liest aus dem Streifenplan. Die Abhängigkeit läuft in
eine Richtung — die Kuration liest den eingefrorenen Satz, nie
umgekehrt. Angeheftet werden nur die, die der Plan noch nicht trägt.
*Technisch:* `tools/eigenhand/corpus.py::REFERENCE_WORDS`, abgeleitet
aus `tools/tracebench/sets.py::TRACEBENCH_DEV_IDS`; angeheftet als
`S0182`–`S0188` (2026-09-19, Autor-Entscheid Q17).
→ proposals/eigenhand-erfassung.md §4

**Fassung** — EINE konkrete Aufnahme eines Streifens (eine gesiebte
Bogenzeile). Status `angenommen` · `verworfen` (nur Kartei-Protokoll,
keine Datei) · `zurueckgezogen` (explizit per `redo --retire`; ASCII, wie
alle drei Werte — `core/eigenhand/ids.py::STATUSES`, und die API nimmt
kein zweites Schreibweise-Paar an);
Neuaufnahme ERGÄNZT, sie ersetzt nicht. Nur angenommene Fassungen
zählen als Trainingsmaterial. *Technisch:*
`fassungen/S0037/F02/{streifen.png, meta.json}`; der PNG ist
selbst-zuordenbar (gedruckte Streifen-ID + Wortlabels im Ausschnitt).
→ proposals/eigenhand-erfassung.md §6–§7

**Bogen** — ein gedrucktes A4-Blatt der Eigenhand-Erfassung: dynamische
Zusammenstellung offener Streifen mit Wortkästen samt Lineatur,
Klartext-Labels, Streifen-IDs am Rand und Passmarken; derselbe Streifen
darf mehrfach daraufstehen (Versuche, `--repeat`). Jeder Bogen schreibt
neben sein PDF die `layout.json` — den einzigen Geometrie-Vertrag des
Importers (Registrierung statt Erkennung). *Technisch:* IDs `B0012`;
komponiert in `core/eigenhand/bogen.py::compose_sheet` (Auswahl, Layout,
PDF), abgelegt entweder lokal durch `tools/eigenhand/sheet.py` oder als
Zeile `eigenhand_sheets` durch `POST /eigenhand/sheets`.
→ proposals/eigenhand-erfassung.md §5, §7.1

**Passmarken** — die vier gedruckten schwarzen 8-mm-Eckquadrate eines
Bogens, links oben mit 3-mm-Lochung (Donut) zur Orientierung: darüber
entzerrt der Import Scan wie Handyfoto (Homographie) und erkennt
gedrehte Aufnahmen. *Technisch:* `tools/eigenhand/fiducial.py`
(scikit-image, bewusst ohne OpenCV).
→ proposals/eigenhand-erfassung.md §6

**Schnittband** — das Rechteck, zu dem eine Bogenzeile geschnitten wird:
feste Spalten (x = 12 … 197 mm) plus feste Polster über der Oberlinie und
unter der Klartext-Zeile. Für jede Zeile eines Stils identisch (Sütterlin
185 × 29 mm; Kurrent und Offenbacher 185 × 28 mm, weil `CUT_MIN_HEIGHT_MM`
ihren flacheren Zeilen mehr Polster über und unter der Lineatur gibt),
unabhängig von der Wortzahl — deshalb haben am Ende ALLE Streifen EINER
Schrift dieselbe Höhe und Breite. Die Streifen-ID sitzt im oberen
Polster, also auf dem Streifen (Zuordenbarkeit); die Stiftmarke bleibt
draußen. Der Import schneidet digital am selben Rechteck, damit
Papierstreifen und `streifen.png` dasselbe Objekt sind. *Technisch:*
`core/eigenhand/geometry.py::cut_box`/`cut_size_mm`, je Zeile in
`layout.json` unter `cut_mm`.
→ proposals/eigenhand-erfassung.md §5

**Schnittmarken** — die kurzen Striche in den Blatträndern, die zeigen, wo
geschnitten wird: je Zeile vier auf Höhe der Querschnitte (links und
rechts), dazu die beiden Längsschnitte in den Lücken ZWISCHEN den
Streifen. Nie innerhalb des Schnittbands — gedruckte Tinte auf dem
Streifen wäre Tinte in den Trainingsdaten — und nie am Blattkopf, wo eine
Haarlinie auf dem Scan in eine Passmarke verlaufen und deren Schwerpunkt
verziehen könnte. *Technisch:*
`core/eigenhand/geometry.py::cut_ticks`/`page_cut_ticks`.
→ proposals/eigenhand-erfassung.md §5

**Stiftmarke** — das eine gedruckte Kästchen am rechten Rand JEDER
Bogenzeile (5 mm, ab x = 199 mm, im Kopf einmal mit „ok“ beschriftet —
außerhalb des Schreibfelds, in Reichweite der Hand am Zeilenende). Der
Schreiber hakt direkt nach dem Schreiben ab, ob die Zeile taugt; der
Import liest die Marke aus dem entzerrten Bild und belegt die Siebung
damit vor. Anders als die QC-Flags DARF sie vorbelegen: sie ist ein
Menschenurteil im besten Moment, nicht eine Maschinenvermutung —
überschreibbar bleibt sie trotzdem. Die Regel (Autor, 2026-08-26, löst
das „leer = verworfen" vom 23.08. ab): **Haken oder Kreuz = angenommen;
ohne Haken zählt die Zeile nicht** — sie bleibt unbeurteilt, der
Streifen steht wieder in der Warteschlange; `verworfen` mit Grund ist
eine ausdrückliche Wahl auf der Siebungsseite, keine Vorgabe.
`apply --haken` verbucht die Haken direkt. *Technisch:*
`core/eigenhand/geometry.py::mark_box`,
`tools/eigenhand/ingest.py::read_pen_mark`, je Zeile in `layout.json`
unter `mark_mm`. → proposals/eigenhand-erfassung.md §5–§6

**Siebung** — der Annehmen/Verwerfen-Schritt je Bogenzeile auf einer
selbstständigen Offline-HTML-Seite (humanbench-Muster: data-URIs,
Resume, uid-verschlüsseltes Ergebnis). Regel ist die **Sieb-Disziplin**
(aus mvp-roadmap M2): verworfen wird nur nach Schreibqualität
(verschrieben, verrutscht) — nie wegen Verbindungsenge; Ausfälle müssen
zufällig sein, nicht selektiv; best-of über Mehrfach-Versuche desselben
Streifens ist erlaubt. *Technisch:* `tools/eigenhand/page.py` →
`apply.py`.
→ proposals/eigenhand-erfassung.md §6

**Streifenkartei** *(kurz: Kartei)* — das lokale Manifest einer Hand und
ihre EINZIGE Zustandsquelle: Bögen, Fassungen, Schreibsitzungen
(Datum · Feder · Tinte · Papier · Gerät), Redo-Liste. Streifen-Zustände
(`geplant` · `unterwegs` · `belegt`) werden ABGELEITET, nie gespeichert;
`unterwegs` ist reine Anzeige — die Druck-Warteschlange beginnt immer
vorn im Plan minus `belegt` (Autor-Entscheid 2026-08-26, proposals
§7), ein Stapel setzt sie seitenweise fort und wird EIN PDF.
Nie committet, nie von Hand editiert. *Technisch:*
`data/samples/own-hand/<hand>/kartei.json`,
`tools/eigenhand/kartei.py::strip_state`.
→ proposals/eigenhand-erfassung.md §7

**Übergangsraum** — die Soll-Grundgesamtheit der Eigenhand-Erfassung:
alle GEFORMTEN glyph_key-Übergänge und Glyph-Positionen, die in echtem
Wortschatz vorkommen, korpusfrequenz-gewichtet; berechnet aus
Konsultationskorpora (Klasse 2). Die Gewichtstabelle wird nie
committet (Frequenzlisten-Doktrin, quiz-wortbank.md §4); seit dem
Autor-Entscheid 2026-08-25 liegt sie neben der lokalen Kopie als EINE
Zeile in der privaten, geteilten DB (`eigenhand_uebergangsraum`,
Migration `0026`, Push `tools.eigenhand.universe --push`) — als
vollständiges Soll-Universum (Korpus-Items ∪ Pool-Items zu 0) samt
Provenienz, damit Werkbank und Terminal dieselben Quoten und dieselbe
gewichtete Druck-Warteschlange rechnen. Item-Notation `l>e`
(Übergang) und `e@medial` (Glyph-Position). Bewusst nicht „Abdeckung“
genannt — der Begriff gehört der Humanbench-Abdeckungsmatrix (§4).
*Technisch:* `tools/eigenhand/universe.py`,
`core/eigenhand/coverage.py` (`soll_from_weights` = die eine
Ziel-Ableitung beider Seiten), `GET|PUT /eigenhand/uebergangsraum`.
→ proposals/eigenhand-erfassung.md §4, §7.1

**Mindestbelegung (Eigenhand)** — die harte Untergrenze des
Streifenplans: JEDE Glyphe — Buchstabe, Ligatur, Ziffer, Zeichen — wird
mindestens dreimal eingeplant, unabhängig von ihrer Textfrequenz
(Owner-Regel 2026-08-23: „sowas wie q nur 1× darf nicht sein“). Eine
Garantie, keine Präferenz: Phase A2 des Builders hebt jede unterbelegte
Glyphe auf, bevor der frequenzgetriebene Ausbau beginnt, und meldet
namentlich, wenn die Wellenkapazität nicht reicht. Nicht zu verwechseln
mit dem gewichteten Aufbauziel (→ Bestandsbericht), das je nach Frequenz
zwischen 3 und 20 liegt. *Technisch:*
`tools/eigenhand/pool.py::GLYPH_MIN_PLANNED`, Prüfzeile am Ende jedes
`tools.eigenhand.progression`-Laufs.
→ proposals/eigenhand-erfassung.md §4

**Beleg (Eigenhand)** — ein Vorkommen eines Übergangsraum-Items in den
angenommenen Fassungen einer Hand; die Zähleinheit des
Bestandsberichts. → proposals/eigenhand-erfassung.md §7

**Bestandsbericht** — der Soll/Ist-Bericht der Eigenhand-Erfassung je
Glyph-Position und Übergang, mit zwei Kopfzahlen: **Erstbeleg-Quote**
(Anteil Items mit ≥1 Beleg) und **Ausbau-Quote** (Σ min(Ist, Soll)/
Σ Soll), beide ungewichtet UND übergangsraum-gewichtet (die gewichtete
Zahl ist die ehrliche Kopfzeile). Dazu der Druckvorschlag — dieselbe
Warteschlange, die `sheet.py --next` druckt: Redo > nie belegt >
Wiederholung nach gewichtetem Soll-Gewinn. Zweistufiges Soll: die
Erstbeleg-Stufe (≥1 Beleg je Item — sie misst die Erstbeleg-Quote und
treibt Phase A des Streifenplans) und das Aufbauziel
`clamp(3 + 17·√(w/wmax), 3, 20)` (`coverage.target_for_weight`,
Untergrenze 3 — es misst die Ausbau-Quote).
*Technisch:* `core/eigenhand/bestand.py` (die Rechnung),
`tools/eigenhand/report.py` (Terminal), `GET /eigenhand/bestand/{hand}`
+ `/admin/eigenhand` (Werkbank — mit Quoten, sobald die Gewichte per
`universe --push` in der DB liegen), `tools/eigenhand/pool.py::soll_model`
über `coverage.soll_from_weights`.
→ proposals/eigenhand-erfassung.md §7

**Streifen-Befund** — was EINE geschriebene Fassung über sich sagt, in
Zahlen, plus ein **Vorschlag** und der EINE Grund, der ihn dominiert
(Autor-Frage 2026-09-07: dürfen auch unfertige Streifen hoch? Ja — mit der
Schleife schreiben → scannen → Befund → Haken → das Schwächste neu
schreiben). Sechs Felder, alle an der TINTE gemessen, weil der
Fit-Anschluss Phase 5 ist: `nib` (Median-Halbbreite auf der Mittellinie,
gegen die Tafelfeder 0,0968 UND gegen den eigenen Median der Hand),
`unstetigkeit` (Knick · Wackler · Bogen · Krümmungsverlust, die
eingefrorene #558-Arithmetik je Schreibzug), `kringel` (die
eingeschlossenen Löcher gegen die Kringel-Landmarke — ein `offen`
zugelaufener Kringel ist ein Verlust, ein `wechselnd` nicht, ein `punkt`
nie), `duktus` (Körper-Züge gegen die Zahl, in die die Schrift das Wort
verbindet), `deckung` (Tinte im Band, über/unter der Lineatur, Schwärzung)
und `lesbarkeit` (die §5-FÖRMIGE Zusammenfassung `100 · G^0,5 · N`, die
allein die Reihenfolge macht). **Nichts verwirft automatisch** — der Haken
auf dem Blatt bleibt das Urteil, und „ersetzt durch F0n" heißt nur, dass
eine spätere Fassung sauberer ausfiel; aus den Trainingsdaten nimmt eine
Fassung nur `redo --retire`. Gespeichert wird nur die MESSUNG
(`eigenhand_fassungen.befund`, Migration `0029`); Vorschlag, Grund, Güte
und Rang entstehen beim Lesen, wie `strip_state`. Keine Bench-Kopfzahl
liest daraus (Prüfstein 2).
*Technisch:* `core/eigenhand/befund.py` (`measure_strip` misst,
`befund`/`befunde_of_strip`/`befund_index` leiten ab), gemessen in
`tools/eigenhand/apply.py`, gedruckt von `tools/eigenhand/report.py
--befund`, hochgeschoben von `sync.py`, gezeigt als Chips in
`/admin/eigenhand`.
→ proposals/eigenhand-erfassung.md §7.3

**Fleckenmaske** — die Toner-Punkte des Druckers, entfernt als DATEN statt
als Pixel (Autor-Meldung 2026-09-07: „Mein Laserdrucker macht leider im
rechten Bereich unkontrolliert schwarze Punkte"). Eine Liste von Kreisen in
den Millimetern des Streifen-Crops (`[{x_mm, y_mm, r_mm, quelle}]`,
`quelle` = `auto` vom Detektor beim Einlesen oder `hand` vom runden Pinsel
der Werkbank); beim Abruf wird dort die LOKALE Papierfarbe eingefüllt (aus
einem Ring um den Kreis, nie Weiß — ein Scan-Papier ist weder weiß noch
gleichmäßig). Das abgelegte Bild bleibt unberührt: Zwei-Kanal-Doktrin, wie
bei der Lineatur-Ansicht — Maske löschen heißt Rohbild zurück, Byte für
Byte (`?flecken=mit` zeigt es jederzeit). Die automatische Hälfte ist
bewusst schüchtern: sie fasst nur an, was klein ist
(`SPECK_MAX_EXTENT_MM` 1,2 · `SPECK_MAX_AREA_MM2` 0,6, kalibriert am
ersten echten Bogen B0001 zwischen den gemessenen Tonerpartikeln und den
i-Punkten der Hand), keine Schrift berührt
(`WRITING_MIN_AREA_MM2` 1,0 trennt Buchstabe von Punkt), frei steht
(`SPECK_CLEARANCE_MM` 2,5) und nicht als Punkt über einem Buchstaben sitzt
(`DOT_MAX_RISE_MM`) — i-Punkte, Kommas und eigene Kleckse bleiben stehen
und sind Sache des Pinsels. Dieselbe Rechnung liest das Verdikt-Kästchen:
punktgroße Komponenten fallen aus der Zählung, **ein Haken ist ein Strich**
(`MARK_MIN_STROKE_MM`), damit drei Flecken keinen Haken vortäuschen. EINE
Richtung: gefunden wird lokal, radiert wird oben — `sync` füllt nur eine
Zeile ohne Maske, `pull --flecken` holt die hand-korrigierte zurück.
*Technisch:* `core/eigenhand/flecken.py` (`find_flecken` · `read_mark` ·
`paint_out` · `check_circles`), `core/eigenhand/crop.py::without_flecken`,
`eigenhand_fassungen.flecken` (Migration `0030`),
`PATCH /eigenhand/strips/{hand}/{strip}/{fassung}/flecken`,
`app/src/sections/admin/eigenhand/FleckenEditor.tsx`.
→ proposals/eigenhand-erfassung.md §7.4

**Streifen-Pfad** — die gefolgte FEDERBAHN eines geschriebenen Wortes,
abgelegt als Daten neben dem Streifenbild (Autor-Wunsch 2026-09-12: „bitte
auch im admin integrieren das ich bei den handstreifen und den wörtern
generell den pfad auch sehen kann"). **Der Name ist ein Glossar-Name des
Felds und nie ein UI-Wort** (Autor-Entscheid 2026-09-18, Q8 b;
`proposals/admin-redesign.md` §5.0): in der Oberfläche heißt die Linie
„Bahn", hier heißt das Feld `eigenhand_strips.pfade`. Die
Locale-SCHLÜSSEL (`eigenhand.pfad*`) tragen den Feldnamen weiter, ihre
Werte sagen „Bahn" — und `locales/de/admin.vocabulary.test.ts` prüft genau
diese Trennung. Eine Liste je Wortkasten, jede mit
ihren Zügen in den EINHEITEN DES WORTES (Grundlinie 0, Mittelband 1 —
derselbe Vertrag wie `word_instances.strokes`, weshalb EIN Overlay Wörter-
und Eigenhand-Ansicht bedient), der Registrierung in den Pixeln des
STREIFENS (ein Wort-Crop folgt daraus durch Abzug seines Kastens), dem
`verfahren`, der Folger-Konfiguration, dem Datum und `flecken_n` — der
Größe der Fleckenmaske, unter der gefolgt wurde, damit eine spätere
Pinselkorrektur als „Maske geändert" sichtbar wird statt still. Gerechnet
wird AUSSERHALB (`tools.eigenhand.pfad` über den Tintenpfad, Trockenlauf
als Vorgabe) und über die Admin-API abgelegt, weil das API-Abbild `tools/`
nicht ausliefert; der Admin zeigt nur. Die Saat für Reihenfolge und
Richtung ist der Tafel-Duktus, nicht diese Hand, und die Saat-Lineatur ist
die GEDRUCKTE — beides steht in der Ansicht daneben, sonst läse sich der
Pfad als Behauptung über den Schreiber. Er hängt am STREIFEN und nicht an
der Fassung (nur wo Tinte liegt, lässt sich folgen), ist wie das PNG
verzögert geladen, und er wandert bewusst NICHT nach `word_instances`:
das wäre eine Verdrängung im eingefrorenen Referenzsatz. Als Ableitung
gilt er als wiederherstellbar — das Archiv trägt ihn nicht.
**Eine von Hand gezeichnete Bahn ersetzt der Folger nie** (Autor-Entscheid
Q4 (i), 2026-09-18): trägt ein gespeicherter Kasten `verfahren:
"authored"`, weist der Server einen Push, der ihn überschreibt ODER
weglässt, als Ganzes ab (409 — die Ersetzung ist voll, also nimmt auch das
Weglassen die Zeichnung weg), das Werkzeug mischt von sich aus um solche
Kästen herum, und der einzige Weg daran vorbei ist
`?replace_authored=true` hinter dem Terminal-Flag `--replace-authored`.
`authored` über `authored` geht durch — der Autor korrigiert sich selbst.
Der Satz von der Ableitung oben gilt dabei nur für die GEFOLGTE Bahn: eine
`authored`-Bahn lässt sich nicht neu folgen, ist also keine Ableitung und
wird seit dem 2026-09-20 von der → Bahn-Archivkette gesichert.
**Welches Format eine Zeile trägt, sagt seit dem 2026-09-20 die Zeile
selbst** (`eigenhand_strips.pfade_format`, Migration `0032`, NOT NULL,
Bestand = 1): der Read antwortete vorher mit der Konstante `PFAD_FORMAT`,
also mit dem, was das laufende Abbild glaubt — sobald die Konstante auf 2
steht, läse sich jede unter 1 gefolgte Bahn als 2, und eine Ampel färbte
Sensoren, die auf ihr nie gerechnet wurden. Format 1 und 2 koexistieren
erst, seit die Marke je Zeile steht. Eine Spalte statt eines
Umschlags in der JSON-Zelle, damit die verzögerte Zelle unangetastet
bleibt — und nicht verzögert geladen, weil „welche Fassungen stehen noch
auf dem alten Format" eine Listenfrage ist.
**Seit dem 2026-09-20 LIEST und AKZEPTIERT die API beide Formate**
(`SUPPORTED_FORMATS`) und speichert weiter, was gepusht wird; der 409 fällt
nur noch bei einem Format, das dieses Abbild nicht kennt. Das ist die erste
Hälfte des Lockstep: die API nimmt die neue Form einen Release VOR dem
ersten Schreiber an, `PFAD_FORMAT` bleibt derweil die Zahl, die dieses
Abbild SCHREIBT — die beiden Zahlen sind bewusst nicht dieselbe. Die zweite
Hälfte steht seit #641 (ebenfalls 2026-09-20): `PFAD_FORMAT` ist 2, und das
Werkzeug schreibt Skip-Einträge und die zwei Sensoren Exkursion und AIoU
mit (`tools/eigenhand/pfad.py::STORED_SENSORS`). Was
Format 2 trägt, sind drei echte Schema-Änderungen (nicht die Sensoren 4/5:
`meta` ist ein freier Dict, zwei Zahlen darin sind additiv und
formatneutral): der → Skip-Eintrag, die → Span-Herkunft und der
Feld-Vergleich des authored-Schutzes. Weil eine Zeile mit dem gestempelt
wird, was sie gepusht bekam, sind Format-2-Felder unter Format 1 verweigert
und umgekehrt `meta.letter_spans` unter Format 2 — eine Zelle, die ihre
eigene Nummer nicht einhält, ist genau die Falschbeschriftung, gegen die
die Marke gebaut wurde. Und `format` ist im Push seither PFLICHT: ein
Vorgabewert, der an der wandernden Konstante hängt, ließe einen Push ohne
Angabe die Nummer dieses Abbilds behaupten.
*Technisch:* `core/eigenhand/pfad.py` (`frame_for_box` · `check_paths` ·
`is_authored` · `authored_spans` · `displaced_authored` · `AUTHORED` ·
`PFAD_FORMAT` · `SUPPORTED_FORMATS`),
`eigenhand_strips.pfade` (Migration `0031`) + `…pfade_format`
(Migration `0032`),
`GET|PUT /eigenhand/strips/{hand}/{strip}/{fassung}/pfade`,
`tools/eigenhand/pfad.py`,
`app/src/sections/admin/shell/PathOverlay.tsx`.
→ Skip-Eintrag; Span-Herkunft; Bahn-Archivkette;
proposals/eigenhand-erfassung.md §7.5

**Eingabestufen (Streifen-Folger)** *(follower input stages)* — die drei
schaltbaren Stufen, die ändern, was der Tintenpfad auf einem
Eigenhand-Streifen BEKOMMT, nie den Folger selbst (der Dekoder bleibt der
A45-Standard der Platte): **Beschriftungszonen** (die gedruckte Streifen-ID,
Herkunftszeile und Wort-Beschriftungen, aus denselben Seitenprimitiven wie
das Bogen-PDF, werden NACH der Binarisierung aus Maske und Skelett
gelöscht — der Graupegel bleibt, also verrückt sich die adaptive Schwelle
nicht), **Plattenmaßstab** (der Kasten wird auf die 31 px je x-Höhe der
Platte umgetastet, nur außerhalb ihres Bereichs 28–33, und die Bahn exakt
auf die Streifenpixel zurückgebildet) und **Saat-Registrierung, anisotrop**
(sy und Grundlinie aus den Moden der spaltenweisen Skelett-Extreme, an den
63 Plattenwörtern kalibriert — der Schätzer liest dort 0,643 der Lineatur —,
sx getrennt aus Tinten- gegen Kompositionsbreite; unlesbare Moden oder ein
Maß jenseits der x-Höhen-Toleranz der API lassen die Saat stehen, nie
geklemmt). Nicht zu verwechseln mit der Saat-Registrierung der Kette
(`--chain-seed grid`, → Saat-Abstand), die je Buchstaben-Slot sucht; diese
hier registriert das ganze Wort auf die Lineatur der Hand. Die ersten beiden
sind auf jedem Plattenwort No-ops per Konstruktion, die dritte ist eine
Registrierung und bewegt jede Saat (→ Platten-Wächter). Die dritte hat seit
`sep24b` zwei Formen (**R-split**): `k` liest nur die x-Skala, gegen die
x-Höhe des Falls, Grundlinie und x-Höhe bleiben gedruckt; `ky` ist die ganze
anisotrope Registrierung von `sep24`. Und sie steht hinter dem
**Stufe-3-Tor** (**R-gate**): sie läuft nur auf einem Fall, der aus einem
Bogen-Streifen geschnitten ist (`origin` beginnt mit `eigenhand:`); jeder
andere Fall — ein Plattenwort trägt `fixture:` oder `live:` — kommt
unverändert zurück, den Grund in den `readings` von `adapt_case`. Damit ist
der Platten-Wächter auch für die dritte Stufe Byte-Identität per Konstruktion,
mit der Kehrseite,
dass sie dem Platten-Lineal entzogen statt dort als harmlos bewiesen ist.
Anlass war die Eigenhand-Diagnose vom 2026-09-24: Beschriftung als Tinte
gefahren, Pixelpreise mit 0,44× ihrer Plattenreichweite, die Saat auf der
gedruckten statt der geschriebenen Lineatur. Die Beschriftungszonen sind
seit dem Autor-Entscheid vom 2026-09-24 die VORGABE (messjournal.md §14
„Folger-Eingabe-Leiter `sep24`": die Deckungsregel schrieb ihnen nichts gut,
aber eine Maske kann keine Tinte hinzufügen — sie nimmt fremde weg); die
anderen beiden bleiben aus, bis eine vorregistrierte Runde sie trägt. Alle
drei aus ist der Lauf, mit dem jede Bahn vor diesem Tag gefolgt wurde.
*Technisch:* `core/eigenhand/follower_input.py` (`label_zones_px` ·
`ink_of` · `resample_to_plate` · `CropToStrip` · `register_seed` ·
`register_seed_width` · `PLATE_MODE_CALIBRATION` · `scale_composed_x`),
`tools/eigenhand/pfad.py` (`FollowerInput` · `STANDARD_INPUT` ·
`adapt_case` · `STRIP_ORIGIN_PREFIX` · `SEED_REGISTRATIONS`,
`--mask-labels` / `--no-mask-labels` · `--resample-plate` ·
`--register-seed {k,ky}`),
`WordCase.seed_x_scale`; im gespeicherten Eintrag
`konfiguration.input` + `meta.input`.
→ Streifen-Pfad; Schnittband; Saat-Abstand; Platten-Wächter

**Platten-Wächter** *(plate guard)* — die Bedingung, unter der eine Stufe
für den Eigenhand-Streifen den Plattenpfad nicht bewegen darf, gleich was
sie auf der eigenen Hand gewinnt. Zwei Formen: **Byte-Identität**, wo die
Stufe per Konstruktion nichts an einem Plattenwort ändert (63 Plattenwörter
Array-gleich, die 19 dev-Wörter Folger-JSON-gleich ohne Uhrzeitfelder), und
**kein schlechterer dev-19-Median**, wo sie jede Saat bewegt (dtw und aiou
gegen die Ledger-Zeile, ohne Toleranz). Ein gerissener Wächter nimmt die
Stufe heraus und lässt ihr kein Verdikt. Eingeführt mit der
Folger-Eingabe-Leiter: die Saat-Registrierung riss ihn am aiou-Median
(0,7929 → 0,7895), am Medianwort und nicht an der Katastrophe. Eine Stufe,
die ihn nur über ein TOR hält (sie läuft nie auf einem Plattenwort), sagt
das dazu und berichtet ihre Plattenwirkung trotzdem.
*Technisch:* der Beweis läuft über die Standard-Plattenroute
(`tools.pairlab.tintenpfad --all --set words` gegen den gespeicherten
Kandidaten, `tools.tracebench --split dev`) und über die Stufen mit leeren
Beschriftungszonen auf jedem Plattenfall.
→ Eingabestufen (Streifen-Folger); messjournal.md §14
„Folger-Eingabe-Leiter `sep24`"

**Skip-Eintrag** — ein Eintrag der Pfad-Liste, der sagt, dass ein Wortkasten
KEINE Bahn hat, und warum: `status: "skipped"` plus ein `grund` aus einer
geschlossenen Liste, keine Züge, Registrierung und x-Höhe optional
(Autor-Entscheid C vom 2026-09-20, ab PFAD_FORMAT 2). Vorher sahen vier
verschiedene Lagen in der Datenbank identisch aus — „kein Eintrag": der
Kasten war im Lauf nicht gewählt (`not_selected`), der Bogen hat keine
Schnitt- oder Lineatur-Geometrie (`no_geometry`), das Wort braucht Glyphen,
die auf der Tafel nicht eingerichtet sind (`unauthored`), oder der Folger
hat aufgegeben (`gave_up`); `other` ist der ehrliche Platz für eine fünfte
Lage, und `detail` eine kurze Zeile in den Worten des Folgers. Der
Unterschied ist keine Kosmetik, sondern das, was die Nachfahr-Liste
überhaupt erst triagieren lässt: „übersprungen: unautoriert" ist KEINE
Nachfahr-Arbeit, sondern ein Absprung zur Tafel, während nur `gave_up`
echte Folger-Arbeit ist. Die Liste ist GESCHLOSSEN — ein freier String
verschmölze die vier binnen eines Monats wieder —, und der Eintragstyp
steht in DERSELBEN Liste statt in einer zweiten daneben, weil ein Kasten
genau einen Zustand hat und zwei Listen sich irgendwann widersprechen.
Geschrieben wird er seit PFAD_FORMAT 2 (#641) vom Werkzeug an drei der vier
Stellen (`no_geometry` · `unauthored` · `gave_up`); `not_selected` schreibt
es absichtlich nie, weil `--box` nur einen LAUF verengt und der volle Ersatz
sonst den Rest der Zeile überschriebe. Ein Skip darf NIE
`verfahren: "authored"` behaupten: diese
Herkunft heißt „eine Bahn, die der Autor GEZEICHNET hat", und alles
dahinter setzt eine voraus — der 409 sperrt den Kasten, `pull --pfade`
archiviert ihn, `--replace-authored` verlangt ihn zuvor archiviert. Ein
authored Skip wäre eine Phantom-Zeichnung, aus der nie etwas verloren
gehen kann. *Technisch:* `core/eigenhand/pfad.py` (`STATUS_VALUES` ·
`SKIP_REASONS` · `MAX_DETAIL`), `api/schemas.py` (`PfadStatus` ·
`PfadGrund`). → Streifen-Pfad; Nachfahr-Liste;
proposals/admin-redesign.md §6.3, §6.4

**Span-Herkunft** *(authored-Span)* — woher eine → Buchstabengrenze einer
Bahn stammt: `auto` vom Folger, `authored` vom Autor von Hand korrigiert.
Seit PFAD_FORMAT 2 sind die Grenzen ein GEPRÜFTES Feld des Eintrags
(`letter_spans`) statt einer Zeile im freien `meta`, und das aus zwei
Gründen. Erstens indizieren sie SAMPLES eines Zuges, und niemand hielt sie
dagegen: der Folger vergibt sie auf der dekodierten Bahn, gespeichert
werden die GEKAPPTEN Züge (`cap_word_strokes` dünnt über 4096 Punkte und
über 128 Züge aus) — eine entsynchronisierte Grenze ist in jeder Zahl
wohlgeformt, also kann nur der Zug sie abweisen, den sie nennt, und die
Verweigerung nennt beide. Zweitens ist eine korrigierte Grenze Wahrheit von
Hand und braucht denselben Schutz wie die → Bahn, aber nicht dieselbe
Reichweite: der authored-Schutz vergleicht seit dem 2026-09-20 FELDER statt
Kästen, sodass ein gewöhnliches Neu-Folgen des Kastens durchgeht, solange
es die Grenzen mitbringt — das Werkzeug trägt sie von sich aus hinüber, und
ein hand-korrigierter ZUG behält seine Grenzen ganz, statt mit den frisch
gefolgten verschränkt zu werden. Passt die frische Bahn nicht mehr zu
ihnen, bleibt der gespeicherte Eintrag stehen: Umindizieren ist Arbeit des
Span-Zuordners, keine stille Reparatur im Merge. Eine Antwort VON HAND geht
dagegen für beide Felder durch: Grenzen liegen auf einer Bahn und überleben
sie nicht, also gibt ein Kasten, den der Autor neu zeichnet, die Grenzen der
alten Zeichnung mit ihr auf — sonst könnte er einen selbst korrigierten
Kasten gar nicht mehr nachzeichnen (die Grenzen fallen zu lassen wäre der
409, sie mitzubringen der 422). Ein → Skip-Eintrag zählt dabei NIE als
Antwort von Hand, was immer sein `verfahren` behauptet. *Technisch:*
`core/eigenhand/pfad.py` (`SPAN_HERKUNFT` · `_checked_spans` ·
`authored_spans` · `displaced_authored` · `FIELD_PATH`/`FIELD_SPANS`),
`api/schemas.py::EigenhandPfadSpan`, `tools/eigenhand/pfad.py::_carry_spans`.
→ Buchstabengrenzen einer Bahn; Streifen-Pfad;
proposals/admin-redesign.md §6.3

**Span-Zuordner** — das Werkzeug, das die → Buchstabengrenzen einer Bahn
setzt, hinter der KEINE Dekodierung steht. Eine gefolgte Bahn bringt ihre
Grenzen mit, weil jeder ausgelieferte Stützpunkt den Slot des Saat-Punktes
erbt, der ihn gesetzt hat — die Zuordnung ist dort die Ausrichtung selbst.
Eine von Hand nachgefahrene Bahn hat davon nichts (**A48**, 2026-09-13: die
Saat-Zuordnung trägt nur auf dekodierten Bahnen), und ohne den Zuordner
erreichte sie den → Streifen-Editor ohne eine einzige Naht zum Ziehen. Er
baut dieselbe Saat, gegen die der Folger dekodiert, und ordnet jedem
Stützpunkt der Bahn einen Saat-Punkt zu; die Regel ist **monoton** (der
Saat-Index darf beliebig weit vor, nie zurück), Züge werden einzeln
zugeordnet, damit ein nachgetragener i-Punkt nicht auf den vorigen Buchstaben
fällt. Er ersetzt **nie** einen authored-Span: einen Kasten, dessen Grenzen
der Autor korrigiert hat, lässt er ganz in Ruhe, denn eine Grenze ist nur
neben den benachbarten sinnvoll. Und er folgt nichts — ein `--spans`-Lauf
kann keine Koordinate einer Bahn bewegen. *Technisch:*
`tools/eigenhand/spans.py` (`match_seed` · `runs_of` · `flat_spans`), Modus
`tools/eigenhand/pfad.py --spans`; Zahlen und die benannte Zirkularität der
Runde in [`messjournal.md`](messjournal.md) §14 „Span-Zuordner `sep20`".
→ Buchstabengrenzen einer Bahn; Span-Herkunft; Saat-Korrespondenz;
Trainingsmenge (nachgefahrene Bahnen)

**Nachmessung** *(`pfad --messen`, V21)* — der Lauf, der einer von Hand
gezeichneten → Bahn dieselben Sensoren gibt, die der Folger für seine eigene
speichert, damit sie dieselbe → Tintentreue-Ampel trägt (seit #662).
Der Streifen-Editor speichert eine Zeichnung mit leerem `meta`; bis zur
Nachmessung steht sie darum grau als „von Hand gezeichnet". Gemessen wird auf
derselben Tinte, die der Folger bekäme (Vorgabe: → Eingabestufen mit
Beschriftungsmaske): Papier-Exkursion und AIoU mit dem Code des Folgers selbst,
„Tinte ohne Bahn" auf den Strängen des Folgers mit einer eigenen
**Befahren-Regel** — ein Strang gilt als befahren, wenn mindestens die Hälfte
seiner Bogenlänge innerhalb von 0,10 x-Höhen der Zeichnung liegt (bloße Nähe
würde jeden gekreuzten Strich mitzählen) —, die Absetzer als Züge minus eins
minus die Absetzer, die die Saat selbst erlaubt, nie unter null. Das ist eine
Anzahl ohne Ort: ein vergessener i-Punkt hebt einen falschen Absetzer an
anderer Stelle auf. Sprünge und Haken sind Dekoder-Ereignisse und bleiben
`null`. Die AIoU liest bei einer Zeichnung mehr mit als beim Folger: dessen Bahn
liegt auf der Mitte der Tinte, eine gezeichnete liegt, wo die Hand sie zog, und
schon rund zwei Pixel Versatz (bei etwa sieben Pixeln Strichbreite) ziehen den
Kasten unter den vorläufigen Schwellen auf Rot, obwohl jeder Punkt auf der Tinte
liegt. Die Nachmessung bewegt
nichts: Züge, Registrierung und Buchstabengrenzen gehen Byte für Byte zurück,
`verfahren` bleibt `authored`; gesetzt werden nur `meta` (mit
`meta.measurement.measured_by: "messen"`) und `flecken_n`, die Maske, unter der
die ZAHLEN entstanden. Geschrieben wird je Kasten per `PATCH` mit
`If-Match`; ein schon gemessener Kasten bleibt ohne `--neu` stehen, außer die
Maske hat sich seither geändert, ein Kasten, an dem eine der vier
bewerteten Zahlen fehlt, wird genannt statt halb gespeichert, und eine Fassung,
die noch als Format 1 abgelegt ist, wird erst neu gefolgt. In die →
Tintentreue-Kalibrierung gehört auch eine nachgemessene Zeichnung nicht
(Autor-Entscheid 2026-12-25, admin-redesign.md §15.7, Nr. 34).
*Technisch:* `tools/eigenhand/measure.py`, Modus
`tools/eigenhand/pfad.py --messen`.
→ Tintentreue; Streifen-Editor; Span-Zuordner

**Bahn-Archivkette** — die drei Glieder, die eine von Hand nachgefahrene →
Bahn aus der geteilten Datenbank ins private Archiv und zurück bringen:
`pull --pfade` zieht die `authored`-Einträge einer Hand herunter,
`snapshot` trägt sie mit, `sync --from` stellt sie wieder her (gebaut
2026-09-20 als erster PR der Phase 2, Autor-Entscheide A und B). Sie ist
nötig, weil eine nachgefahrene Bahn das EINZIGE Eigenhand-Datum ist, das
oben entsteht: Scan, Verdikt und → Fleckenmaske werden am Rechner des
Autors gemacht und hochgeschoben, der Archivlauf greift dort einfach die
Arbeitskopie ab — eine Bahn entsteht im Browser und muss erst
heruntergeholt werden. Gezogen wird nur, was die Hand des Autors trägt: eine
`authored`-Bahn und, seit PFAD_FORMAT 2, auch ein GEFOLGTER Eintrag, dessen
Buchstabengrenzen von Hand korrigiert sind (→ Span-Herkunft) — auch die
lassen sich nicht neu folgen, und die Kette hielte sonst nur für eines der
beiden Stücke Handarbeit. Ein rein gefolgter →
Streifen-Pfad bleibt eine Ableitung und wird neu gefolgt statt archiviert. Die
Bahn landet als Satz in der zentralen `kartei.json` und nirgends sonst
(Entscheid A): die Kartei wird bei jedem Archivlauf VOLL kopiert, ein
abgelegtes Fassungs-Verzeichnis ist dagegen eine unveränderliche
Kopiereinheit, die der Lauf am relativen Pfad überspringt — eine
nachträglich dort abgelegte Datei käme nie ins Archiv, und der Lauf meldete
Erfolg. Der Satz trägt ZWEI Versionen: `format` (die Form der Kartei-Zeile)
und `pfad_format` (das Streifen-Pfad-Format, unter dem die ZEILE geantwortet
wurde — `eigenhand_strips.pfade_format`, nicht die Konstante des laufenden
Abbilds, zwei Fassungen einer Hand dürfen also verschieden sein);
ein Satz in unbekannter Form wird verweigert, nie als „keine Bahn" gelesen
(unbekannt heißt NEUER, nie älter — eine archivierte Kartei wird nie
umgeschrieben, eine Verweigerung machte jeden früheren Schnappschuss
unlesbar). Der Restore ist die einzige Richtung — ein gewöhnlicher `sync`
schöbe eine bewusst aufgegebene Zeichnung wieder hoch —, er füllt nur
Kästen ohne Pfad und lässt einen, der schon einen trägt, unangetastet
(das Archiv ist Herr über das Fehlende, nie über das Lebende), und er endet
LAUT: er nennt die Zahl der NICHT wiederhergestellten Bahnen, gezählt aus
der Antwort des Servers, und bricht ab, weil ein stiller
Teil-Restore der Fehler ist, gegen den die Kette gebaut ist. Und
`--replace-authored` verweigert, solange genau DIESE Zeichnung nicht
archiviert ist (Entscheid B); die Verweigerung nennt den einen Befehl, der
sie auflöst. *Technisch:* `tools/eigenhand/pull.py::pull_pfade`,
`tools/eigenhand/kartei.py` (`PFAD_ARCHIVE_FORMAT` · `pfad_record` ·
`pfade_of` · `pfad_wire_format` · `archived_pfade`),
`tools/eigenhand/sync.py::_push_pfade`, `tools/eigenhand/snapshot.py`
(unverändert — die volle Kartei-Kopie ist der Träger),
`tools/dbsnapshot/fetch.py` (`known_gaps`).
→ Streifen-Pfad; Bahn; proposals/eigenhand-erfassung.md §7.5, §8.1

**Bahn-Marke** *(Content-ETag der Pfad-Liste)* — die Marke, die eine
gespeicherte Pfad-Liste als GENAU DIESEN Stand ausweist: ein sha256 über die
Zelle (die Einträge plus das → Streifen-Pfad-Format der Zeile), als
HTTP-`ETag` mitgeschickt und beim Schreiben als `If-Match` zurückgegeben.
Sie ist nötig, seit die Liste aus ZWEI Türen beschrieben wird: das Terminal
ersetzt die ganze Zeile (`PUT …/pfade`), der Editor antwortet EINEN Kasten
(`PATCH …/pfade/{box}`). Ohne Marke ist die zweite Tür ein verlorenes
Update — der Editor liest die Liste, ein Folgerlauf ersetzt sie, der Editor
schreibt seinen Kasten auf die gelesene Liste zurück und nimmt den Lauf mit.
BEIDE Türen verlangen sie (428 ohne, 412 bei Konflikt); die ältere der
beiden Lücken ist die des Terminals: `sync --from <Schnappschuss>` liest
eine Fassung, mischt die archivierten Kästen in das, was oben liegt, und
schreibt die ganze Liste zurück — alles, was dazwischen landete, lag in
diesem Fenster. `*` wird abgewiesen: „was immer da steht" ist genau das
„ich habe nicht nachgesehen", gegen das die Marke gebaut ist; eine
GESCHWÄCHTE Marke desselben Digests (`W/"…"`) dagegen wird angenommen,
weil Cloudflare starke ETags beim Umkodieren schwächt. Sie ist ein
ANWENDUNGS-Schloss, kein Cache-Validator — die Antworten sind
`private, no-store`, weil eine Bahn aus reservierten Pixeln abgeleitet
ist —, deshalb stehen Marke und `no-store` nebeneinander statt
gegeneinander. Das Format gehört mit in die Marke, weil Liste und Semantik
EINE Aussage sind. Das kurze Fenster INNERHALB einer Anfrage schließt die
Marke nicht; dafür nimmt der Schreibweg die Zeile unter eine Sperre.
Am Terminal kommt die Verweigerung als eigene Ausnahme an (`StaleRead`),
damit der Lauf den Satz anhängen kann, den nur er schreiben kann — welchen
Befehl der Bedienende wiederholt: `pfad --apply` hält an und nennt ihn,
`sync --from` zählt die Fassung als NOT restored und geht die übrigen
weiter durch. Automatisch wiederholt wird nie: dieselbe Mischung ein
zweites Mal gegen die neue Liste geschickt wäre genau das verlorene
Update, das die Marke eben verweigert hat.
*Technisch:* `core/eigenhand/pfad.py::pfad_etag`,
`api/routers/eigenhand.py` (`_pfad_precondition` · `read_pfade` ·
`write_pfade` · `write_pfad_box`), `tools/eigenhand/apiclient.py`
(`request_json_with_etag` · `StaleRead`), `app/src/lib/api/endpoints.ts`
(`getEigenhandPfadeWithEtag` · `patchEigenhandPfad`).
→ Streifen-Pfad; Bahn; Bahn-Archivkette;
proposals/admin-redesign.md §6.7

**Vorschlag (Streifen-Befund)** — die dreistufige Empfehlung eines
Streifen-Befunds: `sauber` (nichts fällt auf) · `brauchbar` (etwas fällt
auf, taugt aber) · `neu schreiben` (einen Bogen wert). Sie folgt der
SCHWERSTE der gefundenen Auffälligkeiten, und bei Gleichstand entscheidet
eine feste Rangfolge der Gründe — „Strichfolge weicht ab" vor „Kringel zu"
vor „läuft aus der Zeile" vor „Knick im Übergang" vor „wackelig" vor „zu
blass" vor „Feder zu dünn/dick": Duktus-Treue schlägt Glätte, weil der
Tintenfolger zuerst die richtige Topologie braucht. Ein Vorschlag ist nie
ein `status`. → proposals/eigenhand-erfassung.md §7.3

**Eigenhand-Buchführung** — die Hälfte der Streifenkartei, die in der
GETEILTEN Datenbank liegt: welche Bögen gedruckt sind (mit ihrem Layout)
und welche Streifen wie oft angenommen wurden (`eigenhand_sheets` ·
`eigenhand_fassungen`, Migration `0024`, Owner-Entscheidung 2026-08-23).
Die Zahlen brauchen keine Pixel — die Wörter folgen aus Streifen-ID plus
committetem Plan. Seit `0025` liegen die Streifenbilder trotzdem
daneben (`eigenhand_strips`, Owner 2026-08-24), damit die Werkbank einen
geschriebenen Streifen zeigen kann wie einen Tafel-Crop: eigene Tabelle,
PNG-Spalte überall deferred, admin-gesichert, `private, no-store`, nie im
Repository — der Master bleibt das private Archiv. Nahtstelle ist die
Kartei-FORM: lokal `kartei.json`, serverseitig
`EigenhandRepository.kartei` — dahinter rechnet dieselbe Schicht. Seit
`0026` liegt auch das Soll daneben: die Übergangsraum-Gewichte als EINE
hand-unabhängige Zeile (`eigenhand_uebergangsraum`, Autor 2026-08-25,
Push `universe --push`), damit Quoten und gewichtete Warteschlange auf
beiden Seiten dieselben sind.
*Technisch:* `core/database/models.py`, `api/routers/eigenhand.py`,
hoch/runter mit `tools/eigenhand/sync.py` ↔ `pull.py`
(Bilder nur auf `--mit-streifen`).
→ proposals/eigenhand-erfassung.md §7.1, §7.2

**Stehendes Setup** — Feder, Tinte, Papier und Aufnahmegerät einer Hand,
EINMAL erklärt statt bei jedem Import getippt (`eigenhand_hands`,
Migration `0025`). Begründung ist photometrisch, nicht ergonomisch:
diese vier sind Parameter der ganzen Kampagne — wechseln sie mittendrin,
zerfällt das Korpus in Kohorten, die man auf Strichbreite und Schwärzung
nicht mehr vergleichen kann. `ingest` liest sie als Vorgabe aus einem
lokalen Zwischenspeicher; die EFFEKTIVEN Werte stehen zusätzlich an jeder
Fassung (bewusst denormalisiert — ein echter Wechsel soll als Bruch in
den Daten sichtbar sein, nicht rekonstruiert werden müssen). Reihenfolge:
vor der ersten Sitzung erklären, sonst bleiben die Felder der davor
eingelesenen Fassungen leer. *Technisch:* `tools/eigenhand/setup.py`
(CLI, lokaler Cache `setup.json`), `GET|PUT /eigenhand/setups/{hand}`,
Panel „Stehendes Setup“ in `/admin/eigenhand`.
→ proposals/eigenhand-erfassung.md §7.2

**Wort-Ausschnitt (Eigenhand)** — ein einzelnes Wort, aus einem
gespeicherten Streifen HERAUSGERECHNET statt zusätzlich abgelegt: der
Streifen merkt sich seinen Crop-Anfang in Millimetern
(`crop_origin_mm`), das `layout.json` des Bogens sagt, wo die Wortkiste
sitzt, und die Pixelbreite über der Schnittband-Breite gibt den Maßstab.
Senkrecht bleibt der Ausschnitt auf VOLLER Streifenhöhe — Ober- und
Unterlängen sind das Interessante an einem Wort. Dieselbe Überlegung wie
beim Tafel-Crop-Endpunkt, nur in mm statt in Tafelpixeln.
*Technisch:* `core/eigenhand/crop.py`,
`GET /eigenhand/strips/{hand}/{strip}/{fassung}?wort=…`.
→ proposals/eigenhand-erfassung.md §7.2

### Admin-Redesign (geplant, 2026-09-17)

Die Begriffe des Plans `proposals/admin-redesign.md` — jeder Eintrag trägt
„geplant", bis ein PR ihn in Code bringt; die Phase-0-PRs streichen die
Marke Eintrag für Eintrag, ein Eintrag ohne sie ist gebaut.
Sie stehen hier, damit der Plan und die Diskussion darüber ein Vokabular
haben, das nicht mit dem laufenden Admin kollidiert. Seit dem 2026-09-18
sind die Rückfragen des Plans entschieden (dort §4.5), und die Begriffe, die
erst diese Entscheide geprägt haben, stehen mit im Block.

**Arbeitsliste** — eine gefilterte, sortierte Übersicht mit Zähler, deren
Zustand in der URL steht: der Ersatz für die Kartenwände der Übersichten.
Eine Zeile trägt das Subjekt, seine Chips und seine Zahlen und KEIN Bild;
Bilder laden erst in der aufgeklappten Zeile oder in der Galerie — die
Buchstaben-Übersicht fiel damit von 10 451 px und 31 Bildern auf 3 480 px
und keines (gemessen am Wegwerf-Stack, 31 Buchstaben, 2026-09-19). Der
Zustand steht in der URL und nie im `localStorage`, weil ein Korb-Link auf
einem anderen Gerät sonst wieder die Wand öffnet. Die **Nachfahr-Liste**
ist eine davon, der **Arbeitsvorrat** die Seite, die alle Listen bündelt
(nur Option C). Eine Arbeitsliste verlinkt nur und löst nie einen
Statuswechsel aus. `ansicht` gehört der DARSTELLUNG — Liste oder Galerie
derselben Fläche —, nicht dem Ort: der Autor-Entscheid Q1 c vom 2026-09-19
hat den Namen der Arbeitsliste zugesprochen, und die → Unteransicht
(Eigenhand) nennt ihren Reiter seit demselben Entscheid `?reiter=`. Auf der
Streifen-Fläche stehen beide deshalb nebeneinander, ohne sich zu treffen.
*Technisch:* `app/src/sections/admin/shell/listState.ts` liest und schreibt
`?ansicht=liste|galerie&filter=&sort=&seite=` (V14 wie geschrieben:
unbekannte Werte fallen auf die Vorgabe, Vorgabewerte stehen nicht in der
URL, fremde Parameter wie `g`/`h` überleben unberührt),
`shell/WorkList.tsx` sind die Bauteile (Chip-Reihe, Umschalter, Seitenwahl,
aufklappbare Zeile, die drei Leerzustände), und je Fläche sagt ein eigenes
Zeilenmodell, was die Zeile weiß: `letters/letterRows.ts` +
`letters/LetterList.tsx` für die Buchstaben, `pairs/pairRows.ts` +
`pairs/PairCells.tsx` für die Übergänge (dort ist die Zeile eine ZELLE der
Matrix und trägt ihre Zähler in Worten statt in einer Randfarbe),
`words/wordRows.ts` + `words/WordList.tsx` für die Wörter. Eine Fläche darf
mehr als die vier Achsen haben: die `ListSpec` erklärt zusätzlich `freeText`
(`filter=` trägt dann einen Suchtext statt Chip-Marken), `statuses`
(`status=`) und `tabs` (`reiter=`) — die Wörter-Übersicht nutzt alle drei
(Autor-Entscheid Q5 a vom 2026-09-19). Was eine Fläche NICHT erklärt,
gehört ihr auch nicht: ein `reiter=` überlebt unberührt in einer Übersicht
ohne Reiter. Die Wortlaute, damit die Routen-Karte sie nicht wiederholen
muss: Wörter `sort=reihenfolge|schlechteste`,
`status=alle|offen|nachgefahren|unvollstaendig`,
`reiter=woerter|andere|nachgefahren`; Übergänge
`sort=alphabet|vorkommen` und die Chips
`mit-uebersteuerung|mit-korb|ohne-vorkommen`. Eine Rangfolge, die keine
Zeile mehr trägt, verlässt die URL, statt in ihr stehen zu bleiben: nach
„Neu laden", in einem Reiter ohne Messung und bei einem eingefügten Link
ohne Scores fällt `sort=schlechteste` auf die Vorgabe zurück
(`words/wordRows.ts: rankingIsStale`) — sonst behauptete der Link eine
Ordnung, die die Liste nicht hat. → proposals/admin-redesign.md §5.0,
§5.1 (Idee 4), Vorgabe V14

**Auslieferungs-Zeiger (geplant)** — die Antwort auf „welcher →
Laufform-Stand schreibt öffentlich?", als Protokoll statt als Schalter: eine
nur anhängende Tabelle, in der ausliefern und zurücknehmen (Rollback)
dasselbe sind — eine neue Zeile mit Pflicht-Grund; der ausgelieferte Stand
einer Hand ist ihre jüngste Zeile. Aufgelöst wird über die Quelle in der
öffentlichen URL: Quelle → `sources.hand_id` → Hand → Stand. Darum können
nach dem Rollenwechsel zwei Hände EINER Schrift zugleich ausliefern — das
Quiz bleibt bei der Platte, die Schreib-Flächen wechseln zur Eigenhand. Jede
Zeile trägt eine **Auslieferungs-Nummer** — je Hand fortlaufend, nie
wiederverwendet, eine eigene Spalte statt des generierten Schlüssels, damit
sie einen Archiv-Restore unverändert übersteht. Sie ist der Stempel für den
Randcache (`&v=`), und der Server prüft sie: eine fremde Nummer wird nie
gecacht. *Technisch:* nichts gebaut; Arbeitsname `hand_deliveries`,
`POST /hands/{hand_id}/deliveries`. → Freigabe-Maschine;
proposals/freigabe-maschine.md §5

**Bahn-Deckung (geplant)** — Items (Glyphen, Übergänge), bei denen weniger
als drei Wortkästen eine grüne oder nachgefahrene Bahn tragen; der
Sortierschlüssel der Nachfahr-Liste. Bewusst kein zweiter Belegzähler: die
Mindestbelegung des Bestands zählt angenommene Fassungen, die Bahn-Deckung
zählt Bahnen. → proposals/admin-redesign.md §6.4

**Belegleiste (geplant)** — je Buchstabe und Übergang eines Textes die
Wortkästen der Hand, die ihn tragen: die Brücke zwischen Platte und
Eigenhand, weil sich nur 24 von 140 Platten-Wörtern mit dem Streifen-Plan
überschneiden. *Technisch:* `GET /eigenhand/strips/{hand}?item=`.
→ proposals/admin-redesign.md §5.1 (Idee 3)

**Buchstabengrenzen einer Bahn** *(authored-Spans · Span-Herkunft)* — wo
auf einer Streifen-Bahn ein Buchstabe anfängt und aufhört
(`letter_spans`). Auf einer gefolgten Bahn schreibt sie der Folger mit; auf
einer von Hand nachgefahrenen setzt sie der Werkzeugschritt `pfad --spans`
automatisch (der **Span-Zuordner**). Autor-Entscheid 2026-09-18:
die Grenzen werden im Kasten und im Editor angezeigt und sind von Hand
korrigierbar. Eine korrigierte Grenze trägt eine
eigene Herkunft (**authored-Span**), wird vom Zuordner nie ersetzt, wird
archiviert und ist Trainings- und Prüfmenge des Zuordners. Korrigiert wird
die NAHT zwischen zwei Buchstaben, nie eine Grenze allein: ein Sample gehört
zu einem Buchstaben, also wandert der Nachbar mit — sonst überlappen die
beiden, was `check_paths` abweist. Wer sie nicht anfasst, lässt sie beim
Folger: eine unberührte Grenze als `authored` zu speichern fröre die
Vermutung des Folgers zur Wahrheit ein und speiste sie dem Zuordner als
Trainingsstoff ein. Und sie gehören dem ZUG, auf dem sie sitzen: wird der neu
gezeichnet, gibt er seine Grenzen auf (die Indizes zeigen auf Punkte, die es
nicht mehr gibt). Ein Anpassen behält sie, weil es Punkte verschiebt und nie
ihre Zahl ändert — und ein Zug, der NEBEN ihnen dazukommt (genau das, worum
das → Absetzer-Soll bittet, wenn ein Markenzug fehlt), verschiebt keinen
Index und lässt sie stehen. Die weite Antwort „die Zeichnung hat sich
geändert" wäre hier teuer: der Kasten-Schreibweg ersetzt den Eintrag ganz,
eine mitverworfene `authored`-Grenze ist also endgültig weg.
*Technisch:* das
geprüfte Feld `pfade[].letter_spans` samt → Span-Herkunft und dem
Feld-Vergleich des authored-Schutzes steht seit dem 2026-09-20 (PFAD_FORMAT
2), Anzeige und Korrektur im → Streifen-Editor
(`eigenhand/letterSpans.ts`, `LetterSpanLayer.tsx`), der Zuordner in
`tools/eigenhand/spans.py` (Modus `pfad --spans`) seit dem 2026-09-20.
→ Span-Zuordner; Span-Herkunft; Streifen-Editor;
Trainingsmenge (nachgefahrene Bahnen); proposals/admin-redesign.md §6.4

**Ebenen-Token** *(`layer`, `layerDash`)* — die Farben und Stricharten der
Lesarten, die im Admin ÜBER einem Ausschnitt, Scan oder einer Skizze liegen:
Spur (die nachgefahrene Feder), Pfad (das ferne Ende der
Schreibreihenfolge-Rampe) und Engine — genau die drei, die in der Legende
stehen; der Absetzer ist keine Ebene, sondern die zweite Marke des Pfades und
hat sein eigenes Token. Jede Ebenenfarbe erreicht **deckend gezeichnet** 3 : 1
gegen weiß UND gegen Platten-Tinte, weil ein Overlay auf beiden Gründen liegt —
die Farbe davor (`#00b37e`) schaffte auf weiß nur 2,71 : 1 und traf über der
Tinte auf das Engine-Rot, ein Paar, das ein Deuteranope nicht trennen kann.
Zwei benannte Ausnahmen stehen daneben: Ocker und Zinnober sind für einen
Deuteranopen EINE Farbe, und der **durchscheinende Vergleichs-Overlay** über
einem Scan unterschreitet den Boden absichtlich — Zinnober bei 0,42 Deckkraft
ergibt zusammengerechnet 1,81 : 1 auf weiß und 1,71 : 1 auf der Tinte, denn die
Tinte darunter soll lesbar bleiben. Beide Ausnahmen trägt Strichart + Legende,
nicht die Farbe. *Technisch:* `app/src/styles/paper.ts` (`layer`, `layerDash`,
`layerAlpha`); `WERKBANK_COLORS` in `sections/admin/shell/model.ts` zeigt
darauf; `app/src/styles/paper.test.ts` prüft Gründe, Abstände und misst jede
Deckkraft namentlich mit ihrer Zahl. *Nachzug:* höhere Deckkraft oder
`mix-blend-mode: multiply` erst an echten Platten-Daten im Produktions-Admin
beurteilen. → Rollen-Token; Strichart-Regel; concepts/design-system.md §2

**Abzugs-Token** *(`penalty`, `penaltyCropAlpha`)* — die Farben der
→ Abzugs-Linse, bewusst KEINE → Ebenen-Token: ein vierter Farbton, der
deckend 3 : 1 gegen weiß UND gegen Platten-Tinte schafft, ist unmöglich.
Geändert wird darum der Grund statt des Bands — der Tafel-Ausschnitt liegt
auf 0,35 gedimmt (wie in der Skelett-Spalte der Diagnose), und jedes Token
erreicht 3 : 1 gegen weiß und gegen die gedimmte Tinte. EIN Farbton
(`mark`, Karmin) für alle sechs Kategorien und NUR für Abzüge: die
Kategorie trägt die Form, die Größe die Breite, und kein Leser muss sechs
Farben unterscheiden. `context` (Ultramarin) zeichnet, was einen Abzug
rahmt, ohne einer zu sein — den Umriss der Doppelzug-Zone, die Eckfenster
der Glätte —, dünn gestrichelt und in Formen, die kein Abzug trägt; vorher
waren Zonenrand und Chamfer-Rand dieselbe Punktkette auf denselben
Kantenpixeln (Review 2026-09-24). Dazu `centerline` (die gemessene
Mittellinie), `selected` (ein Zustand, darum Viridian in Textstärke) und
`pin` (die ①–⑤-Scheiben). *Technisch:* `app/src/styles/paper.ts`;
`app/src/styles/paper.test.ts` misst die gedimmte Tinte als Tripwire, hält
`context` zu jedem anderen Token über der Deuteranopen-Schwelle und benennt
das eine knappe Paar (Auswahl ↔ Mittellinie, von Ring und Breite getragen).
→ Ebenen-Token; Strichart-Regel; concepts/design-system.md §2

**Freigabe-Maschine (geplant)** — das Zielbild für den Rollenwechsel von
der Platte zur Eigenhand, als WIEDERKEHRENDE Freigabe statt als einmaliger
Schalter: versionierte Stände (create-only), ein Auslieferungs-Zeiger, der
sagt, welcher Stand die Seite schreibt, eine Regression je Hand, ein
Änderungsprotokoll der Applies und ein Rollback. Der Grund ist der Leitsatz
vom 2026-09-18 — die Eigenhand wächst dauerhaft, also wird immer wieder
freigegeben. Sie steht NICHT im Admin-Plan, sondern hat seit dem 2026-09-19
ihr eigenes Proposal — geschrieben vor dem Schema-PR von Phase 5, weil sie
das Varianten-Band schneidet. „Freigabe" heißt dort der ganze Zyklus; der
einzelne Akt heißt **Auslieferung**, weil „Freigabe" im Code schon das
`approved`-Häkchen einer Paar-Übersteuerung ist. *Technisch:* nichts gebaut.
→ Laufform-Stand; Auslieferungs-Zeiger; Varianten-Band;
proposals/freigabe-maschine.md; proposals/admin-redesign.md §4.5, §15.3

**Gate-Status (geplant)** — die Anzeige, ob eine Glyphe das Zeilen-Gate der
Laufform erfüllt (n ≥ 3 · Sprung-Verhältnis · Kopfabweichung), plus „Zeile
fehlt" / „veraltet". Keine Distanzschwelle, kein neues Kriterium — das Gate
wird gezeigt, nicht verändert. *Technisch:*
`core/laufform.py::spike_gate/head_gate`; `AggregateOut` müsste die Werte
tragen. → proposals/admin-redesign.md §5.0, §9.2

**Hand-Stil-Kopplung** *(Vorgabe V19)* — die aktive Eigenhand gehört immer
zum Stil der geladenen Vorlage. Bei einem Stilwechsel fällt sie auf die
zuletzt für DIESEN Stil GEWÄHLTE Hand zurück, sonst auf die EINZIGE Hand
des Stils (Autor-Entscheid 2026-09-23, admin-redesign.md §15.5 Nr. 13),
sonst auf leer — nie auf die erste von mehreren: „sonst auf deren erste"
würde einen Arbeitsbereich unter die Überschrift und in jeden Korb-Link
schreiben, den niemand gewählt hat, eine einzige Kandidatin dagegen ist
keine Wahl, die anders hätte ausfallen können. Die Vorbelegung wird nicht
als Wahl gemerkt. Nie eine Hand eines anderen Stils, nie eine erfundene
Kennung; ein Gedankenstrich in der → Scope-Leiste ist die ehrliche Antwort
für einen Stil ohne eigene Hand, und solange die beiden Abrufe nicht
geantwortet haben, steht dort gar nichts. Daraus folgt umgekehrt: zwei
Vorlagen desselben Stils teilen ihre Hand, weshalb die Wahl über der
Vorlagen-Schale liegt. Die Kandidaten sind die VEREINIGUNG von
`GET /eigenhand/hands` und `GET /eigenhand/setups` — die erste Liste kennt
nur Hände mit Bogen oder Fassung —, der Stil kommt aus dem Setup, sonst aus
dem Kennungs-Suffix `<schreiber>-<stil>`. *Technisch:*
`app/src/sections/admin/shell/handScope.ts::resolveHand`, gehalten im
äußeren `AdminProvider`. → Scope-Leiste; proposals/admin-redesign.md §7.2

**Laufform-Stand (geplant)** *(kurz: Stand)* — ein vollständiger,
nummerierter, nie wieder veränderter Satz der Laufform EINER Hand: die
Zeilen unter einer Varianten-Nummer im → Varianten-Band der Hand und ein
Kopf, der festhält, woraus der Stand wurde; ob er auch die
Paar-Übersteuerungen und die Feder der Hand bindet, sind zwei offene
Rückfragen des Proposals. Heute überschreibt jeder Apply die Zeilen, mit
denen die Seite schreibt; künftig legt er einen neuen Stand an
(kopieren-dann-einfügen) und berührt nichts Öffentliches. Kopiert wird von
der **Arbeitslinie** der Hand — ihrem jüngsten Stand seit der letzten
Zeiger-Bewegung, sonst dem ausgelieferten —, damit sich Teil-Applies wie
heute sammeln und nach einem Rollback nichts vom zurückgenommenen Stand
weiterlebt. Der Kopf IST das
**Änderungsprotokoll der Applies**: er trägt den Bericht des Applies
wörtlich — heute lebt der nur in der HTTP-Antwort. Nicht zu verwechseln mit
dem → Stand-Block eines Docs.
*Technisch:* nichts gebaut; Arbeitsname `laufform_stands`, Zeilen in
`templates` unter `variant ≥ 100`. → Auslieferungs-Zeiger;
proposals/freigabe-maschine.md §4

**Rohzahlen-Chip** — die gespeicherten Sensoren eines Wortkastens
(`ink_unvisited_share`, `paper_lifts`, `jumps`, `hairpins`) als Zahl ohne
Farbe, Etikett „Zahl, kein Urteil" — Phase 0 des Plans; die →
Tintentreue-Ampel steht seit Phase 2 nicht hier, sondern in der →
Nachfahr-Liste und auf den Wort-Ausschnitten der Galerie (der ganze
Streifen trägt keine). Eine einzelne fehlende
Zahl steht als Strich da, eine Bahn ganz ohne Sensoren als „nicht gemessen"
— keine von beiden als Null: `ink_unvisited_share: 0` ist die beste Lesung,
die eine Bahn bekommen kann, und der Folger legt jeden Sensor, den er nicht
ausgerechnet hat, als `null` ab. *Technisch:*
`app/src/sections/admin/eigenhand/pfadRohzahlen.ts` liest sie aus dem
ungetypten `pfade[].meta.tintenpfad`, `StripsPanel` zeigt je Kasten eine
Chip-Zeile — am Schalter „Bahn zeigen", der dieselben Daten ohnehin lädt.
→ proposals/admin-redesign.md §5.1 (Idee 5)

**Rollen-Spalte (geplant)** — die drei Rollen aus `vision.md` (Tafel ·
Platte · Eigenhand) als feste Spalten einer Detailfläche; jede Zahl trägt
den Namen ihrer Hand, zwei Hände sind ein Nebeneinander, nie eine Summe.
Dass die zweite Hand auf einer Vorlagen-Fläche stehen darf, hat die
Leitplanke „genau eine Quelle/Hand" bewegt: seit dem Autor-Entscheid vom
2026-09-18 (Q3 a) heißt sie „genau eine Hand als Subjekt; eine zweite Hand
nur eingeklappt, beschriftet, nie verrechnet" (optimierungs-werkbank.md
§6). → proposals/admin-redesign.md §5.1 (Idee 2), §10.2

**Rollen-Token** *(`role`, `roleDash`)* — Farbe und Strichart der drei Rollen
(Tafel durchgezogen · Platte gestrichelt · Eigenhand gepunktet). Sie werden auf
PAPIER gelesen — sie färben die MARKE eines Chips, einer Listenzeile oder einer
Legende, nie deren laufenden Text (3 : 1 ist die Nicht-Text-Schwelle) —, nie
über Tinte, und
stehen darum am dunklen Ende des Perioden-Sets in drei getrennten
Helligkeitsstufen: Helligkeit ist der eine Kanal, den jede Farbfehlsicht behält.
**Keine Rolle trägt Viridian**, es ist Akzent, `success` und Fokusring zugleich;
ein aktiver Zustand darf es tragen. Ausgeliefert seit dem Token-PR der Phase 0,
Verbraucher erst ab Phase 3 (die → Rollen-Spalte). *Technisch:*
`app/src/styles/paper.ts`. → Rollen-Spalte; Strichart-Regel;
concepts/design-system.md §2

**Scope-Leiste** — die Zeile unter der Kopfleiste, die Vorlage UND Hand
benennt und das aktive Feld hervorhebt; sie schaltet nicht um. Die Antwort
auf den Scope-Bruch der alten Kopfleiste (Vorlagen-Chip und Vorlagen-Korb
standen auch auf der Hand-Seite). Beide Felder sind Links — die Vorlage
zurück zur Auswahl, die Hand auf die Eigenhand-Seite —, das Hand-Feld nennt
IMMER die Eigenhand samt Rollen-Zusatz „Eigenhand (meine Hand)" (Entscheid
P1-Q3 a), und der Korb-Zähler sitzt sichtbar im Vorlagen-Feld, weil er den
Korb DIESER Vorlage zählt. Der Vorlagen-Chip der Kopfleiste ist dafür
entfallen: er war derselbe Link zur selben Auswahl. *Technisch:*
`app/src/sections/admin/shell/ScopeBar.tsx` im `below`-Schlitz von
`components/HeaderBar`, die aktive Hand aus
`sections/admin/shell/handScope.ts` (→ Hand-Stil-Kopplung).
→ proposals/admin-redesign.md §3.1, §7.1; Hand-Stil-Kopplung

**Roving-Liste** — eine Übersicht, die als GANZES einen einzigen Tab-Stopp
hat: Tab führt hinein (auf die zuletzt besuchte Zeile, sonst die erste), die
Pfeile gehen darin weiter, Tab führt hinaus. ↑/↓ wechseln die Zeile, ←/→ die
Bedienelemente einer Zeile, `Home`/`End` springen an die Enden; kein Umlauf.
Eine **umbrechende** Kachelfläche (Paar-Zellen, Streifen-Galerie) bekommt nur
←/→ — ein Flex-Grid hat keine feste Spaltenzahl, und ein ↓ über sechs Kacheln
bei 1440 px und drei bei 1024 px wäre schlechter als keins. Der gemessene
Anlass (1440 × 900, geblätterte Seite): die Buchstaben-Übersicht kostete **77**
Anschläge bis zur Werkzeugleiste und kostet jetzt 19, die Paar-Matrix 142 statt
jetzt 44; ungeblättert wären es in der Buchstabenliste ~190. Eine umbrechende
Kachelfläche ist dabei eine `toolbar` mit Namen — ein Tab-Stopp ohne
zusammengesetzte Rolle ließe einen Screenreader im Lesemodus, der die Pfeile
gar nicht erst weiterreicht; die Arbeitslisten bleiben bewusst rollenlos, weil
eine Zeile ein GEGENSTAND mit mehreren Bedienelementen ist und damit ein
`grid`, kein flacher Satz. Der Fokus hängt am Zeilen-SCHLÜSSEL, nicht am Index —
fällt die Zeile durch einen Filter weg, übernimmt die an ihrer Stelle, und der
Fokus landet nie auf `<body>`. Kein Teil des → Kurztasten-Schalters: Roving ist
Struktur, keine Kurztaste. *Technisch:* `app/src/hooks/useRovingList.ts` über
`app/src/lib/roving.ts` (die reine Arithmetik). → Subjekt-Stepper;
concepts/design-system.md §9.5

**Subjekt-Stepper** — die ‹ ›-Knöpfe um den Gegenstand eines Detailkopfs, mit
derselben Bewegung auf **Alt + Umschalt + ← / →**. Er folgt der Reihenfolge der
ÜBERSICHT, aus der der Leser kam — Filter und Sortierung eingeschlossen
(Entscheid P1-Q12 a) —, weshalb der Kopf die Reihenfolge in einer sichtbaren
Zeile nennt („Reihenfolge: Schlechteste zuerst · gefiltert"); ohne
veröffentlichte Reihenfolge gilt die Registerfolge. Die Übersicht *veröffentlicht*
ihre Reihenfolge beim Verlassen, statt sie im Detail neu herzuleiten: die
Herleitung hinge an den Lesungen, für die sie schon bezahlt wurde (ein
Score-Read je Vorlage, eine CPU-Anfrage je Wortprobe). Nicht `Alt+←/→`, weil das
Zurück/Vorwärts des Browsers ist. *Technisch:*
`app/src/sections/admin/shell/SubjectStepper.tsx` + `subjectNav.ts`.
→ Kurztasten-Schalter; Roving-Liste; concepts/design-system.md §9.5

**Kurztasten-Schalter** — der Schalter „Kurztasten" am Ende der →
Scope-Leiste, der die eine Tastenbindung des Admins (→ Subjekt-Stepper)
abschaltet; Voreinstellung AN, Zustand als sichtbares Wort daneben und die
Kombination als Beschriftung. Er ist der einzige Zustand des Admins in
`localStorage` — er gehört dem LESER und nicht dem Gegenstand, darf also nie in
einem Link reisen (die Regel, auf der `listState.ts` steht) —, jeder Zugriff in
`try/catch`. Aus geschaltet ist NICHTS gebunden; die ‹ ›-Knöpfe arbeiten weiter,
und die → Roving-Listen bleiben, weil sie Struktur sind. Nicht wegen WCAG SC
2.1.4 (die gilt für Kurztasten aus Buchstaben, Ziffern, Satz- und
Sonderzeichen — eine Kombination mit Zusatztasten fällt nicht darunter),
sondern weil V24 es verlangt. *Technisch:*
`app/src/sections/admin/shell/shortcuts.ts`. → Subjekt-Stepper; Scope-Leiste

**Strichart-Regel** — Farbe ist nie der einzige Kanal: erkennbar wird eine Ebene
oder Rolle aus **Rollen-Etikett + Position + Strichart**, die Farbe kommt dazu.
Eine Strichart ist dabei Strichmuster UND Linienende (`StrokeStyle =
{ dash, cap }`): „gepunktet" ist ein Null-Strich unter rundem Ende, weil
`[2, 2]` unter dem SVG-Standard `butt` Quadrate zeichnet und damit eine zweite
Strichelung wäre — Verbraucher nehmen darum das ganze Token, nie nur das Muster.
Daraus folgen drei Pflichten: jede Ebene und jede Rolle hat genau eine Strichart
und die Legende (`LayerDot`) zeigt sie mit; eine FLÄCHE trägt statt der Strichart
ihre Deckkraft; und die deutschen Texte zu Ebenen und Rollen nennen keine Farben
— „erster Zug grün, letzter blau" ist genau der Satz, mit dem ein
farbfehlsichtiger Leser nichts anfangen kann, und er wird bei jeder
Palettenpflege wieder falsch (die Diagnose- und Wizard-Signalfarben sind ein
benannter Nachzug, dort ist die Farbe teils die Handlungsanweisung).
*Technisch:*
`app/src/styles/paper.ts` (`layerDash`, `roleDash`),
`sections/admin/shell/LayerDot.tsx`. → Ebenen-Token; Rollen-Token;
concepts/design-system.md §2

**Tintentreue** — die referenzfreie Ampel je Wortkasten: folgt ·
folgt teils · folgt nicht, plus ein grauer ungemessener Zustand mit Grund
im Text („kein Eintrag" · „übersprungen: unautoriert / aufgegeben /
keine Bogen-Geometrie / nicht gewählt / ohne Angabe" · „von Hand
gezeichnet" · „Maske geändert" · „Format 1 — unvollständig gemessen" ·
„unvollständig gemessen", in dieser Vorrangfolge). Ein → Skip-Eintrag
wird VOR jedem Sensor gelesen: er sagt, dass es keine Bahn gibt, also
wird auch keine beurteilt — sonst bekäme ein Kasten ohne Bahn die grüne
Stufe, sobald ein Folger seine Aufgabe-Gründe einmal in `meta`
mitschreibt. Grau macht dabei die fehlende MESSUNG, nie die Herkunft:
eine nachgefahrene Bahn, die das Werkzeug gemessen hat, trägt dieselbe
Ampel wie jede andere (V21). Der schlechteste Sensor entscheidet, bei Gleichstand
benennt eine feste Sensor-Ordnung den Kasten; gerechnet wird mit fünf
Sensoren (Autor-Entscheid 2026-09-18, Q9 b), von denen vier eine
vorregistrierte Grenze haben — `jumps`/`hairpins` werden gelesen und
gezeigt, aber mangels Anker nicht bewertet. Die Schwellen stehen als
datierte Konstanten JE HAND im Code (nie in der DB, nie ein Regler) und
tragen das Etikett „vorläufig", bis die EINE vorregistrierte Kalibrierung
je Hand gelaufen ist — 30 Kästen blind beurteilt, datiert eingefroren
(Q10 b; eigenhand-erfassung.md §7.3). Eine FASSUNG bekommt nie eine
Ampelfarbe, nur einen Zähler („3 von 4 Kästen folgen", Autor-Entscheid E
vom 2026-09-20), und ausgegeben wird nie eine Skalarzahl — Stufe,
benennender Sensor, Rohwerte. Sie liest keine Bench-Zahl und speist keine.
Über eine ganze Hand GEZÄHLT heißt sie **Tintentreue-Verteilung** (Stufe 1,
seit #661 in der Statistik-Ansicht der Eigenhand,
`app/src/sections/admin/eigenhand/tintentreueDistribution.ts`): je Stufe die
Zahl der Kästen, bei den schlechten Stufen nach benennendem Sensor, beim Grau
nach Grund, wahlweise je Fassung — gezählt, nie verrechnet, und nie über
Hände verglichen, weil die Schwellen je Hand gelten. Eine von Hand
gezeichnete Bahn zählt erst nach ihrer → Nachmessung in einer Stufe und ist
dort eigens genannt („davon 1 von Hand gezeichnet"); ungemessen steht sie
unter Grau.
*Technisch:* `core/eigenhand/tintentreue.py` (beim Lesen abgeleitet wie
→ Streifen-Befund), Sensoren aus `pfade[].meta.tintenpfad`; Zeilen unter
PFAD_FORMAT 1 bleiben grau, weil Exkursion und AIoU auf ihnen nie
gerechnet wurden. → Rohzahlen-Chip; Offen (Streifen-Kasten);
messjournal.md §14 „Tintentreue `sep20`";
proposals/admin-redesign.md §6.3

**Tintentreue-Kalibrierung** *(der Streifen-Modus)* — die EINE blinde Runde
je Hand, die die geborgten, „vorläufig“ etikettierten Schwellen der →
Tintentreue durch an dieser Hand gemessene ersetzt (Q10 b): 30 Wortkästen,
je genau EINE Stufe (folgt · folgt teils · folgt nicht) plus beliebig viele
Merkmale, die die Stufe nicht löschen, sondern den Sensor benennen, der sie
hätte sehen müssen. Die Abbildung ist nicht interpretativ: die Stufe, die
der Mensch setzt, IST die, gegen die die Ampel gehalten wird. Gezogen wird
nach der vorläufigen Stufe geschichtet — die Prävalenz der Runde sagt also
nichts über die Hand —, ausgewertet in vorregistrierter Reihenfolge, und
geschnitten nach einer Regel ohne freien Parameter: die grüne Grenze eines
Sensors ist das 90-%-Quantil seiner Lesungen über die als „folgt“
beurteilten Kästen, die gelbe dasselbe über „folgt“ und „folgt teils“ (bei
AIoU, wo größer besser ist, von unten; der Absetzer folgt einer eigenen
Ganzzahl-Regel), gerundet auf zwei Stellen in die strengere Richtung, weil
ein falsches Grün die einzige Fehlersorte ist, die Arbeit am falschen Ort
erzeugt. Die Seite trägt reservierte Pixel und bleibt lokal; die gemessenen
Schwellen schreibt ein eigener, datierter Commit des Autors, nie das
Werkzeug. Gebaut ist das Instrument (#649); die Runde ist ein
Autorenschritt und noch nicht gelaufen (`SCHWELLEN_JE_HAND` leer).
*Technisch:* `tools/eigenhand/tintentreue_calibration.py` (`build` ·
`analyse`, liest nur über die Admin-API; Schnitt `GREEN_QUANTILE`, Rundung
`ROUND_DIGITS`), Kategorien `tools/humanbench/page.py::STRIP_CATEGORIES`.
→ menschliche-bewertung.md §8b; messjournal.md §14
„Tintentreue-Kalibrierung `sep20`“

**Offen (Streifen-Kasten)** — ob ein Wortkasten eines Streifens noch
Nachfahr-Arbeit ist, serverseitig aus der → Tintentreue abgeleitet und
je Kasten mitgeliefert (`offen`). ERLEDIGT sind genau zwei Zustände: eine
Bahn, die die Sensoren „folgt" nennen, und eine vom Autor von Hand
gezeichnete, die noch niemand gemessen hat — die ist Wahrheit, und ihr
Grau ist die fehlende Messung, kein Mangel. Offen ist alles andere:
ein Kasten ohne Eintrag, JEDER → Skip-Eintrag (sein `grund` sagt, WOHIN
die Arbeit geht — „unautoriert" zur Tafel, „aufgegeben" zur
Nachfahr-Fläche —, nicht ob es welche gibt), beide schlechteren Stufen
und die grauen Zustände, die ein Neu-Folgen verlangen. Eine von Hand
gezeichnete Bahn, die das Werkzeug gemessen und für schlecht befunden
hat, bleibt absichtlich offen. NICHT zu verwechseln mit dem „offen" des
→ Nachfahr-Stands: das ist der dreiwertige Stand einer WORTPROBE der
Tafel und hängt an `authored`-Bahn vs. angeschnitten, nicht an einer
Ampel. *Technisch:* `_offen`, `api/routers/eigenhand.py`; Filter
`GET /eigenhand/pfade/{hand}?nur=offen`. → Tintentreue; Skip-Eintrag;
proposals/admin-redesign.md §6.4

**Nachfahr-Liste** — die → Arbeitsliste der Eigenhand, und die einzige, deren
Subjekt kein Vorlagen-Gegenstand ist: EINE ZEILE JE WORTKASTEN. Sie sagt je
Kasten, was die → Tintentreue findet, welcher Sensor die Stufe benennt, woher
die Bahn kommt, wie viele Absetzer die Schrift für das Wort vorsieht — und
welcher EINE Schritt als Nächstes dran ist. Genau dafür gibt es sie: die
Umleitungen (proposals/admin-redesign.md §6.4). „übersprungen: unautoriert"
ist keine Folger-Arbeit, sondern eine Ground-Truth-Lücke und springt zur
Tafel (`/admin/buchstaben?g=<key>`, die Schlüssel stehen im `detail` des
→ Skip-Eintrags) — und bekommt dort KEINEN Korb-Knopf, weil die Lücke nicht in
den Auftragskorb gehört (V9); „Maske geändert" verlangt erst `pfad --apply`, bei
einer von Hand gezeichneten Bahn `pfad --messen --apply`; ein Kasten
ohne `rect_px` („keine Bogen-Geometrie") bekommt einen Satz und gar keinen
Befehl, weil er „nie machbar" ist; und auf einem von Hand gezogenen Kasten
wird NIE zum Neu-Folgen eingeladen — das ist die eigene Linie des Autors, und
der Folger darf sie nicht ersetzen. Ordnung in Phase 2: **Schwere → Streifen**
(Q13, gestuft), wobei die Schwere eine Leiter ist und keine Zahl — rot ·
Folger fand nichts · grau · gelb · von Hand · grün, innerhalb einer Stufe die
Streifenfolge. „Folger fand nichts" ist genau der `gave_up`-→ Skip-Eintrag:
ein Kasten ohne Eintrag sagt nichts darüber, warum keiner da ist (`--box`
verengt einen LAUF, nicht den Befund), und steht deshalb auf „grau". Ohne eine
einzige Messung sagt die Fläche das (sonst wäre „Schwere zuerst"
stillschweigend die Streifenfolge).
Sie steht auf `?reiter=streifen` neben der Streifen-Galerie und wird mit
demselben `?ansicht=liste|galerie`-Umschalter gewählt wie jede Übersicht (V2 —
keine eigene Unterroute vor Phase 4); die Wortsuche gilt beiden Flächen, der
ZEICHEN-Filter nur der Galerie, weil eine Kasten-Zeile ihr Wort kennt, aber
nicht dessen Items. Ein roter Kasten geht als Korb-Eintrag `kind=word` +
`specimen_kind='strip'` + `specimen_id='S0041/F02#2'` in den Auftragskorb (V7)
— gezählt wird er auf dem KASTEN, nie auf der gleichnamigen Wortprobe der
Platte. *Technisch:* `app/src/sections/admin/eigenhand/stripBoxRows.ts` (das
Zeilenmodell), `NachfahrListe.tsx` + `NachfahrRow.tsx`, gespeist aus dem
meta-only Read `GET /eigenhand/pfade/{hand}`. → Arbeitsliste; Tintentreue;
Offen (Streifen-Kasten); Skip-Eintrag; proposals/admin-redesign.md §6.4, §7.2

**Streifen-Editor** — die Fläche, auf der der Autor einen Wortkasten mit dem
Stift NACHFÄHRT: aus einer → Nachfahr-Zeile geöffnet, Vollbild, alle Werkzeuge
über der Zeichenfläche. Ein ZWEITER, schlanker Editor neben dem Platten-Editor
(Autor-Entscheid G vom 2026-09-20) — keine Props-Naht durch den getesteten
Plattenfluss, aber dieselben Bausteine: EINE Zeichenfläche
(`shell/TraceCanvas`) und EIN Registrierungsmodul für beide, weil kopierte
Geometrie auseinanderläuft und die zwei Editoren dann uneins darüber sind, wo
ein Zug liegt. Drei Dinge unterscheiden ihn von der Platte und sind der Grund
für die eigene Fläche: die Unterlage ist ein **Blob** (die Streifen-Route ist
admin-gegatet und `private, no-store`, ein nacktes `<image href>` schickt
keinen Admin-Header); der Rahmen ist die gespeicherte → Registrierung der Bahn
MINUS dem Kastenrechteck, sodass eine gezeichnete, gespeicherte und wieder
gelesene Bahn auf denselben Pixeln landet; und **„Speichern & weiter"** geht
zum nächsten Kasten der Listen-Ordnung, ohne die Fläche zu verlassen — auf der
ETag-Marke, die der Schreibvorgang selbst zurückgibt, also ohne zweiten Read
innerhalb einer Fassung. Neben der Bahn steht das **Absetzer-Soll** mit
Warnung bei Abweichung (Prüfstein 7: sonst liefert Nachfahren still eine neue
Strichreihenfolge per Bild), und die → Buchstabengrenzen werden gezeigt und
sind mit dem Stift verschiebbar. Ein Kasten OHNE Bahn zeichnet auf der
gedruckten Lineatur des Bogens und sagt das („Saat", nie eine Messung); zwei
Dinge bietet die Fläche bewusst nicht an: einen → Skip-Eintrag (den weist der
Kasten-Schreibweg zusammen mit `authored` ab) und ein Neu-Folgen.
*Technisch:* `app/src/sections/admin/eigenhand/StripTraceEditor.tsx` mit
`stripTraceFrame.ts` (Rahmen-Rundreise), `letterSpans.ts` (Grenzen),
`LetterSpanLayer.tsx`, geschrieben über `PATCH …/pfade/{box}`.
→ Nachfahr-Liste; Buchstabengrenzen einer Bahn; Streifen-Pfad;
proposals/admin-redesign.md §6.4

**Trainingsmenge (nachgefahrene Bahnen)** — die von Hand
nachgefahrenen Streifen-Bahnen der Eigenhand (`verfahren: authored`) und
die von Hand korrigierten Buchstabengrenzen darauf, in ihrer ZWEITEN Rolle:
sie sind nicht nur Wahrheit, sondern das Material, an dem der Folger
(Tintenpfad) und der Span-Zuordner dauerhaft besser werden. Der Autor am
2026-09-18: „die hand nachgefahrenen linien dienen auch als trainingsmenge
um den folger nachhaltig immer besser zu machen". Trainingsdaten, kein
Mess-Satz: die dev-19-Kopfzahl liest sie nie, und gemessen wird auf ihr nur
mit einer vorregistrierten, eingefrorenen → Rückhaltemenge (Eigenhand).
*Technisch:* ausgeliefert als → Trainingssatz (Eigenhand). →
Buchstabengrenzen einer Bahn; proposals/tintenfolger.md
§2.5; proposals/eigenhand-erfassung.md §7.5, §12 (Prüfstein 2)

**Trainingssatz (Eigenhand)** — der lokale, gitignorte Baum, in dem die →
Trainingsmenge einer Hand als benutzbares Material liegt: je Kasten mit
Handarbeit ein Verzeichnis mit `bahn.json` (Einträge wortgleich wie auf der
API, dazu Adresse, Satz, geformte Slots), dem Wortausschnitt und seiner
Tintenmaske. Geschnitten wird mit denselben Einstiegen wie beim Folgen
(`core.extract`, `despeckle`) — Material, das anders aussieht als das, was
der Folger liest, wäre Material für etwas anderes. Der Statusfilter kommt
aus dem Archiv-Read (`GET /eigenhand/archive/{hand}`), weil die
Streifenliste gar keinen Status trägt: nur `angenommen` reist, eine
zurückgezogene Fassung verlässt den Baum beim nächsten Lauf wieder.
**Ausdrücklich keine Bench-Wurzel** (Prüfstein 2: ein Streifen hat keine
Referenzspur, eine Zahl gegen eine gezeichnete Bahn ist keine Bench-Zahl) —
daher die Wurzel außerhalb jedes `fixtures/`-Namens, ein Manifest, das
bewusst NICHT `manifest.json` heißt (danach suchen die Lab-Lader), und ein
Test, der beides pinnt. Kein Byte davon ist je committet; gesichert wird
nicht der Baum, sondern das, woraus er entsteht (Archiv + DB) — bis auf die
→ Ziehung, die in der → Streifenkartei wohnt. *Technisch:*
`tools/eigenhand/training_set.py`, Wurzel
`tools/eigenhand/training-sets/` (Umgebungsvariable
`EIGENHAND_TRAINING_SET`), Test `tests/test_eigenhand_training_set.py`. Der
Begriff bleibt deutsch, die Bezeichner sind englisch: „training set" und
„hold-out set" sind etabliert, und der Bezeichner-Freiraum der
[Sprachregelung](sprachregelung.md) §5 deckt nur Befund, Tintentreue und
Laufform.
→ Trainingsmenge; Rückhaltemenge (Eigenhand); reference/werkzeuge.md;
reference/datenablage.md §1

**Rückhaltemenge (Eigenhand)** *(mit ihrer Ziehung)* — die beiden Teile des
→ Trainingssatzes, die zurückgehalten werden, damit eine Zahl über die
Eigenhand etwas bedeutet: `holdout-follower` für die Messung einer
Folger-Verbesserung, `holdout-release` für die Freigabe-Prüfung einer
Hand; der Rest heißt `practice`. ZWEI und nicht eine ist ein Autor-Entscheid
vom 2026-09-20, der zugleich FM3 der Freigabe-Maschine beantwortet. Die
**Ziehung** ist ein eigener, einmaliger Akt mit einem Schlüssel: Einheit ist
der STREIFEN (jede Fassung ist eine Wiederholung derselben Wörter, die
Kästen einer Zeile sind ein Zug — innerhalb zu teilen legte nahezu gleiche
Schrift auf beide Seiten der Linie), die Zugehörigkeit ist eine reine
Funktion aus Schlüssel, Hand-ID und Streifen-ID, und gezogen wird über den
EINGEFRORENEN Plan: ohne Netz, ohne eine einzige Bahn, am besten vor der
ersten — eine Linie, die feststeht, ehe jemand weiß, welcher Streifen eine
schöne Bahn tragen wird. Ein zweites Ziehen wird verweigert (ohne Override),
ein später angehängter Streifen fällt dorthin, wo derselbe Schlüssel ihn
immer hingelegt hätte, und wird mit Beitrittsdatum nachgetragen; eine
gespeicherte Zugehörigkeit, die der Lauf nicht mehr reproduziert, bricht ab
— maßgeblich ist die Aufzeichnung, nicht die Regel. Diese Aufzeichnung
wohnt in der `kartei.json` (Entscheid A: sie ist das Einzige, was jeder
Schnappschuss voll kopiert) und ist das einzige Stück dieses Werkzeugs, das
nicht neu herstellbar ist. *Technisch:*
`tools/eigenhand/training_set.py` (`draw` · `set_for_strip` · `extend` ·
`holdout_of` · `archived_holdout`, Kartei-Schlüssel `holdout`). →
Rückhaltemenge;
Trainingssatz (Eigenhand); reference/messjournal.md §14 „Trainingssatz
`sep20`"; proposals/freigabe-maschine.md (FM3)

**Übergabekarte** — die zustandsgetriebene Karte im Admin für einen Schritt,
der lokal bleiben muss (`pull`, `ingest`, `apply`, `sync`, `pfad`,
`snapshot`, `redo`): Titel, Warum mit Doktrin-Grund, Befehl mit Parametern,
„Danach hier", Reihenfolge — sie verschwindet, sobald der Zustand da ist.
Sie zeigt nur, was der SERVER sieht; einen Schnappschuss oder ein lokal
eingelesenes Blatt kann sie nicht bestätigen. Repo-Schritte (`pool pin`)
sind keine Karte, sondern Korb-Notiz an die KI-Runde; am Rechner ist
`tools.eigenhand.report --faellig` der Zwilling der Karten — der EINE
Modus dieses Werkzeugs, der die API liest, weil eine fällige Liste die
Frage „was ist noch nicht oben angekommen" beantwortet und lokal immer
erledigt aussähe. Hochschieben ist der Zweck der Kette, eine Karte darf
also einen schreibenden Befehl weiterreichen — aber **nie einen, der
Vorhandenes ersetzt**: die Bahn-Karte kopiert den Trockenlauf, `--apply`
steht im Reihenfolge-Hinweis hinter dem Schnappschuss, und `universe
--push` (die eine Eigenhand-Schreibung, die einen vorhandenen Bau
überschreibt, §7.1) nennt den Schnappschuss ebenso (Q9, 2026-09-19).
*Technisch:* die Regeln stehen EINMAL und serverseitig in
`core/eigenhand/faellig.py` (Phase 1: `setup_pull` · `universe_push` ·
`bogen_pull` auf dem ÄLTESTEN offenen Bogen, die weiteren namentlich
daneben, damit ein liegengebliebener den frisch gedruckten nicht verdeckt ·
`sync_streifen`; die
zurückgestellten Regeln stehen mit Grund im Modul-Docstring) und reisen als
Feld `faellig` auf dem bestehenden Bestand-Abruf
(`EigenhandBestandOut.faellig`, keine neue Route). Die BEFEHLE kommen als
Code von dort, die deutsche Fassung liegt nach Regel-Id im Katalog
(`locales/de/admin.ts`, `eigenhand.uebergabe`); eine unbekannte Id ergibt
keine Karte, nie eine leere
(`app/src/sections/admin/eigenhand/uebergabe.ts`, Bauteil
`Uebergabekarte.tsx`, Block „Am Rechner weiter" in `BestandView`). Die
Karte „Bahn folgen" baut die Ansicht selbst, weil es vor der schlanken
Streifen-Leseschicht (Phase 2) keinen handweiten Read gibt, der sagt,
welche Fassung eine Bahn hat. → proposals/admin-redesign.md §5.1
(Idee 11), §9.2, §10.3

**Unteransicht (Eigenhand)** — eine der vier Flächen, die sich die eine Route
`/admin/eigenhand` teilen: *bestand* (wie weit ist die Hand gekommen),
*streifen* (die geschriebenen Fassungen), *statistik* (was die Tinte sagt)
und *drucken* (die nächsten Bögen). Der Name steht ausgeschrieben in der
Query (`?reiter=…`), nicht in einer Unterroute — die kommt erst, wenn die
Nachfahr-Liste eine eigene Fläche wird (Phase 4) —, und ein unbekannter Wert
landet auf *bestand*, nach derselben Regel, mit der `focus.ts` ein
unbekanntes Subjekt auf die Übersicht schickt. Der Parameter heißt `reiter`,
weil er im ganzen Admin „welcher Reiter dieser Seite" heißt (so auch bei den
Reitern der Wörter-Übersicht); `ansicht` gehört der Liste/Galerie-Umschaltung
der → Arbeitsliste (Autor-Entscheid Q1 c vom 2026-09-19), und ein `?ansicht=`
wird auf `/admin/eigenhand` deshalb nie als Unteransicht gelesen — auch dann
nicht, wenn sein Wert zufällig eine der vier Flächen buchstabiert. Der
Bestand wird EINMAL für alle vier gelesen; Hand und zuletzt gedruckte
Bogen-Ids hält die Schale, der Streifen-Filter (`item`/`wort`) liegt in der
URL, weil Erzeuger (Zeichen-Zelle auf *bestand*) und Verbraucher (*streifen*)
sich seit der Teilung keine Komponente mehr teilen. Nicht zu verwechseln mit
der Darstellungsart einer → Arbeitsliste (Liste/Galerie): das ist ein
Rendering derselben Fläche, die Unteransicht ein anderer Ort. Ein Korb-Eintrag,
der auf einen Wort-Ausschnitt zeigt, löst sich entsprechend zu
`?reiter=streifen&strip=&fassung=&box=` auf (V7, Phase 3).
*Technisch:* `EIGENHAND_ANSICHTEN`,
`readEigenhandFocus`, `eigenhandUrl` in
`app/src/sections/admin/shell/focus.ts`; Schale
`sections/admin/eigenhand/EigenhandView.tsx`, Flächen `BestandView` ·
`StripsPanel` · `StatistikView` · `DruckenView`. →
proposals/admin-redesign.md §7.1–§7.2, V2

**Varianten-Band (geplant)** — der Bereich von Template-Varianten, in dem
die Laufform EINER Hand lebt. Heute gibt es nur die eine Laufform-Variante
100 (`LAUFFORM_VARIANT`), und sie gehört faktisch der Platten-Hand.
Autor-Entscheid 2026-09-18 (Q19 a): das Band wird ein Datum der Hand
(`hands.laufform_variant`: Platte 100, Eigenhand 200), „Band ≥ 100 =
Laufform je Hand". Zwei Bedingungen hängen daran: die öffentliche Route
`/write/glyphs?variant=` lehnt fremde Bänder ab, sonst wäre die
Eigenhand-Laufform vor dem Rollenwechsel öffentlich lesbar; und das Band
wird so geschnitten, dass mehrere Stände der → Freigabe-Maschine Platz
haben. Der vorgeschlagene Schnitt (2026-09-19): `laufform_variant` ist die
Band-BASIS — ein Datum je HAND, das nächste freie Hundert ihrer Schrift
(eine Schrift mit zwei Platten-Händen trägt also 100 und 200, ihre
Eigenhand 300) —, das Band reicht von Basis bis Basis + 99, eine
Stand-Nummer ist Basis + laufender Index und wird nie wiederverwendet;
öffentlich ist nicht das Band, sondern genau der ausgelieferte Stand. Die Eigner-Regel des →
Apply-Guards wird damit zur **Band-Regel**: ein Apply schreibt nur in das
Band SEINER Hand. *Technisch:* nichts gebaut;
`core/database/models.py::LAUFFORM_VARIANT`, `api/routers/write.py`.
→ Laufform-Stand; proposals/freigabe-maschine.md §4.2, §4.3, §5.2;
proposals/admin-redesign.md §6.6, §15.3

**Vergleichsstreifen (geplant)** — die Fläche im Admin, auf der ein neuer →
Laufform-Stand fürs Auge neben dem ausgelieferten steht: die Referenztexte
(`lesen`, `das`, `denen`, der Entwicklungssatz) dreimal nebeneinander —
als Tinte des Streifens, im ausgelieferten Stand, im Kandidaten. Bilder mit
Etikett, bewusst keine Zahl: Lineale bleiben im Terminal. *Technisch:*
nichts gebaut; vorgesehen über die reservierte Hand-Vorschau mit `?stand=`.
→ proposals/freigabe-maschine.md §8

**Wachstumsschleife (Eigenhand) (geplant)** — die Hauptschleife des
geplanten Admins: Bögen → Bahnen → Nachfahren / Trainingsmenge → Ernte →
Statistik → Laufform → Vorschau. Sie folgt aus dem Leitsatz des Autors vom
2026-09-18: das Optimierungsziel ist die Eigenhand — beliebig viele
Beispiele, dauerhaft wachsend, „bis das system sie perfekt schreiben
kann" —, die Platte bleibt Maßstab und „so ok". Das Cockpit der Phase 4 und
die Arbeitslisten ordnen sich nach ihr. *Technisch:* nichts gebaut.
→ proposals/admin-redesign.md §4.5 (Leitsatz 2), §15.1

**Wortkasten (Admin-Redesign)** — der Name, den der Plan für die
Wortkiste in der Oberfläche vorschlägt („Kasten"): die Ortsangabe eines
Wortes auf dem Streifen. Umgesetzt seit der → Nachfahr-Liste (#643,
2026-09-20); in `eigenhand-erfassung.md` heißt das Feld meist weiter
Wortkiste. *Technisch:* `boxes[]` der
Streifen-Liste, `rect_px`. → Wort-Ausschnitt (Eigenhand);
proposals/admin-redesign.md §5.0

---

## §6 Extern — Forschung und Vergleichsmaße

Diese Begriffe stammen aus der Literatur, nicht aus dem Repo. Sie stehen
hier, weil sie in Recherche-Notizen und Issue-Diskussionen als
Vergleichsmaßstab auftauchen — und weil unsere Hausmaße (`gen_chamfer`,
`dconn`) eben *Hausmaße* sind.

**DTW** *(Dynamic Time Warping)* — Standardverfahren, um zwei
unterschiedlich lange Sequenzen (z. B. zwei Stiftbahnen) elastisch
aufeinander abzubilden und ihren Abstand zu messen. Klassiker der
Handschrift-Literatur, für Trajektorienvergleich aber schlecht kalibriert.

**LDTW** *(Length-independent DTW)* — längenunabhängige Variante davon,
eingeführt von PEN-Net (ACCV 2022). Präzise (Primärquelle verbatim
geprüft, `aug14`): **unconstrained DTW geteilt durch die Länge T des
gefundenen optimalen Warping-Pfads** (Eq. 1) — kein Band, kein fester
Schrittvorrat, und der Divisor ist datenabhängig (T ≤ M+N), keine
Konstante. Kleiner ist besser. Es existiert KEINE
Referenz-Implementierung (das PEN-Net-Repo enthält nur Trainingscode);
publizierte Werte hängen an [0,64)-Koordinatenboxen und
CASIA-Einzelzeichen und sind mit unseren Wort-Zahlen nicht
vergleichbar. Unsere Headline **`dtw_xh`** (§4) übernimmt genau diese
T-Normalisierung, resampelt aber beide Seiten arc-length-uniform und
misst in xh — deshalb der eigene Name.

**AIoU** *(Adaptive Intersection over Union)* — das zweite Maß aus
derselben Arbeit. Präzise (Primärquelle verbatim geprüft, `aug14`): die
Referenz ist NICHT eine Ground-Truth-Bahn, sondern die
**OTSU-binarisierte Tintenmaske des Bildes**; nur die VORHERSAGE wird
1 px gerastert und per 3×3-Dilatation iterativ verbreitert, bis die IoU
maximal ist — `AIoU = max_k IoU(G, dilate^k(P))`. „Adaptiv" heißt: an
die argmax-Dilatationsstufe, nicht an eine gemessene Breite; genau das
eliminiert den Einfluss der Strichbreite. Größer ist besser;
auflösungsabhängig (Raster immer mitnennen). Publizierte
Größenordnungen: 0,45–0,55 (PEN-Net, isolierte CASIA-Zeichen), ~0,75
(Diffusions-Rekonstruktion 2026, ebenfalls Zeichen-Ebene) — beide NIE
als Zielwerte für verbundene Wörter importieren. Der tracebench (§4)
implementiert die Spalte papertreu gegen die eingefrorene `ref_mask.png`
— was sie nebenbei auf alle Wörter ohne Nachfahrung ausdehnt; eine
Wordbench-Variante (komponierte Maske statt Bahn) bleibt ein eigenes,
anderes Maß.

**HTG** *(Handwritten Text Generation)* — der Literatur-Sammelbegriff für
Modelle, die Handschrift als **Bild** synthetisieren (Offline-Synthese):
GANs wie ScrabbleGAN, Transformer wie HWT/VATr, Diffusionsmodelle wie
DiffusionPen und One-DM. Gegenstück zur Online-Synthese nach Graves, die
Stiftbahnen statt Pixel erzeugt. Für uns relevant als möglicher
Parallelweg (Kurrent-Bilder generieren, dann die Bahn zurückgewinnen) —
Stand der Technik, Datenlage und Prüfsteine in
[`bildsynthese-und-stiftbahn.md`](../research/bildsynthese-und-stiftbahn.md).

**HWD** *(Handwriting Distance)* — perzeptuelle Distanz im Merkmalsraum
eines eigens auf Handschrift-*Stil* trainierten Netzes (BMVC 2023).
Eingeführt, weil **FID** (*Fréchet Inception Distance*, das übliche Maß
für generierte Bilder) für Handschrift schlecht taugt: falsches Backbone,
quadratischer Bildausschnitt, Stichprobengrößen-Bias.

**Sigma-Lognormal / Kinematic Theory** — Réjean Plamondons Modell, das
einen Handschriftzug als Überlagerung lognormaler
Geschwindigkeitsprofile beschreibt — also eine *physiologisch plausible*
Kurvenfamilie. Interessant für uns, weil es **keine Online-Trainingsdaten
braucht** und direkt auf die erzeugten Verbinder zielt: Es sagt nicht nur,
wie schnell, sondern auch **welche Kurvenform** ein Mensch zwischen zwei
Punkten zieht. Daniel Berios Kalligrafie-Synthese ist die ausgebaute
Variante davon.

**Zwei-Drittel-Gesetz** — die schwache, bereits benutzte Version davon:
die Schreibgeschwindigkeit sinkt mit der Krümmung (`v ∝ κ^(−1/3)`), dazu
**Isochronie** — die Dauer eines Zuges wächst deutlich langsamer als seine
Länge (im Repo `Dauer ∝ Länge^0,6`), ein langer Zug wird also einfach
schneller geschrieben. Steckt in
`app/src/lib/strokeTiming.ts` und macht die Schreib-Animation glaubwürdig.
→ animation-rendering.md §1

**G1- / G2-Stetigkeit** — geometrische Stetigkeitsgrade an einer Nahtstelle
zweier Kurven: **G0** = gleicher Punkt, **G1** = zusätzlich gleiche
Tangentenrichtung, **G2** = zusätzlich gleiche Krümmung. Unser
Übergangs-Generator trifft Punkt und Tangente, also **G1**; nichts erzwingt
Krümmungsstetigkeit über die Fuge. Saubere Schreibschrift lebt aber genau
davon — ohne ein Krümmungskriterium bleibt jede Fuge lokal richtig und
global sichtbar. Als benannte offene Naht notiert.

**Trajektorien-Recovery** *(handwriting trajectory recovery)* — das
Forschungsfeld „aus einem Bild die Stiftbahn zurückgewinnen“, in dem der
Kettenfit fachlich zu Hause ist. Verwandt und ausdrücklich **nicht**
gewählt: blindes Skelett-Tracing (löst das Kreuzungsproblem nicht) und
neuronale Bildsynthese (liefert Raster, keine Bahn — also keinen Duktus,
keine Strichfolge, keine Animation, keine Belegbarkeit).

**MDN** *(Mixture Density Network)* — Ausgabeschicht, die statt eines
Punktes eine Mischverteilung vorhersagt (mehrere Gauß-Komponenten samt
Gewichten). Graves 2013 setzt sie auf ein LSTM, um je Zeitschritt die
Verteilung des nächsten Stift-Offsets zu modellieren — die Grundlage der
generativen Handschrift-Synthese. *Technisch:* Parameter μ/σ/ρ/π plus
Stift-ab-Wahrscheinlichkeit; Kontext in
[`graves-handschrift-synthese.md`](../research/graves-handschrift-synthese.md)
und [`kurrent-writer-and-recognizer.md`](../research/kurrent-writer-and-recognizer.md) §1.

**Priming / Biasing** — die zwei Steuerhebel des Graves-Writers:
*Priming* konditioniert den LSTM-Zustand mit echten Trajektorien eines
Zielautors, bevor der neue Text generiert wird (Stil-Imitation);
*Biasing* skaliert zur Laufzeit die Varianz der MDN-Verteilung
(Lesbarkeit ↔ Natürlichkeit). *Technisch:* Mechanik, Grenzen (Style
Collapse, OOV-Alignment) und moderne Nachfolger in
[`graves-handschrift-synthese.md`](../research/graves-handschrift-synthese.md).

**HTR · CER** — *Handwritten Text Recognition* und *Character Error Rate*
(Anteil falscher Zeichen). Der geplante Lesepfad: Transkribus als
Default (CER 5–7 %), das self-hosted Modell `dh-unibe/trocr-kurrent` als
Fallback (CER 2,65 %). → htr-integration.md

**L-BFGS-B** — der benutzte Optimierer: ein quasi-Newton-Verfahren mit
begrenztem Speicher und **Box-Schranken** (daher das B — genau die
Schranken, die die Platzierungsblöcke des Fits brauchen). Steht hier, weil
Abbruchmeldungen dieses Optimierers (`STOP: TOTAL NO. OF ITERATIONS
REACHED LIMIT`) in Befundtexten wörtlich zitiert werden.

---

## §7 Öffentliche Seiten — die Produktnamen

Die Namen, unter denen Besucher die Werkzeuge kennen. Sie stehen hier, weil
sie im Repo bislang nur *benutzt* wurden: „Schreibtafel“, „Lesetafel“ und
„Grundtafel“ meinen drei verschiedene Dinge, und „Tafel · Chart“ (§2) ist
noch einmal ein viertes — die Lehrbuch-Tafel als Datenquelle, nicht die
Seite. Ein Blick hierher spart das Auseinandersortieren (Website-Audit
2026-09-02). Die Texte selbst liegen in `app/src/locales/de/`, eine Datei je
Namensraum; die Seiten sind die Routen aus `app/src/routes/paths.ts`.

**Schriftkunde** *(`/schriftkunde`)* — die belegte Übersichtsseite über
Kurrent, Sütterlin und Offenbacher: Grundbegriffe, die drei
Ausgangsschriften mit ihren Kennwerten, Federn, Tinte und Papier,
Buchstaben-Besonderheiten, Chronologie, Quellen. Jede Angabe stützt sich
auf `docs/schriftkunde/*.md` — das Faktenblatt ist die einzige Quelle für
historische Aussagen auf der Website, nicht das Gedächtnis des Schreibenden.
`locales/de/schriftkunde.ts`, Abschnitts-Anker in
`sections/schriftkunde/sections.ts`.

**Lese-Quiz** *(`/quiz`)* — das Abfragespiel: eine geschriebene Form
(einzelner Buchstabe oder ganzes Wort), vier Antworten, nach einem Fehlgriff
beide Formen nebeneinander. Erklärt wird ein Fehlgriff nur bei den
dokumentierten Verwechslerpaaren (→ Lesefalle §1, `sections/quiz/
lesefallen.ts`) — „no explanation is better than an invented one“. Welche
Auswahlzeilen die Seite überhaupt zeigt, entscheidet `offersChoice`
(`sections/quiz/quizOptions.ts`): eine Zeile mit nur einer verfügbaren
Option ist eine Tatsache, keine Wahl, und erscheint darum weder in der SPA
noch auf der vorgerenderten Crawler-Seite.

**Schreibtafel** *(`/tafel`)* — die Alphabet-Seite: die drei Grundtafeln
nebeneinander zum Vergleichen und Nachschlagen; die Sütterlin schreibt sich
dort Zug um Zug selbst, jeder Buchstabe mit seiner Strichfolge.
`sections/tafel/TafelView.tsx`.

**Grundtafel** — die gemeinfreie Original-Lehrtafel *einer Quelle*
(Loth 1866, Sütterlin 1922, Koch 1928), so wie sie gedruckt wurde — das
Bild, nicht die Nachschrift. Drei davon zeigt die Schreibtafel.
`sections/tafel/useGrundtafeln.ts`; die Quelle dahinter ist die Vorlage
(§2).

**Lesetafel** — das A4-PDF der Schreibtafel: dieselben Formen zum
Ausdrucken und Danebenlegen beim Entziffern. `lib/lesetafel.ts`.

**Lesart prüfen** *(`/lesen/vergleichen`)* — die Hilfe für das eine Wort,
das sich nicht entziffern lässt: Man tippt seine Vermutung ein, die Feder
schreibt sie, daneben stehen die Wörter, die sich von ihr nur in
Verwechslerpaaren unterscheiden (→ Lesart §1, `GET /lesarten`).

**Federprobe** *(`/federprobe`)* — die Schreibfläche für beliebigen Text:
eingetippt, live in Sütterlin geschrieben, mit den generierten Übergängen.
Die öffentliche Kostprobe der Komposition (§2). `sections/scribe/`.

**Tintenboden** — die Untergrenze, unter der eine geschriebene Zeile nicht
mehr klein gesetzt, sondern umgebrochen wird: **14 px x-Höhe**, also 14 px
je Template-Einheit (Grundlinie = 0, Mittelband = 1). Der Wert ist der
Typo-Boden des Design-Systems (§9: „Caption ≥ 14 px“) — geschriebene Formen
bekommen mindestens, was gesetzte Schrift bekommt, und brauchen eher mehr:
Was ein Sütterlin-u vom n trennt, sitzt *innerhalb* des Mittelbands und ist
ein Bruchteil davon, während eine gedruckte Letter sich als Ganzes
unterscheidet. Gemessen: Der Website-Audit 2026-09-02 fand einen
29-Zeichen-Satz auf 360 px bei **7,1 px** je Einheit (22,5 px Tinte für den
ganzen Satz) und nannte ihn unlesbar. Fällt eine Zeile unter den Boden,
bricht `WrittenWord` den Text an Leerzeichen um (→ Umbruch der Federprobe).
Der Boden ist eine Zusage über das ERGEBNIS, nicht über die Schätzung: Der
Umbruch wird aus dem Durchschnittsvorschub des ganzen Textes geplant, und
eine Zeile, die aus dem Komponisten dichter zurückkommt als dieser Schnitt
(sie hat die breiten Buchstaben eingesammelt), wird mit ihrer GEMESSENEN
Breite neu geplant — so bleibt keine umbrechbare Zeile unter dem Boden.
`app/src/lib/lineWrap.ts` `MIN_XHEIGHT_PX`.

**Umbruch der Federprobe** — der Autor-Entscheid vom 2026-09-04 für lange
Texte auf schmalen Geräten: Der Text wird an **Wortgrenzen** in mehrere
Zeilen gebrochen, und **jede Zeile ist eine eigene Komposition** — ein
eigener `GET /write/word`, ein eigener durchgehender Federzug von ihrem
Anstrich bis zu ihrem Auslauf. „Zug um Zug“ gilt damit je ZEILE, nicht je
Text; der Zeilenanfang bekommt seinen richtigen Anstrich, weil
`core/shaping.py` die Wortposition ohnehin je Slot vergibt. Alle Zeilen
teilen sich **eine** x-Höhe (die der breitesten), wie eine Hand über einen
Absatz hinweg; die Schrift läuft links bündig, und die Feder hält am
Zeilenbruch einen längeren Takt als beim Absetzen (`LINE_BREAK_PAUSE_MS`).
Verworfen wurden dabei: Maßstab-Boden mit horizontal scrollender Fläche und
eine viewportgekoppelte Zeichenobergrenze mit Hinweis. Ehrlich benannte
Grenze: Ein einzelnes Wort, das breiter ist als der Rahmen, wird **nicht**
getrennt — es bleibt eine Zeile unter dem Tintenboden und zieht (als
breiteste Zeile) den ganzen Block mit hinunter. **Nicht zu verwechseln mit
der Unantastbaren Lineatur** des Übungsblatts: Dort ist ein Umbruch
verworfen, weil die Vorschrift exakt zwischen ihre Linien gehört; die
Federprobe schreibt auf eine freie Fläche ohne vorgedruckte Zeilen.
`app/src/lib/lineWrap.ts` `planLines` → `components/WrittenWord`.

**Schriftgrößen-Leiter** — die drei Stufen, in denen die Federprobe schreibt
(Autor-Entscheid 2026-09-04, **klein · mittel · groß**, Vorgabe `mittel`): ein
Umschalter, kein Zoom. Eine Stufe ist eine **Ziel-x-Höhe in px je
Template-Einheit** — der Text wird bei dieser Größe GESCHRIEBEN, nicht ein
fertiges Bild vergrößert, also plant `planLines` den Umbruch für sie und eine
größere Stufe bringt mehr Zeilen. Verankert ist die Leiter am → Tintenboden:
**14 · √2 ≈ 20 · 28 (= 2 × 14) · 40**, √2-Schritte über der Größe, bei der eine
geschriebene Zeile gerade noch lesbar ist; `klein` trifft dabei genau das, was
eine volle Desktop-Zeile vorher schrieb (gemessen 20,8 px je Einheit auf
1440 px). Der Boden gewinnt, wo der Rahmen die Stufe nicht trägt: Weil ein Wort
nie getrennt wird, kappt der Planer das Ziel auf die x-Höhe, bei der das
breiteste Wort noch passt — auf 360 px fallen darum alle drei Stufen auf ~14 px
zusammen. Die Wahl bleibt je Leser erhalten (`localStorage`) und reist als
`?size=` im Teilen-Link, wobei die **URL den Speicher schlägt**, damit ein
geteilter Link das Bild des Absenders zeigt. Gilt nur der Federprobe; ohne das
Prop `targetXHeightPx` bemisst wie bisher `height` die Größe.
`app/src/sections/scribe/size.ts`, design-system.md §7.1.

**Postkarte (Federprobe)** — die Größe der Federprobe-Eingabe seit dem
2026-09-04: **480 Zeichen**, gedacht als acht geschriebene Zeilen zu sechzig —
dieselbe Zeilenlänge, die das Übungsblatt druckt (`MAX_LINE_LEN`). Der Zähler
`n/480` zählt getippte Zeilenumbrüche mit, denn sie sind im Feld auch Zeichen.
Ein getippter Umbruch ist immer ein Umbruch: `planParagraphs` teilt ZUERST an
den Umbrüchen und bricht dann jeden Absatz um; eine Leerzeile ist EIN
Absatzabstand (mehrere fallen darauf zusammen, führende und abschließende
entfallen). **Nie geht ein `\n` an die API** — jede Zeile ist eine eigene
`/write/word`-Anfrage, und `core.shaping.shape_text` liest ein `\n` als
gewöhnliches Leerzeichen, schriebe den Umbruch also als Lücke mitten in die
Zeile. Die 60 ist zugleich die harte Obergrenze des Planers
(`MAX_CHARS_PER_LINE`), damit keine Anfrage der 160-Zeichen-Grenze der Route
nahekommt. `app/src/sections/scribe/ScribeView.tsx`, `lib/lineWrap.ts`.

**Übungsblatt** *(`/schreiben/uebungsblatt`)* — das erzeugte PDF mit der
Lineatur der gewählten Ausgangsschrift, wahlweise mit Schräglinien,
Federwinkelmarke und dem eigenen Text als Vorschrift (§1) in den Zeilen.
`sections/worksheet/`.

**Unantastbare Lineatur** — die Doktrin des Übungsblatts für eine
Vorschrift-Zeile, die breiter gerät als die Zeile fasst (Autor-Entscheid
2026-09-02): Sie wird **weder verkleinert noch an einer Wortgrenze
umgebrochen** — beides nähme der Vorschrift genau das, wofür sie da ist,
nämlich exakt zwischen ihren Linien zu stehen. Stattdessen bleibt die Zeile
ungeschrieben, ihr Platz auf dem Blatt bleibt reserviert, sie bekommt ihre
Zeilenmarke, und die Seite sagt es unter dem Textfeld mit Zeilennummer und
Zeichenzahl. Der Gegenentwurf („lieber schief als gar nicht“) ist damit
verworfen. `lib/uebungstext.ts` `placeText`.

**Zeilenmarke** — die rot gestrichelte Bande über dem Mittelband einer Zeile,
die für eine nicht geschriebene Vorschrift-Zeile freigehalten wird, mit deren
Zeilennummer am Seitenrand. Sie erscheint **nur in der Vorschau**: Ein
gedrucktes Übungsblatt trägt keine Warnbänder, es lässt die Zeile einfach
leer. Damit verschwindet nichts still, ohne den Druck zu verunstalten.
`lib/uebungstext.ts` `RowMark` → `sections/worksheet/PreviewSvg.tsx`.

**Zeichenbreiten-Mittel** (`AVG_ADVANCE_UNITS`) — wie breit ein Zeichen im
Mittel läuft, in Template-Einheiten (x-Höhe = 1). Gemessen 2026-09-02 am
Komponisten über `abcdefghijklmnopqrstuvwxyz`: 1,55. Darauf ruht die einzige
Zahl, die das Übungsblatt über die Zeilenlänge verspricht — „bei 6 mm
Mittellänge etwa 18 Zeichen“ statt der früheren pauschalen 60 (das war bloß
die Obergrenze des Eingabefeldes). Es beantwortet „wie viel passt ungefähr“,
nie „diese Zeile passt“: Das Urteil über eine konkrete Zeile fällt an ihrer
eigenen Komposition. `lib/uebungstext.ts` `maxCharsPerLine`.

**Statistik-Seite** *(„Die Seite in Zahlen“, `/statistik`)* — die
öffentliche, bewusst leise Seite über die Website selbst: drei Kacheln über
die letzten 28 Tage, Besuche (engagierte Besuche, §2) · Maschinenleser
(Maschinenlese-Zeile, §2) · Geteilte Links (Vorschau-Abrufe). Verlinkt nur
im Footer und aus dem Zählungs-Satz des Impressums, `noindex`, in keiner
Sitemap; `/stats` leitet per 301 dorthin. Jede Kachel holt ihre Route
selbst und verfällt für sich (**Verfallsregel**: lädt → reservierte Höhe;
Abruf scheitert oder fremde Form → „nicht verfügbar“; leer → Böden und ein
Satz). `app/src/sections/statistik/`. → proposals/statistik-seite.md §7

**Tagesstreifen** *(day strip)* — das Bild einer Statistik-Kachel: ein
Balken je Tag des Fensters, EIN Farbton, ein Tag ohne Zahl als
durchgezogener Boden, ein nicht gezählter Tag als gepunkteter Boden
(Strichart statt Farbe). Ein `role="img"` mit genau einem Namen (Zeitraum,
stärkster Tag, Zahl ungezählter Tage); die Zahlen je Tag stehen sichtbar in
der Aufklapp-Tabelle „Tageswerte“, nie im Tooltip — der Gegenentwurf zu
anyplots `DayStrip` mit fokussierbaren Balken. `sections/statistik/strip.ts`.
→ proposals/statistik-seite.md §7, design-system.md §6

**„Zug um Zug“** — das Leitmotiv der öffentlichen Texte und zugleich eine
inhaltliche Zusage: Was die Seite zeigt, ist die **Bewegung der Feder** in
ihrer Strichfolge, nicht eine Schriftart mit fertigen Buchstabenbildern.
Wo der Satz steht, muss dahinter eine echte Komposition aus dem Duktus (§1)
stehen — `WrittenGlyph`/`WrittenWord`, nicht der Fallback-Font. In der Prosa
heißt die schreibende Instanz „die Feder“; „Synthese“ bzw.
„Synthese-Engine“ bleibt den Stellen vorbehalten, die das Gezeigte
*kennzeichnen* (Bildunterschriften, Herkunftshinweise).

---

## Querverweise

- [`architektur.md`](../concepts/architektur.md) — §2 Analysis-by-Synthesis,
  §3 Schema, §4 Übergänge, §5 Schwellzug vs. Tinte
- [`allgemein.md`](../schriftkunde/allgemein.md) — die belegten
  paläografischen Grundbegriffe (§1 hier ist deren Kurzfassung)
- [`qualitaetsmetrik.md`](qualitaetsmetrik.md) — alle Metriken im Detail
  samt Baseline-Historie
- [`menschliche-bewertung.md`](menschliche-bewertung.md) — der blinde
  Bewertungsdurchgang: Fehler-Taxonomie, Instrumentregeln, Vorregistrierung
- [`uebergaenge-befund.md`](../proposals/uebergaenge-befund.md) §5/§5c —
  das Übergangs- und Kettenfit-Vokabular in seinem Messkontext
- [`handmodell-stufenplan.md`](../proposals/handmodell-stufenplan.md) —
  Laufform, Aggregat, Prüfstein, H0–H5
- [`optimierungs-werkbank.md`](../proposals/optimierungs-werkbank.md) —
  Werkbank, Auftragskorb, Stufen-Doktrin
- [`sprachregelung.md`](sprachregelung.md) — warum die Docs deutsch und
  die Bezeichner englisch sind, und wann ein deutscher Fachbegriff doch
  der Bezeichner sein darf (§5)
