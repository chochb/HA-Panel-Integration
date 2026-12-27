# Bildschirmschoner

Wenn niemand das Display berührt, zeigt es stattdessen eine Uhr, Fotos, bewegtes Wetter oder eine Dashboard-Seite.

![Bildschirmzustände](../images/wiki/screen-states.svg)

## Einrichten

1. In der Seitenleiste **HA Panel** öffnen, Display wählen, Bereich **Bildschirm**, und den **Bildschirmschoner** einschalten.
2. **Zeit bis Schoner** einstellen (Sekunden ohne Berührung).
3. Den Inhalt wählen: **Uhr**, **Fotos** oder **Dashboard-Seite**.
4. Bei *Fotos*: die Quelle wählen (*Wetter*, *Theme*, *Eigene*, *Bildentitäten*) und wie oft die Fotos wechseln.

> [!TIP]
> Im Schoner: nach links/rechts wischen für nächstes/vorheriges Foto, nach oben zum Schließen, nach unten zum Ausschalten, doppelt tippen für Pause.

## Typische Fälle

| Wenn … | dann … |
|---|---|
| du das Wetter draußen als Bild willst | *Fotos* › Quelle **Wetter**, **Bewegtes Wetter** an |
| du anstehende Termine und To-dos im Schoner sehen willst | Karte *Bildschirmschoner* › **Termine & To-dos**: Kalender, To-do-Listen, Anzeigezeit |
| du eine eigene Wetterstation hast | Karte *Bildschirmschoner* › Wetter › **Wetterstation**: Temperatur, Luftfeuchte, Regensensor |
| du Natur- oder Stadtfotos magst | Quelle **Theme** (kostenloser Pixabay-Schlüssel) |
| du eigene Fotos in HA, Immich oder Google Fotos hast | Quelle **Eigene** › Medienordner |
| du im Ruhezustand Kameras sehen willst | Quelle **Bildentitäten** (bis 8, wechselnd oder Raster) |
| die Fotos zur Tageszeit passen sollen | Fotowechsel **Bei Tageszeitwechsel** (eigene Fotos: Ordner wie `Sonnenuntergang`, `Nacht`) |
| eine Automation den Schoner zeigen soll | `switch.<display>_screensaver` an (gehalten, kein Auto-Aus; siehe [Bildschirmsteuerung](Screen.md)) |
| Text auf einem hellen Foto schwer lesbar ist | die Hinterlegung hinter Uhr und Infos passt sich selbst an (*Fotos › Lesbarkeit*) |

<!-- help:screensaver -->
<a id="screensaver"></a>

## Bildschirmschoner

![Bildschirmschoner](../images/wiki/help/timeline.de.svg)

Der Schoner ersetzt nach der Wartezeit das Dashboard. Inhalt: Uhr mit Infos, Fotos mit Uhr oder eine eigene Dashboard-Seite. Eine Berührung führt zurück zum Dashboard.

Wann er kommt und wann der Bildschirm danach ausgeht, steht unter Bildschirm › Zeitablauf. Info-Entitäten zeigen z. B. den nächsten Termin, offene Aufgaben oder Sensorwerte; Mediaplayer erscheinen nur, während etwas spielt. Mit ↑/↓ neben einer Entität legst du die Reihenfolge fest, in der sie erscheinen.

**Anlass-Animationen** (ab App 3.4.7, Integration 3.2.8): ab und zu eine kurze, lustige Animation über Uhr oder Fotos – Schneemann im Winter, Feuerwerk an Silvester, Osterhase, Kürbisse und Fledermäuse zu Halloween, Weihnachtsmann im Advent und an Weihnachten, Konfetti an Karneval, Torte und Konfetti am Geburtstag mit „Alles Gute zum Geburtstag, Anna!“. Geburtstage kommen aus den gewählten Kalendern: Termine mit „Geburtstag“ oder „Birthday“ im Titel. Vorrang: Geburtstag, dann Feiertag, dann Jahreszeit. *Abstand* legt die Minuten zwischen zwei Animationen fest; nachts ruhen sie (außer dem Silvester-Feuerwerk) und in den Modi *Nicht stören* und *Schlafen*. *Animation testen* spielt sofort eine, solange der Schoner läuft. Die Animationen stammen von LottieFiles (Lottie Simple License) und kommen über die Integration, nicht aus der App. *Auch über dem Dashboard* spielt sie ab und zu auch über der Dashboard-Seite, wenn der Schoner aus ist (eigener Abstand, Standard 60 Minuten): nur Figuren in der Ecke oder quer über den Bildschirm, kein Vollbild, Tippen geht an das Dashboard durch. Läuft im Schoner eine Wetteranimation, entfallen die Vollbild-Effekte ebenfalls.

