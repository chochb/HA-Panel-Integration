# Notifications, live activities and dynamic badges

Each display gets a notify service `notify.hapanel_<display>` in the **Companion App format** – automations
written for `notify.mobile_app_*` work with few or no changes.

```yaml
action: notify.hapanel_kitchen
data:
  title: Front door
  message: Someone rang the bell
  data:
    tag: doorbell
    notification_icon: mdi:doorbell
    color: "#ff9800"
    image: /api/camera_proxy/camera.front_door
    actions:
      - action: OPEN_DOOR
        title: Open
```

## Supported `data` fields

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
| `tap_action`, `hold_action` | like in the dashboard: `navigate`, `more-info`, `toggle`, `perform-action`, `url`; or `clickAction` / `longClickAction` as text (path, `entityId:<id>`, `#pop-up`) |
| `entity_id` (or `clickAction: entityId:<id>`) | tap opens the view that shows the entity and its more-info dialog |
| `card` | *Integration 2.4.7, app 2.54.* A card config like in the dashboard, or a list of cards: tapping the notification shows it as a pop-up |
| `card_size` | size of that pop-up: `normal` (default), `wide`, `fullscreen` |
| `popup` | `true` opens the card pop-up as soon as the notification arrives |

Special messages: `clear_notification` (with `data.tag`), `command_screen_on`, `command_screen_off`.
Swiping a notification away fires `mobile_app_notification_cleared`.

While a display is offline, notifications are kept in HA and delivered when it reconnects.

## Card pop-up example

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

## Action `hapanel.notify` and blueprint

*Integration 2.4.7.* `hapanel.notify` takes displays or areas as target and the same `message`, `title` and `data`
as `notify.hapanel_*` – handy for several displays at once.

The integration also places the script blueprint **HA Panel – Mitteilung, Live-Aktivität oder Karte** under
*Settings › Automations & scenes › Blueprints*. Create a script from it, pick the displays and fill in title, text,
icon, colour, live activity (progress from a sensor in %, countdown to a timestamp sensor), entity and card. Run the
script again to update the notification; run it with the field *Beenden* to remove it. Text fields accept templates.

## Live activity example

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

Add `entity_id` (e.g. `switch.washing_machine`) so that tapping the dynamic badge opens that entity.

Live activity that appears **right away as a badge** (no bar), regardless of the display setting
(*app 2.47b2 / integration 2.4.0b3, beta*):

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

To send it to all displays, use the `notify.hapanel_*` actions of all displays (or a `notify` group); each display
decides itself how to show it (badge mode, screensaver, [presence](Presence.md)).

## Dynamic badges (live badges)

![A live activity is swiped away and keeps running as a pulsing badge in the badge row of the view](https://raw.githubusercontent.com/chochb/HA-Panel-Integration/main/docs/images/live-badges.svg)

*Since app 2.27.* A live activity you swipe away does not disappear – it keeps running as a **dynamic
badge** in the badge row at the top of the view, next to your normal badges:

- **Swipe up, right or fully left** on a live activity to turn it into a badge. (A half swipe left still shows
  *mute* and *delete*.)
- The badge shows icon, title and progress in %; its border pulses softly in the notification `color`.
- If the view has no badges, the badge row is shown just for the dynamic badges and hidden again when the
  activity ends.
- **Tap:** shows the live activity again. **Hold**, or tapping the live activity itself, opens the more-info
  dialog of `data.entity_id` as a pop-up. *Since app 2.54; in HA (badge settings, "Tapping a badge") you can switch
  back to the previous behaviour: tap = entity, hold = activity.*
- Updates with the same `tag` update the badge; `clear_notification` removes it.

Settings on the display (settings page › *Notifications*):

| Setting | Options |
|---|---|
| Dynamic badges | on (default) / off – off: hidden activities are shown by the glow bar as before |
| Show on | all views (default) / start page only |
| Position | centre (default) / left of the first badge / right of the last badge |

Per display in Home Assistant (sidebar *HA Panel* › display › *Functions* › **Live badges**, *since app 2.47 /
integration 2.4.0*):

| Setting | Options |
|---|---|
| Show live activity | **as bar** (default: appears large at the top, swipe turns it into a badge) / **as badge** (appears right away as a badge and disappears when the activity ends; tap opens it large) |
| In the screensaver | off (default) / on – running live activities appear as badges at the top of the screensaver |
| Tap in the screensaver | **saver stays** (details shown over the screensaver) / **end saver** (like any touch, then details on the dashboard) |

`data.badge` in a notification overrides *Show live activity* for that one activity. With
[presence](Presence.md) a display can also hide live activities and badges while nobody is there.

## On the display

- Banners appear at the top in your theme. Several open ones **stack like on iOS**; tap the stack to unfold
  it (count, *less*, *clear all*).
- Hidden live activities become [dynamic badges](#dynamic-badges-live-badges). With dynamic badges off, a
  **glow bar** lights up at the top edge instead (pulse, glow, line or off); tap it or swipe down on it to show
  them again.
- **Swipe half left** for *mute* and *delete*. Normal notifications: fully left deletes, up/down/right only
  hides. Live activities: up, right or fully left collapses them to a badge.
- **Hold** a notification (without `hold_action`) to mute: this one, all running ones, or all for 15 min,
  1 h, 4 h or until 7 am. Muted = no banner, no sound, no wake-up.

## Settings

On the display: settings page › **Notifications** (position top/middle/bottom, distance to the edge, swipe
directions, sound off/important/always, on notification (nothing/screensaver/dashboard, important ones always wake), display time, glow bar style, test sound, dynamic
badges on/off, all views or start page, position).
In HA: switch *Mute notifications*, sensor *Notifications* (number of open notifications).
