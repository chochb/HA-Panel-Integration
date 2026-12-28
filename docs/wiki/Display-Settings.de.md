# Display-Einstellungen, Zoom und Gesten

Was das Display zeigt und wie es auf Berührung reagiert: Dashboard, Theme, Zoom, Pop-ups, Gesten und Tasten. Alles wird in Home Assistant eingestellt; das Display hat zusätzlich eine eigene Einstellungsseite für Änderungen direkt an der Wand.

## Einrichten

![Bereich Dashboard und Aussehen in HA Panel](../images/wiki/dash-setup.de.jpg)

1. **HA Panel** › Display › Bereich **Dashboard und Aussehen**.
2. **Dashboard**: Dashboard wählen, optional die **Startseite**, und wie Pop-ups aussehen.
3. **Aussehen**: Hell/Dunkel (Theme, Titelleiste und Zoom erscheinen hier ebenfalls, wo das Display sie unterstützt).
4. **Anzeige**, **Leistung**, **Bedienung**: Zurück-Knopf, Animationen, vorgeladene Seiten, Tippton, Tippfläche.
5. Gesten und die Tasten am Rahmen: Bereich **Gesten und Tasten**.

Am Display: von der ersten Ansicht nach rechts wischen oder auf das **Zahnrad** in der Titelleiste tippen. Diese Seite geht auch ohne Home Assistant, z. B. um die HA-Adresse einzugeben.

## Typische Fälle

| Ich möchte … | Einstellung |
|---|---|
| größere oder kleinere Schrift | **Zoom** in 5-%-Schritten |
| keine Reiterleiste | **Titelleiste** aus; Ansichten per Wischen wechseln |
| nach dem Ausschalten zurück auf eine Ansicht | **Startseite** |
| mit zwei Fingern nach oben das Licht ausschalten | Automation auf das Ereignis *Wischen* `up_2` (Beispiel unten) |
| eine geheime Geste | Einstellungsseite am Display › *Gesten* › aufnehmen und belegen |
| kleine Knöpfe leichter treffen | **Tippfläche vergrößern** *Normal* oder *Groß* |
| dass an der Wand niemand etwas verstellt | *System* › **Einstellungen am Display** (siehe unten) |

<!-- help:view -->
<a id="view"></a>

## Ansicht und Entitäten

Jedes Display wird einzeln eingestellt: oben das Display wählen, dann den Bereich. Änderungen gelten sofort; nur das Thermostat wird als Ganzes gespeichert. Welche Bereiche erscheinen, hängt vom Gerät ab.

**System › Ansicht** gilt für diesen Browser: *Hilfen anzeigen* blendet Info-Symbole und Hilfe-Chips ein oder aus. *Entitäts-Schalter* zeigt neben jeder Einstellung ein Symbol: Antippen macht die Einstellung zur Entität am Gerät (für Automationen und Dashboards), erneutes Antippen entfernt sie. Der Wert ist derselbe, egal wo man ihn ändert.

<!-- /help:view -->

<!-- help:dashboard -->
<a id="dashboard"></a>

## Dashboard

![Dashboard](../images/wiki/help/style.de.svg)

Dashboard und Startseite legen fest, was das Display zeigt; Theme und Hell/Dunkel bestimmen die Farben, wie in HA.

| Einstellung | Wirkung |
|---|---|
| **Pop-ups** | wie Karten als Pop-up aufgehen: mittig oder Blatt von unten, Größe, Ecken, Unschärfe, Abdunkeln, Farbe (Karte, Theme oder fest), Schließen bei Tippen daneben, automatisch schließen (Standard 60 s). Je Karte im YAML: `hapanel_popup: {position: sheet, blur: 10, color: theme}` |
| **Vorgeladene Seiten** | wie viele Ansichten im Hintergrund vorbereitet werden (*Automatisch* passt zum Speicher des Geräts) |
| **Tippton** | Klick bei jedem Tippen |
| **Tippfläche vergrößern** | ein Tipp knapp neben ein kleines Element (Chip, Badge, Knopf) trifft es trotzdem: *Normal* 48 dp, *Groß* 64 dp, *Aus* |
| **iframe-Karten** | *Aus*, *Heimnetz* (Standard) oder *Alle Adressen*; eine Webansicht läuft nur, solange die Karte sichtbar ist |
| **Nicht unterstützte Karten im Web zeigen** | `custom:`-Karten, die HA Panel nicht zeichnen kann, erscheinen im echten HA-Frontend; kostet Speicher und Zeit, nur auf starken Displays |

<!-- /help:dashboard -->

<!-- help:gestures -->
<a id="gestures"></a>

## Gesten und Tasten

![Bereich Gesten und Tasten](../images/wiki/gestures-setup.de.jpg)

Gesten macht man auf dem Bildschirm: Tippen, lang Drücken, Wischen, vom Rand, mit 1 bis 3 Fingern. Tasten sind die Tasten am Rahmen und der Schalteingang (SW). Der Eingang schaltet kein Relais von selbst: hier belegen, z. B. *Entität umschalten* mit Relais 1.

