# UX-Durchlauf: vier Aufgaben auf den öffentlichen Seiten (1. Januar 2027)

> **Status (2027-01-01): Befund-Journal.** Durchlauf ohne echte Besucher auf
> main `7c7c01b`; gebaut ist davon nichts. Er findet Defekte (§2). Was
> Menschen wirklich aufhält, bleibt Vermutung (§3), bis der Leitfaden (§6)
> gelaufen ist. Wird nicht fortgeschrieben, nur durch eine neue Runde
> abgelöst.

**Ergebnis.** Wort schreiben, Übungsblatt und Quiz sind auf Desktop, Tablet
und Handy zu schaffen. Das Wort aus einem echten Kurrent-Brief gelingt nur
halb: Die Seite gibt vier von fünf verschiedenen Buchstaben her, das r
verriet erst der Satz. Dabei fielen 17 wiederholbare Defekte auf. Empfohlen
ist genau ein nächster Schritt: den Fehler beim Start des Quiz beheben (D1,
§5).

**So gelaufen.** Lokale Seite mit den Live-Daten, nur lesend; Browser und
Fenstergrößen nach `/verify-frontend`. Zwei voneinander unabhängige
Durchläufe, danach eine Gegenprüfung, die jeden Befund widerlegen sollte.
Nichts wurde gespeichert oder abgeschickt. In keinem Lauf gab es einen
Konsolenfehler, eine fehlgeschlagene Anfrage oder seitliches Scrollen. Die
Screenshots liegen in den Projektdateien (`ux-durchlauf-2027-01-01/`), nicht
im Repo.

## 1 Die vier Aufgaben

| Aufgabe | Geschafft | Schritte | Umwege | Fehler (§2) | Screenshot |
|---|---|---|---|---|---|
| 1 Eigenes Wort schreiben lassen (`/federprobe`) | ja, auf allen drei Geräten | 4–5 | Das vorbelegte „lesen“ muss erst weg, sonst entsteht „lesenSchulze“. Das geschriebene Wort liegt unter dem ersten Bildschirm | D2, D10, D15, D16 | `1-federprobe-*` |
| 2 Unbekanntes Wort entziffern (`/tafel`, `/lesen/vergleichen`) | Kurrent „feiern“ halb, Sütterlin „Schmaus“ ja | 13–14 | Zweimal zwischen Tafel und „Lesart prüfen“ hin und her; beide verlinken einander nicht. Am Handy ist die Kurrent-Tafel erst nach einem Tipp lesbar, den nichts ankündigt | D5, D6, D8, D16 | `2-tafel-*`, `2-lesart-*` |
| 3 Übungsblatt als PDF (`/schreiben/uebungsblatt`) | ja; bei Kurrent und Offenbacher steht der Name aber in Sütterlin | 4–5 | 1,4 bis 1,9 Bildschirme bis zum Knopf, auf Desktop und Tablet ist die Vorschau dann nicht mehr zu sehen | D2, D3, D9, D10, D13, D14, D17 | `3-uebungsblatt-*` |
| 4 Quiz beenden (`/quiz`) | ja, als beendet zählt die Auswertung | 3 bis zur ersten Frage, je Antwort einer (falsche zwei), dann „beenden“ | Das Quiz endet nie von selbst. Auf dem Tablet liegt „beenden“ hinter der Kopfzeile | D1, D4, D7, D11, D12 | `4-quiz-*` |

Das Kurrent-Wort stammt aus einem gemeinfreien Brief
(`data/sources/suetterlin-leitfaden-1926`, Abb. 30), die Gegenprobe aus einer
Schülerschrift in Sütterlin (`data/sources/suetterlin-1922`, Abb. 22).

## 2 Reproduzierbare Defekte

Jeder Eintrag trat in mindestens zwei frischen Seitenaufrufen auf. D1 und D4
sind zusätzlich auf der Live-Seite nachgestellt.

**Verdeckt die Aufgabe oder liefert ein falsches Ergebnis**

