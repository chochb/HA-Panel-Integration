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
| text is too small or too big | **Zoom** in 5 % steps (sidebar *Dashboard and appearance* › *Display*, or on the display) |
| you do not want the tab bar | switch off **Title bar**; swipe to change views |
| the display should return to one view | **Start page**: back there after the screen was off for 10 s |
| two fingers swiping up should switch off the lights | automation on the *Swipe* event `up_2` (example below) |
| you want a secret gesture | settings page › *Gestures* › record it and assign it |

<!-- help:view -->
<a id="view"></a>

## View and entities

The HA Panel page configures each display separately: choose the display at the top, then the area (Overview, Dashboard and appearance, Screen, Screensaver, Live badges, Voice assistant, Gestures and buttons, Thermostat, Hardware, Presence, Battery automation, System). Changes apply immediately; only the thermostat is saved as a whole. Which cards appear depends on the device.

System › View applies to this browser: “Show help” shows or hides info icons, help chips and hints. “Entity switches” shows the “also on the device” icon next to each setting.

Also on the device: many settings exist only on this page at first, without an entity. Tapping the icon creates them as an entity (category configuration) on the device, e.g. for automations and dashboards; tapping again removes it. The value is always the same, wherever you change it.

“Show all on the device” creates all of them for this display. “Restore defaults” keeps only Screen and Screensaver as entities; the setting values stay unchanged.

<!-- /help:view -->

<!-- help:dashboard -->
<a id="dashboard"></a>

## Dashboard

![Dashboard](../images/wiki/help/style.svg)

Dashboard and home page define what the display shows. Theme and mode set the colours, as in HA.

**Pop-ups** (Dashboard › Pop-ups): how HA Panel shows a card as pop-up (tap in the screensaver, card of a notification). Position centred or sheet from the bottom, width and height in % (0 = automatic), corners, background blur (Android 12+), dimming, opacity, colour from the card (card colour or entity colour, lights in their light colour), from the theme or fixed, close on tap outside and close automatically after a few seconds without touch (default 60 s, 0 = never; also more-info opened from the screensaver). Per card in its YAML: `hapanel_popup: {position: sheet, blur: 10, color: theme}`. More-info always shows Home Assistant's content; badges follow the theme.

**Web content** (Dashboard › Web content): HA Panel draws everything natively; web views only where you allow them. *iframe cards*: Off, Home network (Home Assistant, `/local/…`, LAN addresses, default) or All addresses. The web view only runs while the card is visible (about 60–120 MB). *Show unsupported cards on the web*: cards HA Panel cannot draw natively (`custom:…`) appear in the real Home Assistant frontend instead of the placeholder „Card not supported“. Each such card loads the whole HA frontend (about 150–250 MB, several seconds, at most 3 at a time), so page changes get noticeably slower. Only available on strong displays (from 1.5 GB RAM, Android 8, WebView 100); on weaker displays such as the Shelly Wall Display X2 the switch is locked. Web cards use the app's theme and light/dark mode; if a web view stops (low memory), only that card shows a note – the app keeps running (app 3.4.4 and later).

**Touch area** (Dashboard › Controls › Larger touch area): if you tap just next to a small element (chip, badge, button in a tile, navigation bar), HA Panel still counts it as a tap on that element instead of the card behind it. *Normal* (default): touch area at least 48 dp, up to 12 dp around the element. *Large*: at least 64 dp, up to 20 dp. *Off*: only the exact area counts. A separate button next to it always keeps its own tap; swiping and scrolling are unchanged. Per display, also on the display's own settings page (app 3.4.6 and later).

<!-- /help:dashboard -->

<!-- help:gestures -->
<a id="gestures"></a>

## Gestures and buttons

Gestures are made on the screen: tap, long press, swipe, from the edge, with 1 to 3 fingers. Buttons are the buttons on the frame and the switch input (SW). The input does not switch a relay by itself: assign it here, e.g. *Toggle entity* with relay 1. In HA it also appears as the sensor *Input 1* and the event *Input 1 press*.

Each assignment starts an action: app function, open view or dashboard, open or toggle entity, script. “Event to HA only” reports the gesture to the “Gesture” entity and an automation decides. Buttons always report their event, even when assigned.

The emergency restart (tap 5×, then swipe down) is preset and restarts the app when it hangs.

<!-- /help:gestures -->

## Local settings access

*HA Panel page › System › Settings on the display* decides when the settings can be opened on the display itself (from integration 3.1.1b5 and app 3.3.2b6):

