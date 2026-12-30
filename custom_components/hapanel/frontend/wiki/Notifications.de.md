# Mitteilungen, Timer und Live-Aktivitäten

Nachrichten, Fortschrittsbalken, Countdowns und Karten an ein Display schicken, wie an die Home-Assistant-Companion-App. Timer per Sprache, Geste oder Automation erscheinen genauso.

![Eine Live-Aktivität wird weggewischt und läuft als pulsierendes Badge weiter](../images/wiki/live-badges.de.svg)

<a id="quick-start"></a>
## Einrichten

![Bereich Timer & Live-Aktivitäten in HA Panel](../images/wiki/badges-setup.de.jpg)

1. **HA Panel** › Display › Bereich **Timer & Live-Aktivitäten**.
2. Karte **Timer**: was Tippen auf einen Timer tut, Ton und Mitteilung bei Ende.
3. Karte **Live-Badges**: Live-Aktivitäten als Leiste oder Badge, nur bei Anwesenheit.
4. Erste Nachricht mit der Aktion `notify.hapanel_<display>` schicken (mehrere Displays oder Bereiche: `hapanel.notify`):
   ```yaml
   action: notify.hapanel_kueche
   data:
     title: Haustür
     message: Es hat geklingelt
     data:
       tag: klingel
       notification_icon: mdi:doorbell
   ```