<!-- /help:screensaver -->

<!-- help:photos -->
<a id="photos"></a>

## Fotos

![Fotos](../images/wiki/help/phases.de.svg)

![Fotos](../images/wiki/help/glass.de.svg)

Fotos kommen aus einer Quelle: freie Wetterfotos (HA Panel oder Pixabay), eigene Ordner aus den Medien von HA oder Bild- und Kamera-Entitäten.

Bewegtes Wetter (Quelle Wetter) baut das Bild in vier Ebenen: hinten das Foto, davor das Wetter in der Tiefe, dann eine klare Glasscheibe mit Tropfen, Schlieren oder Staub, ganz vorn Uhr und Infos. Das Foto wird passend zum Wetter getönt. Vorschau: Fotos › Vorschau › Fotos ansehen; *Am Display ansehen* lässt das Display es dort mit dem gewählten Wetter zeichnen.

Bildwechsel nach Zeit, bei Tageszeit- und bei Wetterwechsel, beliebig kombinierbar. Die Tageszeit folgt dem Sonnenstand in 6 Stufen. Eigene Fotos ordnest du per Unterordner oder Dateiname zu: morgendaemmerung, sonnenaufgang (oder morgen), tag, sonnenuntergang (oder abend), abenddaemmerung, nacht. Fehlt eine Stufe, kommt die nächstgröbere, dann Fotos ohne solches Wort.

**Ambient** (ab App 3.4.6, Integration 3.2.6): ruhige Video-Loops im Stil eines TV-Bildschirmschoners – Wolken, Meer, Wald, Berge, Luftaufnahmen, Wasserfälle, Sternenhimmel, Weltall – und/oder Standbilder zu denselben Themen (*Inhalt*: gemischt, Videos, Standbilder). Mit *Dem Wetter folgen* kommen zuerst Szenen zur aktuellen Wetterlage und Tageszeit. Braucht einen kostenlosen Pixabay-API-Schlüssel; HA lädt die Dateien einmal, speichert bis zu 1,5 GB und liefert sie selbst aus, das Display puffert sie zusätzlich. *Videoqualität* Automatisch = 720p auf schwachen Displays (Shelly X2, NSPanel, Android 8), sonst 1080p; *Nur Standbilder* spielt keine Videos. Bewegtes Wetter läuft auch über Videos, ohne Lichtbrechung.

<!-- /help:photos -->

<details>
<summary>Inhalte</summary>

| Modus | Zeigt |
|---|---|
| Uhr | Digital- oder Analoguhr mit Datum, Wetter und Info-Entitäten (Kalender, To-dos, Sensorwerte, läuft gerade); wie die Uhrkarte: Datum in der Uhr, alle Zifferblatt-Stile, *Hintergrund* = Scheibe hinter dem Zifferblatt |
| Fotos | Fotos mit Uhr aus **einer Quelle** |
| Dashboard-Seite | eine Ansicht des zugewiesenen Dashboards |

**Erstes Tippen schaltet** (nur Dashboard-Seite, ab Werk aus): Die Seite bleibt sichtbar, nur gedimmt. Ein Tippen auf eine Karte schaltet deshalb sofort und beendet dabei den Schoner. Aus: Das erste Tippen beendet nur den Schoner. Ein dunkler Bildschirm wird immer nur geweckt. Braucht App 3.4.6 oder neuer.

**Wetter an der Scheibe** (nur Dashboard-Seite, ab Werk aus): Das bewegte Glas-Wetter des Foto-Schoners (Tropfen, Schnee, Nebel, Hagel, Blitze, Sonne, Sterne) liegt über der gedimmten Seite und richtet sich nach der Wetter-Entität des Schoners und der Tageszeit. Tippen geht weiter an die Seite. Kostet auf schwachen Displays etwas Leistung. Braucht App 3.4.6 oder neuer.

Tippen auf das Wetter oder den Medienblock öffnet den passenden Mehr-Infos-Dialog. Live-Aktivitäten und Badges können
im Schoner erscheinen ([Mitteilungen](Notifications.md)).

**Wiedergabe läuft** (Wiedergabe › Darstellung): Solange ein gewählter Player spielt, zeigt der Schoner ein großes Cover,

