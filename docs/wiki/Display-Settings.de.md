# Display-Einstellungen, Zoom und Gesten

Die meisten Einstellungen liegen in Home Assistant; das Display hat eine eigene Einstellungsseite für das, was du direkt an der Wand ändern willst.

## Einrichten

1. Am Display von der ersten Ansicht nach rechts wischen oder auf den **Zahnrad-Reiter** in der Titelleiste tippen.
2. Einen Bereich wählen: *Bildschirm*, *Darstellung*, *Thermostat*, *Mitteilungen*, *Gesten* oder *System*.
3. Änderungen gehen sofort an Home Assistant (oder bei der nächsten Anmeldung, wenn offline).

> [!TIP]
> Die Einstellungsseite funktioniert ohne Home Assistant und vor der Einrichtung, z. B. um die HA-Adresse einzutragen.

## Typische Fälle

| Wenn … | dann … |
|---|---|
| Text zu klein oder zu groß ist | **Zoom** in 5-%-Schritten (Seitenleiste *Dashboard und Aussehen* › *Anzeige*, oder am Display) |
| du die Reiterleiste nicht willst | **Titelleiste** aus; zum Ansichtswechsel wischen |
| das Display zu einer Ansicht zurückkehren soll | **Startseite**: dorthin, nachdem der Bildschirm 10 s aus war |
| Wischen mit zwei Fingern nach oben das Licht ausschalten soll | Automation auf das *Wischen*-Ereignis `up_2` (Beispiel unten) |
| du eine geheime Geste willst | Einstellungsseite › *Gesten* › aufnehmen und zuweisen |

<!-- help:view -->
<a id="view"></a>

## Ansicht und Entitäten

Die Seite HA Panel stellt jedes Display einzeln ein: oben das Display wählen, darunter den Bereich (Übersicht, Dashboard und Aussehen, Bildschirm, Bildschirmschoner, Live-Badges, Sprachassistent, Gesten und Tasten, Thermostat, Hardware, Anwesenheit, Akkuautomatik, System). Änderungen gelten sofort, nur das Thermostat wird gesammelt gespeichert. Welche Karten erscheinen, hängt vom Gerät ab.

System › Ansicht gilt für diesen Browser: „Hilfen anzeigen“ blendet Info-Symbole, Hilfe-Chips und Hinweise ein oder aus. „Entitäts-Schalter“ zeigt an jeder Einstellung das Symbol „auch im Gerät“.

Auch im Gerät: Viele Einstellungen gibt es zunächst nur hier, ohne Entität. Ein Tipp auf das Symbol legt sie als Entität (Kategorie Konfiguration) am Gerät an, z. B. für Automationen und Dashboards; ein zweiter Tipp entfernt sie wieder. Der Wert ist immer derselbe, egal wo du ihn änderst.

„Alle im Gerät zeigen“ legt für dieses Display alle an. „Standard wiederherstellen“ lässt nur Bildschirm und Bildschirmschoner als Entität; die Einstellungswerte bleiben unverändert.

<!-- /help:view -->

<!-- help:dashboard -->
<a id="dashboard"></a>

## Dashboard

![Dashboard](../images/wiki/help/style.de.svg)

Dashboard und Startseite legen fest, was das Display zeigt. Theme und Modus bestimmen die Farben, wie in HA.

**Pop-ups** (Dashboard › Pop-ups): wie HA Panel eine Karte als Pop-up zeigt (Tippen im Schoner, Karte einer Mitteilung). Position mittig oder als Blatt von unten, Breite und Höhe in % (0 = automatisch), Ecken, Hintergrund-Unschärfe (ab Android 12), Abdunkeln, Deckkraft, Farbe von der Karte (Kartenfarbe oder Farbe der Entität, Lichter in ihrer Lichtfarbe), vom Theme oder fest, Schließen bei Tipp daneben und automatisch schließen nach einigen Sekunden ohne Berührung (Standard 60 s, 0 = nie; gilt auch für Mehr-Infos aus dem Schoner). Je Karte im YAML: `hapanel_popup: {position: sheet, blur: 10, color: theme}`. Mehr-Infos zeigen immer den Inhalt von Home Assistant; Badges folgen dem Theme.

