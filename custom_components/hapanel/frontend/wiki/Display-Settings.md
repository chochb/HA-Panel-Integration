# Display settings, zoom and gestures

What the display shows and how it reacts to touch: dashboard, theme, zoom, pop-ups, gestures and buttons. Everything is set in Home Assistant; the display also has its own settings page for changes right at the wall.

## Set it up

![Area Dashboard and appearance in HA Panel](../images/wiki/dash-setup.jpg)

1. **HA Panel** › display › area **Dashboard and appearance**.
2. **Dashboard**: pick the dashboard, optionally the **Home view**, and how pop-ups look.
3. **Appearance**: light/dark (theme, title bar and zoom also appear here where the display supports them).
4. **Display**, **Performance**, **Interaction**: back button, animations, preloaded pages, touch sound, touch area.
5. Gestures and the buttons on the frame: area **Gestures and buttons**.

On the display: swipe right from the first view or tap the **gear** in the title bar. That page also works without Home Assistant, e.g. to enter the HA address.

## Typical setups

| I want … | Setting |
|---|---|
| bigger or smaller text | **Zoom** in 5 % steps |
| no tab bar | **Title bar** off; swipe to change views |
| back to one view after the screen was off | **Home view** |
| two fingers up to switch off the lights | automation on the *Swipe* event `up_2` (example below) |
| a secret gesture | display settings page › *Gestures* › record and assign |
| to hit small buttons more easily | **Larger touch area** *Normal* or *Large* |
| nobody to change settings at the wall | *System* › **Settings on the display** (see below) |

<!-- help:view -->
<a id="view"></a>

## View and entities

Each display is configured separately: choose the display at the top, then the area. Changes apply immediately; only the thermostat is saved as a whole. Which areas appear depends on the device.

**System › View options** applies to this browser: *Show help* shows or hides info icons and help chips. *Entity controls* shows an icon next to each setting: tap it to make that setting an entity on the device (for automations and dashboards), tap again to remove it. The value is the same wherever you change it.

<!-- /help:view -->

<!-- help:dashboard -->
<a id="dashboard"></a>

## Dashboard

![Dashboard](../images/wiki/help/style.svg)

Dashboard and home view define what the display shows; theme and light/dark set the colours, as in HA.

| Setting | Effect |
|---|---|
| **Pop-ups** | how cards open as pop-ups: centred or sheet from the bottom, size, corners, blur, dimming, colour (card, theme or fixed), close on tap outside, close automatically (default 60 s). Per card in YAML: `hapanel_popup: {position: sheet, blur: 10, color: theme}` |
| **Preloaded pages** | how many views are prepared in the background (*Automatic* fits the device's memory) |
| **Touch sound** | click on every tap |
| **Larger touch area** | a tap just next to a small element (chip, badge, button) still hits it: *Normal* 48 dp, *Large* 64 dp, *Off* |
| **iframe cards** | *Off*, *Home network* (default) or *All addresses*; a web view runs only while the card is visible |
| **Show unsupported cards on the web** | `custom:` cards HA Panel cannot draw appear in the real HA frontend; costs memory and time, only on strong displays |

<!-- /help:dashboard -->

<!-- help:gestures -->
<a id="gestures"></a>

## Gestures and buttons

![Area Gestures and buttons](../images/wiki/gestures-setup.jpg)

Gestures are made on the screen: tap, long press, swipe, from the edge, with 1 to 3 fingers. Buttons are the buttons on the frame and the switch input (SW). The input does not switch a relay by itself: assign it here, e.g. *Toggle entity* with relay 1.

Each assignment starts an action: app function (screensaver, screen off, mode, start timer, settings …), open view or dashboard, open or toggle entity, script. *Event to HA only (automation)* reports it and an automation decides. Buttons always report their event, even when assigned.

The emergency restart (tap 5×, then swipe down) is preset and restarts the app when it hangs.

<!-- /help:gestures -->

## In detail

<a id="local-settings-access"></a>
<details>
<summary>Settings on the display (lock, PIN)</summary>

*System › Settings on the display* decides when the settings can be opened at the wall:

| Option | Connected to HA | Without connection |
|---|---|---|
| Always (default) | open | open |
| Always, with PIN | after the PIN | after the PIN |
| Only without connection | locked | open |
| Only without connection, with PIN | locked | after the PIN |
| Never | locked | locked |

It applies to every way in (swipe, gear, gestures, buttons) and to the Android settings. The option is stored on the display and holds without Home Assistant. While locked, other apps that come to the front are closed again. The PIN (4 to 8 digits) is set in the same card; the display stores only a salted hash.

</details>

<details>
<summary>Restart display</summary>

Display settings page › *System › Maintenance and advanced › Restart display*, or the gesture/button action *Restart display*. It runs on the display via local adb, so it also works without a connection to Home Assistant. **First use:** Android asks *“Allow USB debugging?”*: tick *Always allow from this computer* and tap *Allow* once. *Restart app* only restarts HA Panel.

</details>

<details>
<summary>Zoom, swiping, back button, animations</summary>

- **Zoom** is a factor of the Android system density (100 % = system). It changes the column count of sections views like a narrower browser window. X2 and X2i go up to 170 %.
- **Swiping between views**: the page follows your finger; release after 18 % of the width or flick. A notch at the top shows the target view.
- **Back button on subviews**: without a title bar, subviews get a round back button. Turn it off if your dashboard has its own (Bubble Card, M3 navigation); **Subviews › Choose …** sets it per page.
- **Animations**: card_mod `@keyframes`, button-card `spin`, animated GIF/WebP. Off saves power on weak displays; they pause anyway while the screensaver runs or the screen is off.

</details>

<details>
<summary>Display settings page sections</summary>

| Section | Contents |
|---|---|
| Screen | brightness, auto brightness, turn off automatically, proximity, touch, touch sound, touch area, animations |
| Appearance | light/dark, theme, zoom, title bar |
| Thermostat | presets, schedule, sensor, stand-alone without HA |
| Notifications | open notifications, mute, sound, position, swipe directions, glow bar, live badges |
| Gestures | record gestures and assign them |
| System | connection and HA address, update, restart app, adb, log, language |

</details>

<details>
<summary>Gesture events and an example</summary>

| Event entity | Event types |
|---|---|
| *Swipe* | `from_left`, `from_right`, `from_top`, `from_bottom` (one finger from the edge), `left_2` … `down_3` (2–3 fingers) |
| *Tap* | `double_1`, `triple_1`, `long_1`, `tap_2` … `long_3` (2–3 fingers) |
| *Gesture* | your own recorded gestures, by name |
| *Button n*, *Power button*, *Input n press* | `short`, `double`, `triple`, `long` |

A one-finger swipe starting in the middle of the screen is normal scrolling and is not reported. Panels whose touchscreen detects only one finger (e.g. NSPanel Pro) only have the edge swipes.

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
