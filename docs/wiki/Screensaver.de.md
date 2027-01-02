# Bildschirmschoner

Wenn niemand das Display berührt, zeigt es eine Uhr, Fotos oder eine Dashboard-Seite. Eine Berührung bringt das Dashboard zurück.

![Bildschirmschoner mit Uhr, Terminen, Wetter und Wiedergabe](../images/wiki/a/a-saver.webp)

1. **Uhr**, hier analog; einstellen unter *Inhalte › Uhr*.
2. **Termine & To-dos**: Termine und offene To-dos aus den gewählten Kalendern und Listen.
3. **Wetter** mit Datum; dasselbe Wetter wählt das passende Foto.
4. **Wiedergabe**: was gerade läuft, mit Cover.
5. **Fotos** im Hintergrund, hier ein Wetterfoto. Alternativ Schwarz oder eine Dashboard-Seite.

## Einrichten

![Bereich Bildschirmschoner in HA Panel](../images/wiki/saver-setup.de.jpg)

1. **HA Panel** in der HA-Seitenleiste › Display wählen › Bereich **Bildschirmschoner**.
2. **Bildschirmschoner** einschalten.
3. **Hintergrund** wählen: **Schwarz**, **Fotos** oder **Dashboard-Seite**. Wann er kommt und wie hell er ist: **Bildschirm**.
4. **Vorschau › Ansehen** lässt das Display den Schoner unsichtbar aufbauen und schickt ein Bild. Gespeichert wird nichts.

![Karte Inhalte im Bereich Bildschirmschoner](../images/wiki/saver-content.de.jpg)

Was er zeigt, legt die Karte **Inhalte** fest: je Zeile **Bearbeiten** antippen, für **Uhr**, **Wetter**, **Infos**, **Wiedergabe**, **Termine & To-dos**.

## Typische Fälle

| Ich möchte … | Einstellung |
|---|---|
| das Wetter draußen als Bild | *Fotos* › Fotos › **Wetter**, *Bewegtes Wetter* an |
| ruhige Video-Loops wie ein TV-Schoner | Fotos › **Ambient** (kostenloser Pixabay-Schlüssel) |
| Natur- oder Stadtfotos | Fotos › **Motiv** (kostenloser Pixabay-Schlüssel) |
| eigene Fotos (HA-Medien, Immich, Google Fotos) | Fotos › **Eigene** › Medienordner |
| Kameras im Ruhezustand | Fotos › **Bildentitäten** (bis 8, wechselnd oder Raster) |
| Termine und To-dos | Inhalte › **Termine & To-dos** |
| großes Cover und Tasten, während Musik läuft | Inhalte › **Wiedergabe** › *Große Ansicht* › *Ansicht „Wiedergabe läuft“* |
| den Schoner per Automation | `switch.<display>_screensaver` an (gehalten, siehe [Bildschirmsteuerung](Screen.md)) |

Im Schoner: links/rechts wischen = nächstes/voriges Foto, hoch = Dashboard, runter = Bildschirm aus, doppelt tippen = Pause. Ändern unter **Tippen und Wischen im Schoner**.

## Im Detail

<!-- help:screensaver -->
<details><summary>Bildschirmschoner</summary>
<a id="screensaver"></a>

Der Schoner ersetzt nach der Wartezeit das Dashboard. *Hintergrund*: **Schwarz** (Uhr und Infos auf Schwarz), **Fotos** (Uhr und Infos auf Fotos) oder eine gedimmte **Dashboard-Seite**. Eine Berührung führt zum Dashboard.

*Wetter* gilt für alles im Schoner: Wetter-Infos, Wetterfotos und bewegtes Wetter. *Bewegtes Wetter* lässt das Wetter hinter einer Glasscheibe spielen. *Vorschau › Ansehen* lässt das Display den Schoner unsichtbar aufbauen und schickt ein Bild; *Alle Fotos* zeigt die Fotos, aus denen es wählt.

Wann der Schoner kommt, wie hell er ist und wann der Bildschirm danach ausgeht: Bereich **Bildschirm**.

</details>
<!-- /help:screensaver -->

<!-- help:photos -->
<details><summary>Fotos</summary>
<a id="photos"></a>

![Karte Fotos](../images/wiki/saver-photos.de.jpg)

Fotos kommen aus **einer** Quelle:

| Quelle | Zeigt |
|---|---|
| Wetter | Fotos zum aktuellen Wetter (HA-Panel-Fotos oder Pixabay), wahlweise mit bewegtem Wetter |
| Motiv | Pixabay-Fotos zu gewählten Themen: Natur, Landschaft, Berge, Meer, Wald, Blumen, Stadt, Himmel |
| Eigene | Medienordner aus HA (auch Immich oder Google Fotos über HA); Bild-URL unter *Fotos* |
| Bildentitäten | bis 8 `image.`- / `camera.`-Entitäten, wechselnd oder als Raster |
| Ambient | Video-Loops und/oder Standbilder (Wolken, Meer, Wald, Berge, Luftaufnahmen, Sternenhimmel, Weltall, Wasserfall) |

**Bildwechsel**: nach Zeit, bei Tageszeit- und bei Wetterwechsel, frei kombinierbar. Ohne Auslöser bleibt das erste Foto. **Vorschau › Alle Fotos** zeigt die Fotos, aus denen das Display wählt, mit Grund (Wetter, Tageszeit, Jahreszeit, Motiv).

</details>
<!-- /help:photos -->

<!-- help:contents -->
<details><summary>Inhalte</summary>
<a id="contents"></a>

Je Inhalt eine Zeile mit Kurzfassung; **Bearbeiten** öffnet die Einstellungen: *Uhr*, *Wetter*, *Infos* (Info-Entitäten), *Wiedergabe*, *Termine & To-dos*. Mediaplayer erscheinen nur, während sie spielen.

*Live-Aktivitäten* zeigt Timer und laufende Vorgänge auch im Schoner (*Einzeilig*, *Modus-Symbol*). *Modus und Benutzer* zeigt, ob das Symbol aus *Benutzer und Modi › Am Display* im Schoner erscheint; eingestellt wird es dort (*Ändern* öffnet den Reiter *Bildschirmschoner*: Anzeigen, Position, Lage, Größe, Antippen). *Lage und Größe › Zurücksetzen* stellt die Vorgabe her. *Einbrennschutz* verschiebt den Inhalt jede Minute (nur für OLED).

</details>
<!-- /help:contents -->

<!-- help:touch -->
<details><summary>Tippen und Wischen im Schoner</summary>
<a id="touch"></a>

*Gesten* (ab Werk): links/rechts wischen = nächstes/voriges Foto, hoch = Dashboard, runter = Bildschirm aus, doppelt tippen = Pause. Sie stehen jetzt in der gemeinsamen Gestenliste: **Wischen und Doppeltippen › Gesten und Tasten**. Dort gibt es im Schoner alle Aktionen (auch Ansicht, Entität, Skript) und Wischen mit 2 oder 3 Fingern; „Nur Ereignis“ meldet die Geste mit ihrem Namen an die Entität *Geste*.

*Tippen auf Wetter*, *Tippen auf Wiedergabe* und *Tippen auf Live-Aktivität* legen fest, was ein Tippen auf diesen Inhalt tut. Tippen daneben beendet den Schoner.

</details>
<!-- /help:touch -->

<details>
<summary>Bewegtes Wetter hinter Glas</summary>

![Ebenen von hinten nach vorn](../images/wiki/help/glass.de.svg)

Bei Quelle *Wetter* (auch *Ambient*, dort ohne Lichtbrechung) entsteht das Bild in vier Ebenen: **Foto** (zum Wetter getönt) › **Wetter in der Tiefe** (Regen, Schnee, Blitze, Nebel, Sonne, Sterne) › **Glasscheibe** mit Tropfen, Kristallen oder Staub › **Uhr und Infos**.