Jede Belegung startet eine Aktion: App-Funktion (Bildschirmschoner, Bildschirm aus, Modus, Timer starten, Einstellungen …), Ansicht oder Dashboard öffnen, Entität öffnen oder umschalten, Skript. *Nur Ereignis an HA (Automation)* meldet nur, eine Automation entscheidet. Tasten melden ihr Ereignis immer, auch wenn sie belegt sind.

Der Notfall-Neustart (5× Tippen, dann nach unten wischen) ist vorbelegt und startet die App neu, wenn sie hängt.

<!-- /help:gestures -->

## Im Detail

<a id="local-settings-access"></a>
<details>
<summary>Einstellungen am Display (Sperre, PIN)</summary>

*System › Einstellungen am Display* legt fest, wann sich die Einstellungen an der Wand öffnen lassen:

| Option | Mit HA verbunden | Ohne Verbindung |
|---|---|---|
| Immer (Standard) | offen | offen |
| Immer, mit PIN | nach PIN | nach PIN |
| Nur ohne Verbindung | gesperrt | offen |
| Nur ohne Verbindung, mit PIN | gesperrt | nach PIN |
| Nie | gesperrt | gesperrt |

Das gilt für jeden Weg hinein (Wischen, Zahnrad, Gesten, Tasten) und für die Android-Einstellungen. Die Option liegt auf dem Display und gilt auch ohne Home Assistant. Solange gesperrt, werden andere Apps, die nach vorn kommen, wieder geschlossen. Die PIN (4 bis 8 Ziffern) wird in derselben Karte gesetzt; das Display speichert nur einen gesalzenen Hash.

</details>

<details>
<summary>Display neu starten</summary>

Einstellungsseite am Display › *System › Wartung und Erweitert › Display neu starten*, oder die Gesten-/Tasten-Aktion *Display neu starten*. Läuft per lokalem adb auf dem Display, also auch ohne Verbindung zu Home Assistant. **Beim ersten Mal:** Android fragt *„USB-Debugging zulassen?“*: Haken bei *Von diesem Computer immer zulassen* setzen und einmal *Zulassen* tippen. *App neu starten* startet nur HA Panel neu.

</details>

<details>
<summary>Zoom, Wischen, Zurück-Knopf, Animationen</summary>

- **Zoom** ist ein Faktor auf die Android-Systemdichte (100 % = System). Er ändert die Spaltenzahl von Abschnitts-Ansichten wie ein schmaleres Browserfenster. X2 und X2i gehen bis 170 %.
- **Wischen zwischen Ansichten**: die Seite folgt dem Finger; nach 18 % der Breite loslassen oder schnell wischen. Eine Kerbe oben zeigt die Zielansicht.
- **Zurück-Knopf auf Unterseiten**: ohne Titelleiste bekommen Unterseiten einen runden Zurück-Knopf. Abschalten, wenn das Dashboard eigene hat (Bubble Card, M3-Navigation); **Unterseiten › Auswählen …** stellt es je Seite ein.
- **Animationen**: card_mod-`@keyframes`, button-card `spin`, animierte GIF/WebP. Aus spart Strom auf schwachen Displays; im Bildschirmschoner und bei Bildschirm aus pausieren sie ohnehin.

</details>

<details>
<summary>Bereiche der Einstellungsseite am Display</summary>

| Bereich | Inhalt |
|---|---|
| Bildschirm | Helligkeit, automatische Helligkeit, automatisch ausschalten, Annäherung, Berührung, Tippton, Tippfläche, Animationen |
| Aussehen | Hell/Dunkel, Theme, Zoom, Titelleiste |
| Thermostat | Voreinstellungen, Zeitplan, Sensor, eigenständig ohne HA |
| Mitteilungen | offene Mitteilungen, stumm, Ton, Position, Wischrichtungen, Leuchtleiste, Live-Badges |
| Gesten | Gesten aufnehmen und belegen |
| System | Verbindung und HA-Adresse, Update, App neu starten, adb, Protokoll, Sprache |

</details>

<details>
<summary>Gesten-Ereignisse und ein Beispiel</summary>

| Ereignis-Entität | Ereignistypen |
|---|---|
| *Wischen* | `from_left`, `from_right`, `from_top`, `from_bottom` (ein Finger vom Rand), `left_2` … `down_3` (2–3 Finger) |
| *Tippen* | `double_1`, `triple_1`, `long_1`, `tap_2` … `long_3` (2–3 Finger) |
| *Geste* | eigene aufgenommene Gesten, nach Name |
| *Taste n*, *Ein/Aus-Taste*, *Eingang n Druck* | `short`, `double`, `triple`, `long` |

Ein Wischen mit einem Finger aus der Bildschirmmitte ist normales Scrollen und wird nicht gemeldet. Panels, deren Touchscreen nur einen Finger erkennt (z. B. NSPanel Pro), haben nur die Rand-Wischer.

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
