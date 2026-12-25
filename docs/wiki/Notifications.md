# Notifications, live activities and live badges

Send messages, progress bars, countdowns and cards to a display, like to the Home Assistant Companion App.

![A live activity is swiped away and keeps running as a pulsing badge in the badge row of the view](https://raw.githubusercontent.com/chochb/HA-Panel-Integration/main/docs/images/live-badges.svg)

## Set it up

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
3. For a **live activity** add `live_update: true` and `progress` (or a countdown); send again with the same `tag` to update it.
4. No YAML? Create a script from the blueprint **HA Panel – Mitteilung, Live-Aktivität oder Karte** ([Blueprint](Notifications.md#blueprint)).

> [!TIP]
> Automations written for `notify.mobile_app_*` work with few or no changes.

<a id="blueprint"></a>
## Blueprint: notifications without YAML

The integration installs the script blueprint **HA Panel – Mitteilung, Live-Aktivität oder Karte** by itself. You find it under *Settings › Automations & scenes › Blueprints*.

1. Open the blueprints: [Open in Home Assistant](https://my.home-assistant.io/redirect/blueprints/)
2. Pick the blueprint and choose **Create script**.
3. Select displays or areas, then fill in title, text, icon and colour. Optional: a live activity (progress from a % sensor or a countdown to a timestamp), an entity or a card as pop-up.
4. Save and run the script. Run it again to update the notification; run it with *Beenden* switched on to remove it.

Use the script in automations like any other action. Text fields accept templates, e.g. `{{ states('sensor.washer_remaining') }}`.

> [!TIP]
> Blueprint missing (e.g. deleted)? Restart Home Assistant, or [import it here](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fraw.githubusercontent.com%2Fchochb%2FHA-Panel-Integration%2Fmain%2Fcustom_components%2Fhapanel%2Fblueprints%2Fscript%2Fnotify.yaml).

## Blueprints: doorbell and question to the displays

From integration 3.2.0 two automation blueprints come along (same place, *Create automation*):

- **HA Panel – Türklingel auf den Displays** (doorbell): when the doorbell rings, the chosen displays wake, play the notification sound and show the door camera as a pop-up with **Öffnen** (open, runs a script of your choice, e.g. door opener) and **Fertig** (done). An answer on one display closes it on all; without an answer it disappears after the time you set.
- **HA Panel – Frage an die Displays** (question): on any trigger, ask a question with up to three answers, e.g. *“The garage has been open for 10 minutes – close it?”*. Each answer runs its own script. The first answer on any display closes the question everywhere.

## Typical setups

| If … | then … |
|---|---|
| the washing machine runs | live activity with `progress` from its sensor, `entity_id` for a tap |
| someone rings | `popup: true` + `card` (camera) opens a pop-up right away |
| the activity should not cover the dashboard | `badge: true`: it appears as a live badge |
| it is done | `message: clear_notification` with the same `tag` |
| nobody is in the room | live activities wait invisibly ([Presence](Presence.md)) |
| you swipe a live activity away | it keeps running as a badge; tap the badge to show it again |
| you need quiet | hold a notification › mute (this one, all, or for a while) |

<!-- help:live-badges -->
<a id="live-badges"></a>

## Live badges

![Live badges](../images/wiki/help/badges.svg)

Live activities such as laundry or playback appear as glowing bars at the edge. Swiping them away collapses them into badges in the view’s badge row.

Placement controls where live badges appear among existing badges: before, centered or after. Choose all views or selected views. If enabled, a badge row is created on views without one and hidden when there is no live activity.

<!-- /help:live-badges -->

<details>
<summary>All <code>data</code> fields</summary>

| Field | Effect |
|---|---|
| `tag` | replaces a notification with the same tag; needed for `clear_notification` and live updates |
| `notification_icon`, `color` | icon and colour of the banner |
| `image` | picture in the banner (HA path or URL) |
| `actions` | buttons (`action`, `title`, `uri`); pressing fires `mobile_app_notification_action` like the Companion App |
| `sticky`, `timeout` | stays until dismissed / disappears after _n_ seconds |
| `importance` / `priority` | `high` notifications still sound when the sound is set to *important only* |
| `sound` | `true` / `false` per notification |
| `live_update`, `progress`, `progress_max` | live activity with progress bar |
| `chronometer`, `when`, `when_relative` | live activity with countdown |
| `badge_text` | text of the live badge next to the icon: `auto` = only the value (time left of the countdown such as `42 min` / `1:05 h`, else progress in %), empty (`""`) = icon only, any other text as given (e.g. `180 °C`); omit = title and progress (app 3.4.5+) |
| `end_when` | `{entity_id: sensor.washer, state: [off, idle]}` ends the live activity by itself as soon as the entity reaches one of these states, or no longer exists – also after a Home Assistant restart, when the automation that would have sent `clear_notification` was aborted (integration 3.1.4+). Without `timeout` and without `end_when`, a live activity ends 8 hours after its last update |
| `tap_action`, `hold_action` | like in the dashboard: `navigate`, `more-info`, `toggle`, `perform-action`, `url`; or `clickAction` / `longClickAction` as text (path, `entityId:<id>`, `#pop-up`) |
| `entity_id` (or `clickAction: entityId:<id>`) | tap opens the view that shows the entity and its more-info dialog |
| `card` | A card config like in the dashboard, or a list of cards: tapping the notification shows it as a pop-up |
| `card_size` | size of that pop-up: `normal` (default), `wide`, `fullscreen` |
| `popup` | `true` opens the card pop-up as soon as the notification arrives – with `timeout` it closes together with the notification (app 3.3.2b2+) |

Special messages: `clear_notification` (with `data.tag`), `command_screen_on`, `command_screen_off`.
Swiping a notification away fires `mobile_app_notification_cleared`.

While a display is offline, notifications are kept in HA and delivered when it reconnects.

</details>

<details>
<summary>Live activity examples</summary>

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

Send again with the same `tag` to update it; `message: clear_notification` ends it.

Add `entity_id` (e.g. `switch.washing_machine`) so that tapping the live badge opens that entity.

Live activity that appears **right away as a badge** (no bar), regardless of the display setting:

```yaml
action: notify.hapanel_kitchen
data:
  title: Washing machine
  message: 40 min left
  data:
    tag: washer
    live_update: true
    badge: true          # true = badge right away, false = always as bar; omit = display setting
    progress: 60
    progress_max: 100
    notification_icon: mdi:washing-machine
    entity_id: switch.washing_machine
```

To send it to all displays, use `hapanel.notify` with all displays or areas; each display
decides itself how to show it (badge mode, screensaver, [presence](Presence.md)).

</details>

<details>
<summary>Card pop-up example</summary>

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
<summary>Action <code>hapanel.notify</code> and blueprint</summary>

`hapanel.notify` takes displays (`device_id`) or areas (`area_id`) and the same `message`, `title` and `data`
as `notify.hapanel_*` – handy for several displays at once.

The integration also places the script blueprint **HA Panel – Mitteilung, Live-Aktivität oder Karte** under
*Settings › Automations & scenes › Blueprints*. Create a script from it, pick the displays and fill in title, text,
icon, colour, live activity (progress from a sensor in %, countdown to a timestamp sensor), entity and card. Run the
script again to update the notification; run it with the field *Beenden* to remove it. Text fields accept templates.

</details>

<details>
<summary>Live badges</summary>


A live activity you swipe away does not disappear: it keeps running as a **live
badge** in the badge row at the top of the view, next to your normal badges:

- **Swipe up, right or fully left** on a live activity to turn it into a badge. (A half swipe left still shows
  *mute* and *delete*.)
- The badge shows icon, title and progress in %; its border pulses softly in the notification `color`. With `data.badge_text` it shows only the value (`auto`), only the icon (`""`) or your own text. If the notification carries `data.card`, holding the badge (or tapping, with *tap = entity*) opens that card instead of more info.
- If the view has no badges, the badge row is shown just for the live badges and hidden again when the
  activity ends.
- **Tap:** shows the live activity again. **Hold**, or tapping the live activity itself, opens the more-info
  dialog of `data.entity_id` as a pop-up. In HA (*Live badges* › *Tapping a badge*) you can swap this: tap = entity, hold = activity.
- **Media and weather** (app 3.3.6 / integration 3.1.5): if `data.entity_id` is a media player or a weather entity, `data.card` (with `popup`) or `clickAction` in the notification decide what tapping opens; without them tapping opens more info. *Tap on media* and *Tap on weather* (*Screensaver* › *Playback* / *Weather*: card as pop-up, page or more info) apply only to the screensaver.
- Updates with the same `tag` update the badge; `clear_notification` removes it.

Settings on the display (settings page › *Notifications*):

| Setting | Options |
|---|---|
| Live badges | on (default) / off – off: hidden activities are shown by the glow bar as before |
| Show on | all views (default) / start page only |
| Position | centre (default) / left of the first badge / right of the last badge |

Per display in Home Assistant (sidebar *HA Panel* › display › **Live badges**):

| Setting | Options |
|---|---|
| Show live activity | **as bar** (default: appears large at the top, swipe turns it into a badge) / **as badge** (appears right away as a badge and disappears when the activity ends; tap opens it large) |
| In the screensaver | off (default) / on – running live activities appear as badges at the top of the screensaver |
| Tap in the screensaver | **saver stays** (details shown over the screensaver) / **end saver** (like any touch, then details on the dashboard) |

`data.badge` in a notification overrides *Show live activity* for that one activity. With
[presence](Presence.md) a display can also hide live activities and badges while nobody is there.

</details>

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

<details>
<summary>Settings</summary>

On the display: settings page › **Notifications** (position top/middle/bottom, distance to the edge, swipe
directions, sound off/important/always, on notification (nothing/screensaver/dashboard, important ones always wake), display time, glow bar style, test sound, live
badges on/off, all views or start page, position).
In HA: switch *Mute notifications*, sensor *Notifications* (number of open notifications).

</details>