| | Was passiert | Ursache |
|---|---|---|
| D1 | „Quiz starten“ lässt die Seite gescrollt stehen. In Fenstern unter etwa 820 px Höhe liegen Punktestand und „beenden“ hinter der Kopfzeile (1366×768, 1280×720, 1024×768), bei 390×664 und 1366×650 auch der gefragte Buchstabe. 1440×900 und 390×844 zeigen den Fehler nicht | `RootBoundary.tsx` scrollt nur beim Seitenwechsel nach oben, die erste Frage liegt aber unter demselben Pfad |
| D2 | Zeichen außerhalb des Alphabets verschwinden ohne Hinweis: Aus „René Keller“ wird „Ren Keller“, auch im PDF. Ebenso ë, ó, Ł, &, @. Bei Ziffern und Bindestrich erscheint der Hinweis | `core/compose.py` meldet nur fehlende Zeichen, die einen Glyphen-Schlüssel haben |
| D3 | Wer beim Kurrent- oder Offenbacher-Blatt ein Maß ändert, verliert den Hinweis „Vorschrift in Sütterlin“. Auf dem PDF steht dann „Kurrent“ unter Sütterlin-Buchstaben | `WorksheetView.tsx` vergisst die Voreinstellung, behält aber ihren Namen |
| D4 | Ein Tipp auf einen Buchstaben der Quiz-Auswertung führt zur Tafel. Auf Desktop und Tablet rutscht er dort nach ein bis zwei Sekunden weg, und man sieht die Offenbacher Tafel. Am Handy verschwindet nur die Überschrift | `TafelView.tsx` hört auf nachzuführen, bevor die Glyphen da sind |
| D5 | „Lesart prüfen“ nennt eine Lesart „wohl eindeutig“, obwohl es sie nur nicht nachschlagen konnte: „Schmaus.“ mit Punkt, „ſeinen“ mit langem ſ, zwei Wörter | `core/lesarten` normalisiert die Eingabe nicht |
| D6 | Tafel, Ansicht „Geschrieben“: Die Punkte von Ä, Ö und Ü sind abgeschnitten, Ü sieht aus wie U | feste Zeilenhöhe in `WrittenSheet.tsx` |

**Stört, ohne die Aufgabe zu verhindern**

| | Was passiert |
|---|---|
| D7 | Zurück von der Tafel ist die Auswertung weg, man kann nur einem Fehler je Quiz nachgehen |
| D8 | Handy, „Lesart prüfen“: Ein Tipp auf einen Vorschlag springt nach oben, das neu geschriebene Wort liegt dann unter dem Bildschirmrand |
| D9 | Offenbacher Blatt: Der Name ragt 1,8 mm über die Oberlinie und stößt an die Marke „18°“ |
| D10 | Der Bindestrich fehlt. Vor Großbuchstaben, die nach links ausholen (A, C, F, G, K, O, Q, Ä, Ö), fehlt auch die angekündigte Lücke: „SchulzeGävernitz“, „KarlAugust“ |
| D11 | Quiz: Auch bei der Ziffer 0 fragt die Seite „Welcher Buchstabe ist das?“, und auf der Antworttaste sieht sie aus wie o. Rund jede 20. Frage hat eine 0, selten stehen beide nebeneinander. Ziffern im Quiz sind gewollt, die Verwechslung nicht |
| D12 | Auswertung: Jeder einzelne Fehlgriff steht unter „Häufig verwechselt, diese Formen ähneln sich“, auch V und Z |
| D13 | Ein Wechsel der Schrift überschreibt den eigenen „Titel / Name“ |
| D14 | Ein leeres Zahlenfeld sperrt den Download. Ist schon ein Text eingegeben, steht am Textfeld ein falscher Grund; der richtige steht auf Desktop und Tablet weit weg über der Vorschau |
| D15 | Der Hinweis auf fehlende Zeichen bleibt stehen, wenn das Feld schon leer ist |
| D16 | Der Fuß des langen ſ ist in geschriebenen Wörtern gerade abgeschnitten |
| D17 | Eine zu breite Zeile (schon „Maximilian Wimmer“) fehlt im PDF ganz. Das Weglassen ist entschieden (Glossar, „Unantastbare Lineatur“), aber die Meldung sagt nur „zu breit“ oder gar „gekürzt“ |

Kein Defekt, sondern so entschieden: Die Tafel öffnet mit dem Original-Scan,
die Schriftgröße greift am Handy bei langen Wörtern nicht, „beenden“ ist ein
leiser Knopf, „Königsberg“ bekommt ohne Fugen-Marker ein langes ſ.

## 3 Vermutungen

Die Beobachtungen stammen aus dem Durchlauf. Dass sie jemanden aufhalten, ist
nicht belegt.

**H1: Eingabe und Ergebnis sind nicht zusammen zu sehen.** Auf dem Desktop
sieht man nach dem Tippen 41 px leeres Blatt, während die Feder darunter
schreibt. Am Handy beginnt schon das Eingabefeld der Federprobe erst nach 1,2
Bildschirmen. Beim Übungsblatt passen Vorschau und PDF-Knopf auf Desktop und
Tablet nicht zusammen ins Fenster. *Dagegen:* Auf dem Übungsblatt scrollen
Besucher im Schnitt bis 96 % der Seite, kommen an der Vorschau also vorbei.