| Option | Connected to HA | Without connection |
|---|---|---|
| Always (default) | open | open |
| Always, with PIN | after the PIN | after the PIN |
| Only without connection | locked | open |
| Only without connection, with PIN | locked | after the PIN |
| Never | locked | locked |

It applies to every way in: the swipe from the first view, the cog in the title bar, gestures and buttons with *Settings*, and with them the Android settings. Swiping between views keeps working. The option is stored on the display, so it also holds after a restart or power cut without Home Assistant. An open settings page closes, and the Android settings are left, as soon as the option no longer allows them, for example when the connection comes back. Managing the display from the HA Panel page always stays possible. While the settings are locked, other apps are locked too: if another app comes to the front (for example the Sonoff app via the hidden floating button of the NSPanel Pro), HA Panel comes back after about a second; the other app keeps running in the background (app 3.3.4).

The PIN (4 to 8 digits) is set in the same card. The display only stores a salted hash. If you pick a *with PIN* option before a PIN exists, the PIN field appears and the option applies once the PIN is saved. Deleting the PIN turns *Always, with PIN* into *Always* and *Only without connection, with PIN* into *Only without connection*. *Always, with PIN* needs integration 3.1.2 and app 3.3.3. On the display you type the PIN on the number pad of the PIN window; the Android keyboard does not open (app 3.3.4).

## Restart display

*Settings › System › Maintenance and advanced › Restart display* restarts the whole device (from app 3.2b6). It is also available as action *Restart display* for gestures and buttons.

The restart runs on the display itself via local adb, so it also works when the display has no connection to Home Assistant. If adb is off, the app switches it on briefly and off again after the restart. Only if that fails does it ask the integration.

> **First use:** Android asks **“Allow USB debugging?”** on the display. Tick **“Always allow from this computer”** and tap **Allow** once – after that every restart runs without asking.

*Restart app* (same page) only restarts HA Panel, not the device.

<details>
<summary>Settings page sections</summary>

| Section | Contents |
|---|---|
| Screen | brightness, auto brightness, turn off automatically, time until off, proximity, wake on touch, touch sound, larger touch area, animations |
| Appearance | light/dark mode, theme, zoom, title bar |
| Thermostat | presets, schedule, sensor, stand-alone mode without HA |
| Notifications | open notifications, mute, sound, position, swipe directions, glow bar, live badges |
| Gestures | record gestures and assign them |
| System | connection and HA address, update, restart app, clear cache, reset zoom/theme, adb, log, language (English, German, French, Dutch, Spanish, Italian, Polish, Slovak) |

Rarely used items sit on sub-pages with a back arrow.

</details>

<details>
<summary>Animations</summary>

Cards can move like in the browser: card_mod `@keyframes` with `animation` on `ha-card` (shadow, border colour, background, opacity, transform) and on icons (`ha-tile-icon`, `ha-state-icon`, `ha-icon`, `mushroom-shape-icon`), button-card `spin`/`rotate` and animated GIF/WebP images. See [Cards](Cards.md) › card_mod.

The **Animations** switch (Dashboard and appearance › Display, entity `switch.…_animations`, default on) turns them off per display. They also pause while the screensaver runs, the screen is off, the app is in the background or Android's animation scale is 0 (developer options/accessibility). Off saves power on weak displays.

</details>

<details>
<summary>Back button on subviews</summary>

Without a title bar, subviews and dashboards shown for now get a round back button top left. If your dashboard brings its own back buttons (e.g. Bubble Card, M3 navigation), turn off **Back button on subviews** (Dashboard and appearance › Display, entity `switch.…_back_button_on_subviews`, default on) per display. Going back by gesture or key still works. With the title bar on, its back arrow stays.

The switch is the default. **Subviews › Choose …** lists the subviews of the display's dashboard (automatic dashboards included); tick or untick each page, or use *All on/off*. Only differences are saved; new subviews follow the default, removed ones drop out. *Dashboards shown for now* sets the button for dashboards opened by a gesture or key. With the title bar on, both are greyed out.

</details>

<details>
<summary>Zoom</summary>

Zoom is a factor of the Android system density in **5 % steps** (100 % = system). The X2 and X2i go up to 170 %
(about a 240 px wide CSS layout). Set it via the *Zoom* select entity, the sidebar (*Dashboard and appearance* › *Display*) or the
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

> **Which swipes are reported?** A one-finger swipe that starts in the middle of the screen is *not* reported – that is normal scrolling and moving sliders. Reported are one-finger swipes that **start at the screen edge** and swipes with **2 or 3 fingers** anywhere, in any direction. Panels whose touchscreen detects only one finger (e.g. Sonoff NSPanel Pro) therefore only have the edge swipes.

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