*Position Live-Badges*: oberer Rand (Standard), unterer Rand oder unter Uhr und Wetter; Uhr, Wetter und Cover weichen aus. *Radio, Playlist, Album* (unter *Inhalt*, nur mit „Wiedergabe läuft“) zeigt Sender, Playlist oder Album am Cover – als Badge (Symbol + Name) oder Mini-Cover (Bild des Senders oder der Playlist, nur wenn es ein anderes ist als das Titel-Cover; Alben immer als Badge, ab App 3.4.5), an einer von sechs Positionen, innen oder mittig auf dem Rand. Tippen öffnet „Medien durchsuchen“ genau dort: Radiosender, die laufende Playlist mit ihren Titeln oder das Album. Music Assistant gibt die Herkunft eines Titels nicht an HA weiter; mit der HOMEii Flow Engine liest HA Panel sie aus der Warteschlange, ohne sie öffnet Tippen die Liste aller Playlists (ab App 3.4.5).

**Einbrennschutz** (*Anordnung*): verschiebt den Schonerinhalt jede Minute um wenige Pixel gegen Einbrennen bei OLED. Standard aus, weil Uhr und Wetter auf LCD-Displays sonst nur springen (ab App 3.4.5).
Titel, Künstler, Fortschritt und Tasten zurück/Wiedergabe/weiter; Uhr und Wetter
stehen oben. *Hintergrund*: *Cover-Farbe* (ruhiger Verlauf aus dem Cover) oder *Schoner-Foto* (Foto und Wetteranimation hinter Glas, *Glas abdunkeln* 0–90 %). *Cover-Verlauf* (bei *Schoner-Foto*) legt zusätzlich den Farbverlauf aus dem Cover über das Foto, 0–100 % (0 = aus). Tippen auf Cover oder Titel/Künstler/Album öffnet den Player wie *Tippen auf Wiedergabe*, Tippen daneben beendet den Schoner; ein neues Cover und der Verlauf blenden weich über. *Nur bei Apps*: „Wiedergabe läuft“ nur, wenn auf dem Player eine der gewählten Apps läuft (z. B. Apple TV: Musik, Spotify; Auswahl aus den Apps/Quellen des Players). *Ohne Cover: Schoner-Foto* zeigt bei *Cover-Farbe* Foto und Wetter hinter Glas, wenn die Wiedergabe kein Cover hat. *Position Uhr* und *Position Wetter*: je oben oder unten, links, Mitte oder rechts (gleiche Position = untereinander); auf Deutsch mit 24 h steht „Uhr“ hinter der Zeit. Auf Wunsch startet er von selbst, wenn die Wiedergabe beginnt (Display an und 10 s unberührt);
ab Werk aus. Bei mehreren Playern legt *Auslösen durch* fest, welche die Ansicht zeigen (die übrigen bleiben klein im Schoner). Inhalt (Titel, Künstler, Album, App) und *Cover anzeigen* gelten auch hier. *Datum* aus blendet jedes Datum aus, auch in der Uhr.

**Uhren** (Uhr › Inhalt › Art): Digital, Analog, Klappuhr, Wanduhr, Wortuhr (deutsches oder englisches Raster, Minuten als Punkte in den Ecken), M3-Uhr, Clock-Weather (Wettersymbol und Zustand neben der Uhrzeit, braucht eine Wetter-Entität), groß fett mit Farbverlauf aus dem Foto, minimal gestapelt. Unter Darstellung: Schrift (System, Leicht, Serifen, Monospace, Schmal, Gerundet) und Farbe (automatisch oder fest).

</details>

<details>
<summary>Lokale Wetterstation</summary>

Neben der Wetter-Entität kannst du je Display Sensoren deiner eigenen Wetterstation wählen: Karte *Bildschirmschoner* › Wetter › **Wetterstation**.

| Sensor | Wirkung |
|---|---|
| Temperatur | wird statt der Temperatur des Wetterdienstes angezeigt |
| Luftfeuchte | steht neben der Temperatur (nur mit Sensor) |
| Regen | gleicht den Zustand ab: meldet trocken, der Dienst aber Regen → Wolken statt Regen (Gewitter bleibt Gewitter, Schneeregen wird Schnee); meldet Regen, der Dienst aber trocken → Regen. Gilt für Foto, bewegtes Wetter und Symbol |