**H2: Gesucht wird Kurrent, geschrieben wird Sütterlin.** Federprobe,
„Lesart prüfen“, Quiz und der Name auf dem Übungsblatt können nur Sütterlin.
Für den Kurrent-Brief half vor allem die Tafel. „Lesart prüfen“ kennt für das
r keinen Verwechsler und führt von „feinen“ nie zu „feiern“; der Hinweis auf
ältere Briefe steht am Seitenende. *Dagegen:* Die Seiten sagen an mehreren
Stellen offen, dass es bisher nur Sütterlin gibt.

**H3: Niemand merkt, dass das Quiz erst mit „beenden“ endet.** Die
Startseite des Quiz verspricht „am Ende“ eine Auswertung, nennt aber keine
Länge, und „Richtig 6/10“ liest sich wie Frage 6 von 10. *Dagegen:* Besucher
bleiben im Schnitt 391 Sekunden, es kann ihnen auch einfach gefallen.

## 4 Was die Seitenaufrufe sagen

Plausible, 2026-12-03 bis 2026-12-30: 241 Besucher, 257 Besuche, 678 Aufrufe.

| Seite | Besucher | Aufrufe | Absprung | Zeit | Scrolltiefe |
|---|---|---|---|---|---|
| `/schreiben/uebungsblatt` | 119 | 170 | 74 % | 121 s | 96 % |
| `/federprobe` | 42 | 56 | 58 % | 92 s | 99 % |
| `/tafel` | 37 | 47 | 79 % | 62 s | 96 % |
| `/quiz` | 24 | 33 | 44 % | 391 s | 95 % |
| `/lesen/vergleichen` | 6 | 7 | 0 % | 38 s | 89 % |

**Beantwortet:** Das Übungsblatt ist der Haupteingang. 99 Besucher kommen
direkt dort an, davon 34 am Handy; rund drei von vier dieser Besuche enden,
ohne dass eine zweite Seite geöffnet wird. „Lesart prüfen“ findet kaum
jemand. Vom 2026-12-20 bis 2026-12-30 waren 25 von 35 Besuchern des
Übungsblatts mindestens zehn Sekunden da und haben Maus, Finger oder Tastatur
benutzt. Scrollen zählt dabei mit; ob jemand etwas eingestellt hat, sagt die
Zahl nicht (`stayed_10s`, erst seit 2026-12-20 ganze Tage).

**Nicht beantwortet:** ob ein eigenes Wort geschrieben, ein Wort entziffert,
ein PDF geladen oder ein Quiz ausgewertet wurde, und wo jemand aufgab.

**Offen bleibt eine wichtige Frage:** Gehen die 119 Besucher des
Übungsblatts mit einem PDF weg oder ohne? Der Leitfaden zeigt nur, ob es
gelingt, nicht, wie viele es von sich aus tun. Ein Ereignis dafür wird hier
nicht vorgeschlagen, Fachaktionen sind verworfen (`statistik-seite.md` §11,
E3).

## 5 Empfehlung

**D1 in einem kleinen PR beheben:** beim Start des Quiz nach oben scrollen,
dazu ein Test.

Der Fehler ist belegt, auch auf der Live-Seite. Er trifft jeden, der das Quiz
in einem niedrigen Fenster startet, also übliche Laptops und Tablets; am
Handy ist er nur im Fenster 390×664 nachgestellt, nicht auf einem echten
Gerät. Er verdeckt den Ausgang und teils die Frage selbst, und die Reparatur
braucht keine Gestaltungsentscheidung. Vor den fünf Tests sollte er weg sein,
sonst messen sie in Aufgabe 4 nur ihn.

Das Quiz hatte nur 24 Besucher, das Übungsblatt 119. Trotzdem steht D1 vor D2
und D3: D3 trifft nur, wer Kurrent oder Offenbacher wählt, einen Text eingibt
und danach ein Maß ändert. D2 wiegt im Einzelfall schwerer, trifft aber
vermutlich wenige Namen und berührt den Vertrag der Schreib-API. Umbauten
nach H1 bis H3 lohnen erst, wenn Menschen sie bestätigen.

## 6 Leitfaden: fünf kurze Tests mit Menschen

**Wer.** Fünf Leute, die die Seite nicht kennen; mindestens zwei mit einem
alten Brief oder Interesse an Familiengeschichte, mindestens zwei am eigenen
Handy, die übrigen am Laptop. Einzeln, etwa 30 Minuten, auf
<https://kurrentschrift.ink>. Vorher beide Wortkarten ausdrucken
(`karte-a.png`, `karte-b.png`, bei den Screenshots).

