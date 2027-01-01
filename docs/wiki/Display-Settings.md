# Display settings, zoom and gestures

What the display shows and how it reacts to touch: dashboard, theme, zoom, pop-ups, gestures and buttons. Everything is set in Home Assistant; the display also has its own settings page for changes right at the wall.

![Dashboard on the display](../images/wiki/a/a-dash.webp)

1. **Badges** at the top, as in HA; live activities slot in here.
2. **Cards** are drawn by HA Panel itself: tap toggles, long press opens the details.
3. **Larger cards** from HACS (here media) run natively too.
4. **Swipe** left or right to change the view.

## Set it up

![Area Dashboard and appearance in HA Panel](../images/wiki/dash-setup.jpg)

1. **HA Panel** › display › area **Dashboard and appearance**.
2. **Dashboard**: dashboard, title bar, back button (per subview if needed), zoom and preloaded pages.
3. **Appearance**: theme, light/dark (with *Automatic* by sun or time) and animations.

Below follow the cards **Pop-ups**, **Interaction** and **Web content**: how pop-ups look and close, touch sound and touch area, iframe and web cards. The home view after waking is under **Screen** › *Wake and keep awake*, gestures and the buttons on the frame in the area **Gestures and buttons**.

On the display: swipe right from the first view or tap the **gear** in the title bar. That page also works without Home Assistant, e.g. to enter the HA address.

## Typical setups

| I want … | Setting |
|---|---|
| bigger or smaller text | **Zoom** in 5 % steps |
| no tab bar | **Title bar** off; swipe to change views |
| back to one view after the screen was off | **After waking** (Screen › *Wake and keep awake*) |
| two fingers up to switch off the lights | automation on the *Swipe* event `up_2` (example below) |
| a secret gesture | display settings page › *Gestures and buttons* › record and assign |
| to hit small buttons more easily | **Larger touch area** *Normal* or *Large* |
| nobody to change settings at the wall | *System* › *Access and entities* › **Settings on the display** (see below) |

## In detail

<!-- help:view -->
<details><summary>View and entities</summary>
<a id="view"></a>

Each display is configured separately: choose the display at the top, then the area. Changes apply immediately; only the thermostat is saved as a whole. Which areas appear depends on the device.

**System › HA Panel page** applies to this browser: *Show help* shows or hides info icons and help chips. *Entity controls* shows an icon next to each setting: tap it to make that setting an entity on the device (for automations and dashboards), tap again to remove it. The value is the same wherever you change it. *Offer to apply elsewhere* asks after a change whether it should also go to displays that had the same value. *Language* sets the language of this page (default: as Home Assistant). The *Pixabay API key* applies to all displays and fetches the screensaver photos from Pixabay. *Support HA Panel* links to GitHub Sponsors and Buy Me a Coffee (optional).

</details>
<!-- /help:view -->

<!-- help:dashboard -->
<details><summary>Dashboard</summary>
<a id="dashboard"></a>

![Dashboard](../images/wiki/help/style.svg)

Dashboard and home view define what the display shows; theme and light/dark set the colours, as in HA.

