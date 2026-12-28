# Notifications, live activities and live badges

Send messages, progress bars, countdowns and cards to a display, like to the Home Assistant Companion App.

![A live activity is swiped away and keeps running as a pulsing badge in the badge row of the view](https://raw.githubusercontent.com/chochb/HA-Panel-Integration/main/docs/images/live-badges.svg)

**On this page:** [Quick start](#quick-start) · [Blueprint](#blueprint) · [What tap and hold open](#tap-and-hold) ·
[Live activities](#live-activities) · [Live badges](#live-badges) · [Cards](#cards) · [All fields](#all-fields) ·
[On the display](#on-the-display) · [Settings](#settings)

<a id="quick-start"></a>
## Quick start

1. Each display has the action `notify.hapanel_<display>` (Companion App format). For several displays or areas use `hapanel.notify`.
2. Send a first message:
   ```yaml
   action: notify.hapanel_kitchen
   data:
     title: Front door
     message: Someone rang the bell
     data:
       tag: doorbell
       notification_icon: mdi:doorbell
   ```
3. Send again with the same `tag` to update it; `message: clear_notification` (with the `tag`) removes it.
4. No YAML? Create a script from the [blueprint](#blueprint).

> [!TIP]
> Automations written for `notify.mobile_app_*` work with few or no changes.

### Typical setups

| If … | then … |
|---|---|
| the washing machine runs | live activity with `progress` from its sensor, `badge_text: auto` shows the time left in the badge |
| someone rings | `popup: true` + `card` (camera) opens a pop-up right away |
| tapping should show a thermostat, not more info | `entity_id: climate.living` + `card: thermostat` |
| the activity should not cover the dashboard | `badge: true`: it appears as a live badge |
| it is done | `end_when` ends it by itself, or `message: clear_notification` with the same `tag` |
| nobody is in the room | live activities wait invisibly ([Presence](Presence.md)) |
| you need quiet | hold a notification › mute (this one, all, or for a while) |

<a id="blueprint"></a>
## Blueprint: notifications without YAML

The integration installs the script blueprint **HA Panel – Mitteilung, Live-Aktivität oder Karte** by itself
(*Settings › Automations & scenes › Blueprints*). Create a script from it, run it to send, run it again to update,
run it with *Beenden* switched on to remove it. Text fields accept templates, e.g. `{{ states('sensor.washer_remaining') }}`.

1. Open the blueprints: [Open in Home Assistant](https://my.home-assistant.io/redirect/blueprints/)
2. Pick the blueprint and choose **Create script**.

| Section | Fields | Becomes |
|---|---|---|
| Ziel (target) | displays or areas, *Kennung* | target, `tag` |
| Inhalt (content) | title, text, icon, colour, importance, stays, disappears after, picture, sound | `title`, `message`, `notification_icon`, `color`, `importance`, `sticky`, `timeout`, `image`, `sound` |
| Live-Aktivität | as live activity, progress from entity, countdown to, display (bar/badge), ends by itself at state, text in the live badge | `live_update`, `progress`, `chronometer`/`when`, `badge`, `end_when`, `badge_text` |
| Tippen und Halten (tap and hold) | entity, card type, card, card size, show card right away, tap action, hold action | `entity_id`, `card`, `card_size`, `popup`, `tap_action`, `hold_action` |

The section *Tasten und Hervorhebung* (buttons and highlight) adds timer buttons for a timer name, your own `actions`, the edge glow and a repeated sound.

> [!TIP]
> Blueprint missing (e.g. deleted)? Restart Home Assistant, or [import it here](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fraw.githubusercontent.com%2Fchochb%2FHA-Panel-Integration%2Fmain%2Fcustom_components%2Fhapanel%2Fblueprints%2Fscript%2Fnotify.yaml).

**Doorbell and question:** two automation blueprints come along (same place, *Create automation*):
**HA Panel – Türklingel auf den Displays** wakes the displays and shows the door camera with *Öffnen* (runs your
script) and *Fertig*; **HA Panel – Frage an die Displays** asks a question with up to three answers, each running its
own script. The first answer on any display closes it everywhere.

<a id="tap-and-hold"></a>
## What tap and hold open

One rule for banners, live activities and live badges: **`tap_action` / `hold_action` first, then the `card`, then
the `entity_id`** (more info).

| Where | Tap | Hold |
|---|---|---|
| Banner | `tap_action`, else `card`, else the view with `entity_id` | `hold_action`, else the mute menu |
| Live activity (large) | `tap_action`, else `card`, else more info of `entity_id` | `hold_action`, else the mute menu |
| Live badge (*Tapping a badge: activity*, default) | unfolds the live activity | `card`, else more info of `entity_id` |
| Live badge (*Tapping a badge: entity*) | `card`, else more info of `entity_id` | unfolds the live activity |
| Live badge in the screensaver | like the live badge; *Tap in the screensaver* decides whether the saver stays | – |

A card without `entity_id` works too (app 3.4.5+); before, holding a badge only opened more info.
Media players and weather entities: see *Tap on media/weather* under [Live badges](#live-badges).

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

- **Progress:** `progress` / `progress_max`. **Countdown:** `chronometer: true` + `when` (timestamp, or seconds with `when_relative: true`).
- **Update:** send again with the same `tag`. **End:** `end_when` ends it by itself as soon as the entity reaches one of
  the states or no longer exists – also after a Home Assistant restart (integration 3.1.4+); otherwise
  `message: clear_notification`. Without `timeout` and `end_when`, a live activity ends 8 hours after its last update.
- **Bar or badge:** `badge: true` shows it right away as a live badge (no bar), `badge: false` always as a bar; omit
  it for the display setting *Show live activity*.
- To send it to all displays, use `hapanel.notify` with all displays or areas; each display decides itself how to
  show it (badge mode, screensaver, [presence](Presence.md)).

<a id="voice-timers"></a>

### Voice timers and timers from automations

- **Voice timers** (*“Set a pizza timer for 5 minutes”*, app 3.4.6+) appear by themselves as a live activity on the display you spoke to – no automation needed. Pause, add time and cancel arrive directly. They follow the same settings (bar or badge, screensaver, presence).
- **When a voice timer ends**, the integration sends a live notification to the display the timer was set on – just the information, no buttons: an ended timer is done (extend it while it runs). Tapping or swiping it confirms it; it then disappears on every display and `mobile_app_notification_cleared` fires once with `tag: timer_<last 8 characters of the timer ID>` – e.g. to stop a ringing script on HomePods or the TV. Settings: *Timers & live activities › Timer › Notification when a timer ends* (on by default), *Timer end sound*, *Timer end ringing* (short or until confirmed) and *Edge glow when a timer ends* (off by default). If your own automation also reports finished timers, leave out the display the timer was set on, otherwise it shows twice.
- **Change a running voice timer** (app 3.4.6+, integration 3.2.7+): tap its live activity (bar, expanded badge or on the screensaver) for *+5 min*, *Time left …* (slider, sets the remaining time), *Pause*/*Resume* and *Stop*. These buttons change the running timer itself; the button event `mobile_app_notification_action` fires as usual with `tag: voice_timer:<id>`. *Pause*/*Resume* from app 3.4.7, integration 3.2.8 (also for timers mirrored from other displays).
- **Timer end sound:** *Timers & live activities › Timer › Timer end sound* – *Off*, *System sound*, *Alarm* or one of the wake word tones – three times or until confirmed. Via the eye icon also as a select entity on the device, e.g. to switch it off by automation when nobody is home. Timers also ring while notifications are muted (*Do not disturb*, *Sleep*); set the sound to *Off* inside a mode to silence timers there (integration 3.2.8, app 3.4.7, see [Modes](Modes.md)).
- **Timer helpers** (`timer.*`) started by automations or scripts are not shown by themselves. Send a live activity with your own `tag` for them (countdown with `chronometer: true` + `when`), to one display or several.
- Do not send a live activity for a voice timer in addition – it would show twice.
- A voice timer set on another satellite (e.g. a speaker in another room) does not appear on the panel.

<a id="timers"></a>

### Timers without voice, on other displays and from automations

Integration 3.2.7+, app 3.4.6+. All timer settings are in the area *Timers & live activities*, card *Timer* (before: *Voice › Display*).

- **One timer list per display (integration 3.2.8b3+, app 3.4.7b5+, Home Assistant 2026.12+):** every display has a timer list (`timer_list.<display>_timers`; in ESPHome mode the one of the ESPHome device). It is the central place for all timers: voice, automations and scripts (`timer_list.create_timer` with the display's timer list, or `hapanel.start_timer`), gesture, key and the settings page all put their timers there, and HA Panel shows them according to the settings in this card. So timers set on the display also appear in timer cards and on phones. Like ESPHome timers they live in Home Assistant's memory (gone after a restart). Only without a timer list or without a connection the app starts a local timer.
- **Tap on the timer** (per display): *Show buttons* (default: *+5 min*, *Time left …*, *Pause*/*Resume*, *Stop*), *Card as pop-up* (`timer-list`, `custom:m3-timer-card` or another card of the dashboard with a timer list – settings from the first card of this type), *Open page* or *More info* (the timer list).
- **Start without voice:** gesture or key function *Start timer* (*Gestures and keys*), or *Start timer* on the display's settings page. A slider picks the duration.
- **Local timers run in the app:** they also run without a connection to Home Assistant, survive an app restart and look exactly like voice timers – live activity with *+5 min*, *Time left …*, *Pause*/*Resume* and *Stop*. The end notification follows the display's timer settings (notification, sound, ringing, edge glow).
- **Show timers of other displays:** with this option a display also shows the timers running on other displays – same live activity, same buttons, the name of the display underneath. The buttons change the timer where it runs. When it ends, every display shows the end notification with its own settings; confirming it on one display clears it everywhere.
- **From automations and scripts:** action `hapanel.start_timer` (*Start timer*) with displays or areas, `duration` and optional `name` starts the same local timer. Since integration 3.2.8b3 it goes into the display's timer list (see above).
- **Event `hapanel_timer_finished`:** fires when a display timer ends (local or voice) with `device_id`, `display`, `timer_name`, `duration` (s), `source` (`local` or `voice`), `timer_id` and `tag` (tag of the end notification, for `clear_notification`).
- **Blueprint *HA Panel – Timer*:** both parts are optional. *Start timer*: any trigger (button, Zigbee remote, time) starts a timer on the chosen displays. *Timer ended*: your own actions (e.g. sound on speakers), optionally only for certain displays or timer types, then clear the end notification after a number of seconds.

<!-- help:live-badges -->
<a id="live-badges"></a>

## Live badges

![Live badges](../images/wiki/help/badges.svg)

Live activities such as laundry or playback appear as glowing bars at the edge. Swiping them away collapses them into badges in the view’s badge row.

Placement controls where live badges appear among existing badges: before, centered or after. Choose all views or selected views. If enabled, a badge row is created on views without one and hidden when there is no live activity.

<!-- /help:live-badges -->

- **Swipe up, right or fully left** on a live activity to turn it into a badge (a half swipe left still shows *mute*
  and *delete*). If the view has no badges, a badge row is shown just for the live badges.
- The border pulses softly in the notification `color`. Updates with the same `tag` update the badge;
  `clear_notification` removes it.
- **Text in the badge** (`badge_text`, app 3.4.5+):

  | `badge_text` | Badge shows | Example |
  |---|---|---|
  | not set | icon, title and progress | icon, “Washing machine · 60 %” |
  | `auto` | only the value: time left of the countdown, else progress, else icon only | icon, “42 min” / “1:05 h” / “60 %” |
  | `""` (empty) | icon only | icon |
  | any text | that text | icon, “180 °C” |

- **Media and weather:** if `entity_id` is a media player or a weather entity, `card` (with `popup`) or `clickAction`
  decide what tapping opens; without them more info. *Tap on media* and *Tap on weather* (*Screensaver* › *Playback* /
  *Weather*: card as pop-up, page or more info) apply only to the screensaver.

Per display in Home Assistant (sidebar *HA Panel* › display › **Live badges**):

| Setting | Options |
|---|---|
| Show live activity | **as bar** (default: large at the top, swipe turns it into a badge) / **as badge** (right away as a badge, disappears when the activity ends) |
| In the screensaver | on (default) / off – running live activities appear as badges at the top of the screensaver |
| Tap in the screensaver | **saver stays** (details over the screensaver) / **end saver** (then details on the dashboard) |
| Single row (screensaver) | off (default) / on – all badges in one row; if they don't fit with text, icons only (app 3.4.5+) |
| Mode icon | icon of the active mode (e.g. Do not disturb) left in the screensaver's badge row |
| Badge row | views, show a row on views without badges, position (left / centre / right) |
| Tapping a badge | **activity** (default: tap unfolds, hold opens card/entity) / **entity** (swapped) |

In *Screensaver › Playback › Now playing* you choose where live badges sit while music plays: **top edge** (default),
**bottom edge** or **below clock and weather**; clock, weather and cover make room (app 3.4.5+).
With [presence](Presence.md) a display can hide live activities and badges while nobody is there.

<a id="cards"></a>
## Cards in notifications

`card` takes a card config like in the dashboard, a list of cards (shown as a stack), or – app 3.4.5+ – **only the
card type**. A card without `entity` gets the `entity_id` of the notification, so this opens the entity as a
thermostat card instead of more info:

```yaml
data:
  tag: heating
  entity_id: climate.living_room
  card: thermostat          # or custom:mushroom-climate-card, tile, …
```

Full card with a camera that opens right away:

```yaml
action: notify.hapanel_living_room_wall_display_xl
data:
  title: Front door
  message: Someone is at the door
  data:
    tag: door
    importance: high
    popup: true             # opens on arrival; with timeout it closes together with the notification
    card_size: wide         # normal (default), wide, fullscreen
    card:
      type: picture-entity
      entity: camera.front_door
```

<a id="all-fields"></a>
<details>
<summary>All <code>data</code> fields</summary>

| Field | Effect |
|---|---|
| `tag` | replaces a notification with the same tag; needed for `clear_notification` and live updates |
| `notification_icon`, `color` | icon and colour of the banner |
| `image` | picture in the banner (HA path or URL) |
| `actions` | buttons (`action`, `title`, `uri`); pressing fires `mobile_app_notification_action` like the Companion App |
| `actions` → `behavior: duration` | the button first opens a small card with a duration slider; the event then also carries `duration` (seconds) (app 3.4.6+) |
| `actions` → `HAPANEL_TIMER_ADD` / `HAPANEL_TIMER_DONE` | timer buttons: start a new timer named `timer_name` on the display's `timer_list` (duration from `duration` of the button or the slider) / just acknowledge; the notification disappears on every display with the same `tag`, the event fires as usual. Optional `timer_entity` picks the `timer_list` (integration 3.2.7+) |
| `actions_visible` | `true` shows the buttons right away instead of on hold |
| `edge_glow` | `true` or a colour: the screen edge pulses while the notification is open (not when collapsed) |
| `sound_repeat` | play the sound _n_ times (every 3 s) while the notification is open |
| `sticky`, `timeout` | stays until dismissed / disappears after _n_ seconds |
| `importance` / `priority` | `high` notifications still sound when the sound is set to *important only* |
| `sound` | `true` / `false` per notification |
| `sound` | also a name: `alarm` (alarm sound, about 3 s) or `blip` / `chime` / `computer` / `robot` / `click` (wake word tones; app 3.4.6+) |
| `live_update`, `progress`, `progress_max` | live activity with progress bar |
| `chronometer`, `when`, `when_relative` | live activity with countdown |
| `badge` | `true` = live badge right away, `false` = always as bar; omit = display setting |
| `badge_text` | text in the live badge: `auto` = value only (time left, else %), `""` = icon only, any other text as given; omit = title and progress (app 3.4.5+) |
| `end_when` | `{entity_id: sensor.washer, state: [off, idle]}` ends the live activity by itself at one of these states or when the entity is gone, also after a restart (integration 3.1.4+) |
| `tap_action`, `hold_action` | like in the dashboard: `navigate`, `more-info`, `toggle`, `perform-action`, `url`; or `clickAction` / `longClickAction` as text (path, `entityId:<id>`, `#pop-up`) |
| `entity_id` (or `clickAction: entityId:<id>`) | entity for tap/hold: more info, or filled into `card` |
| `card` | card config, list of cards, or only the card type (app 3.4.5+); see [Cards](#cards) |
| `card_size` | size of that pop-up: `normal` (default), `wide`, `fullscreen` |
| `popup` | `true` opens the card pop-up as soon as the notification arrives – with `timeout` it closes together with the notification (app 3.3.2b2+) |

Special messages: `clear_notification` (with `data.tag`), `command_screen_on`, `command_screen_off`.
Swiping a notification away fires `mobile_app_notification_cleared`.
While a display is offline, notifications are kept in HA and delivered when it reconnects.

`hapanel.notify` takes displays (`device_id`) or areas (`area_id`) and the same `message`, `title` and `data` as
`notify.hapanel_*`.

</details>

<a id="on-the-display"></a>
<details>
<summary>On the display: stack, swipe, mute</summary>

- Banners appear at the top in your theme. Several open ones **stack like on iOS**; tap the stack to unfold
  it (count, *less*, *clear all*).
- Hidden live activities become live badges. With live badges off, a
  **glow bar** lights up at the top edge instead (pulse, glow, line or off); tap it or swipe down on it to show
  them again.
- **Swipe half left** for *mute* and *delete*. Normal notifications: fully left deletes, up/down/right only
  hides. Live activities: up, right or fully left collapses them to a badge.
- **Hold** a notification (without `hold_action`) to mute: this one, all running ones, or all for 15 min,
  1 h, 4 h or until 7 am. Muted = no banner, no sound, no wake-up.

</details>

<a id="settings"></a>
<details>
<summary>Settings</summary>

On the display: settings page › **Notifications** (position top/middle/bottom, distance to the edge, swipe
directions, sound off/important/always, on notification (nothing/screensaver/dashboard, important ones always wake), display time, glow bar style, test sound, live
badges on/off, all views or start page, position).
In HA: switch *Mute notifications*, sensor *Notifications* (number of open notifications); live badges see
[above](#live-badges).

</details>
