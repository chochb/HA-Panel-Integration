# Display-Einstellungen, Zoom und Gesten

Was das Display zeigt und wie es auf Berührung reagiert: Dashboard, Theme, Zoom, Pop-ups, Gesten und Tasten. Alles wird in Home Assistant eingestellt; das Display hat zusätzlich eine eigene Einstellungsseite für Änderungen direkt an der Wand.

![Dashboard am Display](../images/wiki/a/a-dash.webp)

1. **Badges** oben, wie in HA; Live-Aktivitäten sortieren sich hier ein.
2. **Karten** zeichnet HA Panel selbst: Tippen schaltet, langes Drücken öffnet die Details.
3. **Große Karten** aus HACS (hier Medien) laufen ebenso nativ.
4. **Wischen** nach links oder rechts wechselt die Ansicht.

## Einrichten

![Bereich Dashboard und Aussehen in HA Panel](../images/wiki/dash-setup.de.jpg)

1. **HA Panel** › Display › Bereich **Dashboard und Aussehen**.
2. **Dashboard**: Dashboard, Titelleiste, Zurück-Knopf (je Unterseite abweichend), Zoom und vorgeladene Seiten.
3. **Aussehen**: Theme, Hell/Dunkel (bei *Automatisch* nach Sonnenstand oder Uhrzeit) und Animationen.

Darunter folgen die Karten **Pop-ups**, **Bedienung** und **Webinhalte**: wie Pop-ups aussehen und schließen, Tippton und Tippfläche, iframe- und Webkarten. Die Startseite nach dem Aufwachen steht unter **Bildschirm** › *Aufwecken und wach halten*, Gesten und die Tasten am Rahmen im Bereich **Gesten und Tasten**.

Am Display: von der ersten Ansicht nach rechts wischen oder auf das **Zahnrad** in der Titelleiste tippen. Diese Seite geht auch ohne Home Assistant, z. B. um die HA-Adresse einzugeben.

## Typische Fälle

| Ich möchte … | Einstellung |
|---|---|
| größere oder kleinere Schrift | **Zoom** in 5-%-Schritten |
| keine Reiterleiste | **Titelleiste** aus; Ansichten per Wischen wechseln |
| nach dem Ausschalten zurück auf eine Ansicht | **Nach dem Aufwachen** (Bildschirm › *Aufwecken und wach halten*) |
| mit zwei Fingern nach oben das Licht ausschalten | Automation auf das Ereignis *Wischen* `up_2` (Beispiel unten) |
| eine geheime Geste | Einstellungsseite am Display › *Gesten und Tasten* › aufnehmen und belegen |
| kleine Knöpfe leichter treffen | **Tippfläche vergrößern** *Normal* oder *Groß* |
| dass an der Wand niemand etwas verstellt | *System* › *Zugriff und Entitäten* › **Einstellungen am Display** (siehe unten) |

## Im Detail

<!-- help:view -->
<details><summary>Ansicht und Entitäten</summary>
<a id="view"></a>

Jedes Display wird einzeln eingestellt: oben das Display wählen, dann den Bereich. Änderungen gelten sofort; nur das Thermostat wird als Ganzes gespeichert. Welche Bereiche erscheinen, hängt vom Gerät ab.

**System › HA-Panel-Seite** gilt für diesen Browser: *Hilfen anzeigen* blendet Info-Symbole und Hilfe-Chips ein oder aus. *Entitäts-Schalter* zeigt neben jeder Einstellung ein Symbol: Antippen macht die Einstellung zur Entität am Gerät (für Automationen und Dashboards), erneutes Antippen entfernt sie. Der Wert ist derselbe, egal wo man ihn ändert. *Übernehmen anbieten* fragt nach einer Änderung, ob sie auch auf Displays mit bisher gleichem Wert soll. *Sprache* stellt die Sprache dieser Seite ein (Standard: wie Home Assistant). Der *Pixabay-API-Schlüssel* gilt für alle Displays und liefert die Schoner-Fotos von Pixabay. *HA Panel unterstützen* verlinkt GitHub Sponsors und Buy Me a Coffee (freiwillig).

</details>
<!-- /help:view -->

<!-- help:dashboard -->
<details><summary>Dashboard</summary>
<a id="dashboard"></a>

![Dashboard](../images/wiki/help/style.de.svg)

Dashboard und Startseite legen fest, was das Display zeigt; Theme und Hell/Dunkel bestimmen die Farben, wie in HA.