**Vorher sagen.** „Ich teste die Seite, nicht dich. Sprich laut aus, was du
suchst und was du erwartest. Ich helfe erst, wenn du aufgibst.“

**Aufgaben.** Jede beginnt auf der Startseite, höchstens fünf Minuten.
Wortlaut vorlesen, keine Seite und keinen Knopf nennen.

| | Vorlesen | Geschafft, wenn | Besonders hinsehen |
|---|---|---|---|
| 1 | „Du willst sehen, wie dein Heimatort in alter deutscher Schrift aussieht. Finde es heraus.“ | das geschriebene Wort gesehen wurde | Sieht die Person die Feder schreiben, oder wartet sie? (H1) |
| 2 | Karte A zeigen, auf das dritte Wort deuten: „Was heißt dieses Wort? Die Seite darf helfen.“ | das Wort genannt ist, mit Begründung | Welche Hilfe zuerst? Fällt auf, dass die Seite Sütterlin schreibt? (H2) |
| 3 | „Du möchtest ‚Anna Keller‘ auf Papier in Kurrent nachschreiben. Besorg dir von der Seite etwas zum Ausdrucken.“ | das PDF mit dem Namen offen ist | Der Name steht darin in Sütterlin, Kurrent kann die Seite noch nicht. Nicht verraten, nur notieren, ob es auffällt (H2). Sucht sie die Vorschau? (H1) |
| 4 | „Prüfe, wie gut du einzelne alte Buchstaben schon lesen kannst. Hör auf, wenn du dein Ergebnis kennst.“ | die Auswertung zu sehen ist | Wartet sie auf ein Ende? Wie findet sie hinaus? (H3) |

Karte A ist die Zeile „mit ihr **feiern** wollten, zu Grabe“ in Kurrent. Wer
nach fünf Minuten nichts hat, bekommt für drei Minuten Karte B („Schmaus“ in
Sütterlin) mit derselben Frage.

**Notieren.** Je Aufgabe: geschafft, mit Hilfe oder nicht; Minuten; die
erste Stelle, an der die Person stockt; ein wörtlicher Satz. Am Ende zwei
Fragen: „Was hat dir gefehlt?“ und „Wofür würdest du wiederkommen?“

**Datenschutz.** Keine Aufnahme, keine Namen, nur P1 bis P5 und das Gerät.
Eigene Familiennamen nicht eintippen lassen: Der Text steht in der Adresse
des Abrufs und kann damit 30 Tage im Server-Protokoll stehen.

**Auswerten.** Stocken drei von fünf an derselben Stelle, oder alle am Handy,
ist es eine Hürde. Bei zweien bleibt es eine Vermutung. Zeigt es höchstens
einer, wird sie gestrichen.

## 7 Skizze: Feedback-Feld (nicht gebaut)

**Form.** Am Fuß der fünf Werkzeugseiten (§4) eine Zeile „Hat etwas nicht
geklappt?“, dahinter ein Textfeld mit 500 Zeichen und „Senden“. Mitgeschickt
wird nur der Name der Seite, kein eingetipptes Wort und keine Mail-Adresse.
Eine Antwort bekommt deshalb niemand.

| Variante | Aufwand | Datenschutz |
|---|---|---|
| Mail-Link statt Feld | ein kleiner PR nur in `app/`, die Adresse steht schon im Impressum | keine neue Speicherung auf der Seite; dafür kommt die Mail-Adresse der Person mit |
| Eigenes Feld | etwa zwei PRs: Tabelle mit Migration, öffentliche POST-Route, Grenzen für Länge und Anzahl, Schutz gegen Spam, Admin-Ansicht, Löschlauf, Datenschutztext samt Prerender | siehe unten |
| Fremdes Formular | klein | ein weiterer Auftragsverarbeiter, Widerspruch zum Versprechen „Dein Browser spricht nur mit uns“ |

**Folgen des eigenen Felds.** Es wäre die erste öffentliche Route, die Text
von Besuchern speichert; heute nimmt die API ohne Anmeldung nur an
`/csp-report` etwas per POST entgegen. Freitext enthält früher oder später
Namen, auch von Dritten aus Familienbriefen. Nötig sind deshalb ein Zweck,
eine Löschfrist (etwa 90 Tage), ein Hinweis am Feld („bitte keine Namen“),
ein Satz in der Datenschutzerklärung und ein Weg für Auskunft und Löschung.
Der ist ohne Kennung schwer zu bieten, weil niemand zeigen kann, welcher
Eintrag von ihm stammt. Die IP-Adresse gehört nicht in die Tabelle, steht
aber 30 Tage im Server-Protokoll.
