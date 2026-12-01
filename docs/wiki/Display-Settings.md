# Settings on the display, zoom and gestures

## Settings page on the display

Swipe right from the first view, or tap the **gear tab** in the title bar. The page uses the theme of your
dashboard and works without HA and before setup. Changes made offline reach the integration at the next
sign-in.

| Section | Contents |
|---|---|
| Screen | brightness, auto brightness, screensaver, wake on touch, proximity action |
| Appearance | light/dark mode, theme, zoom, title bar |
| Thermostat | presets, schedule, sensor, stand-alone mode without HA |
| Notifications | open notifications, mute, sound, position, swipe directions, glow bar, dynamic badges |
| Gestures | record gestures and assign them |
| System | connection and HA address, update, restart app (with confirmation), clear cache, reset zoom/theme, adb, log |

Rarely used items sit on sub-pages with a back arrow; the back button closes them.

## Proximity

*Since app 2.27 / integration 0.58.0.* Select *Proximity* (sidebar › display › *Screen*, or the select entity):

| Option | Effect |
|---|---|
| Nothing | the proximity sensor does not wake the display |
| Wake | screen on; a running screensaver stays and its *turn screen off* timer starts again |
| Wake and end screensaver | screen on and back to the dashboard |

## Zoom

Zoom is a factor of the Android system density in **5 % steps** (100 % = system). The X2 and X2i go up to
170 %, which is about a 240 px wide CSS layout. Set it

- in HA: the *Zoom* select entity of the display, or the sidebar **HA Panel** › display › *Display*, or
- on the display: settings page › *Appearance*.

Zoom changes the column count of sections views the same way a narrower browser window would.

## Title bar and start page

- The *Title bar* switch shows or hides the bar with the view tabs. Without it, swipe to change views.
- **Start page** (*Home view* switch, view chosen in the sidebar): after the screen was off for
  10 s, the display goes back to that view and closes open dialogs.

## Swiping between views

The page follows your finger; the neighbouring views are prepared in the background. Release after 18 % of
the width (or with a quick flick) to change the view. A notch at the top shows icon and title of the target
view; its icon turns to the primary colour once releasing will switch.

## Gestures

Entity IDs follow the Shelly scheme (`event.<room>_shelly_wall_display_<model>_…`).

| Event entity | Event types |
|---|---|
| *Swipe* | `from_left`, `from_right`, `from_top`, `from_bottom` (one finger from the edge), `left_2` … `down_3` (2–3 fingers) |
| *Tap* | `double_1`, `triple_1`, `long_1`, `tap_2` … `long_3` (2–3 fingers) |
| *Gesture* | your own recorded gestures, by name |
| *Button n*, *Power button*, *Input n press* | `short`, `double`, `triple`, `long` |

**Own gestures:** settings page › *Gestures* › record a combination of taps, holds and swipes (also with
several fingers), then assign it to a system function – restart app, open settings, start page, reconnect –
or send it to HA as an event. Default: **tap 5 × then swipe down = restart app**.

Example automation:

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