| | | |
|---|---|---|
| ![Sonnig](https://raw.githubusercontent.com/chochb/HA-Panel-Integration/main/docs/images/weather/sunny.webp) Sonnig | ![Teils bewölkt](https://raw.githubusercontent.com/chochb/HA-Panel-Integration/main/docs/images/weather/partlycloudy.webp) Teils bewölkt | ![Bewölkt](https://raw.githubusercontent.com/chochb/HA-Panel-Integration/main/docs/images/weather/cloudy.webp) Bewölkt |
| ![Regen](https://raw.githubusercontent.com/chochb/HA-Panel-Integration/main/docs/images/weather/rainy.webp) Regen | ![Starkregen](https://raw.githubusercontent.com/chochb/HA-Panel-Integration/main/docs/images/weather/pouring.webp) Starkregen | ![Gewitter](https://raw.githubusercontent.com/chochb/HA-Panel-Integration/main/docs/images/weather/lightning-rainy.webp) Gewitter |
| ![Schnee](https://raw.githubusercontent.com/chochb/HA-Panel-Integration/main/docs/images/weather/snowy.webp) Schnee | ![Hagel](https://raw.githubusercontent.com/chochb/HA-Panel-Integration/main/docs/images/weather/hail.webp) Hagel | ![Nebel](https://raw.githubusercontent.com/chochb/HA-Panel-Integration/main/docs/images/weather/fog.webp) Nebel |
| ![Windig](https://raw.githubusercontent.com/chochb/HA-Panel-Integration/main/docs/images/weather/windy.webp) Windig | ![Klare Nacht](https://raw.githubusercontent.com/chochb/HA-Panel-Integration/main/docs/images/weather/clear-night.webp) Klare Nacht | |

Schwache Displays (Android 8, z. B. Shelly X2) zeichnen halb so viele Teilchen. Fotos aus dem Repository, die schon Tropfen auf Glas zeigen, werden bei laufender Animation übersprungen.

</details>

<details>
<summary>Tageszeit und eigene Fotos</summary>

![Stufen des Tages](../images/wiki/help/phases.de.svg)

Der Tag folgt dem Sonnenstand in 6 Stufen: Nacht, Morgendämmerung, Sonnenaufgang, Tag, Sonnenuntergang, Abenddämmerung. Mit *Bei Tageszeitwechsel* wechseln die Fotos mit der Stufe.

**Eigene Fotos nach Tageszeit**: in Unterordner (eine Ebene) legen oder Dateinamen mit Stufenwort versehen, z. B. `Sonnenaufgang`, `Tag`, `Sonnenuntergang`, `Nacht` (auch englisch und in den anderen Sprachen; *Morgen* = Sonnenaufgang, *Abend* = Sonnenuntergang). Fehlt eine Stufe, kommt die gröbere, dann Fotos ohne Stufenwort.

**Jahreszeit und Region** (Pixabay, ab Werk an): kein Schnee im Sommer, keine Palmen in Mitteleuropa; auf der Südhalbkugel gespiegelt. **Aktuelles Bild passt nicht** blendet ein Pixabay-Foto dauerhaft aus. HA-Panel-Fotos sind CC0 ([Quellen](https://github.com/chochb/HA-Panel/blob/main/weather/CREDITS.md)).

**Ambient**: *Inhalt* gemischt, Videos oder Standbilder; *Dem Wetter folgen* wählt Szenen zu Wetter und Tageszeit; *Videoqualität* Automatisch = 720p auf schwachen Displays, sonst 1080p. HA lädt die Dateien einmal (bis 1,5 GB) und liefert sie selbst aus.

</details>

<details>
<summary>Uhr</summary>

| Einstellung | Möglichkeiten |
|---|---|
| Stil | digital, analog, Klappuhr, Wanduhr, Wortuhr (deutsch/englisch), M3-Uhr, Uhr mit Wetter, groß und fett mit Farbe aus dem Foto, schlicht gestapelt |
| Darstellung | Schrift (System, leicht, Serif, Monospace, schmal, rund), Farbe (automatisch oder fest), Sekunden, Datum |

</details>

<details>
<summary>Wetter und Wetterstation</summary>

Inhalte › **Wetter**: die Wetter-Entität für Foto, Animation und Vorhersage. Wahlweise Sensoren der eigenen **Wetterstation**:

| Sensor | Wirkung |
|---|---|
| Temperatur | ersetzt die Temperatur des Wetterdienstes |
| Luftfeuchte | wird daneben angezeigt |
| Regen | korrigiert die Wetterlage: trocken → Wolken statt Regen; Regen → Regen (Binärsensor oder Regenrate wie mm/h, keine Tagessumme) |

Ist ein Sensor nicht verfügbar, gilt die Wetter-Entität.

</details>

<details>
<summary>Termine & To-dos</summary>

Beliebig viele Kalender und To-do-Listen je Display, jeder Eintrag mit Symbol, Titel und Zeit.

Das Fenster hat fünf Teile: *Kalender und Listen* (zugeklappt, **Ändern** zeigt die Auswahl), *Anzeigezeit* (nur die Zeilen, die zu den gewählten Quellen passen), *Je Kalender / Liste* (eine Zeile je Quelle, **Ändern** öffnet ihre eigenen Werte), *Darstellung* und *Anordnung*.

| Einstellung | Wirkung |
|---|---|
| Vorher / Nachher anzeigen | wie lange vor dem Beginn und nach dem Ende ein Eintrag erscheint (Vorgabe 1 h vorher) |
| Anzeigen bis | *Ende* oder *Beginn* des Termins |
| Tage voraus | wie weit voraus Termine geladen werden (Vorgabe 7) |
| Überfällige behalten | überfällige To-dos bleiben bis erledigt (ab Werk an) |
| To-dos ohne Datum | ab Werk aus |
| Je Kalender / Liste | eigene Werte, auch **Alle anstehenden** |
| Aussehen | Liste nach Tagen, Kacheln oder Zeitleiste |
| Beim Antippen | Detail-Fenster (To-dos mit **Erledigt**), Karte oder nichts |

Eine Zeile in der Beschreibung überschreibt die Zeiten für einen Eintrag: `[anzeige -2t +2h]`, `[anzeige immer]` (englisch: `[show -1d]`, `[show always]`).

</details>

<details>
<summary>Ansicht „Wiedergabe läuft“</summary>

Im Fenster **Wiedergabe** gibt es drei Reiter: *Beide* (Player, Inhalt und Cover – gilt für Widget und große Ansicht), *Widget* (Anordnung der kleinen Zeile im Schoner) und *Große Ansicht* (alles unten).

Während ein gewählter Player spielt, zeigt der Schoner großes Cover, Titel, Interpret, Fortschritt und Tasten.

| Einstellung | Wirkung |
|---|---|
| Hintergrund | *Cover-Farbe* (Verlauf) oder *Schoner-Foto* (Foto und Wetter hinter Glas, *Glas abdunkeln*, *Cover-Verlauf*) |
| Position Uhr / Wetter | oben oder unten, links, Mitte oder rechts |
| Modus und Benutzer | nur Stand; eingestellt in *Benutzer und Modi › Am Display*, Reiter *Musikschoner* (*Ändern* öffnet ihn): Kreis an acht Stellen (nicht in der Mitte, dort ist das Cover), Uhr, Wetter, Cover und Live-Badges weichen aus; Badge in der Badge-Leiste; ab Werk aus |
| Bei Wiedergabe automatisch einschalten | bei Wiedergabestart (Display an und 10 s unberührt), ab Werk aus |
| Auslösen durch / Nur bei Apps | welche Player oder Apps (z. B. Spotify auf Apple TV) es zeigen |
| Radio, Playlist, Album | Sender, Playlist oder Album am Cover als Badge oder Mini-Cover; Tippen öffnet „Medien durchsuchen“ |

Tippen aufs Cover öffnet den Player, Tippen daneben beendet den Schoner.

</details>

<details>
<summary>Dashboard-Seite als Schoner</summary>

Die gewählte Seite bleibt sichtbar, gedimmt.

- **Erstes Tippen schaltet** (ab Werk aus): Tippen auf eine Karte schaltet sofort und beendet den Schoner. Aus: Das erste Tippen beendet nur den Schoner.
- **Wetter an der Scheibe** (ab Werk aus): das bewegte Glas-Wetter über der gedimmten Seite. Kostet auf schwachen Displays etwas Leistung.

</details>

<details>
<summary>Helligkeit, Anordnung, Lesbarkeit</summary>

- **Helligkeit im Schoner**: 0 = wie im Dashboard.
- **Anordnung**: Lage und Größe jedes Inhalts stehen in seiner Kachel (*Anordnung*); *Inhalte* › **Lage und Größe › Zurücksetzen** stellt die Vorgabe her. **Einbrennschutz** verschiebt den Inhalt jede Minute (nur für OLED).
- **Lesbarkeit**: die Hinterlegung hinter Uhr und Infos passt sich hellen Fotos an.
- **Bildwechsel › Übergang**: Überblenden, Überblenden mit langsamem Zoom, harter Schnitt; 200–5000 ms.

</details>