**Webinhalte** (Dashboard › Webinhalte): HA Panel zeichnet alles nativ; Webansichten nur, wo du sie erlaubst. *iframe-Karten*: Aus, Heimnetz (Home Assistant, `/local/…`, Adressen im Heimnetz, Vorgabe) oder Alle Adressen. Die Webansicht läuft nur, solange die Karte zu sehen ist (etwa 60–120 MB). *Nicht unterstützte Karten im Web zeigen*: Karten, die HA Panel nicht nativ kann (`custom:…`), erscheinen im echten Home-Assistant-Frontend statt als Platzhalter „Karte nicht unterstützt“. Jede solche Karte lädt das ganze HA-Frontend (etwa 150–250 MB, mehrere Sekunden, höchstens 3 gleichzeitig), Seitenwechsel werden spürbar langsamer. Nur auf starken Displays (ab 1,5 GB RAM, Android 8, WebView 100); auf schwächeren wie dem Shelly Wall Display X2 ist der Schalter gesperrt. Webkarten übernehmen Theme und Hell/Dunkel der App; stoppt eine Webansicht (Speicher knapp), zeigt nur diese Karte einen Hinweis – die App läuft weiter (ab App 3.4.4).

**Tippfläche** (Dashboard › Bedienung › Tippfläche vergrößern): Tippt man knapp neben ein kleines Element (Chip, Badge, Knopf in einer Kachel, Nav-Leiste), zählt HA Panel das trotzdem als Tippen auf das Element statt auf die Karte dahinter. *Normal* (Vorgabe): Tippfläche mindestens 48 dp, bis 12 dp um das Element. *Groß*: mindestens 64 dp, bis 20 dp. *Aus*: nur die genaue Fläche zählt. Ein eigener Knopf daneben behält immer sein Tippen; Wischen und Scrollen bleiben unverändert. Je Display, auch auf der Einstellungsseite am Display (ab App 3.4.6).

<!-- /help:dashboard -->

<!-- help:gestures -->
<a id="gestures"></a>

## Gesten und Tasten

Gesten führst du auf dem Bildschirm aus: Tippen, lang drücken, Wischen, vom Rand, mit 1 bis 3 Fingern. Tasten sind die Tasten am Rahmen und der Schalteingang (SW). Der Eingang schaltet kein Relais von selbst: belege ihn hier, z. B. *Entität umschalten* mit Relais 1. In HA gibt es ihn außerdem als Sensor *Eingang 1* und als Ereignis *Eingang 1 Druck*.

Jede Belegung startet eine Aktion: App-Funktion, Ansicht oder Dashboard öffnen, Entität öffnen oder umschalten, Skript. „Nur Ereignis an HA“ meldet die Geste an die Entität „Geste“, eine Automation entscheidet. Tasten melden ihr Ereignis immer, auch wenn sie belegt sind.

Der Notfall-Neustart (5× Tippen, dann nach unten wischen) ist vorbelegt und startet die App neu, wenn sie hängt.

<!-- /help:gestures -->

## Zugriff auf die Einstellungen am Display

*HA-Panel-Seite › System › Einstellungen am Display* legt fest, wann man die Einstellungen am Display selbst öffnen kann (ab Integration 3.1.1b5 und App 3.3.2b6):

| Option | Mit HA verbunden | Ohne Verbindung |
|---|---|---|
| Immer (Standard) | offen | offen |
| Immer, mit PIN | nach der PIN | nach der PIN |
| Nur ohne Verbindung | gesperrt | offen |
| Nur ohne Verbindung, mit PIN | gesperrt | nach der PIN |
| Nie | gesperrt | gesperrt |