| Einstellung | Wirkung |
|---|---|
| **Pop-ups** | wie Karten als Pop-up aufgehen: mittig oder Blatt von unten, Größe, Ecken, Unschärfe, Abdunkeln, Farbe (Karte, Theme oder fest), *Dahinter* abdunkeln und unscharf, *Schließen* bei Tipp daneben und nach Zeit (Standard 60 s). Je Karte im YAML: `hapanel_popup: {position: sheet, blur: 10, color: theme}` |
| **Vorgeladene Seiten** | wie viele Ansichten im Hintergrund vorbereitet werden (*Automatisch* passt zum Speicher des Geräts) |
| **Tippton** | Klick bei jedem Tippen |
| **Tippfläche vergrößern** | ein Tipp knapp neben ein kleines Element (Chip, Badge, Knopf) trifft es trotzdem: *Normal* 48 dp, *Groß* 64 dp, *Aus* |
| **iframe-Karten** | *Aus*, *Heimnetz* (Standard) oder *Alle Adressen*; eine Webansicht läuft nur, solange die Karte sichtbar ist |
| **Nicht unterstützte Karten im Web zeigen** | `custom:`-Karten, die HA Panel nicht zeichnen kann, erscheinen im echten HA-Frontend; kostet Speicher und Zeit, nur auf starken Displays |

</details>
<!-- /help:dashboard -->

<!-- help:gestures -->
<details><summary>Gesten und Tasten</summary>
<a id="gestures"></a>

![Bereich Gesten und Tasten](../images/wiki/gestures-setup.de.jpg)

Gesten macht man auf dem Bildschirm: Tippen, lang Drücken, Wischen, vom Rand, mit 1 bis 3 Fingern. Tasten sind die Tasten am Rahmen und der Schalteingang (SW). Der Eingang schaltet kein Relais von selbst: hier belegen, z. B. *Entität umschalten* mit Relais 1.

**Eine Liste für Dashboard und Schoner:** Jede Geste hat *Gilt im* Dashboard, Schoner oder Beide und kann überall dieselben Aktionen auslösen. Im Dashboard ist ein Finger normale Bedienung, Gesten brauchen dort 2 oder 3 Finger, den Rand oder eine Folge. Im Schoner beendet einfaches Tippen ihn; Gesten sind dort einzelnes Wischen (1 bis 3 Finger) und Doppeltippen, zusätzlich mit den Aktionen *Nächstes/Voriges Foto*, *Diashow anhalten/fortsetzen* und *Zum Dashboard*. Der Schalter *Gesten im Schoner* schaltet alle Schoner-Gesten ab. Tasten: eine Zeile je Taste, **Bearbeiten** belegt Kurz, Doppelt, Dreifach und Lang. Die Schoner-Gesten brauchen App ab 3.4.8.

Jede Belegung startet eine Aktion: App-Funktion (Bildschirmschoner, Bildschirm aus, Modus, Benutzer, Timer starten, Einstellungen …), Ansicht oder Dashboard öffnen, Entität öffnen oder umschalten, Skript. *Nur Ereignis an HA (Automation)* meldet nur, eine Automation entscheidet. Tasten melden ihr Ereignis immer, auch wenn sie belegt sind.

Der Notfall-Neustart (5× Tippen, dann nach unten wischen) ist vorbelegt und startet die App neu, wenn sie hängt.

</details>
<!-- /help:gestures -->

<a id="local-settings-access"></a>
<details>
<summary>Einstellungen am Display (Sperre, PIN)</summary>

*System › Zugriff und Entitäten › Einstellungen am Display* legt fest, wann sich die Einstellungen an der Wand öffnen lassen:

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

Einstellungsseite am Display › *System › Wartung › Display neu starten*, oder die Gesten-/Tasten-Aktion *Display neu starten*. Läuft per lokalem adb auf dem Display, also auch ohne Verbindung zu Home Assistant. **Beim ersten Mal:** Android fragt *„USB-Debugging zulassen?“*: Haken bei *Von diesem Computer immer zulassen* setzen und einmal *Zulassen* tippen. *App neu starten* startet nur HA Panel neu.

</details>

<details>
<summary>Zoom, Wischen, Zurück-Knopf, Animationen</summary>

- **Zoom** ist ein Faktor auf die Android-Systemdichte (100 % = System). Er ändert die Spaltenzahl von Abschnitts-Ansichten wie ein schmaleres Browserfenster. X2 und X2i gehen bis 170 %.
- **Wischen zwischen Ansichten**: die Seite folgt dem Finger; nach 18 % der Breite loslassen oder schnell wischen. Eine Kerbe oben zeigt die Zielansicht.
- **Zurück-Knopf auf Unterseiten**: ohne Titelleiste bekommen Unterseiten einen runden Zurück-Knopf. Abschalten, wenn das Dashboard eigene hat (Bubble Card, M3-Navigation); **Je Unterseite › Bearbeiten** stellt es je Seite ein.
- **Animationen**: card_mod-`@keyframes`, button-card `spin`, animierte GIF/WebP. Aus spart Strom auf schwachen Displays; im Bildschirmschoner und bei Bildschirm aus pausieren sie ohnehin.

</details>

<details>
<summary>Bereiche der Einstellungsseite am Display</summary>

