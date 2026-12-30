# Notifications, timers and live activities

Send messages, progress bars, countdowns and cards to a display, like to the Home Assistant Companion App. Timers from voice, gestures or automations appear the same way.

![A live activity is swiped away and keeps running as a pulsing badge](../images/wiki/live-badges.svg)

<a id="quick-start"></a>
## Set it up

![Area Timers & live activities in HA Panel](../images/wiki/badges-setup.jpg)

1. **HA Panel** › display › area **Timers & live activities**.
2. Card **Timer**: what tapping a timer does, sound and message when it ends.
3. Card **Live badges**: live activities as a bar or badge, only when someone is there.
4. Send a first message with the action `notify.hapanel_<display>` (several displays or areas: `hapanel.notify`):
   ```yaml
   action: notify.hapanel_kitchen
   data:
     title: Front door
     message: Someone rang the bell
     data:
       tag: doorbell
       notification_icon: mdi:doorbell
   ```
5. Send again with the same `tag` to update it; `message: clear_notification` (with the `tag`) removes it.
6. No YAML? Create a script from the [blueprint](#blueprint).

Automations written for `notify.mobile_app_*` work with few or no changes.

## Typical setups

| I want … | How |
|---|---|
| the washing machine's time left | live activity with `progress`, `badge_text: auto` |
| the door camera right away when it rings | `popup: true` + `card` (camera), or blueprint *Türklingel* |
| a thermostat card on tap instead of more info | `entity_id: climate.living` + `card: thermostat` |
| the activity not to cover the dashboard | `badge: true` (live badge) |
| it to end by itself | `end_when` with the end states |
| a kitchen timer without voice | gesture/key *Start timer*, or `hapanel.start_timer` |
| a view or the door camera to come up when someone rings | `hapanel.navigate` or `hapanel.show_camera`, see [below](#navigate-camera) |
| quiet for a while | hold a notification › mute, or a [mode](Modes.md) |

<a id="navigate-camera"></a>
## Show a view or a camera from an automation

Two actions (integration 3.2.9b1, app 3.4.8b3) for displays or areas. Both turn the screen on.

```yaml
# open a view, back to where the display was after 2 minutes
action: hapanel.navigate
data:
  device_id: <display>
  path: /dashboard-home/security   # or just "security" for a view of the display's dashboard
  return_after: "00:02:00"

# live camera full screen over the current view
action: hapanel.show_camera
data:
  area_id: hallway
  entity_id: camera.doorbell
  duration: "00:02:00"   # optional, without it the picture stays until tapped
  tag: door              # optional
```

`show_camera` keeps the dashboard as it is underneath. Tapping the picture closes it. A new call replaces the picture; `notify` with message `clear_notification` and the same `tag` closes it, e.g. when the door was opened. The picture comes over HLS like in camera cards, so a few seconds behind live.

<a id="blueprint"></a>
## Blueprints: without YAML

The integration installs these blueprints by itself (*Settings › Automations & scenes › Blueprints*, [open](https://my.home-assistant.io/redirect/blueprints/)):

| Blueprint | Creates | Does |
|---|---|---|
| **HA Panel – Mitteilung, Live-Aktivität oder Karte** | script | message, live activity or card; run again to update, with *Beenden* to remove |
| **HA Panel – Türklingel auf den Displays** | automation | wakes the displays, shows the door camera with *Öffnen* and *Fertig* |
| **HA Panel – Frage an die Displays** | automation | question with up to three answers, each runs a script |
| **HA Panel – Timer** | automation | starts timers (button, remote, time) and/or reacts to timers that ended |

In **HA Panel** every blueprint is also listed where you need it: area **Timers & live activities**, card **Blueprints** (notification, doorbell, question) and card **Timer** (row *Blueprint*). The row shows whether it is in use; *Open* goes to the blueprints in Home Assistant, *Show* lists the automations or scripts already using it.

Text fields accept templates, e.g. `{{ states('sensor.washer_remaining') }}`. Blueprint missing? Restart Home Assistant or [import it](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fraw.githubusercontent.com%2Fchochb%2FHA-Panel-Integration%2Fmain%2Fcustom_components%2Fhapanel%2Fblueprints%2Fscript%2Fnotify.yaml).

<a id="live-activities"></a>
## Live activities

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
    entity_id: switch.washing_machine
    end_when: {entity_id: sensor.washer_state, state: [off, idle]}
```

| Field | Effect |
|---|---|
| `progress` / `progress_max` | progress bar |
| `chronometer: true` + `when` | countdown (timestamp, or seconds with `when_relative: true`) |
| `end_when` | ends by itself at one of the states or when the entity is gone, also after a restart |
| `badge` | `true` = live badge right away, `false` = always a bar, omitted = display setting |
| `badge_text` | `auto` = value only (time left, else %), `""` = icon only, any text as given |

Without `timeout` and `end_when`, a live activity ends 8 hours after its last update. Sent to several displays, each decides how to show it (badge, screensaver, [presence](Presence.md)).

<a id="voice-timers"></a>
<a id="timers"></a>
## Timers

Every display has a timer list (`timer_list.<display>_timers`, Home Assistant 2026.12+). All timers go there: voice (*“Set a pizza timer for 5 minutes”*), gesture or key *Start timer*, the display's settings page, `timer_list.create_timer` and `hapanel.start_timer`. They also show in timer cards and on phones. Without a timer list or connection the app runs a local timer.

Cards **Timer · Display**, **Timer · Ringing** and **Timer · Starting** in *Timers & live activities*:

| Setting | Effect |
|---|---|
| Tap on the timer | *Show buttons* (+5 min, time left, pause/resume, stop), *Card as pop-up*, *Open page* or *More info* |
| Show timers of other displays | same live activity with the display name; buttons act where the timer runs |
| Timers of other services | timers that don't come from HA Panel, e.g. timer helpers, Google Home or Alexa timers, appliance end times; see [below](#timers-of-other-services) |
| Ring only when someone is present | for timers of other displays: rings here (and on this display's speaker) only if the display's presence sees someone; otherwise the end message comes silently and starts ringing when someone enters while it still rings. Without presence: as set. The display the timer ran on always rings |
| Own timers: ring here only when someone is present | for timers started on this display: if presence reports nobody here, this display and its speaker stay silent – but only if at least one other display rings because someone is there; otherwise it rings here as usual (fallback). Someone entering while it still rings makes it ring here too. Timers the app starts without Home Assistant always ring here. Off by default |
| Announce the room | for timers of other displays: this display's speaker also says where the timer ran (“The Pizza timer in the Kitchen is done”); room = the display's area, otherwise its name |
| Notification when a timer ends | end message on the display; confirming it clears it everywhere |
| Rings on | *Nowhere* (only the message, e.g. when an automation handles the sound), *Display*, *Speaker* (the display stays quiet; if the speaker is unreachable, the display rings) or *Both*. With *Speaker* and *Both* the **Speaker** follows below (preselected from the music screensaver). Can be set per [mode](Modes.md) (e.g. *Sleep*: *Nowhere*); by default timers ring in every mode |
| Ringtone | one sound for display and speaker: system sound, alarm, the voice-assistant tones, the ringtones **Oxygen … Argon** (Android) and **Voice PE**, or your **own sound file** (`/local/…`, `/media/…`). The ringtones sound the same everywhere; with the others the speaker plays a chime. *Listen* plays it |
| Ring duration | short (3×), 30 s, 1, 2 or 5 min, or until confirmed (max. 10 min); display and speaker |
| Edge glow when a timer ends | the screen edge pulses |
| Announce timer name | the speaker rings and also says “The … timer is done”; the ringing gets quieter during the announcement. No Music Assistant chime before the ringing |
| Ring volume | speaker volume while it rings (20–100 %). Afterwards HA Panel restores the previous volume, also after stopping on the display, by voice or with Siri; music that was playing continues at the old volume. Default: same as player |
| Start without voice | start a timer right here |

**Stop the ringing:** tap or swipe away the end message on any display, say the wake word or **“Stop”** while it rings (no wake word needed, like the Voice PE), or stop the speaker – e.g. *“Siri, stop”* on a HomePod. Either way it goes quiet on every display and speaker.

For automations: events `hapanel_timer_finished` (`device_id`, `display`, `timer_name`, `duration`, `source`, `timer_id`, `tag`), `hapanel_timer_acknowledged` (`tag`, `device_id`, `display`, `source`: `display`, `voice` or `speaker`), action `hapanel.start_timer` (displays or areas, `duration`, `name`). Don't send an extra live activity for a voice timer, it would show twice. Timer helpers (`timer.*`) and timers of other services: see below.

<a id="timers-of-other-services"></a>

### Timers of other services

Under **Timers of other services** you pick timer entities per display (timer helpers, timer lists, sensors with a timer list). Their timers then look and behave like HA Panel's own (live activity, badge, end message, ringing with this display's settings, *Ring only when someone is present*, *Announce the room*). HA Panel recognises the kind of entity by itself:

| Entity | Examples | Buttons |
|---|---|---|
| Timer helper `timer.*` | helpers, automations | pause/resume, +5 min, time left, stop |
| Timer list `timer_list.*` | Voice PE, ESPHome satellites, other integrations (HA 2026.12+) | whatever the list supports |
| Timer list in an attribute | Google Home `sensor.<room>_timers` (`timers`), Alexa Media `sensor.<echo>_next_timer` (`sorted_active`), HOMEii (`timers`) | none; Google: stop |
| End time or time left | timestamp sensors (dishwasher, oven programme end), duration sensors, entities with `end_time`, `finishes_at`, `start_time` + `duration`, `remaining` | none; optional own stop action. Only via *Take over from dashboard cards* |

**Take over from dashboard cards** collects these entities from your dashboards, including the settings of the [timer-bar-card](https://github.com/rianadon/timer-bar-card) (`active_state`, `pause_state`, `start_time`, `end_time`, `duration`, `remain_time`). A timer counts as finished when it disappears at its end time or the service reports it ringing; if it disappears earlier it was cancelled. Timer lists of HA Panel displays are not offered here, they come via *Show timers of other displays*.

<!-- help:live-badges -->
<a id="live-badges"></a>

## Live badges

![Live badges](../images/wiki/help/badges.svg)

Live activities such as laundry or playback appear as glowing bars at the edge. Swiping them away collapses them into badges in the view's badge row.

*Placement* controls where live badges sit among existing badges: before, centered or after. Choose all views or selected views. A badge row is created on views without one and hidden when there is no live activity.

<!-- /help:live-badges -->

| Setting | Options |
|---|---|
| Show live activity | **As bar** (large at the top, swipe makes it a badge) or **As badge** |
| Only when present | hide while nobody is in the room ([Presence](Presence.md)) |
| In the screensaver | live activities as badges on the screensaver; *Mode icon* shows the active mode |
| Badge bar | views, show badge row, placement |
| Tapping a badge | **Open activity** (hold opens card/entity) or **Open entity** (swapped) |

<a id="tap-and-hold"></a>
<a id="cards"></a>
## Tap, hold and cards

One rule for banners, live activities and live badges: **`tap_action` / `hold_action` first, then `card`, then `entity_id`** (more info). Holding a banner without `hold_action` opens the mute menu.

`card` takes a card config, a list of cards (shown as a stack) or only the card type; a card without `entity` gets the notification's `entity_id`:

```yaml
data:
  tag: door
  importance: high
  popup: true          # opens on arrival; with timeout it closes with the notification
  card_size: wide      # normal, wide, fullscreen
  card:
    type: picture-entity
    entity: camera.front_door
```

## In detail

<a id="all-fields"></a>
<details>
<summary>All <code>data</code> fields</summary>

| Field | Effect |
|---|---|
| `tag` | replaces a notification with the same tag; needed for `clear_notification` and live updates |
| `notification_icon`, `color`, `image` | icon, colour, picture (HA path or URL) |
| `actions` | buttons (`action`, `title`, `uri`); fire `mobile_app_notification_action` like the Companion App |
| `actions` → `behavior: duration` | the button opens a duration slider first; the event also carries `duration` (s) |
| `actions` → `HAPANEL_TIMER_ADD` / `HAPANEL_TIMER_DONE` | start a timer `timer_name` (duration from the button or slider; `timer_entity` picks the list) / just acknowledge |
| `actions_visible` | `true` shows the buttons right away instead of on hold |
| `edge_glow` | `true` or a colour: the screen edge pulses while the notification is open |
| `sound` | `true` / `false`, or a name: `alarm`, `blip`, `chime`, `computer`, `robot`, `click` |
| `sound_repeat` | play the sound _n_ times (every 3 s) while open |
| `sticky`, `timeout` | stays until dismissed / disappears after _n_ seconds |
| `importance` / `priority` | `high` sounds even with sound set to *important only*, always wakes to the dashboard |
| `live_update`, `progress`, `progress_max`, `chronometer`, `when`, `when_relative`, `badge`, `badge_text`, `end_when` | see [Live activities](#live-activities) |
| `tap_action`, `hold_action` | like in the dashboard; or `clickAction` / `longClickAction` as text (path, `entityId:<id>`, `#pop-up`) |
| `entity_id` | entity for tap/hold: more info, or filled into `card` |
| `card`, `card_size`, `popup` | see [Cards](#cards) |

Special messages: `clear_notification` (with `data.tag`), `command_screen_on`, `command_screen_off`. Swiping away fires `mobile_app_notification_cleared`. While a display is offline, notifications wait in HA. `hapanel.notify` takes displays (`device_id`) or areas (`area_id`) and the same fields.

</details>

<a id="on-the-display"></a>
<details>
<summary>On the display: stack, swipe, mute</summary>

- Several open banners **stack like on iOS**; tap the stack to unfold it.
- **Swipe half left** for *mute* and *delete*. Live activities: up, right or fully left turns them into a badge.
- **Hold** a notification to mute: this one, all running ones, or all for 15 min, 1 h, 4 h or until 7 am. Muted = no banner, no sound, no wake-up.
- With live badges off, a glow bar at the top edge brings hidden live activities back.

</details>

<a id="settings"></a>
<details>
<summary>Settings on the display and entities</summary>

On the display: settings page › **Notifications** (position, distance to the edge, swipe directions, sound, display time, glow bar style). In HA: switch *Mute notifications*, sensor *Notifications* (number of open ones).

</details>
