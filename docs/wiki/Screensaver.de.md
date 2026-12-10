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
| du Natur- oder Stadtfotos magst | Quelle **Theme** (kostenloser Pixabay-Schlüssel) |
| du eigene Fotos in HA, Immich oder Google Fotos hast | Quelle **Eigene** › Medienordner |
| du im Ruhezustand Kameras sehen willst | Quelle **Bildentitäten** (bis 8, wechselnd oder Raster) |
| die Fotos zur Tageszeit passen sollen | Fotowechsel **Bei Tageszeitwechsel** (eigene Fotos: Ordner wie `Sonnenuntergang`, `Nacht`) |
| eine Automation den Schoner zeigen soll | `switch.<display>_screensaver` an (gehalten, kein Auto-Aus; siehe [Bildschirmsteuerung](Screen.md)) |
| Text auf einem hellen Foto schwer lesbar ist | die Hinterlegung hinter Uhr und Infos passt sich selbst an (*Fotos › Lesbarkeit*) |

<details>
<summary>Inhalte</summary>

| Modus | Zeigt |
|---|---|
| Uhr | Digital- oder Analoguhr mit Datum, Wetter und Info-Entitäten (Kalender, To-dos, Sensorwerte, läuft gerade); wie die Uhrkarte: Datum in der Uhr, alle Zifferblatt-Stile, *Hintergrund* = Scheibe hinter dem Zifferblatt |
| Fotos | Fotos mit Uhr aus **einer Quelle** |
| Dashboard-Seite | eine Ansicht des zugewiesenen Dashboards |

Tippen auf das Wetter oder den Medienblock öffnet den passenden Mehr-Infos-Dialog. Live-Aktivitäten und Badges können
im Schoner erscheinen ([Mitteilungen](Notifications.md)).

</details>

<details>
<summary>Fotoquellen und Tageszeit</summary>

Die Karte **Fotos** beginnt mit der Quelle; nur deren Optionen werden gezeigt.

| Quelle | Zeigt | Optionen |
|---|---|---|
| Wetter | Fotos passend zum aktuellen Wetter (braucht eine Wetter-Entität, Karte *Bildschirmschoner* › Wetter) | Fotoquelle HA-Panel oder Pixabay (+ Motiv), **Bewegtes Wetter** (siehe unten), **Vorhersage-Bild** (standardmäßig aus: ein Tagesfoto für die Vorhersage von heute/morgen im Wechsel) |
| Theme | Pixabay-Fotos zu einem oder mehreren Themen, unabhängig vom Wetter: Natur, Landschaft, Berge, Meer, Wald, Blumen, Stadt, Himmel | Themen (Mehrfachauswahl); braucht einen kostenlosen Pixabay-API-Schlüssel |
| Eigene | HA-Medienordner (auch Immich oder Google Fotos über HA); Bild-URL unter *Weitere Quellen* | Ordner |
| Bildentitäten | bis zu 8 `image.`- / `camera.`-Entitäten | wechselnd oder Raster, Aktualisierungsintervall (neues Kamerabild), füllen oder ganz zeigen |

Die Wetterbilder folgen der **Tageszeit** nach Sonnenstand (Morgendämmerung, Tag, Abenddämmerung, Nacht): Fotos für
Dämmerung und Nacht, Tagesfotos in der Dämmerung eingefärbt. HA-Panel-Fotos sind CC0 / gemeinfrei und kommen aus dem
[App-Repository](https://github.com/chochb/HA-Panel/tree/main/weather)
([Bildnachweise](https://github.com/chochb/HA-Panel/blob/main/weather/CREDITS.md)). Pixabay-Fotos sucht und liefert
Home Assistant (der Schlüssel verlässt HA nie); **Passt nicht** blendet das aktuelle Pixabay-Foto dauerhaft aus.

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

Aufgenommen im Emulator (Profil Shelly Wall Display XL) mit den HA-Panel-Fotos. Android-8-Geräte (X2) zeichnen halb so
viele Partikel mit 20 fps. **Ausprobieren › Wetter testen** zeigt 2 Minuten lang ein beliebiges Wetter, während der Schoner
läuft, **Tageszeit testen** eine beliebige Tageszeit. Repository-Fotos, die schon Tropfen auf Glas zeigen, werden bei
laufender Animation übersprungen.

</details>

<details>
<summary>Fotowechsel und Übergang</summary>

| Einstellung | Optionen |
|---|---|
| Fotowechsel | Auslöser, frei kombinierbar: nach einer Zeit, bei Tageszeitwechsel (Wetter, Theme, Eigene: Fotos passen dann zu Morgen, Tag, Abend oder Nacht), bei Wetterwechsel (Wetter); keiner = erstes Bild bleibt. Bildentitäten: *Wechsel nach* plus Aktualisierungsintervall |
| Übergang | Überblenden, Überblenden mit langsamem Zoom (Ken Burns), harter Schnitt |
| Übergangsdauer | 200–5000 ms (nicht bei *harter Schnitt*) |

</details>
