# HA Panel

[![Sponsor](https://img.shields.io/badge/Sponsor-GitHub-ea4aaa?logo=githubsponsors)](https://github.com/sponsors/chochb)
[![Buy Me a Coffee](https://img.shields.io/badge/Buy%20Me%20a%20Coffee-support-ffdd00?logo=buymeacoffee&logoColor=black)](https://buymeacoffee.com/chochb)
![Home Assistant](https://img.shields.io/badge/Home%20Assistant-2025.1%2B-41BDF5?logo=homeassistant)
![Version](https://img.shields.io/badge/version-2.4-brightgreen)
![License](https://img.shields.io/badge/license-MIT-blue)

**Your Home Assistant dashboard, native on your wall display or tablet.**
For Android wall displays and tablets: Shelly Wall Display X1/X2/XL, Sonoff NSPanel Pro, Android tablets and other
Android wall panels.

[Deutsch](README.de.md) · [Wiki](docs/wiki/Home.md) · [Android app](https://github.com/chochb/HA-Panel)

[![Open your Home Assistant instance and open a repository inside the Home Assistant Community Store.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=chochb&repository=HA-Panel-Integration&category=integration)

![HA Panel on a Shelly Wall Display XL: native dashboard with tiles, weather forecast, chips and media](docs/images/screens/hero-xl.jpg)
<sub>Screenshot from a Shelly Wall Display XL (visionOS theme, dark).</sub>

HA Panel is an Android app that draws your Lovelace dashboard **natively** – no WebView, no browser, no kiosk
hacks. It starts fast, scrolls smoothly even on small, slow panels and keeps running for weeks. On a wall display it
takes the place of the maker's app (Shelly, Sonoff eWeLink), on a tablet the place of a kiosk browser or the HA
Companion App; the original app stays installed and you can switch back at any time. It also uses the device's own
hardware: relays, buttons, light, proximity and temperature sensors, battery. This repository holds the Home Assistant integration (`hapanel`) that
installs, configures and connects the app; the app itself lives in
[chochb/HA-Panel](https://github.com/chochb/HA-Panel).

> **Status: stable.** HA Panel runs every day on Shelly Wall Displays (X2, X2i, XL); users run it on the Sonoff
> NSPanel Pro (Gen1 and Gen2), the X1i and Android tablets. New features arrive on the optional
> [beta channel](#beta-versions-optional) first. You can always switch back to the original app – see
> [Back to the original app](#-back-to-the-original-app).

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/images/performance/performance-en-dark.svg">
  <img alt="Indicative performance comparison on low/mid-range wall panels: WebView solutions vs. HA Panel (page switch, detail views, charts, images, dynamic content, memory, stutter)" src="docs/images/performance/performance-en-light.svg" width="100%">
</picture>

## Contents

[Supported devices](#supported-devices) · [Screenshots](#screenshots) · [Features](#features) ·
[Installation](#installation) · [Security](#-security-model) · [Back to the original app](#-back-to-the-original-app) ·
[Troubleshooting](#troubleshooting) · [Contributing](#contributing) · [Support](#support)

## Supported devices

HA Panel runs on **Android 7.0 or newer** and uses the hardware of each device directly. The integration recognises
the device type and only offers what it has: relays and buttons on wall displays, battery and camera on tablets,
switching back to the maker's app where there is one.

| Device | Status | Android | Hardware HA Panel uses |
|---|---|---|---|
| Shelly Wall Display **X2** | ✅ tested, in daily use | 8.1 (32 bit) | relay, temperature, humidity, light and proximity sensor |
| Shelly Wall Display **X2i** | ✅ tested, in daily use | 11 | relay (no power button) |
| Shelly Wall Display **XL** | ✅ tested, in daily use | 11 | relays, light and proximity sensor |
| Shelly Wall Display **X1** | 🟡 first user report ([#15](https://github.com/chochb/HA-Panel-Integration/issues/15)), runs | – | expected like the X2 |
| Shelly Wall Display **X1i** | ✅ user report ([#16](https://github.com/chochb/HA-Panel-Integration/issues/16)) | 11 | relay, light and proximity sensor (touch only, no buttons) |
| Sonoff **NSPanel Pro** 86 and 120 (Gen1) | ✅ supported (user-tested, [#15](https://github.com/chochb/HA-Panel/issues/15)) | 8.1 | light and proximity sensor, no relays; Android sleep off at setup, instant screen off and wake by touch ([details](docs/wiki/NSPanel-Pro.md)) |
| Sonoff **NSPanel Pro** 86 **Gen2** | ✅ supported (user-tested, [#15](https://github.com/chochb/HA-Panel/issues/15)) | 11 | 2 relays (experimental, can be turned off under *Features*), light and proximity sensor; eWeLink stays available ([details](docs/wiki/NSPanel-Pro.md)) |
| Android tablets, e.g. **Teclast T65** | ✅ reported working by users | 7.0 or newer | battery level and charging sensor (only on devices with a battery), [battery automation](#-android-tablets-battery-automation); camera as motion sensor (experimental, opt-in) |
| Other Android wall panels | 🟡 should work – please report | 7.0 or newer | – |

> **Own an X1 or X1i? Please help!** Install HA Panel, try it for a few days and tell us how it went – what
> works, what doesn't, with a screenshot if possible. Open an
> [issue](https://github.com/chochb/HA-Panel-Integration/issues/new) with the title *“Device report: X1”* (or
> *X1i*). Every report moves a device from 🟡 to ✅. Reports for other Android wall panels are welcome too.

You need Home Assistant **2025.1** or newer, the display in the same network, and **adb over Wi-Fi** switched
on once ([how](#3-enable-adb-on-the-device-once)).

## Screenshots

All screenshots are taken on our own displays (Shelly Wall Display XL and X2i) with a neutral test view.

**Your theme, light or dark** – HA themes are applied natively, light/dark by hand, by the sun or by time:

![The same dashboard in the themes visionOS, Graphite and Liquid Glass, each light and dark](docs/images/screens/themes.jpg)

**Live activities and live badges** – progress and countdowns in a bar with a glowing edge; swipe one away and it
keeps running as a pulsing badge in the badge row:

![Left: two live activities with progress and countdown; right: the same activities as live badges in the badge row](docs/images/screens/live-activities.jpg)

**Pop-ups and dialogs** – Bubble Card pop-ups and Home Assistant's more-info dialogs, drawn natively:

![Left: a Bubble Card pop-up with light tiles; right: the more-info dialog of a light](docs/images/screens/popups.jpg)

**Screensaver** – clock, weather photos and **weather behind glass**: rain, snow, hail, lightning, fog, wind, sun and
stars move between the photo and a clear pane of glass with drops, following the real weather and the time of day
([all weather conditions](docs/wiki/Screensaver.md#weather-behind-glass)):

![Screensaver animation: rain behind glass, drops on the pane refract the photo](docs/images/weather/rainy.webp)

![Overview of all weather conditions](docs/images/weather/overview.jpg)

**Settings on the display** – swipe right from the first view; works even without HA:

![Settings page on the display: screen, appearance, thermostat, notifications, gestures, system](docs/images/screens/settings-display.jpg)

**Settings in Home Assistant** – the sidebar page *HA Panel* holds everything per display:

| Overview | Screen and screensaver | Features |
|---|---|---|
| ![Sidebar page HA Panel: overview of a display](docs/images/screens/sidebar-overview.jpg) | ![Sidebar page HA Panel: screen and screensaver settings](docs/images/screens/sidebar-screen.jpg) | ![Sidebar page HA Panel: live badges, voice assistant, gestures and hardware](docs/images/screens/sidebar-features.jpg) |

**M3 Cards** – all 65 Material 3 cards of [M3 Cards](https://github.com/j0sp0r/m3-cards), drawn natively
(home, energy, status and devices; HA demo data):

![Four views with M3 cards: clock, weather, room, light, climate, cover and media; power summary, balcony battery, meter and gauge; alarm, locks, open windows, progress, status and updates; robot vacuum, 3D printer and electric car](docs/images/screens/m3-overview-light.jpg)

**Cards HA Panel draws natively:**

![Overview of the supported cards in coloured groups: layout, controls, tile features, media, information, energy, Mushroom, Bubble Card and more custom cards](docs/images/screens/cards-overview.png)

## How it works

![Architecture: Home Assistant integration and the app on the display, connected by WebSocket; adb only for installs](docs/images/architecture.svg)

The **integration** is the control centre: it creates a device per display, checks the dashboard, holds every
setting and delivers app updates. The **app** is the home screen of the display: it signs in with its own
restricted HA user, renders the dashboard and reports the display hardware back as entities. adb is used
only to install and update the app and is switched off the rest of the time.

## Features

### <img src="docs/images/icons/dashboard.svg" width="28" align="top" alt=""> Native dashboard

- Sections and masonry views, sub-views, badges, headings, conditional cards and visibility rules.
- Built-in cards: tile (with features), entities, button, glance, gauge, sensor, light, thermostat,
  humidifier, weather forecast, calendar, to-do, map, logbook, media control, picture cards, picture elements,
  **live camera** (HLS), statistic / statistics graph / history graph, alarm panel, plant status, area,
  home summary and the energy cards (distribution, Sankey in Home Assistant's own layout, graphs, gauges;
  day / week / month / year with *compare with previous period* and the date selection card).
- **Camera full screen:** tap a camera for a full-screen live view with sound and optional action buttons.
- **Map:** history paths, marker clusters, scale ruler, zone radius and an overview list.
- **Badges:** state-label options, entity pictures, Mushroom chips; plus [dynamic badges](#-notifications-live-activities-and-dynamic-badges)
  for running live activities.
- Taps, holds and double taps behave like in HA, including the more-info dialogs (bottom sheet, or a centred
  dialog on the landscape XL; drag down to close).
- **Swipe between views:** the page follows your finger, the neighbouring view is already prepared, and a
  notch at the top shows icon and title of the view you are swiping to.
- Your HA theme, fonts and colours; light/dark by hand, by the sun or by time.
- Custom icon sets (`ios:`, `phu:` …) are resolved by Home Assistant and handed to the app.

### <img src="docs/images/icons/zoom.svg" width="28" align="top" alt=""> Zoom, title bar and start page

- **Zoom** in 5 % steps relative to the system density, so the same dashboard fits the small X2 and the XL
  (X2/X2i up to 170 %). Set it in HA (`select.…_zoom`) or on the display.
- Title bar with the view tabs on or off.
- **Start page:** after the screen was off for 10 s the display returns to a view of your choice and closes
  open dialogs, so it always wakes up on the same page.

### Automatic dashboards

The Home Assistant **Overview**, Areas, Map and community dashboards such as **simon42** or **Grafit** consist only of
a strategy that builds the views when the dashboard opens. From integration 2.0 the integration runs the strategy's
original code itself (embedded JavaScript engine, no browser) and sends the finished views to the display; it computes them again in
the background when devices, areas or dashboards change, and only pushes real changes.

- **Overview** can be chosen as the dashboard of a display. Its area tiles open the area pages, the summary tiles
  open the HA pages *Lights*, *Climate*, *Security*, *Maintenance* and *Energy* – the display shows them temporarily
  and returns to your dashboard with the back arrow or a swipe.
- **simon42** and **Grafit**: their own cards (summaries, light and cover groups, Grafit rooms, media and key grids)
  are drawn natively, with live values.
- **Automatic sections:** normal dashboards with a view or section strategy are expanded too.
- **Fast sub pages:** swipe right in any sub page to go back. Sub pages the current view links to are built ahead
  while the display is idle and open instantly; how many is set per display (*Dashboard › Advanced › Preloaded
  pages*, automatic or 0–16; the app stops early when its memory gets tight).
- Runs on Home Assistant OS too (QuickJS engine there, V8 where it loads; both installed by Home Assistant from the
  requirements, nothing is downloaded at runtime).

Compatibility list: [Automatic dashboards](docs/wiki/Automatic-Dashboards.md).

### <img src="docs/images/icons/cards.svg" width="28" align="top" alt=""> Popular custom cards

Mushroom (all cards and chips), Bubble Card (pop-ups, buttons, media, calendar), button-card,
clock-weather-card (with animated icons), vacuum-card and berlin-transport-card are rebuilt natively.
Since app 2.49: hourly-weather, atomic-calendar-revive, week-planner-card and advanced-camera-card/frigate-card
(live view only).

**M3 Cards** (since app 2.41): all 65 cards and the badge of [j0sp0r/m3-cards](https://github.com/j0sp0r/m3-cards)
– Material 3 Expressive for lights, climate, weather, rooms, media, energy, security, presence, vacuum, remote,
3D printer, vehicle, navigation bar and more – are drawn natively from the same YAML. Keep M3 Cards installed in
HA for the browser; the display does not need its JavaScript. Details and known gaps: [M3 Cards](docs/wiki/M3-Cards.md). button-card
supports `custom_fields`, lock, PIN protection, tooltips, spinner and live-stream backgrounds.
Every supported card type with its options: [Supported cards](docs/wiki/Cards.md).

**Card packages** (since app 2.27): a card the app does not know can be added **without an app update** as a
small JSON package that builds it from supported cards (tile, entities, grid …).

- **Catalog:** packages in the app repository are loaded by every display automatically – e.g. the Home Connect
  appliance cards. List and format: [Card packages](https://github.com/chochb/HA-Panel/blob/main/cards/README.md).
- **Your own:** put the file into `/config/www/hapanel/cards/` and list it in `index.json` there; the displays
  load it at the next connection. A local package overrides a catalog package of the same card type.
- **Let an AI write it:** [PROMPT.md](https://github.com/chochb/HA-Panel/blob/main/cards/PROMPT.md); share good packages by pull request.

Native support for a card instead: [Contributing cards](docs/wiki/Contributing-Cards.md).

### <img src="docs/images/icons/repair.svg" width="28" align="top" alt=""> Dashboard check with repairs

Every dashboard assigned to a display is checked against what the app can draw – at start, after every
dashboard change and when a new app version signs in. Unsupported cards or options show up under
**Settings › Repairs**, where you can replace a card by a tile, remove it or ignore the finding. Automatic dashboards
are checked as well, but cannot be edited – their findings only appear in the sidebar, not as repairs.

### <img src="docs/images/icons/device.svg" width="28" align="top" alt=""> The display as a Home Assistant device

- **Screen:** three states off < screensaver < dashboard. For automations: light *Screen* (on = dashboard or
  screensaver, brightness) and switch *Screensaver* (shows and holds it); each optional as an entity. Turn off
  automatically, wake on touch, auto brightness with lux thresholds. See [Screen control](docs/wiki/Screen.md).
- **Proximity / notification:** wake to *nothing*, *screensaver* or *dashboard*; important notifications always
  to the dashboard.
- **Appearance:** dashboard, theme, light/dark mode, zoom, title bar, start page.
- **Maintenance:** app update, restart app, reboot display, open findings of the dashboard check.
- **Sensors:** light, proximity, temperature, humidity, inputs, relays, RAM, CPU, system load, connection,
  number of open notifications.
- **Functions you don't need can be switched off** per display (relays, inputs, buttons, sensors); their
  entities disappear and the display no longer reads them.
- **Entity IDs follow the Shelly scheme** (`<room>_shelly_wall_display_<model>_<attribute>`), and the repair
  *Finish switch from Shelly* takes over the previous IDs – your automations keep working.

### <img src="docs/images/icons/settings.svg" width="28" align="top" alt=""> Settings on the display

Swipe right from the first view (or tap the gear tab) to open the **settings page on the display** – in
the theme of your dashboard:

- **Screen:** brightness, auto brightness, screensaver, wake.
- **Appearance:** mode, theme, zoom, title bar.
- **Thermostat:** presets, schedule, sensor.
- **Notifications:** list of open notifications, mute, sound, position and swipe directions, glow bar,
  dynamic badges (on/off, all views or start page only, position).
- **Gestures:** record your own gestures and assign them.
- **System:** connection and HA address, update, restart app, clear cache, reset zoom/theme, adb, log.

It works without HA and before setup; changes made offline are sent to the integration at the next sign-in.

### <img src="docs/images/icons/gesture.svg" width="28" align="top" alt=""> Buttons, swipes and gestures

- Hardware buttons, swipes from the edges, taps (double, triple, long press) and swipes with 2–3 fingers
  arrive as **event entities**, ready for automations (e.g. two-finger swipe up = all lights off).
- **Record your own gestures** on the display (taps, holds and swipes, also with several fingers) and assign
  them to a system function (restart app, settings, start page, reconnect) or send them to HA as an event.
  Default: tap 5 × then swipe down = restart app. More: [Wiki › Display settings](docs/wiki/Display-Settings.md).

### <img src="docs/images/icons/screensaver.svg" width="28" align="top" alt=""> Screensaver

![Three screensaver modes: clock with weather, photos with clock, a dashboard page](docs/images/screensaver.svg)

Starts after a delay without touch and can turn the screen off later. Three modes:
**clock** (digital or analog, with date, weather, calendar, to-dos, sensor values and what is playing),
**photos** from one source: weather photos, Pixabay photos on a theme, HA media folders or image/camera
entities (rotating or as a grid), always with a clock,
or **a page of your dashboard**. Media players appear only while something plays (title, artist, optional
cover). Tap the weather or the media block to open the details. The select entity `screen_state`
(`off` / `saver` / `on`) lets automations control it.

- **Weather images:** free photos (or Pixabay) per weather condition, optionally with **moving weather** (rain,
  snow, lightning, fog, stars). They follow the time of day (dawn, day, dusk, night by sun elevation).
- **Photo change:** after a time, on a change of weather or time of day, or not at all; **transition** fade,
  fade with slow zoom (Ken Burns) or cut, with adjustable duration.

### <img src="docs/images/icons/thermostat.svg" width="28" align="top" alt=""> Thermostat on the display

![Thermostat: the display reads a Bluetooth sensor and switches its relay itself; Home Assistant configures it](docs/images/thermostat.svg)

The display reads a **Bluetooth sensor** (BTHome or SwitchBot) or its own temperature sensor (X2) and
switches its relay by **schedule and presets** (comfort, eco, night, away) with hysteresis. Home Assistant
configures it and shows it as a `climate` entity – but the display keeps regulating when HA or Wi-Fi is
down: after one minute without HA it can switch to a **stand-alone mode** with only the thermostat view and
the settings. The Bluetooth sensor stays connected **directly to the display** (readings that reach the
Bluetooth proxy count too); HA is only the fallback. Bluetooth is switched on automatically when needed and
restarted when Android stops accepting scans. Repairs warn when the sensor goes quiet or sits in another room.

### <img src="docs/images/icons/voice.svg" width="28" align="top" alt=""> Voice assistant

Wake word on the display itself (Okay Nabu, Hey Jarvis, Alexa, Hey Mycroft; adjustable sensitivity). After
the wake word the display streams to your **Assist pipeline** and plays the answer. It is a normal
`assist_satellite`, so announcements and *start conversation* work too.

**Voice typing on the keyboard:** HA Panel registers itself as the voice input of the display. The microphone
key of the on-screen keyboard dictates into any text field – a to-do item, a search, a message – using Android
speech recognition where available, otherwise the speech-to-text of your Assist pipeline.

### <img src="docs/images/icons/notify.svg" width="28" align="top" alt=""> Notifications, live activities and dynamic badges

`notify.hapanel_<display>` speaks the **Companion App format**: title, message, icon, colour, image,
actions, sticky, importance, `clear_notification` and `command_screen_on/off`. Messages are queued while a
display is offline.

- **Banners** at the top in your theme; several open ones stack like on iOS – tap to unfold the list.
- **Live activities** (`live_update`) show as a bar with **progress and countdown**.
- **Dynamic badges:** swipe a live activity up, right or fully left and it keeps running as a small,
  softly pulsing **badge in the badge row of the view** – icon, title and progress in %. If the view has no
  badges, the row appears just for it. Tap the badge for the details of the related entity (`entity_id`),
  hold it to show the activity again. On the display: on/off, all views or start page only, position
  centre / left / right.
- **As badge right away**: per display a new live activity can appear directly as a badge (no bar to
  swipe away) and disappear when it ends; `data: badge: true/false` decides per notification. Optionally live
  badges also show **in the screensaver** – tapping one keeps the screensaver or ends it, as set.
- **Presence**: presence/motion sensors, people or an area tell each display whether someone is there –
  live activities and badges are shown only then (automations simply send to all displays). Optionally the
  screen goes to the screensaver or off when nobody is there. [Wiki › Presence](docs/wiki/Presence.md)
- With dynamic badges off, a **glow bar** at the top edge reminds you of hidden activities (pulse, glow,
  line or off).
- Swipe half left for **mute / delete**. Hold to **mute** this one, all running ones or all for 15 min,
  1 h, 4 h or until 7 am.
- **Tap and hold actions** like in the dashboard (navigate, more-info, toggle, perform action, URL); a
  notification with an `entity_id` opens the view that shows the entity.
- Sound off / important only / always; position top / middle / bottom; wake target (nothing / screensaver / dashboard) and display time.

![A live activity is swiped away and keeps running as a pulsing badge in the badge row of the view](docs/images/live-badges.svg)

More: [Wiki › Notifications](docs/wiki/Notifications.md).

### <img src="docs/images/icons/energy.svg" width="28" align="top" alt=""> Android tablets: battery automation

Tablets on the charger around the clock wear out their battery. The **battery automation** keeps it
between two limits – charging on at ≤ 20 %, off at ≥ 80 % (adjustable):

- **On the device:** HA Panel stops and starts **Android's own charging** – no extra hardware. Android has no
  public API for this; it works where the kernel has a charging switch and the app may write it (usually
  **root**). Below 10 % the app always charges again, even without Home Assistant.
- **Outlet (optional):** for tablets without root, HA switches the plug of the power supply; if the tablet stays
  offline for 10 min, the plug is turned on.
- *Automatic* picks the device when possible, otherwise the outlet. Battery level and charging are also sensors
  for your own automations.

More: [Wiki › Battery automation](docs/wiki/Battery-Automation.md).

### <img src="docs/images/icons/bluetooth.svg" width="28" align="top" alt=""> Bluetooth proxy

Each display can act as a Bluetooth proxy for Home Assistant (it shows up as an ESPHome device) – more range
for BLE sensors in every room.

### <img src="docs/images/icons/update.svg" width="28" align="top" alt=""> Updates from Home Assistant

New app versions appear as **update entities** with release notes and **progress in %**. The integration
checks the SHA-256, picks the smaller APK for the display's CPU, keeps the previous version for a roll-back
and needs no computer. The display's settings page shows the offered version and its changes as well.
**Beta channel:** set **Update channel** (sidebar page HA Panel › Maintenance) to *Beta* to get pre-releases there first
([wiki](https://github.com/chochb/HA-Panel-Integration/wiki/Beta-Channel)).

### <img src="docs/images/icons/check.svg" width="28" align="top" alt=""> Self-healing

Watchdog, restart after a crash without the Android dialog, memory care on long uptimes, automatic reconnect,
and adb switched off again after 30 minutes without HA.

### <img src="docs/images/icons/help.svg" width="28" align="top" alt=""> Everything in one place

The sidebar page **HA Panel** holds all settings per display: display, screen, screensaver, maintenance,
thermostat, voice, functions and an *Advanced* section. Drag the display tabs into the order you like.
Entities (sensors, weather, info entities, media players) are picked with Home Assistant's own **entity
search**. Commands sent to a display (restart, reboot …) show a **wait dialog** until the display confirms.
Repairs and notifications name a display by its **device name and area** (e.g. *Living room Shelly Wall
Display XL*), never by the Android codename. The **?** at the top right opens this documentation.

## Installation

![Setup: enable adb, allow debugging, pick a dashboard, done](docs/images/setup.svg)

### 1. Install the integration

[![Open your Home Assistant instance and open a repository inside the Home Assistant Community Store.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=chochb&repository=HA-Panel-Integration&category=integration)

**Home Assistant 2026.11 or newer (Marketplace):** Settings › **Marketplace** › add a repository by link ›
`https://github.com/chochb/HA-Panel-Integration`. Install **HA Panel**, restart Home Assistant.

**Older versions (HACS):** HACS › ⋮ › **Custom repositories** › `https://github.com/chochb/HA-Panel-Integration`,
category **Integration**. Install **HA Panel**, restart Home Assistant.

Then: Settings › Devices & services › **Add integration** › *HA Panel*, or:

[![Open your Home Assistant instance and start setting up a new integration.](https://my.home-assistant.io/badges/config_flow_start.svg)](https://my.home-assistant.io/redirect/config_flow_start/?domain=hapanel)

Manual alternative: copy `custom_components/hapanel` to `config/custom_components/` and restart.

### 2. Source for the app

Integration › **Configure** › **Source for app updates**:

```
https://github.com/chochb/HA-Panel/releases/latest/download
```

### Beta versions (optional)

New versions are released as **beta** first and become stable after testing. App and integration have
separate switches:

| | Beta on | Back to stable |
|---|---|---|
| **Integration** | HACS/Marketplace › HA Panel › ⋮ › *Redownload* › turn on **Show beta versions**, pick the `b` version (e.g. `0.57.0b1`) | turn the switch off, install the latest stable version |
| **App** (per display) | sidebar page HA Panel › Maintenance › **Update channel** = *Beta* | set the channel to *Stable*, install the stable version via the update entity |

The app beta needs the GitHub source from step 2; it is found automatically. Betas may contain bugs – use
them on a display you can reach. Details: [wiki](https://github.com/chochb/HA-Panel-Integration/wiki/Beta-Channel).

### 3. Enable adb on the device (once)

The integration installs and maintains the app over adb (Wi-Fi, port 5555). Switch it on once:

**Shelly Wall Display**

1. On the display: Settings › General › About device. Tap the **Firmware (F)** and **Hardware (H)** rows:
   - X2 from firmware 2.8.4: `H F H H F F F F`
   - older firmware and other models: `F H F F H F H H`

   The Shelly developer options open; at the bottom tap **Open Android settings**.
2. Developer options: turn on **USB debugging**.
3. Connect a computer by USB, run `adb devices`, confirm on the display, then `adb tcpip 5555`.
   From firmware 2.8.5 (X2i and others) just turn on **Enable ADB over WiFi** in the developer options instead – no computer needed ([#28](https://github.com/chochb/HA-Panel-Integration/issues/28)).

**Sonoff NSPanel Pro:** turn on developer mode and ADB in the eWeLink app or on the panel – see
[Wiki › NSPanel Pro](docs/wiki/NSPanel-Pro.md).

**Android tablets and other panels:** Android settings › About › tap **Build number** 7 times, then Developer
options › **USB debugging** (and **Wireless debugging** / `adb tcpip 5555` by USB once). Some panels ship with adb
on port 5555 already.

### 4. Set up the device

Integration › **Configure** › **Set up display** › IP address – the same wizard for every device type. Displays
known to the **Shelly integration** also get a repair **“Set up HA Panel”**. The wizard checks adb, asks you to
confirm **“Allow USB debugging? – Always allow”** on the device (the NSPanel Pro does not ask), lets you pick a
dashboard and installs the app as the home screen. It recognises the device type and sets up what it needs, e.g.
Android's own screen sleep off on the NSPanel Pro. Details: [Wiki › Installation](docs/wiki/Installation.md).

**Shelly:** afterwards the repair **“Finish switch from Shelly”** can disable the Shelly entry and hand the entity
IDs over. Turn off dimming and screen off in the Shelly Stargate display settings before or after setup. Stargate
keeps running in the background and would otherwise dim or turn off the screen next to HA Panel
([#32](https://github.com/chochb/HA-Panel-Integration/issues/32)).

**Tablets:** you can also install the APK yourself and sign in from the app (Home Assistant URL); the display then
appears in Home Assistant as a new display to approve.

## <img src="docs/images/icons/security.svg" width="28" align="top" alt=""> Security model

![Security: one local HA user, a token and a key per display; unknown displays need approval](docs/images/security.svg)

- One **local, non-admin HA user “HA Panel”**, created and managed by the integration.
- Each display has its **own refresh token** – revoking it disconnects only that display.
- **New displays must be approved.** The display then receives a random key; HA stores only its SHA-256.
  A sign-in with a known display ID but without the right key is held back and reported.
- adb uses the integration's own key, confirmed once on the display, and is **off in normal operation**.
- APKs are installed only when their SHA-256 matches.

More: [Wiki › Security](docs/wiki/Security.md).

## <img src="docs/images/icons/switch.svg" width="28" align="top" alt=""> Back to the original app

![Switching between HA Panel and the original app, uninstall and factory reset](docs/images/switchover.svg)

Sidebar **HA Panel** › display › **Advanced**:

- **Switch to the original app:** the app the device came with becomes the home screen again – Shelly Stargate on
  Shelly Wall Displays, eWeLink on the Sonoff NSPanel Pro, the HA Companion App or the previous launcher on
  tablets. HA Panel stays installed but idle. On Shelly displays the Shelly entry is enabled again and the entity
  IDs go back to Shelly. **Switch to HA Panel** reverses it.
- **Uninstall HA Panel:** removes the app and the display; settings are kept for a later reinstall.
- **Factory reset** (Shelly only): uninstall, then reset the display through Shelly (Wi-Fi and settings are lost).

## Troubleshooting

See [Wiki › Troubleshooting](docs/wiki/Troubleshooting.md). Bugs and ideas:
[issues](https://github.com/chochb/HA-Panel-Integration/issues).

## Contributing

Card support lives in the app – see [CONTRIBUTING](https://github.com/chochb/HA-Panel/blob/main/CONTRIBUTING.md)
and [Wiki › Contributing cards](docs/wiki/Contributing-Cards.md). Integration tests: `pytest`
(analyzer tests run without Home Assistant; the rest needs `pytest-homeassistant-custom-component`).

## Support

If HA Panel is useful to you, you can support its development via [GitHub Sponsors](https://github.com/sponsors/chochb) or [Buy Me a Coffee](https://buymeacoffee.com/chochb).

## License

MIT, see [LICENSE](LICENSE). Icons: [Material Design Icons](https://pictogrammers.com/library/mdi/)
(Apache-2.0). Illustrations in `docs/images` are drawn; screenshots in `docs/images/screens` are taken on our own displays. Screensaver weather photos are
CC0 / public domain ([credits](https://github.com/chochb/HA-Panel/blob/main/weather/CREDITS.md)); sky colours
of the animated weather from [Nimbus Weather Card](https://github.com/maxfok/nimbus-weather-card) (MIT).

## Disclaimer

HA Panel is not affiliated with Shelly / Allterco Robotics or Home Assistant. Shelly and Wall Display are
trademarks of their respective owners.

### Settings language

The HA Panel sidebar includes a **Language** selector: **Automatic (Home Assistant)**, **English**, **Deutsch**, **Français**, **Nederlands**, **Español**, **Italiano** and **Polski**. Automatic follows the Home Assistant profile language (unsupported languages use English). The choice is saved in this browser separately for each Home Assistant user. It translates the settings, help, and diagrams without renaming entities or changing commands or the Assist pipeline. The Android app has its own language choice under **Appearance → Language**.

**Adding or correcting a language:** translations live in one file per language,
`custom_components/hapanel/frontend/i18n/<code>.json` (`{"German source text": "translation"}`). To add a language,
copy `en.json` to `<code>.json`, translate the values (keep `{0}`, `{1}` placeholders), add `['<code>', 'Name']` to
`LANGUAGES` in `hapanel-i18n.js` and open a pull request. Missing entries fall back to English. For the Android app,
add `app/src/main/res/values-<code>/settings.xml` and `strings.xml` in the HA-Panel repository.

Frontend translation checks: `node --test tests/frontend-i18n.test.mjs` (Node 22 or later).