Zustand, Vorhersage und Wetterfotos kommen weiter von der Wetter-Entität. Ein Regensensor kann ein binärer Sensor sein (an = Regen) oder ein Sensor mit Regenrate, z. B. mm/h (über 0 = Regen); eine Tagessumme passt nicht. Solange ein Sensor nicht verfügbar ist, gilt der Wert der Wetter-Entität. Braucht App 3.3.5 oder neuer.

</details>

<details>
<summary>Termine & To-dos</summary>

Karte *Bildschirmschoner* › **Termine & To-dos** zeigt Termine aus Kalendern und offene Einträge aus To-do-Listen direkt im Schoner, je mit Symbol, Titel und Zeit. Je Display bis zu 8 Kalender und 8 To-do-Listen. Position und Größe wie bei den anderen Inhalten (*Anordnung*).

**Wann ein Eintrag erscheint** (*Anzeigezeit*):

| Einstellung | Wirkung |
|---|---|
| Vorher anzeigen | der Eintrag erscheint so lange vor Beginn (Termin) bzw. Fälligkeit (To-do), z. B. 1 Tag; Standard 1 Std. |
| Nachher anzeigen | er bleibt so lange nach dem Ende; Standard aus |
| Anzeigen bis | *Ende*: bis zum Ende des Termins plus *Nachher anzeigen*; *Beginn*: ab Beginn nur noch *Nachher anzeigen* |
| Überfällige behalten | überfällige To-dos bleiben (markiert) sichtbar, bis sie erledigt sind; Standard an |
| To-dos ohne Datum | Standard aus; dann nur mit `[anzeige immer]` |

**Je Eintrag** überschreibt eine Zeile in der Beschreibung des Termins oder To-dos die Zeiten: `[anzeige -1d +2h]` (1 Tag vorher, 2 Stunden danach), `[anzeige immer]`. Englisch geht auch: `[show -2d]`, `[show always]`. Einheiten: `d`/`t`, `h`/`std`, `m`/`min` (auch `HH:MM`). Ein To-do nur mit Datum gilt den ganzen Tag.

**Je Kalender / Liste** (ab 3.2.4, App ab 3.4.4): Jeder Kalender und jede To-do-Liste übernimmt die Werte aus *Anzeigezeit*, kann aber eigene setzen: *Vorher anzeigen* (auch **Alle anstehenden**), *Nachher anzeigen*, bei Kalendern *Anzeigen bis* und *Tage voraus*, bei To-do-Listen *Überfällige behalten* und *To-dos ohne Datum*. Beispiel: Liste „Routinen“ mit *Alle anstehenden*, die übrigen Quellen 1 Std. vorher. *Alle anstehenden* gibt es auch als allgemeinen Wert; Termine reichen dabei so weit wie *Tage voraus*. Die Zeile `[anzeige …]` eines Eintrags geht weiterhin vor.

*Darstellung*: *Höchstens* 1–10 Einträge (überfällige zuerst, dann nach Zeit), *Tage voraus* = wie weit Termine geladen werden. Ohne sichtbaren Eintrag verschwindet der Block. Der Schoner zeichnet nur neu, wenn ein Eintrag erscheint oder verschwindet (und um Mitternacht), nicht jede Minute. Braucht App 3.4.3 oder neuer.

*Aussehen* (App ab 3.4.4): **Liste nach Tagen** (Standard; Tagesüberschrift, Uhrzeit links, Kalenderfarbe als Strich), **Kacheln** (je Eintrag eine Glaskachel mit Farbkante, Zeit groß, Ort darunter) oder **Zeitleiste** (Linie mit Punkten in Kalenderfarbe und Markierung *jetzt*).

*Beim Antippen*: **Details** (Standard) öffnet ein Pop-up mit Zeit, Kalender, Ort und Beschreibung, bei To-dos mit **Erledigt** zum Abhaken. **Karte** öffnet die Kalender- bzw. To-do-Listen-Karte als Pop-up. **Nichts** beendet nur den Schoner. Pop-ups schließen sich wie alle Pop-ups über dem Schoner nach der eingestellten Zeit (Standard 60 s).

</details>

<details>
<summary>Fotoquellen und Tageszeit</summary>

Die Karte **Fotos** beginnt mit der Quelle; nur deren Optionen werden gezeigt.

