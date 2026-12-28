# Mitteilungen, Live-Aktivitäten und Live-Badges

Nachrichten, Fortschrittsbalken, Countdowns und Karten an ein Display senden, wie an die Home-Assistant-Companion-App.

![Eine Live-Aktivität wird weggewischt und läuft als pulsierendes Badge in der Badge-Reihe der Ansicht weiter](https://raw.githubusercontent.com/chochb/HA-Panel-Integration/main/docs/images/live-badges.svg)

**Auf dieser Seite:** [Schnellstart](#quick-start) · [Blueprint](#blueprint) · [Tippen und Halten](#tap-and-hold) ·
[Live-Aktivitäten](#live-activities) · [Live-Badges](#live-badges) · [Karten](#cards) · [Alle Felder](#all-fields) ·
[Am Display](#on-the-display) · [Einstellungen](#settings)

<a id="quick-start"></a>
## Schnellstart

1. Jedes Display hat die Aktion `notify.hapanel_<display>` (Companion-App-Format). Für mehrere Displays oder Bereiche `hapanel.notify` nutzen.
2. Eine erste Nachricht senden:
   ```yaml
   action: notify.hapanel_kitchen
   data:
     title: Haustür
     message: Es hat geklingelt
     data:
       tag: doorbell
       notification_icon: mdi:doorbell
   ```
3. Mit demselben `tag` erneut senden aktualisiert sie; `message: clear_notification` (mit dem `tag`) entfernt sie.
4. Ohne YAML: ein Skript aus der [Blueprint](#blueprint) anlegen.

> [!TIP]
> Automationen für `notify.mobile_app_*` funktionieren mit wenigen oder keinen Änderungen.

### Typische Fälle

| Wenn … | dann … |
|---|---|
| die Waschmaschine läuft | Live-Aktivität mit `progress` aus ihrem Sensor, `badge_text: auto` zeigt die Restzeit im Badge |
| es klingelt | `popup: true` + `card` (Kamera) öffnet sofort ein Pop-up |
| Tippen ein Thermostat statt Mehr-Infos zeigen soll | `entity_id: climate.wohnzimmer` + `card: thermostat` |
| die Aktivität das Dashboard nicht verdecken soll | `badge: true`: sie erscheint als Live-Badge |
| sie fertig ist | `end_when` beendet sie von selbst, oder `message: clear_notification` mit demselben `tag` |
| niemand im Raum ist | Live-Aktivitäten warten unsichtbar ([Anwesenheit](Presence.md)) |
| du Ruhe brauchst | Mitteilung halten › stumm (diese, alle oder für eine Weile) |

<a id="blueprint"></a>
## Blueprint: Mitteilungen ohne YAML

Die Integration legt die Skript-Blueprint **HA Panel – Mitteilung, Live-Aktivität oder Karte** selbst an
(*Einstellungen › Automationen & Szenen › Blueprints*). Skript daraus erstellen, ausführen sendet, erneut ausführen
aktualisiert, mit eingeschaltetem *Beenden* verschwindet sie. Textfelder können Vorlagen enthalten, z. B. `{{ states('sensor.waschmaschine_rest') }}`.

1. Blueprints öffnen: [In Home Assistant öffnen](https://my.home-assistant.io/redirect/blueprints/)
2. Die Blueprint wählen und **Skript erstellen** antippen.

| Abschnitt | Felder | Wird zu |
|---|---|---|
| Ziel | Displays oder Bereiche, *Kennung* | Ziel, `tag` |
| Inhalt | Titel, Text, Symbol, Farbe, Wichtigkeit, bleibt stehen, verschwindet nach, Bild, Ton | `title`, `message`, `notification_icon`, `color`, `importance`, `sticky`, `timeout`, `image`, `sound` |
| Live-Aktivität | als Live-Aktivität, Fortschritt aus Entität, Countdown bis, Anzeige (Leiste/Badge), endet von selbst bei Zustand, Text im Live-Badge | `live_update`, `progress`, `chronometer`/`when`, `badge`, `end_when`, `badge_text` |
| Tippen und Halten | Entität, Kartentyp, Karte, Größe der Karte, Karte sofort zeigen, Aktion beim Tippen, Aktion beim Halten | `entity_id`, `card`, `card_size`, `popup`, `tap_action`, `hold_action` |

Der Abschnitt *Tasten und Hervorhebung* ergänzt Timer-Tasten für einen Timer-Namen, eigene `actions`, den Leuchtrand und einen wiederholten Ton.

> [!TIP]
> Blueprint fehlt (z. B. gelöscht)? Home Assistant neu starten oder [hier importieren](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fraw.githubusercontent.com%2Fchochb%2FHA-Panel-Integration%2Fmain%2Fcustom_components%2Fhapanel%2Fblueprints%2Fscript%2Fnotify.yaml).

**Türklingel und Frage:** zwei Automations-Blueprints kommen mit (gleiche Stelle, *Automation erstellen*):
**HA Panel – Türklingel auf den Displays** weckt die Displays und zeigt die Türkamera mit *Öffnen* (startet dein
Skript) und *Fertig*; **HA Panel – Frage an die Displays** stellt eine Frage mit bis zu drei Antworten, jede startet
ihr eigenes Skript. Die erste Antwort an einem Display schließt sie überall.

<a id="tap-and-hold"></a>
## Was Tippen und Halten öffnen

Eine Regel für Banner, Live-Aktivitäten und Live-Badges: **zuerst `tap_action` / `hold_action`, dann die `card`, dann
die `entity_id`** (Mehr-Infos).

| Wo | Tippen | Halten |
|---|---|---|
| Banner | `tap_action`, sonst `card`, sonst die Ansicht mit `entity_id` | `hold_action`, sonst das Stumm-Menü |
| Live-Aktivität (groß) | `tap_action`, sonst `card`, sonst Mehr-Infos von `entity_id` | `hold_action`, sonst das Stumm-Menü |
| Live-Badge (*Tippen auf ein Badge: Aktivität*, Standard) | klappt die Live-Aktivität auf | `card`, sonst Mehr-Infos von `entity_id` |
| Live-Badge (*Tippen auf ein Badge: Entität*) | `card`, sonst Mehr-Infos von `entity_id` | klappt die Live-Aktivität auf |
| Live-Badge im Schoner | wie das Live-Badge; *Tippen im Schoner* entscheidet, ob der Schoner bleibt | – |

Eine Karte ohne `entity_id` geht auch (ab App 3.4.5); vorher öffnete Halten auf ein Badge nur Mehr-Infos.
Mediaplayer und Wetter-Entitäten: siehe *Tippen auf Wiedergabe/Wetter* unter [Live-Badges](#live-badges).

<a id="live-activities"></a>
## Live-Aktivitäten

```yaml
action: notify.hapanel_kitchen
data:
  title: Waschmaschine
  message: noch 40 min
  data:
    tag: washer
    live_update: true
    progress: 60
    progress_max: 100
    notification_icon: mdi:washing-machine
    entity_id: switch.washing_machine
    end_when: {entity_id: sensor.washer_state, state: [off, idle]}
```

- **Fortschritt:** `progress` / `progress_max`. **Countdown:** `chronometer: true` + `when` (Zeitstempel, oder Sekunden mit `when_relative: true`).
- **Aktualisieren:** mit demselben `tag` erneut senden. **Beenden:** `end_when` beendet sie von selbst, sobald die Entität
  einen der Zustände erreicht oder nicht mehr existiert – auch nach einem Neustart von Home Assistant (ab Integration
  3.1.4); sonst `message: clear_notification`. Ohne `timeout` und `end_when` endet eine Live-Aktivität 8 Stunden nach
  der letzten Aktualisierung.
- **Leiste oder Badge:** `badge: true` zeigt sie gleich als Live-Badge (ohne Leiste), `badge: false` immer als Leiste;
  weglassen = Display-Einstellung *Live-Aktivität anzeigen*.
- An alle Displays: `hapanel.notify` mit allen Displays oder Bereichen; jedes Display entscheidet selbst, wie es sie zeigt
  (Badge-Modus, Schoner, [Anwesenheit](Presence.md)).

<a id="voice-timers"></a>

### Sprach-Timer und Timer aus Automationen

- **Sprach-Timer** (*„Stell einen Pizza-Timer auf 5 Minuten“*, ab App 3.4.6) erscheinen von selbst als Live-Aktivität auf dem Display, an dem du gesprochen hast – ohne Automation. Pausieren, Zeit dazu und Abbrechen kommen direkt an. Sie folgen denselben Einstellungen (Leiste oder Badge, Schoner, Anwesenheit).
- **Läuft ein Sprach-Timer ab**, schickt die Integration eine Live-Mitteilung an das Display, an dem er gestellt wurde – nur zur Info, ohne Tasten: abgelaufen ist fertig (verlängern geht, solange er läuft). Antippen oder Wegwischen bestätigt sie; dann verschwindet sie auf allen Displays und `mobile_app_notification_cleared` kommt einmal mit `tag: timer_<letzte 8 Zeichen der Timer-ID>` – z. B. um ein Klingel-Skript auf HomePods oder dem Fernseher zu beenden. Einstellungen: *Timer & Live-Aktivitäten › Timer › Mitteilung bei Timer-Ende* (an), *Ton bei Timer-Ende*, *Klingeln bei Timer-Ende* (kurz oder bis zur Bestätigung) und *Leuchtrand am Timer-Ende* (aus). Meldet deine eigene Automation abgelaufene Timer auch, lass dort das Display weg, an dem der Timer gestellt wurde, sonst erscheint er doppelt.
- **Laufenden Sprach-Timer ändern** (ab App 3.4.6, Integration 3.2.7): Tippen auf seine Live-Aktivität (Leiste, aufgeklapptes Badge oder im Schoner) zeigt *+5 Min*, *Restzeit …* (Schieberegler, setzt die verbleibende Zeit), *Pause*/*Fortsetzen* und *Stopp*. Die Tasten ändern den laufenden Timer selbst; das Ereignis `mobile_app_notification_action` kommt wie gewohnt mit `tag: voice_timer:<id>`. *Pause*/*Fortsetzen* ab App 3.4.7, Integration 3.2.8 (auch bei gespiegelten Timern anderer Displays).
- **Ton bei Timer-Ende:** *Timer & Live-Aktivitäten › Timer › Ton bei Timer-Ende* – *Aus*, *Systemton*, *Wecker* oder einer der Aktivwort-Töne – dreimal oder bis zur Bestätigung. Per Augen-Symbol auch als Auswahl-Entität im Gerät, z. B. um ihn per Automation auszuschalten, wenn niemand da ist. Timer klingeln auch bei stummen Mitteilungen (*Nicht stören*, *Schlafen*); still je Modus: im Modus den Ton auf *Aus* stellen (Integration 3.2.8, App 3.4.7, siehe [Modi](Modes.de.md)).
- **Timer-Helfer** (`timer.*`), die Automationen oder Skripte starten, erscheinen nicht von selbst. Für sie schickst du eine Live-Aktivität mit eigenem `tag` (Countdown mit `chronometer: true` + `when`), an ein Display oder mehrere.
- Für einen Sprach-Timer keine zusätzliche Live-Aktivität schicken – er stünde sonst doppelt da.
- Ein Sprach-Timer, der an einem anderen Satelliten gestellt wird (z. B. Lautsprecher in einem anderen Raum), erscheint nicht am Panel.

<a id="timers"></a>

### Timer ohne Sprache, auf anderen Displays und aus Automationen

Integration ab 3.2.7, App ab 3.4.6. Alle Timer-Einstellungen stehen im Bereich *Timer & Live-Aktivitäten*, Karte *Timer* (vorher *Sprache › Anzeige*).

- **Eine Timer-Liste je Display (Integration 3.2.8b3+, App 3.4.7b5+, Home Assistant 2026.12+):** jedes Display hat eine Timer-Liste (`timer_list.<display>_timer`; im ESPHome-Modus die des ESPHome-Geräts). Sie ist die zentrale Stelle für alle Timer: Sprache, Automationen und Skripte (`timer_list.create_timer` mit der Timer-Liste des Displays oder `hapanel.start_timer`), Geste, Taste und Einstellungsseite legen ihre Timer dort an, HA Panel zeigt sie nach den Einstellungen dieser Karte. Timer vom Display erscheinen so auch in Timer-Karten und auf dem Handy. Wie ESPHome-Timer liegen sie im Speicher von Home Assistant (nach einem Neustart weg). Nur ohne Timer-Liste oder ohne Verbindung startet die App einen lokalen Timer.
- **Tippen auf den Timer** (je Display): *Tasten zeigen* (Standard: *+5 Min*, *Restzeit …*, *Pause*/*Fortsetzen*, *Stopp*), *Karte als Pop-up* (`timer-list`, `custom:m3-timer-card` oder eine andere Karte des Dashboards mit Timer-Liste – Einstellungen von der ersten Karte dieses Typs), *Seite öffnen* oder *Mehr-Infos* (die Timer-Liste).
- **Starten ohne Sprache:** Gesten- oder Tastenfunktion *Timer starten* (*Gesten und Tasten*) oder *Timer starten* auf der Einstellungsseite des Displays. Ein Schieberegler wählt die Dauer.
- **Lokale Timer laufen in der App:** auch ohne Verbindung zu Home Assistant, sie überstehen einen App-Neustart und sehen genau aus wie Sprach-Timer – Live-Aktivität mit *+5 Min*, *Restzeit …*, *Pause*/*Fortsetzen* und *Stopp*. Die Ablaufmeldung folgt den Timer-Einstellungen des Displays (Mitteilung, Ton, Klingeln, Leuchtrand).
- **Timer anderer Displays zeigen:** mit dieser Option zeigt ein Display auch die Timer, die auf anderen Displays laufen – gleiche Live-Aktivität, gleiche Tasten, darunter der Name des Displays. Die Tasten ändern den Timer dort, wo er läuft. Beim Ablauf zeigt jedes Display die Meldung nach seinen eigenen Einstellungen; Bestätigen an einem Display räumt sie überall ab.
- **Aus Automationen und Skripten:** die Aktion `hapanel.start_timer` (*Timer starten*) mit Displays oder Bereichen, `duration` und optional `name` startet denselben lokalen Timer. Ab Integration 3.2.8b3 kommt er in die Timer-Liste des Displays (siehe oben).
- **Ereignis `hapanel_timer_finished`:** kommt, wenn ein Display-Timer abläuft (lokal oder Sprache), mit `device_id`, `display`, `timer_name`, `duration` (s), `source` (`local` oder `voice`), `timer_id` und `tag` (Kennung der Ablaufmeldung, für `clear_notification`).
- **Blueprint *HA Panel – Timer*:** beide Teile sind optional. *Timer starten*: ein beliebiger Auslöser (Taster, Zigbee-Fernbedienung, Uhrzeit) startet einen Timer auf den gewählten Displays. *Timer abgelaufen*: eigene Aktionen (z. B. Ton auf Lautsprechern), optional nur für bestimmte Displays oder Timer-Arten, danach Ablaufmeldung nach einigen Sekunden abräumen.

<!-- help:live-badges -->
<a id="live-badges"></a>

## Live-Badges

![Live-Badges](../images/wiki/help/badges.de.svg)

Live-Aktivitäten (z. B. Waschmaschine, Wiedergabe) erscheinen am Rand als Leuchtbalken. Weggewischt landen sie als leuchtendes Badge in der Badge-Leiste der Ansicht.

Einsortieren: wo das Live-Badge zwischen den vorhandenen Badges steht – links vor dem ersten, mittig oder rechts nach dem letzten. Anzeigen auf: alle Seiten oder nur ausgewählte. Badge-Leiste einblenden: hat eine Seite keine Badges, wird eine Leiste nur für Live-Badges eingeblendet (ohne Aktivität unsichtbar).

<!-- /help:live-badges -->

- **Nach oben, rechts oder ganz nach links wischen** macht eine Live-Aktivität zum Badge (halb nach links zeigt weiter
  *Stumm* und *Löschen*). Hat die Ansicht keine Badges, erscheint eine Badge-Leiste nur für die Live-Badges.
- Der Rand pulsiert sanft in der `color` der Mitteilung. Aktualisierungen mit demselben `tag` ändern das Badge;
  `clear_notification` entfernt es.
- **Text im Badge** (`badge_text`, ab App 3.4.5):

  | `badge_text` | Badge zeigt | Beispiel |
  |---|---|---|
  | nicht gesetzt | Symbol, Titel und Fortschritt | Symbol, „Waschmaschine · 60 %“ |
  | `auto` | nur den Wert: Restzeit des Countdowns, sonst Fortschritt, sonst nur das Symbol | Symbol, „42 min“ / „1:05 h“ / „60 %“ |
  | `""` (leer) | nur das Symbol | Symbol |
  | beliebiger Text | diesen Text | Symbol, „180 °C“ |

- **Wiedergabe und Wetter:** ist `entity_id` ein Mediaplayer oder eine Wetter-Entität, bestimmen `card` (mit `popup`)
  oder `clickAction`, was Tippen öffnet; ohne sie Mehr-Infos. *Tippen auf Wiedergabe* und *Tippen auf Wetter*
  (*Bildschirmschoner* › *Wiedergabe* / *Wetter*: Karte als Pop-up, Seite oder Mehr-Infos) gelten nur im Schoner.

Je Display in Home Assistant (Seitenleiste *HA Panel* › Display › **Live-Badges**):

| Einstellung | Optionen |
|---|---|
| Live-Aktivität anzeigen | **als Leiste** (Standard: groß oben, Wischen macht sie zum Badge) / **als Badge** (gleich als Badge, verschwindet mit dem Ende der Aktivität) |
| Im Bildschirmschoner | an (Standard) / aus – laufende Live-Aktivitäten erscheinen oben im Schoner als Badges |
| Tippen im Schoner | **Schoner bleibt** (Details über dem Schoner) / **Schoner beenden** (danach Details im Dashboard) |
| Einzeilig (Schoner) | aus (Standard) / an – alle Badges in einer Zeile; passen sie mit Text nicht hinein, nur Symbole (ab App 3.4.5) |
| Modus-Symbol | Symbol des aktiven Modus (z. B. Nicht stören) links in der Badge-Leiste des Schoners |
| Badge-Leiste | Seiten, Leiste auf Seiten ohne Badges einblenden, Einsortieren (links / mittig / rechts) |
| Tippen auf ein Badge | **Aktivität** (Standard: Tippen klappt auf, Halten öffnet Karte/Entität) / **Entität** (vertauscht) |

Unter *Bildschirmschoner › Wiedergabe › Ansicht „Wiedergabe läuft“* legst du fest, wo Live-Badges stehen, während Musik
läuft: **oberer Rand** (Standard), **unterer Rand** oder **unter Uhr und Wetter**; Uhr, Wetter und Cover weichen aus (ab App 3.4.5).
Mit [Anwesenheit](Presence.md) kann ein Display Live-Aktivitäten und Badges ausblenden, solange niemand da ist.

<a id="cards"></a>
## Karten in Mitteilungen

`card` nimmt eine Karte wie im Dashboard, eine Liste von Karten (als Stapel) oder – ab App 3.4.5 – **nur den
Kartentyp**. Eine Karte ohne `entity` bekommt die `entity_id` der Mitteilung; so öffnet sich die Entität als
Thermostat-Karte statt als Mehr-Infos:

```yaml
data:
  tag: heating
  entity_id: climate.living_room
  card: thermostat          # oder custom:mushroom-climate-card, tile, …
```

Ganze Karte mit Kamera, die sofort aufgeht:

```yaml
action: notify.hapanel_living_room_wall_display_xl
data:
  title: Haustür
  message: Jemand ist an der Tür
  data:
    tag: door
    importance: high
    popup: true             # öffnet beim Eintreffen; mit timeout schließt es zusammen mit der Mitteilung
    card_size: wide         # normal (Standard), wide, fullscreen
    card:
      type: picture-entity
      entity: camera.front_door
```

<a id="all-fields"></a>
<details>
<summary>Alle <code>data</code>-Felder</summary>

| Feld | Wirkung |
|---|---|
| `tag` | ersetzt eine Mitteilung mit gleichem Tag; nötig für `clear_notification` und Live-Aktualisierungen |
| `notification_icon`, `color` | Symbol und Farbe des Banners |
| `image` | Bild im Banner (HA-Pfad oder URL) |
| `actions` | Tasten (`action`, `title`, `uri`); Drücken feuert `mobile_app_notification_action` wie die Companion-App |
| `actions` → `behavior: duration` | die Taste öffnet erst eine kleine Karte mit Laufzeit-Schieberegler; das Ereignis enthält dann zusätzlich `duration` (Sekunden) (ab App 3.4.6) |
| `actions` → `HAPANEL_TIMER_ADD` / `HAPANEL_TIMER_DONE` | Timer-Tasten: neuer Timer mit Namen `timer_name` am `timer_list` des Displays (Dauer aus `duration` der Taste oder vom Schieberegler) / nur quittieren; die Mitteilung verschwindet auf allen Displays mit gleichem `tag`, das Ereignis kommt wie immer. Optional wählt `timer_entity` das `timer_list` (ab Integration 3.2.7) |
| `actions_visible` | `true` zeigt die Tasten gleich statt erst beim Halten |
| `edge_glow` | `true` oder eine Farbe: der Bildschirmrand pulsiert, solange die Mitteilung offen ist (nicht eingeklappt) |
| `sound_repeat` | Ton _n_-mal (alle 3 s), solange die Mitteilung offen ist |
| `sticky`, `timeout` | bleibt bis zum Wegwischen / verschwindet nach _n_ Sekunden |
| `importance` / `priority` | `high` klingelt auch, wenn der Ton auf *nur wichtige* steht |
| `sound` | `true` / `false` je Mitteilung |
| `sound` | auch als Name: `alarm` (Weckton, ca. 3 s) oder `blip` / `chime` / `computer` / `robot` / `click` (Aktivwort-Töne; ab App 3.4.6) |
| `live_update`, `progress`, `progress_max` | Live-Aktivität mit Fortschrittsbalken |
| `chronometer`, `when`, `when_relative` | Live-Aktivität mit Countdown |
| `badge` | `true` = gleich als Live-Badge, `false` = immer als Leiste; weglassen = Display-Einstellung |
| `badge_text` | Text im Live-Badge: `auto` = nur der Wert (Restzeit, sonst %), `""` = nur Symbol, sonst dieser Text; weglassen = Titel und Fortschritt (ab App 3.4.5) |
| `end_when` | `{entity_id: sensor.waschmaschine, state: [off, idle]}` beendet die Live-Aktivität bei einem dieser Zustände oder wenn die Entität fehlt, auch nach einem Neustart (ab Integration 3.1.4) |
| `tap_action`, `hold_action` | wie im Dashboard: `navigate`, `more-info`, `toggle`, `perform-action`, `url`; oder `clickAction` / `longClickAction` als Text (Pfad, `entityId:<id>`, `#pop-up`) |
| `entity_id` (oder `clickAction: entityId:<id>`) | Entität für Tippen/Halten: Mehr-Infos, oder in die `card` eingesetzt |
| `card` | Karte, Liste von Karten oder nur der Kartentyp (ab App 3.4.5); siehe [Karten](#cards) |
| `card_size` | Größe des Pop-ups: `normal` (Standard), `wide`, `fullscreen` |
| `popup` | `true` öffnet das Karten-Pop-up gleich beim Eintreffen – mit `timeout` schließt es zusammen mit der Mitteilung (ab App 3.3.2b2) |

Sondernachrichten: `clear_notification` (mit `data.tag`), `command_screen_on`, `command_screen_off`.
Wegwischen einer Mitteilung feuert `mobile_app_notification_cleared`.
Ist ein Display offline, hält HA die Mitteilungen und stellt sie beim Wiederverbinden zu.

`hapanel.notify` nimmt Displays (`device_id`) oder Bereiche (`area_id`) und dieselben `message`, `title` und `data` wie
`notify.hapanel_*`.

</details>

<a id="on-the-display"></a>
<details>
<summary>Am Display: Stapel, Wischen, Stumm</summary>

- Banner erscheinen oben in deinem Theme. Mehrere offene **stapeln sich wie bei iOS**; Tippen auf den Stapel klappt ihn
  auf (Anzahl, *weniger*, *alle löschen*).
- Versteckte Live-Aktivitäten werden Live-Badges. Mit Live-Badges aus leuchtet stattdessen eine **Leuchtleiste** am
  oberen Rand (Puls, Glühen, Linie oder aus); Tippen oder nach unten Wischen zeigt sie wieder.
- **Halb nach links wischen** für *Stumm* und *Löschen*. Normale Mitteilungen: ganz nach links löscht, oben/unten/rechts
  blendet nur aus. Live-Aktivitäten: oben, rechts oder ganz links klappt sie zum Badge zu.
- Eine Mitteilung (ohne `hold_action`) **halten** zum Stummschalten: diese, alle laufenden, oder alle für 15 min, 1 h,
  4 h oder bis 7 Uhr. Stumm = kein Banner, kein Ton, kein Wecken.

</details>

<a id="settings"></a>
<details>
<summary>Einstellungen</summary>

Am Display: Einstellungsseite › **Mitteilungen** (Position oben/Mitte/unten, Abstand zum Rand, Wischrichtungen, Ton
aus/wichtige/immer, bei Mitteilung (nichts/Schoner/Dashboard, wichtige wecken immer), Anzeigedauer, Stil der
Leuchtleiste, Testton, Live-Badges an/aus, alle Ansichten oder Startseite, Position).
In HA: Schalter *Mitteilungen stumm*, Sensor *Mitteilungen* (Anzahl offener Mitteilungen).

</details>
