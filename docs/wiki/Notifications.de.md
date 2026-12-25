# Mitteilungen, Live-Aktivitäten und Live-Badges

Nachrichten, Fortschrittsbalken, Countdowns und Karten an ein Display senden, wie an die Home-Assistant-Companion-App.

![Eine Live-Aktivität wird weggewischt und läuft als pulsierendes Badge in der Badge-Reihe der Ansicht weiter](https://raw.githubusercontent.com/chochb/HA-Panel-Integration/main/docs/images/live-badges.svg)

## Einrichten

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
3. Für eine **Live-Aktivität** `live_update: true` und `progress` (oder einen Countdown) ergänzen; mit demselben `tag` erneut senden, um sie zu aktualisieren.
4. Ohne YAML: ein Skript aus der Blueprint **HA Panel – Mitteilung, Live-Aktivität oder Karte** anlegen ([Blueprint](Notifications.md#blueprint)).

> [!TIP]
> Automationen für `notify.mobile_app_*` funktionieren mit wenigen oder keinen Änderungen.

<a id="blueprint"></a>
## Blueprint: Mitteilungen ohne YAML

Die Integration legt die Skript-Blueprint **HA Panel – Mitteilung, Live-Aktivität oder Karte** selbst an. Du findest sie unter *Einstellungen › Automationen & Szenen › Blueprints*.

1. Blueprints öffnen: [In Home Assistant öffnen](https://my.home-assistant.io/redirect/blueprints/)
2. Die Blueprint wählen und **Skript erstellen** antippen.
3. Displays oder Bereiche wählen, dann Titel, Text, Symbol und Farbe ausfüllen. Optional: Live-Aktivität (Fortschritt aus einem %-Sensor oder Countdown zu einem Zeitpunkt), eine Entität oder eine Karte als Pop-up.
4. Speichern und das Skript ausführen. Erneut ausführen aktualisiert die Mitteilung; mit eingeschaltetem *Beenden* verschwindet sie.

Das Skript lässt sich in Automationen wie jede andere Aktion nutzen. Textfelder können Vorlagen enthalten, z. B. `{{ states('sensor.waschmaschine_rest') }}`.

> [!TIP]
> Blueprint fehlt (z. B. gelöscht)? Home Assistant neu starten oder [hier importieren](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fraw.githubusercontent.com%2Fchochb%2FHA-Panel-Integration%2Fmain%2Fcustom_components%2Fhapanel%2Fblueprints%2Fscript%2Fnotify.yaml).

## Blueprints: Türklingel und Frage an die Displays

Ab Integration 3.2.0 kommen zwei Automations-Blueprints mit (gleiche Stelle, *Automation erstellen*):

- **HA Panel – Türklingel auf den Displays**: Klingelt es, wachen die gewählten Displays auf, spielen den Mitteilungston und zeigen die Türkamera als Pop-up mit **Öffnen** (startet ein Skript deiner Wahl, z. B. Türöffner) und **Fertig**. Eine Antwort an einem Display schließt es auf allen; ohne Antwort verschwindet es nach der eingestellten Zeit.
- **HA Panel – Frage an die Displays**: bei einem beliebigen Auslöser eine Frage mit bis zu drei Antworten, z. B. *„Garage ist seit 10 Minuten offen – schließen?“*. Jede Antwort startet ihr eigenes Skript. Die erste Antwort an einem Display schließt die Frage überall.

## Typische Fälle

| Wenn … | dann … |
|---|---|
| die Waschmaschine läuft | Live-Aktivität mit `progress` aus ihrem Sensor, `entity_id` für Tippen |
| es klingelt | `popup: true` + `card` (Kamera) öffnet sofort ein Pop-up |
| die Aktivität das Dashboard nicht verdecken soll | `badge: true`: sie erscheint als Live-Badge |
| sie fertig ist | `message: clear_notification` mit demselben `tag` |
| niemand im Raum ist | Live-Aktivitäten warten unsichtbar ([Anwesenheit](Presence.md)) |
| du eine Live-Aktivität wegwischst | läuft sie als Badge weiter; Badge tippen zeigt sie wieder |
| du Ruhe brauchst | Mitteilung halten › stumm (diese, alle oder für eine Weile) |

<!-- help:live-badges -->
<a id="live-badges"></a>

## Live-Badges

![Live-Badges](../images/wiki/help/badges.de.svg)

Live-Aktivitäten (z. B. Waschmaschine, Wiedergabe) erscheinen am Rand als Leuchtbalken. Weggewischt landen sie als leuchtendes Badge in der Badge-Leiste der Ansicht.

Einsortieren: wo das Live-Badge zwischen den vorhandenen Badges steht – links vor dem ersten, mittig oder rechts nach dem letzten. Anzeigen auf: alle Seiten oder nur ausgewählte. Badge-Leiste einblenden: hat eine Seite keine Badges, wird eine Leiste nur für Live-Badges eingeblendet (ohne Aktivität unsichtbar).

<!-- /help:live-badges -->

<details>
<summary>Alle <code>data</code>-Felder</summary>

| Feld | Wirkung |
|---|---|
| `tag` | ersetzt eine Mitteilung mit gleichem Tag; nötig für `clear_notification` und Live-Updates |
| `notification_icon`, `color` | Symbol und Farbe des Banners |
| `image` | Bild im Banner (HA-Pfad oder URL) |
| `actions` | Tasten (`action`, `title`, `uri`); Drücken löst wie in der Companion App `mobile_app_notification_action` aus |
| `sticky`, `timeout` | bleibt bis zum Wegwischen / verschwindet nach _n_ Sekunden |
| `importance` / `priority` | `high`-Mitteilungen klingen auch, wenn der Ton auf *nur wichtige* steht |
| `sound` | `true` / `false` je Mitteilung |
| `live_update`, `progress`, `progress_max` | Live-Aktivität mit Fortschrittsbalken |
| `chronometer`, `when`, `when_relative` | Live-Aktivität mit Countdown |
| `badge_text` | Text im Live-Badge neben dem Symbol: `auto` = nur der Wert (Restzeit des Countdowns wie `42 min` / `1:05 h`, sonst Fortschritt in %), leer (`""`) = nur Symbol, sonst dieser Text (z. B. `180 °C`); weglassen = Titel und Fortschritt (ab App 3.4.5) |
| `end_when` | `{entity_id: sensor.waschmaschine, state: [off, idle]}` beendet die Live-Aktivität von selbst, sobald die Entität einen dieser Zustände erreicht oder nicht mehr existiert – auch nach einem Home-Assistant-Neustart, wenn die Automation mit dem `clear_notification` abgebrochen wurde (Integration ab 3.1.4). Ohne `timeout` und ohne `end_when` endet eine Live-Aktivität 8 Stunden nach ihrer letzten Aktualisierung |
| `tap_action`, `hold_action` | wie im Dashboard: `navigate`, `more-info`, `toggle`, `perform-action`, `url`; oder `clickAction` / `longClickAction` als Text (Pfad, `entityId:<id>`, `#pop-up`) |
| `entity_id` (oder `clickAction: entityId:<id>`) | Tippen öffnet die Ansicht mit der Entität und ihren Mehr-Infos-Dialog |
| `card` | eine Kartenkonfiguration wie im Dashboard, oder eine Liste von Karten: Tippen auf die Mitteilung zeigt sie als Pop-up |
| `card_size` | Größe dieses Pop-ups: `normal` (Standard), `wide`, `fullscreen` |
| `popup` | `true` öffnet das Karten-Pop-up sofort beim Eintreffen – mit `timeout` schließt es zusammen mit der Mitteilung (App ab 3.3.2b2) |

Sondernachrichten: `clear_notification` (mit `data.tag`), `command_screen_on`, `command_screen_off`.
Wegwischen einer Mitteilung löst `mobile_app_notification_cleared` aus.

Ist ein Display offline, bleiben Mitteilungen in HA und werden beim Wiederverbinden zugestellt.

</details>

<details>
<summary>Beispiele Live-Aktivität</summary>

```yaml
action: notify.hapanel_kitchen
data:
  title: Washing machine
  message: 40 min left
  data:
    tag: washer
    live_update: true
    progress: 60
    progress_max: 100
    notification_icon: mdi:washing-machine
```

Mit demselben `tag` erneut senden aktualisiert sie; `message: clear_notification` beendet sie.

`entity_id` ergänzen (z. B. `switch.washing_machine`), damit Tippen auf das Live-Badge diese Entität öffnet.

Live-Aktivität, die **sofort als Badge** erscheint (ohne Leiste), unabhängig von der Display-Einstellung:

```yaml
action: notify.hapanel_kitchen
data:
  title: Washing machine
  message: 40 min left
  data:
    tag: washer
    live_update: true
    badge: true          # true = sofort als Badge, false = immer als Leiste; weglassen = Display-Einstellung
    progress: 60
    progress_max: 100
    notification_icon: mdi:washing-machine
    entity_id: switch.washing_machine
```

An alle Displays senden: `hapanel.notify` mit allen Displays oder Bereichen; jedes Display entscheidet selbst, wie es sie
zeigt (Badge-Modus, Schoner, [Anwesenheit](Presence.md)).

</details>

<details>
<summary>Beispiel Karten-Pop-up</summary>

```yaml
action: notify.hapanel_living_room_wall_display_xl
data:
  title: Front door
  message: Someone is at the door
  data:
    tag: door
    importance: high
    popup: true
    card:
      type: picture-entity
      entity: camera.front_door
```

</details>

<details>
<summary>Aktion <code>hapanel.notify</code> und Blueprint</summary>

`hapanel.notify` nimmt Displays (`device_id`) oder Bereiche (`area_id`) als Ziel und dieselben `message`, `title` und
`data` wie `notify.hapanel_*`: praktisch für mehrere Displays auf einmal.

Die Integration legt außerdem die Skript-Blueprint **HA Panel – Mitteilung, Live-Aktivität oder Karte** unter
*Einstellungen › Automationen & Szenen › Blueprints* ab. Daraus ein Skript anlegen, Displays wählen und Titel, Text,
Symbol, Farbe, Live-Aktivität (Fortschritt aus einem Sensor in %, Countdown zu einem Zeitstempel-Sensor), Entität und
Karte ausfüllen. Skript erneut ausführen aktualisiert die Mitteilung; mit dem Feld *Beenden* wird sie entfernt.
Textfelder können Templates enthalten.

</details>

<details>
<summary>Live-Badges</summary>

Eine weggewischte Live-Aktivität verschwindet nicht: sie läuft als **Live-Badge** in der Badge-Reihe oben in der
Ansicht weiter, neben deinen normalen Badges:

- **Nach oben, rechts oder ganz nach links** wischen macht aus einer Live-Aktivität ein Badge. (Halb nach links zeigt
  weiterhin *Stumm* und *Löschen*.)
- Das Badge zeigt Symbol, Titel und Fortschritt in %; sein Rand pulsiert sanft in der `color` der Mitteilung. Mit `data.badge_text` zeigt es nur den Wert (`auto`), nur das Symbol (`""`) oder eigenen Text. Bringt die Mitteilung `data.card` mit, öffnet Halten auf das Badge (bzw. Tippen bei *Tippen = Entität*) diese Karte statt Mehr-Infos.
- Hat die Ansicht keine Badges, wird die Badge-Reihe nur für Live-Badges gezeigt und nach dem Ende wieder ausgeblendet.
- **Tippen:** zeigt die Live-Aktivität wieder. **Halten**, oder Tippen auf die Live-Aktivität selbst, öffnet den
  Mehr-Infos-Dialog von `data.entity_id` als Pop-up. In HA (*Live-Badges* › *Tippen auf ein Badge*) lässt sich das
  tauschen: Tippen = Entität, Halten = Aktivität.
- **Wiedergabe und Wetter** (App 3.3.6 / Integration 3.1.5): Ist `data.entity_id` ein Mediaplayer oder eine Wetter-Entität, bestimmen `data.card` (mit `popup`) oder `clickAction` in der Mitteilung, was Tippen öffnet; ohne sie öffnet Tippen Mehr-Infos. *Tippen auf Wiedergabe* und *Tippen auf Wetter* (*Bildschirmschoner* › *Wiedergabe* / *Wetter*: Karte als Pop-up, Seite oder Mehr-Infos) gelten nur im Bildschirmschoner.
- Updates mit demselben `tag` aktualisieren das Badge; `clear_notification` entfernt es.

Am Display (Einstellungsseite › *Mitteilungen*):

| Einstellung | Optionen |
|---|---|
| Live-Badges | an (Standard) / aus – aus: versteckte Aktivitäten zeigt wie früher die Leuchtleiste |
| Zeigen auf | allen Ansichten (Standard) / nur Startseite |
| Position | Mitte (Standard) / links vom ersten Badge / rechts vom letzten Badge |

Je Display in Home Assistant (Seitenleiste *HA Panel* › Display › **Live-Badges**):

| Einstellung | Optionen |
|---|---|
| Live-Aktivität zeigen | **Als Leiste** (Standard: erscheint groß oben, Wischen macht ein Badge daraus) / **Als Badge** (erscheint sofort als Badge und verschwindet mit dem Ende der Aktivität; Tippen öffnet sie groß) |
| Im Schoner | aus (Standard) / an – laufende Live-Aktivitäten erscheinen als Badges oben im Schoner |
| Tippen im Schoner | **Schoner bleibt** (Details über dem Schoner) / **Schoner beenden** (wie jede Berührung, dann Details auf dem Dashboard) |

`data.badge` in einer Mitteilung überschreibt *Live-Aktivität zeigen* für diese eine Aktivität. Mit
[Anwesenheit](Presence.md) kann ein Display Live-Aktivitäten und Badges auch ausblenden, solange niemand da ist.

</details>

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

<details>
<summary>Einstellungen</summary>

Am Display: Einstellungsseite › **Mitteilungen** (Position oben/Mitte/unten, Abstand zum Rand, Wischrichtungen, Ton
aus/wichtige/immer, bei Mitteilung (nichts/Schoner/Dashboard, wichtige wecken immer), Anzeigedauer, Stil der
Leuchtleiste, Testton, Live-Badges an/aus, alle Ansichten oder Startseite, Position).
In HA: Schalter *Mitteilungen stumm*, Sensor *Mitteilungen* (Anzahl offener Mitteilungen).

</details>