| Quelle | Zeigt | Optionen |
|---|---|---|
| Wetter | Fotos passend zum aktuellen Wetter (braucht eine Wetter-Entität, Karte *Bildschirmschoner* › Wetter) | Fotoquelle HA-Panel oder Pixabay (+ Motiv), **Bewegtes Wetter** (siehe unten) |
| Theme | Pixabay-Fotos zu einem oder mehreren Themen, unabhängig vom Wetter: Natur, Landschaft, Berge, Meer, Wald, Blumen, Stadt, Himmel | Themen (Mehrfachauswahl); braucht einen kostenlosen Pixabay-API-Schlüssel |
| Eigene | HA-Medienordner (auch Immich oder Google Fotos über HA); Bild-URL unter *Weitere Quellen* | Ordner |
| Bildentitäten | bis zu 8 `image.`- / `camera.`-Entitäten | wechselnd oder Raster, Aktualisierungsintervall (neues Kamerabild), füllen oder ganz zeigen |

Die Wetterbilder folgen der **Tageszeit** nach Sonnenstand (Morgendämmerung, Tag, Abenddämmerung, Nacht): Fotos für
Dämmerung und Nacht, Tagesfotos in der Dämmerung eingefärbt. HA-Panel-Fotos sind CC0 / gemeinfrei und kommen aus dem
[App-Repository](https://github.com/chochb/HA-Panel/tree/main/weather)
([Bildnachweise](https://github.com/chochb/HA-Panel/blob/main/weather/CREDITS.md)). Pixabay-Fotos sucht und liefert
Home Assistant (der Schlüssel verlässt HA nie); **Passt nicht** blendet das aktuelle Pixabay-Foto dauerhaft aus. **Jahreszeit und Region** (Standard an) hält Pixabay-Fotos passend zur aktuellen Jahreszeit und zur Klimazone des HA-Standorts: kein Schnee im Sommer, keine Palmen in Mitteleuropa; auf der Südhalbkugel sind die Jahreszeiten gespiegelt.

**Tageszeit in 6 Stufen** nach Sonnenstand: Nacht (unter −6°), Morgendämmerung (−6…0°, steigend), Sonnenaufgang
(0…8°), Tag, Sonnenuntergang (8…0°, sinkend), Abenddämmerung (0…−6°).

**Eigene Fotos nach Tageszeit:** mit dem Auslöser *Bei Tageszeitwechsel* zeigt der Schoner nur Fotos, deren Unterordner
oder Dateiname ein Tageszeitwort enthält, z. B. ein Medienordner `Schoner` mit Unterordnern `Morgendämmerung`,
`Sonnenaufgang`, `Tag`, `Sonnenuntergang`, `Abenddämmerung`, `Nacht` (englisch *Dawn, Sunrise, Day, Sunset, Dusk,
Night*; *Morgen* zählt als Sonnenaufgang, *Abend* als Sonnenuntergang; andere Panelsprachen auch), oder Dateinamen wie
`see_sonnenuntergang.jpg`. Hat eine Stufe keine Fotos, gilt die gröbere Stufe (Morgen/Abend), dann Fotos ohne solches
Wort, dann Tagesfotos. Gelesen wird nur eine Unterordner-Ebene unter einem hinzugefügten Ordner. **Tageszeit testen**
(Wetter, Theme, Eigene) zeigt 2 Minuten lang die Bilder einer gewählten Tageszeit, während der Schoner läuft.

</details>

<details>
<summary>Wetter hinter Glas (Animationen)</summary>

Mit Quelle *Wetter* und **Bewegtes Wetter** an baut der Schoner das Bild in vier Ebenen, inspiriert von Apple Wetter:

1. **Foto** – je Wetter eingefärbt (Regen dunkler und entsättigt, Nacht blauer).
2. **Wetter in der Tiefe** – Regen, Schnee, Hagel, Blitze, Nebel, Wind, Sonne und Sterne zwischen Foto und Glas.
3. **Klare Glasscheibe** – Tropfen, Kristalle, Beschlag oder Staub, die *auf* dem Glas sitzen und das Foto brechen.
4. **Uhr und Infos** vorne.

| Wetter | Was sich bewegt | |
|---|---|---|
| **Sonnig** | Sonnenstrahlen, Blendenfleck, Staub im Licht | ![Sonnig: Schoner-Animation](https://raw.githubusercontent.com/chochb/HA-Panel-Integration/main/docs/images/weather/sunny.webp) |
| **Teilweise bewölkt** | weichere Strahlen, ziehende Wolkenschatten, Staub | ![Teilweise bewölkt: Schoner-Animation](https://raw.githubusercontent.com/chochb/HA-Panel-Integration/main/docs/images/weather/partlycloudy.webp) |
| **Bewölkt** | ziehende Wolkenschatten, gedämpftes Foto | ![Bewölkt: Schoner-Animation](https://raw.githubusercontent.com/chochb/HA-Panel-Integration/main/docs/images/weather/cloudy.webp) |
| **Regnerisch** | feine Schlieren in drei Tiefen; Tropfen auf dem Glas rutschen, verschmelzen und brechen das Foto | ![Regnerisch: Schoner-Animation](https://raw.githubusercontent.com/chochb/HA-Panel-Integration/main/docs/images/weather/rainy.webp) |
| **Starkregen** | dichterer Regen mit Schleiern, mehr und größere Tropfen | ![Starkregen: Schoner-Animation](https://raw.githubusercontent.com/chochb/HA-Panel-Integration/main/docs/images/weather/pouring.webp) |
| **Gewitter** | verzweigter Blitz, der die Szene erhellt, Regen | ![Gewitter: Schoner-Animation](https://raw.githubusercontent.com/chochb/HA-Panel-Integration/main/docs/images/weather/lightning-rainy.webp) |
| **Schnee** | Flocken in drei Tiefen, Kristalle schmelzen auf dem Glas, Frost in den Ecken | ![Schnee: Schoner-Animation](https://raw.githubusercontent.com/chochb/HA-Panel-Integration/main/docs/images/weather/snowy.webp) |
| **Hagel** | Hagelkörner prallen vom Glas ab | ![Hagel: Schoner-Animation](https://raw.githubusercontent.com/chochb/HA-Panel-Integration/main/docs/images/weather/hail.webp) |
| **Nebel** | beschlagenes Glas, Rinnsale ziehen klare Spuren | ![Nebel: Schoner-Animation](https://raw.githubusercontent.com/chochb/HA-Panel-Integration/main/docs/images/weather/fog.webp) |
| **Windig** | anschwellende und abflauende Böen, Wolkenfetzen, Staub in drei Tiefen | ![Windig: Schoner-Animation](https://raw.githubusercontent.com/chochb/HA-Panel-Integration/main/docs/images/weather/windy.webp) |
| **Klare Nacht** | funkelnde Sterne nur in dunklen Teilen des Fotos, Sternschnuppen | ![Klare Nacht: Schoner-Animation](https://raw.githubusercontent.com/chochb/HA-Panel-Integration/main/docs/images/weather/clear-night.webp) |

Aufgenommen im Emulator (Profil Shelly Wall Display XL) mit den HA-Panel-Fotos. Android-8-Geräte (X2) zeichnen halb so viele Partikel mit 20 fps. **Bildschirmschoner › Vorschau › Schoner ansehen** (ab App 3.3.8) lässt das Display den Schoner unsichtbar mit seinen eigenen Einstellungen aufbauen und ein Bild schicken; Inhalt, Fotoquelle, Wetter und Tageszeit lassen sich nur für die Vorschau wechseln, gespeichert wird nichts. Läuft der Schoner gerade, bleibt er unverändert; die Vorschau wird daneben unsichtbar gebaut, die Auswahl wirkt also auch dann (ab App 3.3.8). **Fotos › Vorschau** zeigt je Display und mit dessen Einstellungen die Fotos, aus denen der Schoner wählt, jedes mit seinen Schlagworten farbig nach Grund (Wetter, Tageszeit, Jahreszeit, Region, Motiv), dazu die Animation zum gewählten Wetter; unpassende Pixabay-Fotos lassen sich direkt aussortieren. Das Display muss dafür nicht laufen. **Ausprobieren › Tageszeit testen** zeigt 2 Minuten lang eine beliebige Tageszeit, während der Schoner läuft. Repository-Fotos, die schon Tropfen auf Glas zeigen, werden bei laufender Animation übersprungen.

</details>

<details>
<summary>Fotowechsel und Übergang</summary>

| Einstellung | Optionen |
|---|---|
| Fotowechsel | Auslöser, frei kombinierbar: nach einer Zeit, bei Tageszeitwechsel (Wetter, Theme, Eigene: Fotos passen dann zu Morgen, Tag, Abend oder Nacht), bei Wetterwechsel (Wetter); keiner = erstes Bild bleibt. Bildentitäten: *Wechsel nach* plus Aktualisierungsintervall |
| Übergang | Überblenden, Überblenden mit langsamem Zoom (Ken Burns), harter Schnitt |
| Übergangsdauer | 200–5000 ms (nicht bei *harter Schnitt*) |

</details>
