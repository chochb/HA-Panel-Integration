# HA Panel

[![Sponsor](https://img.shields.io/badge/Sponsor-GitHub-ea4aaa?logo=githubsponsors)](https://github.com/sponsors/chochb)
![Home Assistant](https://img.shields.io/badge/Home%20Assistant-2025.1%2B-41BDF5?logo=homeassistant)
![License](https://img.shields.io/badge/license-MIT-blue)

**Your Home Assistant dashboard, native on the Shelly Wall Display.**

[Deutsch](README.de.md) · [Wiki](docs/wiki/Home.md) · [Android app](https://github.com/chochb/HA-Panel)

![HA Panel on a wall display: native dashboard with tiles, weather and media](docs/images/hero.svg)
<sub>Drawn illustration, not a screenshot.</sub>

HA Panel replaces the Shelly app on a Shelly Wall Display with an Android app that draws your Lovelace
dashboard **natively** – no WebView, no browser, no kiosk hacks. It starts fast, scrolls smoothly even on the
small X2 and keeps running for weeks. This repository holds the Home Assistant integration (`hapanel`) that
installs, configures and connects the app; the app itself lives in
[chochb/HA-Panel](https://github.com/chochb/HA-Panel).

> **Status:** early public release, in daily use on four displays (X2, X2i, XL). You can always switch back
> to the Shelly app – see [Back to the Shelly app](#-back-to-the-shelly-app).

## Contents

[Supported devices](#supported-devices) · [Features](#features) · [Installation](#installation) ·
[Security](#-security-model) · [Back to the Shelly app](#-back-to-the-shelly-app) ·
[Troubleshooting](#troubleshooting) · [Contributing](#contributing) · [Support](#support)

## Supported devices

| Device | Android | Hardware HA Panel uses |
|---|---|---|
| Shelly Wall Display **X2** | 8.1 (32 bit) | relay, temperature, humidity, light and proximity sensor |
| Shelly Wall Display **X2i** | 11 | relay (no power button) |
| Shelly Wall Display **XL** | 11 | relays, light and proximity sensor |

You need Home Assistant **2025.1** or newer, the display in the same network, and **adb over Wi-Fi** switched
on once ([how](#3-enable-adb-on-the-display-once)).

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
  statistic / statistics graph / history graph, alarm panel, plant status, area, home summary and the energy
  cards (distribution, Sankey, graphs, gauges).
- Taps, holds and double taps behave like in HA, including the more-info dialogs.
- Your HA theme, fonts and colours; light/dark by hand, by the sun or by time.
- Custom icon sets (`ios:`, `phu:` …) are resolved by Home Assistant and handed to the app.

### <img src="docs/images/icons/cards.svg" width="28" align="top" alt=""> Popular custom cards

Mushroom (all cards and chips), Bubble Card (pop-ups, buttons, media, calendar), button-card,
clock-weather-card, vacuum-card and berlin-transport-card are rebuilt natively. Missing a card? See
[Contributing cards](docs/wiki/Contributing-Cards.md) – there is a ready-made prompt for AI assistants.

### <img src="docs/images/icons/repair.svg" width="28" align="top" alt=""> Dashboard check with repairs

Every dashboard assigned to a display is checked against what the app can draw – at start, after every
dashboard change and when a new app version signs in. Unsupported cards or options show up under
**Settings › Repairs**, where you can replace a card by a tile, remove it or ignore the finding.

### <img src="docs/images/icons/device.svg" width="28" align="top" alt=""> The display as a Home Assistant device

- **Screen:** on/off, brightness, auto brightness with lux thresholds, wake on proximity or touch, sleep timer,
  zoom/density, title bar on/off, restart app, reboot.
- **Sensors:** light, proximity, temperature, humidity, inputs, relays, RAM, CPU, connection.
- **Entity IDs follow the Shelly scheme** (`<room>_shelly_wall_display_<model>_<attribute>`), and the repair
  *Finish switch from Shelly* takes over the previous IDs – your automations keep working.

### <img src="docs/images/icons/gesture.svg" width="28" align="top" alt=""> Buttons, swipes and gestures

Hardware buttons, swipes from the edges, taps and multi-finger gestures arrive as **event entities**, ready
for automations (e.g. swipe up = all lights off).

### <img src="docs/images/icons/screensaver.svg" width="28" align="top" alt=""> Screensaver

![Three screensaver modes: clock with weather, photos with clock, a dashboard page](docs/images/screensaver.svg)

Starts after a delay without touch and can turn the screen off later. Three modes:
**clock** (digital or analog, with date, weather, calendar, to-dos, sensor values and what is playing),
**photos** (HA media folder, image URLs, cameras, random or weather photos that crossfade, always with a clock),
or **a page of your dashboard**. Tap the weather or the media block to open the details. The select entity
`screen_state` (`off` / `saver` / `on`) lets automations control it.

### <img src="docs/images/icons/thermostat.svg" width="28" align="top" alt=""> Thermostat on the display

![Thermostat: the display reads a Bluetooth sensor and switches its relay itself; Home Assistant configures it](docs/images/thermostat.svg)

The display reads a **Bluetooth sensor** (BTHome or SwitchBot) directly and switches its relay by **schedule
and presets** (comfort, eco, night, away) with hysteresis. Home Assistant configures it and shows it as a
`climate` entity – but the display keeps regulating when HA or Wi-Fi is down. Repairs warn when the sensor
goes quiet or sits in another room.

### <img src="docs/images/icons/voice.svg" width="28" align="top" alt=""> Voice assistant

Wake word on the display itself (Okay Nabu, Hey Jarvis, Alexa, Hey Mycroft; adjustable sensitivity). After
the wake word the display streams to your **Assist pipeline** and plays the answer. It is a normal
`assist_satellite`, so announcements and *start conversation* work too.

### <img src="docs/images/icons/notify.svg" width="28" align="top" alt=""> Notifications

`notify.hapanel_<display>` speaks the **Companion App format**: title, message, image, actions, sticky,
importance, colour, live updates with progress and chronometer, `clear_notification`, and
`command_screen_on/off`. Messages are queued while a display is offline.

### <img src="docs/images/icons/bluetooth.svg" width="28" align="top" alt=""> Bluetooth proxy

Each display can act as a Bluetooth proxy for Home Assistant – more range for BLE sensors in every room.

### <img src="docs/images/icons/update.svg" width="28" align="top" alt=""> Updates from Home Assistant

New app versions appear as **update entities** with release notes and progress. The integration checks the
SHA-256, picks the smaller APK for the display's CPU, keeps the previous version for a roll-back and needs no
computer.

### <img src="docs/images/icons/check.svg" width="28" align="top" alt=""> Self-healing

Watchdog, restart after a crash without the Android dialog, memory care on long uptimes, automatic reconnect,
and adb switched off again after 30 minutes without HA.

### <img src="docs/images/icons/help.svg" width="28" align="top" alt=""> Everything in one place

The sidebar page **HA Panel** holds all settings per display: display, screen, screensaver, maintenance,
thermostat, voice, functions and an *Advanced* section. The **?** at the top right opens this documentation.

## Installation

![Setup: enable adb, allow debugging, pick a dashboard, done](docs/images/setup.svg)

### 1. Install the integration

**Home Assistant 2026.11 or newer (Marketplace):** Settings › **Marketplace** › add a repository by link ›
`https://github.com/chochb/HA-Panel-Integration`. Install **HA Panel**, restart Home Assistant.

**Older versions (HACS):** HACS › ⋮ › **Custom repositories** › `https://github.com/chochb/HA-Panel-Integration`,
category **Integration**. Install **HA Panel**, restart Home Assistant.

Then: Settings › Devices & services › **Add integration** › *HA Panel*.
Manual alternative: copy `custom_components/hapanel` to `config/custom_components/` and restart.

### 2. Source for the app

Integration › **Configure** › **Source for app updates**:

```
https://github.com/chochb/HA-Panel/releases/latest/download
```

### 3. Enable adb on the display (once)

1. On the display: Settings › General › About device. Tap the **Firmware (F)** and **Hardware (H)** rows:
   - X2 from firmware 2.8.4: `H F H H F F F F`
   - older firmware and other models: `F H F F H F H H`

   The Shelly developer options open; at the bottom tap **Open Android settings**.
2. Developer options: turn on **USB debugging**.
3. Connect a computer by USB, run `adb devices`, confirm on the display, then `adb tcpip 5555`.

### 4. Set up the display

Displays known to the **Shelly integration** get a repair **“Set up HA Panel”**; any other display:
integration › **Configure** › **Set up display** › IP address. The wizard checks adb, asks you to confirm
**“Allow USB debugging? – Always allow”** on the display, lets you pick a dashboard and installs the app.
Afterwards the repair **“Finish switch from Shelly”** can disable the Shelly entry and hand the entity IDs
over. Details: [Wiki › Installation](docs/wiki/Installation.md).

## <img src="docs/images/icons/security.svg" width="28" align="top" alt=""> Security model

![Security: one local HA user, a token and a key per display; unknown displays need approval](docs/images/security.svg)

- One **local, non-admin HA user “HA Panel”**, created and managed by the integration.
- Each display has its **own refresh token** – revoking it disconnects only that display.
- **New displays must be approved.** The display then receives a random key; HA stores only its SHA-256.
  A sign-in with a known display ID but without the right key is held back and reported.
- adb uses the integration's own key, confirmed once on the display, and is **off in normal operation**.
- APKs are installed only when their SHA-256 matches.

More: [Wiki › Security](docs/wiki/Security.md).

## <img src="docs/images/icons/switch.svg" width="28" align="top" alt=""> Back to the Shelly app

![Switching between HA Panel and the Shelly app, uninstall and factory reset](docs/images/switchover.svg)

Sidebar **HA Panel** › display › **Advanced**:

- **Switch to Shelly Stargate:** the Shelly app becomes the home screen again, HA Panel stays installed but
  idle, the Shelly entry is enabled and entity IDs go back to Shelly. **Switch to HA Panel** reverses it.
- **Uninstall HA Panel:** removes the app and the display; settings are kept for a later reinstall.
- **Factory reset:** uninstall, then reset the display through Shelly (Wi-Fi and settings are lost).

## Troubleshooting

See [Wiki › Troubleshooting](docs/wiki/Troubleshooting.md). Bugs and ideas:
[issues](https://github.com/chochb/HA-Panel-Integration/issues).

## Contributing

Card support lives in the app – see [CONTRIBUTING](https://github.com/chochb/HA-Panel/blob/main/CONTRIBUTING.md)
and [Wiki › Contributing cards](docs/wiki/Contributing-Cards.md). Integration tests: `pytest`
(analyzer tests run without Home Assistant; the rest needs `pytest-homeassistant-custom-component`).

## Support

If HA Panel is useful to you, you can support its development via [GitHub Sponsors](https://github.com/sponsors/chochb).

## License

MIT, see [LICENSE](LICENSE). Icons: [Material Design Icons](https://pictogrammers.com/library/mdi/)
(Apache-2.0). Illustrations in `docs/images` are drawn, not screenshots.

## Disclaimer

HA Panel is not affiliated with Shelly / Allterco Robotics or Home Assistant. Shelly and Wall Display are
trademarks of their respective owners.