| Setting | Effect |
|---|---|
| **Pop-ups** | how cards open as pop-ups: centred or sheet from the bottom, size, corners, blur, dimming, colour (card, theme or fixed), *Behind* dimmed and blurred, *Close* on tap outside and after a time (default 60 s). Per card in YAML: `hapanel_popup: {position: sheet, blur: 10, color: theme}` |
| **Preloaded pages** | how many views are prepared in the background (*Automatic* fits the device's memory) |
| **Touch sound** | click on every tap |
| **Larger touch area** | a tap just next to a small element (chip, badge, button) still hits it: *Normal* 48 dp, *Large* 64 dp, *Off* |
| **iframe cards** | *Off*, *Home network* (default) or *All addresses*; a web view runs only while the card is visible |
| **Show unsupported cards on the web** | `custom:` cards HA Panel cannot draw appear in the real HA frontend; costs memory and time, only on strong displays |

</details>
<!-- /help:dashboard -->

<!-- help:gestures -->
<details><summary>Gestures and buttons</summary>
<a id="gestures"></a>

![Area Gestures and buttons](../images/wiki/gestures-setup.jpg)

Gestures are made on the screen: tap, long press, swipe, from the edge, with 1 to 3 fingers. Buttons are the buttons on the frame and the switch input (SW). The input does not switch a relay by itself: assign it here, e.g. *Toggle entity* with relay 1.

**One list for dashboard and screensaver:** each gesture has *Applies in* Dashboard, Screensaver or Both and can trigger the same actions everywhere. In the dashboard one finger is normal use, so gestures there need 2 or 3 fingers, the edge or a sequence. In the screensaver a single tap ends it; gestures there are a single swipe (1 to 3 fingers) and double tap, plus the actions *Next/Previous photo*, *Pause/resume slideshow* and *To dashboard*. The *Gestures in the screensaver* switch turns all screensaver gestures off. Buttons: one row per button, **Edit** assigns short, double, triple and long press. Screensaver gestures need app 3.4.8 or later.

Each assignment starts an action: app function (screensaver, screen off, mode, user, start timer, settings …), open view or dashboard, open or toggle entity, script. *Event to HA only (automation)* reports it and an automation decides. Buttons always report their event, even when assigned.

The emergency restart (tap 5×, then swipe down) is preset and restarts the app when it hangs.

</details>
<!-- /help:gestures -->

<a id="local-settings-access"></a>
<details>
<summary>Settings on the display (lock, PIN)</summary>

*System › Access and entities › Settings on the display* decides when the settings can be opened at the wall:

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

Display settings page › *System › Maintenance › Restart display*, or the gesture/button action *Restart display*. It runs on the display via local adb, so it also works without a connection to Home Assistant. **First use:** Android asks *“Allow USB debugging?”*: tick *Always allow from this computer* and tap *Allow* once. *Restart app* only restarts HA Panel.

</details>

<details>
<summary>Zoom, swiping, back button, animations</summary>

- **Zoom** is a factor of the Android system density (100 % = system). It changes the column count of sections views like a narrower browser window. X2 and X2i go up to 170 %.
- **Swiping between views**: the page follows your finger; release after 18 % of the width or flick. A notch at the top shows the target view.
- **Back button on subviews**: without a title bar, subviews get a round back button. Turn it off if your dashboard has its own (Bubble Card, M3 navigation); **Per subview › Edit** sets it per page.
- **Animations**: card_mod `@keyframes`, button-card `spin`, animated GIF/WebP. Off saves power on weak displays; they pause anyway while the screensaver runs or the screen is off.

</details>

<details>
<summary>Display settings page sections</summary>

| Section | Contents |
|---|---|
| Local controls (top) | own view: thermostat, switch relays, local timers – works without HA |
| Dashboard and appearance | *Appearance*: light/dark, theme, night mode, zoom, title bar · *Operation*: touch sound, volume, touch area, animations, back button |
| Screen | *Without touch*: turn off automatically, off after · *Wake and keep awake*: touch, proximity · *Brightness* |
| Screensaver | show the screensaver now |
| Users and modes | choose mode and user (when set up) |
| Live activities and badges | open notifications, mute, sound, position, swipe directions, glow bar, live badges |
| Gestures and buttons | record and assign gestures, button assignments |
| System | connection and info, update, language, maintenance (reconnect, restarts, cache), advanced (Android, adb, log) |

Same sections and names as HA Panel in Home Assistant. Wide displays show the list on the left and the section on the right, small ones the list first.

</details>

<a id="local-controls"></a>
<details>
<summary>Local controls (thermostat, relays, timers)</summary>

Own view for everything that runs on the display without Home Assistant. Only what the display has is shown:

- **Thermostat**, when it is turned on in HA: target temperature, mode, *Schedule*.
- **Relays**: one row per free relay to switch it. Name and icon come from the switch in HA. Hide one under *Hardware and presence › Relays and inputs › In local controls*. The thermostat's relay is shown as *Heating* and cannot be switched here. NSPanel Pro Gen2 relays are missing, only the integration switches them.
- **Timers**: running local timers with *+1 min* and *Stop*, quick start 1–30 min or *Other…*. These timers run in the app and are reported to HA as soon as it is reachable.

Open it from the top row of the settings page, the gesture/button action *Open local controls*, a button with the navigation path `/<dashboard>/__local`, or automatically: set *Hardware and presence › Local controls › When HA is down* to *Show local controls*, and it opens after about 2 minutes without HA and closes when HA is back. This works with or without a thermostat; *Turn the screen on for it* (off by default) wakes the screen right away, otherwise the view is there once someone wakes the display. Also a step of the *Basic display settings* setup assistant. Controls always work; the gear and *Schedule* follow the lock under *Settings on the display*.

</details>

<a id="camera-live-view-webrtc"></a>
<details>
<summary>Camera live view (WebRTC)</summary>

By default cameras play over HLS: works on every display and network, but the picture is 2–3 seconds behind. With **WebRTC** it is practically live (app 3.4.12b3 and later).

- Turn it on per display under *Hardware and presence › Camera live view (WebRTC)*, in the app under *Settings › Hardware*, with the switch entity *Camera live view (WebRTC)* or in the *Basic display settings* assistant (step *Cameras*). Off by default.
- When turned on, the display downloads a verified module once from the GitHub release (7–12 MB, checked against the checksum built into the app). *Download now* fetches it right away, otherwise it loads the first time it is needed.
- Then open a camera full screen, tap the connection pill at the top left and choose *WebRTC* (or *WebRTC compatibility mode* for a distorted picture). The choice is stored per camera and display. HLS stays the default, and if WebRTC fails the display falls back to HLS.
- Turning it off deletes the module; *Delete* frees the storage without turning WebRTC off (it loads again when needed). Both take full effect after the next app restart.
- Cameras that only offer WebRTC (e.g. some doorbells) need it turned on. Needs about 50–100 MB more memory while a WebRTC picture runs; no talkback.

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