| Bereich | Inhalt |
|---|---|
| Lokale Steuerung (oben) | eigene Ansicht: Thermostat, Relais schalten, lokale Timer – läuft ohne HA |
| Dashboard und Aussehen | *Aussehen*: Hell/Dunkel, Theme, Nachtmodus, Zoom, Titelleiste · *Bedienung*: Tippton, Lautstärke, Tippfläche, Animationen, Zurück-Knopf |
| Bildschirm | *Ohne Berührung*: automatisch aus, Aus nach · *Aufwecken und wach halten*: Berührung, Annäherung · *Helligkeit* |
| Bildschirmschoner | Schoner jetzt zeigen |
| Benutzer und Modi | Modus und Benutzer wählen (wenn eingerichtet) |
| Live-Aktivitäten und Badges | offene Mitteilungen, stumm, Ton, Position, Wischrichtungen, Leuchtleiste, Live-Badges |
| Gesten und Tasten | Gesten aufnehmen und belegen, Tastenbelegung |
| System | Verbindung und Info, Update, Sprache, Wartung (Neu verbinden, Neustarts, Cache), Erweitert (Android, adb, Protokoll) |

Gleiche Bereiche und Namen wie in HA Panel in Home Assistant. Breite Displays zeigen die Liste links und den Bereich rechts, kleine erst die Liste.

</details>

<a id="local-controls"></a>
<details>
<summary>Lokale Steuerung (Thermostat, Relais, Timer)</summary>

Eigene Ansicht für alles, was ohne Home Assistant auf dem Display läuft. Es erscheint nur, was das Display hat:

- **Thermostat**, wenn es in HA eingeschaltet ist: Soll-Temperatur, Betrieb, *Zeitplan*.
- **Relais**: je freies Relais eine Zeile zum Schalten. Name und Symbol kommen vom Schalter in HA. Ausblenden unter *Hardware und Anwesenheit › Relais und Eingänge › In Lokaler Steuerung*. Das Relais des Thermostats steht als *Heizung* da und lässt sich hier nicht schalten. Das NSPanel Pro Gen2 fehlt, dort schaltet nur die Integration.
- **Timer**: laufende lokale Timer mit *+1 min* und *Stopp*, Schnellstart 1–30 min oder *Eigene…*. Diese Timer laufen in der App und werden HA gemeldet, sobald es erreichbar ist.

Hin kommst du über die oberste Zeile der Einstellungsseite, die Gesten-/Tastenaktion *Lokale Steuerung öffnen*, einen Knopf mit dem Navigationspfad `/<dashboard>/__local` oder von selbst: steht *Hardware und Anwesenheit › Lokale Steuerung › Bei HA-Ausfall* auf *Lokale Steuerung zeigen*, öffnet sie sich nach etwa 2 Minuten ohne HA und schließt, wenn HA zurück ist. Das geht mit und ohne Thermostat; *Bildschirm dafür einschalten* (ab Werk aus) weckt den Bildschirm sofort, sonst steht die Ansicht bereit, sobald jemand das Display weckt. Auch ein Schritt im Assistenten *Display-Grundeinstellungen*. Bedienen geht immer; das Zahnrad und *Zeitplan* folgen der Sperre unter *Einstellungen am Display*.

</details>

<a id="camera-live-view-webrtc"></a>
<details>
<summary>Kamera-Livebild (WebRTC)</summary>

Kameras laufen standardmäßig über HLS: klappt auf jedem Display und in jedem Netz, das Bild ist aber 2–3 Sekunden verzögert. Mit **WebRTC** ist es praktisch live (ab App 3.4.12b3).

- Einschalten je Display unter *Hardware und Anwesenheit › Kamera-Livebild (WebRTC)*, in der App unter *Einstellungen › Hardware*, mit der Schalter-Entität *Kamera-Livebild (WebRTC)* oder im Assistenten *Display-Grundeinstellungen* (Schritt *Kameras*). Ab Werk aus.
- Beim Einschalten lädt das Display einmal ein geprüftes Modul aus dem GitHub-Release (7–12 MB, geprüft gegen die Prüfsumme in der App). *Jetzt laden* holt es sofort, sonst kommt es beim ersten Gebrauch.
- Dann eine Kamera im Vollbild öffnen, die Verbindungs-Pille oben links antippen und *WebRTC* wählen (bei verzerrtem Bild *WebRTC-Kompatibilitätsmodus*). Die Wahl gilt je Kamera und Display. HLS bleibt Standard, klappt WebRTC nicht, geht es mit HLS weiter.
- Ausschalten löscht das Modul; *Löschen* gibt den Speicher frei, ohne WebRTC auszuschalten (es lädt bei Bedarf neu). Beides wirkt ganz nach dem nächsten App-Neustart.
- Kameras, die nur WebRTC anbieten (z. B. manche Klingeln), brauchen es eingeschaltet. Braucht etwa 50–100 MB mehr Speicher, solange ein WebRTC-Bild läuft; kein Gegensprechen.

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
