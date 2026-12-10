# Display settings, zoom and gestures

Most settings live in Home Assistant; the display has its own settings page for what you want to change right at the wall.

## Set it up

1. On the display, swipe right from the first view, or tap the **gear tab** in the title bar.
2. Pick a section: *Screen*, *Appearance*, *Thermostat*, *Notifications*, *Gestures* or *System*.
3. Changes go to Home Assistant at once (or at the next sign-in, if offline).

> [!TIP]
> The settings page works without Home Assistant and before setup, e.g. to enter the HA address.

## Typical setups

| If … | then … |
|---|---|
| text is too small or too big | **Zoom** in 5 % steps (sidebar *Dashboard* › *Display*, or on the display) |
| you do not want the tab bar | switch off **Title bar**; swipe to change views |
| the display should return to one view | **Start page**: back there after the screen was off for 10 s |
| two fingers swiping up should switch off the lights | automation on the *Swipe* event `up_2` (example below) |
| you want a secret gesture | settings page › *Gestures* › record it and assign it |

<details>
<summary>Settings page sections</summary>

| Section | Contents |
|---|---|
| Screen | brightness, auto brightness, turn off automatically, time until off, proximity, wake on touch, touch sound |
| Appearance | light/dark mode, theme, zoom, title bar |
| Thermostat | presets, schedule, sensor, stand-alone mode without HA |
| Notifications | open notifications, mute, sound, position, swipe directions, glow bar, live badges |
| Gestures | record gestures and assign them |
| System | connection and HA address, update, restart app, clear cache, reset zoom/theme, adb, log |

Rarely used items sit on sub-pages with a back arrow.

</details>

<details>
<summary>Zoom</summary>

Zoom is a factor of the Android system density in **5 % steps** (100 % = system). The X2 and X2i go up to 170 %
(about a 240 px wide CSS layout). Set it via the *Zoom* select entity, the sidebar (*Dashboard* › *Display*) or the
settings page. Zoom changes the column count of sections views like a narrower browser window would.

</details>

<details>
<summary>Swiping between views</summary>

The page follows your finger; neighbouring views are prepared in the background. Release after 18 % of the width (or
with a quick flick) to change the view. A notch at the top shows icon and title of the target view; its icon turns to
the primary colour once releasing will switch.

</details>

<details>
<summary>Gesture events and an example</summary>

| Event entity | Event types |
|---|---|
| *Swipe* | `from_left`, `from_right`, `from_top`, `from_bottom` (one finger from the edge), `left_2` … `down_3` (2–3 fingers) |
| *Tap* | `double_1`, `triple_1`, `long_1`, `tap_2` … `long_3` (2–3 fingers) |
| *Gesture* | your own recorded gestures, by name |
| *Button n*, *Power button*, *Input n press* | `short`, `double`, `triple`, `long` |

Own gestures can also trigger system functions: restart app, open settings, start page, reconnect.
Default: **tap 5 × then swipe down = restart app**.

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