Das gilt für jeden Weg hinein: Wischen von der ersten Ansicht, Zahnrad in der Titelleiste, Gesten und Tasten mit *Einstellungen* und damit auch die Android-Einstellungen. Wischen zwischen den Ansichten bleibt. Die Option liegt auf dem Display und gilt auch nach einem Neustart oder Stromausfall ohne Home Assistant. Eine offene Einstellungsseite schließt sich, und die Android-Einstellungen werden verlassen, sobald die Option sie nicht mehr erlaubt, etwa wenn die Verbindung zurückkommt. Die Verwaltung über die HA-Panel-Seite bleibt immer möglich. Solange die Einstellungen gesperrt sind, sind es auch andere Apps: Kommt eine andere App nach vorn (z. B. die Sonoff-App über den versteckten Schwebeknopf des NSPanel Pro), holt sich HA Panel nach etwa einer Sekunde zurück; die andere App läuft im Hintergrund weiter (App 3.3.4).

Die PIN (4 bis 8 Ziffern) legst du in derselben Karte fest. Auf dem Display liegt nur ein Hash mit Salz. Wählst du eine Option *mit PIN*, bevor es eine PIN gibt, erscheint das PIN-Feld; die Option gilt, sobald die PIN gespeichert ist. Löschst du die PIN, wird aus „Immer, mit PIN“ „Immer“ und aus „Nur ohne Verbindung, mit PIN“ „Nur ohne Verbindung“. „Immer, mit PIN“ braucht Integration 3.1.2 und App 3.3.3. Am Display tippst du die PIN auf dem Ziffernblock im PIN-Fenster ein; die Android-Tastatur öffnet sich nicht (App 3.3.4).

## Display neu starten

*Einstellungen › System › Wartung und Erweitert › Display neu starten* startet das ganze Gerät neu (ab App 3.2b6). Für Gesten und Tasten gibt es dazu die Aktion *Display neu starten*.

Der Neustart läuft auf dem Display selbst über lokales adb und klappt deshalb auch, wenn das Display keine Verbindung zu Home Assistant hat. Ist adb aus, schaltet die App es kurz ein und nach dem Neustart wieder aus. Nur wenn das nicht klappt, fragt sie die Integration.

> **Beim ersten Mal:** Android fragt am Display **„USB-Debugging zulassen?“**. Einmal den Haken **„Von diesem Computer immer zulassen“** setzen und **Zulassen** tippen – danach läuft jeder Neustart ohne Rückfrage.

*App neu starten* (gleiche Seite) startet nur HA Panel neu, nicht das Gerät.

<details>
<summary>Bereiche der Einstellungsseite</summary>

| Bereich | Inhalt |
|---|---|
| Bildschirm | Helligkeit, automatische Helligkeit, automatisch ausschalten, Zeit bis aus, Annäherung, Wecken per Berührung, Tippton, Tippfläche vergrößern, Animationen |
| Darstellung | Hell/Dunkel, Theme, Zoom, Titelleiste |
| Thermostat | Voreinstellungen, Zeitplan, Sensor, Standalone-Modus ohne HA |
| Mitteilungen | offene Mitteilungen, stumm, Ton, Position, Wischrichtungen, Leuchtleiste, Live-Badges |
| Gesten | Gesten aufnehmen und zuweisen |
| System | Verbindung und HA-Adresse, Update, App neu starten, Cache leeren, Zoom/Theme zurücksetzen, adb, Log, Sprache (Englisch, Deutsch, Französisch, Niederländisch, Spanisch, Italienisch, Polnisch, Slowakisch) |

Selten genutzte Punkte liegen auf Unterseiten mit Zurück-Pfeil.

</details>

<details>
<summary>Animationen</summary>

Karten können sich wie im Browser bewegen: card_mod-`@keyframes` mit `animation` an `ha-card` (Schatten, Rahmenfarbe, Hintergrund, Deckkraft, transform) und an Symbolen (`ha-tile-icon`, `ha-state-icon`, `ha-icon`, `mushroom-shape-icon`), button-card `spin`/`rotate` sowie animierte GIF-/WebP-Bilder. Siehe [Karten](Cards.de.md) › card_mod.