5. Mit demselben `tag` erneut senden = aktualisieren; `message: clear_notification` (mit `tag`) entfernt sie.
6. Kein YAML? Ein Skript aus der [Blueprint](#blueprint) erstellen.

Automationen für `notify.mobile_app_*` funktionieren mit wenigen oder ohne Änderungen.

## Typische Fälle

| Ich möchte … | So geht's |
|---|---|
| die Restzeit der Waschmaschine | Live-Aktivität mit `progress`, `badge_text: auto` |
| beim Klingeln sofort die Türkamera | `popup: true` + `card` (Kamera), oder Blueprint *Türklingel* |
| beim Tippen eine Thermostat-Karte statt Mehr-Infos | `entity_id: climate.wohnzimmer` + `card: thermostat` |
| dass die Aktivität das Dashboard nicht verdeckt | `badge: true` (Live-Badge) |
| dass sie von selbst endet | `end_when` mit den End-Zuständen |
| einen Küchentimer ohne Sprache | Geste/Taste *Timer starten* oder `hapanel.start_timer` |
| beim Klingeln eine Ansicht oder die Türkamera | `hapanel.navigate` oder `hapanel.show_camera`, siehe [unten](#navigate-camera) |
| eine Weile Ruhe | Mitteilung halten › stumm, oder ein [Modus](Modes.md) |

<a id="navigate-camera"></a>
## Ansicht oder Kamera aus einer Automation zeigen

Zwei Aktionen (Integration 3.2.9b1, App 3.4.8b3) für Displays oder Bereiche. Beide schalten den Bildschirm ein.

```yaml
# Ansicht öffnen, nach 2 Minuten zurück, wo das Display vorher war
action: hapanel.navigate
data:
  device_id: <Display>
  path: /dashboard-home/sicherheit   # oder nur "sicherheit" für eine Ansicht des Display-Dashboards
  return_after: "00:02:00"

# Live-Bild einer Kamera als Vollbild über der aktuellen Ansicht
action: hapanel.show_camera
data:
  area_id: flur
  entity_id: camera.klingel
  duration: "00:02:00"   # optional, ohne bleibt das Bild, bis jemand tippt
  tag: tuer              # optional
```

Bei `show_camera` bleibt das Dashboard darunter, wie es ist. Tippen auf das Bild schließt es. Ein neuer Aufruf ersetzt das Bild; `notify` mit der Nachricht `clear_notification` und gleichem `tag` schließt es, z. B. wenn die Tür geöffnet wurde. Das Bild kommt wie in Kamerakarten über HLS, also einige Sekunden hinter live.

<a id="blueprint"></a>
## Blueprints: ohne YAML

Die Integration bringt diese Blueprints selbst mit (*Einstellungen › Automationen & Szenen › Blueprints*, [öffnen](https://my.home-assistant.io/redirect/blueprints/)):

| Blueprint | Erstellt | Macht |
|---|---|---|
| **HA Panel – Mitteilung, Live-Aktivität oder Karte** | Skript | Mitteilung, Live-Aktivität oder Karte; erneut ausführen = aktualisieren, mit *Beenden* = entfernen |
| **HA Panel – Türklingel auf den Displays** | Automation | weckt die Displays, zeigt die Türkamera mit *Öffnen* und *Fertig* |
| **HA Panel – Frage an die Displays** | Automation | Frage mit bis zu drei Antworten, jede startet ein Skript |
| **HA Panel – Timer** | Automation | startet Timer (Taster, Fernbedienung, Uhrzeit) und/oder reagiert auf abgelaufene Timer |

In **HA Panel** steht jeder Blueprint auch dort, wo man ihn braucht: Bereich **Timer & Live-Aktivitäten**, Karte **Blueprints** (Mitteilung, Türklingel, Frage) und Karte **Timer** (Zeile *Blueprint*). Die Zeile zeigt, ob er schon verwendet wird; *Öffnen* führt zu den Blueprints in Home Assistant, *Anzeigen* listet die Automationen oder Skripte, die ihn schon nutzen.

Textfelder nehmen Templates, z. B. `{{ states('sensor.waschmaschine_rest') }}`. Blueprint fehlt? Home Assistant neu starten oder [importieren](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fraw.githubusercontent.com%2Fchochb%2FHA-Panel-Integration%2Fmain%2Fcustom_components%2Fhapanel%2Fblueprints%2Fscript%2Fnotify.yaml).

<a id="live-activities"></a>
## Live-Aktivitäten

```yaml
action: notify.hapanel_kueche
data:
  title: Waschmaschine
  message: noch 40 min
  data:
    tag: waschmaschine
    live_update: true
    progress: 60
    progress_max: 100
    notification_icon: mdi:washing-machine
    entity_id: switch.waschmaschine
    end_when: {entity_id: sensor.waschmaschine_status, state: [off, idle]}
```

| Feld | Wirkung |
|---|---|
| `progress` / `progress_max` | Fortschrittsbalken |
| `chronometer: true` + `when` | Countdown (Zeitpunkt, oder Sekunden mit `when_relative: true`) |
| `end_when` | endet von selbst bei einem der Zustände oder wenn die Entität fehlt, auch nach einem Neustart |
| `badge` | `true` = sofort Live-Badge, `false` = immer Leiste, weglassen = Einstellung des Displays |
| `badge_text` | `auto` = nur der Wert (Restzeit, sonst %), `""` = nur Symbol, sonst der Text |

Ohne `timeout` und `end_when` endet eine Live-Aktivität 8 Stunden nach dem letzten Update. An mehrere Displays geschickt, entscheidet jedes selbst über die Darstellung (Badge, Schoner, [Anwesenheit](Presence.md)).

<a id="voice-timers"></a>
<a id="timers"></a>
## Timer

Jedes Display hat eine Timer-Liste (`timer_list.<display>_timers`, ab Home Assistant 2026.12). Alle Timer landen dort: Sprache (*„Stell einen Pizza-Timer auf 5 Minuten“*), Geste oder Taste *Timer starten*, die Einstellungsseite am Display, `timer_list.create_timer` und `hapanel.start_timer`. Sie erscheinen auch in Timer-Karten und auf Handys. Ohne Timer-Liste oder Verbindung läuft ein lokaler Timer in der App.

Karten **Timer · Anzeige**, **Timer · Klingeln** und **Timer · Starten** in *Timer & Live-Aktivitäten*:

| Einstellung | Wirkung |
|---|---|
| Tippen auf den Timer | *Tasten zeigen* (+5 min, Restzeit, Pause/Fortsetzen, Stopp), *Karte als Pop-up*, *Seite öffnen* oder *Mehr-Infos* |
| Timer anderer Displays zeigen | gleiche Live-Aktivität mit Displayname; Tasten wirken dort, wo der Timer läuft |
| Timer anderer Dienste | Timer, die nicht von HA Panel kommen, z. B. Timer-Helfer, Google-Home- oder Alexa-Timer, Programmende von Geräten; siehe [unten](#timers-of-other-services) |
| Nur bei Anwesenheit klingeln | für Timer anderer Displays: klingelt hier (und auf dem Lautsprecher dieses Displays) nur, wenn die Anwesenheit des Displays jemanden sieht; sonst kommt die Meldung still und klingelt los, wenn jemand den Raum betritt, solange es noch klingelt. Ohne Anwesenheit: wie eingestellt. Das Display, auf dem der Timer lief, klingelt immer |
| Eigene Timer: hier nur bei Anwesenheit klingeln | für Timer, die auf diesem Display gestartet wurden: meldet die Anwesenheit hier niemand, bleiben Display und Lautsprecher still – aber nur, wenn mindestens ein anderes Display klingelt, weil dort jemand da ist; sonst klingelt es hier wie immer (Rückfall). Kommt jemand, solange es noch klingelt, klingelt es auch hier. Timer, die die App ohne Home Assistant startet, klingeln hier immer. Ab Werk aus |
| Raum ansagen | für Timer anderer Displays: der Lautsprecher dieses Displays sagt dazu, wo der Timer lief („Der Timer Pizza in der Küche ist abgelaufen“); Raum = Bereich des Displays, sonst sein Name |
| Mitteilung bei Timer-Ende | Ablaufmeldung am Display; Bestätigen räumt sie überall ab |
| Klingelt auf | *Nirgends* (nur die Meldung, z. B. wenn eine Automation den Ton übernimmt), *Display*, *Lautsprecher* (das Display bleibt still; ist der Lautsprecher nicht erreichbar, klingelt das Display) oder *Beide*. Bei *Lautsprecher* und *Beide* darunter der **Lautsprecher** (Vorschlag aus dem Musik-Schoner). Je [Modus](Modes.md) einstellbar (z. B. *Schlafen*: *Nirgends*); ab Werk klingeln Timer in jedem Modus |
| Klingelton | ein Ton für Display und Lautsprecher: Systemton, Wecker, die Töne des Sprachassistenten, die Klingeltöne **Oxygen … Argon** (Android) und **Voice PE** oder eine **eigene Tondatei** (`/local/…`, `/media/…`). Die Klingeltöne klingen überall gleich; bei den anderen spielt der Lautsprecher einen Gong. *Anhören* spielt ihn ab |
| Klingeldauer | kurz (3×), 30 s, 1, 2 oder 5 min oder bis zur Bestätigung (höchstens 10 min); Display und Lautsprecher |
| Leuchtrand am Timer-Ende | der Bildschirmrand pulsiert |
| Timer-Namen ansagen | der Lautsprecher klingelt und sagt dazu „Der Timer … ist abgelaufen“; das Klingeln wird während der Ansage leiser. Vor dem Klingeln kommt kein Gong von Music Assistant |
| Klingellautstärke | Lautstärke des Lautsprechers, solange er klingelt (20–100 %). Danach stellt HA Panel die vorherige Lautstärke wieder her, auch nach Stopp am Display, per Sprache oder Siri; lief Musik, geht sie in der alten Lautstärke weiter. Standard: wie der Player |
| Starten ohne Sprache | Timer direkt hier starten |

**Klingeln beenden:** Ablaufmeldung an einem Display antippen oder wegwischen, beim Klingeln das Aktivwort oder **„Stopp“** sagen (ohne Aktivwort, wie beim Voice PE) oder den Lautsprecher anhalten – z. B. *„Siri, stopp“* am HomePod. Danach ist es an allen Displays und Lautsprechern still.

Für Automationen: Ereignisse `hapanel_timer_finished` (`device_id`, `display`, `timer_name`, `duration`, `source`, `timer_id`, `tag`), `hapanel_timer_acknowledged` (`tag`, `device_id`, `display`, `source`: `display`, `voice` oder `speaker`), Aktion `hapanel.start_timer` (Displays oder Bereiche, `duration`, `name`). Für einen Sprach-Timer keine zusätzliche Live-Aktivität schicken, sonst erscheint er doppelt. Timer-Helfer (`timer.*`) und Timer anderer Dienste: siehe unten.

<a id="timers-of-other-services"></a>

### Timer anderer Dienste

Unter **Timer anderer Dienste** wählst du je Display Timer-Entitäten (Timer-Helfer, Timer-Listen, Sensoren mit Timer-Liste). Ihre Timer sehen dann aus und verhalten sich wie die eigenen von HA Panel (Live-Aktivität, Badge, Ablaufmeldung, Klingeln nach den Einstellungen dieses Displays, *Nur bei Anwesenheit klingeln*, *Raum ansagen*). HA Panel erkennt die Art der Entität selbst:

| Entität | Beispiele | Tasten |
|---|---|---|
| Timer-Helfer `timer.*` | Helfer, Automationen | Pause/Fortsetzen, +5 Min, Restzeit, Stopp |
| Timer-Liste `timer_list.*` | Voice PE, ESPHome-Satelliten, andere Integrationen (HA ab 2026.12) | was die Liste kann |
| Timer-Liste im Attribut | Google Home `sensor.<raum>_timers` (`timers`), Alexa Media `sensor.<echo>_next_timer` (`sorted_active`), HOMEii (`timers`) | keine; Google: Stopp |
| Endzeit oder Restzeit | Zeitstempel-Sensoren (Programmende Geschirrspüler, Backofen), Dauer-Sensoren, Entitäten mit `end_time`, `finishes_at`, `start_time` + `duration`, `remaining` | keine; optional eigene Stopp-Aktion. Nur über *Aus Dashboard-Karten übernehmen* |

**Aus Dashboard-Karten übernehmen** holt diese Entitäten aus deinen Dashboards, samt den Einstellungen der [timer-bar-card](https://github.com/rianadon/timer-bar-card) (`active_state`, `pause_state`, `start_time`, `end_time`, `duration`, `remain_time`). Ein Timer gilt als abgelaufen, wenn er zu seiner Endzeit verschwindet oder der Dienst „klingelt“ meldet; verschwindet er vorher, wurde er abgebrochen. Timer-Listen von HA-Panel-Displays stehen hier nicht zur Wahl, die kommen über *Timer anderer Displays zeigen*.

<!-- help:live-badges -->
<a id="live-badges"></a>

## Live-Badges

![Live-Badges](../images/wiki/help/badges.de.svg)

Live-Aktivitäten wie Wäsche oder Wiedergabe erscheinen als leuchtende Leisten am Rand. Weggewischt werden sie zu Badges in der Badge-Leiste der Ansicht.

*Einsortieren* legt fest, wo Live-Badges zwischen vorhandenen Badges stehen: links, mittig oder rechts. Alle Ansichten oder ausgewählte. Auf Ansichten ohne Badges entsteht eine Leiste, die ohne Live-Aktivität verschwindet.

<!-- /help:live-badges -->

| Einstellung | Möglichkeiten |
|---|---|
| Live-Aktivität zeigen | **Als Leiste** (groß oben, Wischen macht ein Badge daraus) oder **Als Badge** |
| Nur bei Anwesenheit | ausblenden, solange niemand im Raum ist ([Anwesenheit](Presence.md)) |
| Im Bildschirmschoner | Live-Aktivitäten als Badges im Schoner; *Modus-Symbol* zeigt den aktiven Modus |
| Badge-Leiste | Ansichten, Leiste einblenden, Einsortieren |
| Tippen auf ein Badge | **Aktivität öffnen** (Halten öffnet Karte/Entität) oder **Entität öffnen** (umgekehrt) |

<a id="tap-and-hold"></a>
<a id="cards"></a>
## Tippen, Halten und Karten

Eine Regel für Banner, Live-Aktivitäten und Live-Badges: **zuerst `tap_action` / `hold_action`, dann `card`, dann `entity_id`** (Mehr-Infos). Halten eines Banners ohne `hold_action` öffnet das Stumm-Menü.

`card` nimmt eine Kartenkonfiguration, eine Liste von Karten (als Stapel) oder nur den Kartentyp; eine Karte ohne `entity` bekommt die `entity_id` der Mitteilung:

```yaml
data:
  tag: tuer
  importance: high
  popup: true          # öffnet sofort; mit timeout schließt es mit der Mitteilung
  card_size: wide      # normal, wide, fullscreen
  card:
    type: picture-entity
    entity: camera.haustuer
```

## Im Detail

<a id="all-fields"></a>
<details>
<summary>Alle <code>data</code>-Felder</summary>

| Feld | Wirkung |
|---|---|
| `tag` | ersetzt eine Mitteilung mit gleichem Tag; nötig für `clear_notification` und Live-Updates |
| `notification_icon`, `color`, `image` | Symbol, Farbe, Bild (HA-Pfad oder URL) |
| `actions` | Tasten (`action`, `title`, `uri`); lösen `mobile_app_notification_action` aus wie die Companion-App |
| `actions` → `behavior: duration` | die Taste öffnet erst einen Dauer-Regler; das Ereignis trägt zusätzlich `duration` (s) |
| `actions` → `HAPANEL_TIMER_ADD` / `HAPANEL_TIMER_DONE` | Timer `timer_name` starten (Dauer aus Taste oder Regler; `timer_entity` wählt die Liste) / nur bestätigen |
| `actions_visible` | `true` zeigt die Tasten sofort statt erst beim Halten |
| `edge_glow` | `true` oder eine Farbe: der Bildschirmrand pulsiert, solange die Mitteilung offen ist |
| `sound` | `true` / `false` oder ein Name: `alarm`, `blip`, `chime`, `computer`, `robot`, `click` |
| `sound_repeat` | Ton _n_-mal (alle 3 s), solange offen |
| `sticky`, `timeout` | bleibt bis zum Wegwischen / verschwindet nach _n_ Sekunden |
| `importance` / `priority` | `high` tönt auch bei Ton *nur wichtige*, weckt immer zum Dashboard |
| `live_update`, `progress`, `progress_max`, `chronometer`, `when`, `when_relative`, `badge`, `badge_text`, `end_when` | siehe [Live-Aktivitäten](#live-activities) |
| `tap_action`, `hold_action` | wie im Dashboard; oder `clickAction` / `longClickAction` als Text (Pfad, `entityId:<id>`, `#pop-up`) |
| `entity_id` | Entität für Tippen/Halten: Mehr-Infos, oder in `card` eingesetzt |
| `card`, `card_size`, `popup` | siehe [Karten](#cards) |

Sondernachrichten: `clear_notification` (mit `data.tag`), `command_screen_on`, `command_screen_off`. Wegwischen löst `mobile_app_notification_cleared` aus. Ist ein Display offline, warten Mitteilungen in HA. `hapanel.notify` nimmt Displays (`device_id`) oder Bereiche (`area_id`) und dieselben Felder.

</details>

<a id="on-the-display"></a>
<details>
<summary>Am Display: Stapel, Wischen, Stumm</summary>

- Mehrere offene Banner **stapeln sich wie bei iOS**; Tippen auf den Stapel klappt ihn auf.
- **Halb nach links wischen** zeigt *Stumm* und *Löschen*. Live-Aktivitäten: hoch, rechts oder ganz links macht ein Badge daraus.
- **Halten** schaltet stumm: diese, alle laufenden, oder alle für 15 min, 1 h, 4 h oder bis 7 Uhr. Stumm = kein Banner, kein Ton, kein Wecken.
- Sind Live-Badges aus, holt eine Leuchtleiste am oberen Rand ausgeblendete Live-Aktivitäten zurück.

</details>

<a id="settings"></a>
<details>
<summary>Einstellungen am Display und Entitäten</summary>

Am Display: Einstellungsseite › **Mitteilungen** (Position, Abstand zum Rand, Wischrichtungen, Ton, Anzeigedauer, Stil der Leuchtleiste). In HA: Schalter *Mitteilungen stumm*, Sensor *Mitteilungen* (Anzahl offener).

</details>