Der Schalter **Animationen** (Dashboard und Aussehen › Anzeige, Entität `switch.…_animationen`, Standard an) schaltet sie je Display ab. Sie ruhen außerdem, solange der Bildschirmschoner läuft, der Bildschirm aus ist, die App im Hintergrund ist oder Android die Animationsskala auf 0 setzt (Entwickleroptionen/Bedienungshilfen). Aus spart Leistung auf schwachen Displays.

</details>

<details>
<summary>Zurück-Knopf auf Unterseiten</summary>

Ohne Kopfzeile bekommen Unterseiten und vorübergehend gezeigte Dashboards oben links einen runden Zurück-Knopf. Hat dein Dashboard eigene Zurück-Knöpfe (z. B. Bubble Card, M3-Navigation), schalte **Zurück-Knopf auf Unterseiten** (Dashboard und Aussehen › Anzeige, Entität `switch.…_zuruck_knopf_auf_unterseiten`, Standard an) je Display ab. Zurück per Geste oder Taste geht weiter. Mit Kopfzeile bleibt deren Zurück-Pfeil.

Der Schalter ist die Vorgabe. **Unterseiten › Auswählen …** listet die Unterseiten des Dashboards des Displays (auch automatische Dashboards); je Seite Haken setzen oder entfernen, oder *Alle ein/aus*. Gespeichert werden nur Abweichungen; neue Unterseiten folgen der Vorgabe, entfernte fallen weg. *Vorübergehend gezeigte Dashboards* gilt für Dashboards, die eine Geste oder Taste öffnet. Mit Kopfzeile ist beides ausgegraut.

</details>

<details>
<summary>Zoom</summary>

Zoom ist ein Faktor auf die Android-Systemdichte in **5-%-Schritten** (100 % = System). X2 und X2i gehen bis 170 %
(etwa ein 240 px breites CSS-Layout). Einstellbar über die Auswahl-Entität *Zoom*, die Seitenleiste (*Dashboard und Aussehen* ›
*Anzeige*) oder die Einstellungsseite. Zoom ändert die Spaltenzahl von Abschnitts-Ansichten wie ein schmaleres Browserfenster.

</details>

<details>
<summary>Zwischen Ansichten wischen</summary>

Die Seite folgt dem Finger; Nachbaransichten werden im Hintergrund vorbereitet. Nach 18 % der Breite (oder mit einem
schnellen Wisch) loslassen, um die Ansicht zu wechseln. Eine Kerbe oben zeigt Symbol und Titel der Zielansicht; das
Symbol wird in der Primärfarbe gezeigt, sobald Loslassen wechselt.

</details>

<details>
<summary>Gesten-Ereignisse und ein Beispiel</summary>

| Ereignis-Entität | Ereignistypen |
|---|---|
| *Wischen* | `from_left`, `from_right`, `from_top`, `from_bottom` (ein Finger vom Rand), `left_2` … `down_3` (2–3 Finger) |
| *Tippen* | `double_1`, `triple_1`, `long_1`, `tap_2` … `long_3` (2–3 Finger) |
| *Geste* | eigene aufgenommene Gesten, nach Name |
| *Taste n*, *Ein/Aus-Taste*, *Eingang n Druck* | `short`, `double`, `triple`, `long` |

> **Welche Wischgesten werden gemeldet?** Wischen mit einem Finger, das mitten auf dem Bildschirm beginnt, wird *nicht* gemeldet – das ist normales Scrollen und Schieben von Reglern. Gemeldet wird Wischen mit einem Finger, das **am Bildschirmrand beginnt**, und Wischen mit **2 oder 3 Fingern** überall und in jede Richtung. Panels, deren Touchscreen nur einen Finger erkennt (z. B. Sonoff NSPanel Pro), haben deshalb nur das Wischen vom Rand.

Eigene Gesten können auch Systemfunktionen auslösen: App neu starten, Einstellungen öffnen, Startseite, neu verbinden.
Standard: **5 × tippen, dann nach unten wischen = App neu starten**.

```yaml
triggers:
  - trigger: state
    entity_id: event.kitchen_shelly_wall_display_x2_swipe
    attribute: event_type
    to: up_2
actions:
  - action: light.turn_off
    target:
      area_id: kitchen
```

</details>
