# HA Panel

[![Sponsor](https://img.shields.io/badge/Sponsor-GitHub-ea4aaa?logo=githubsponsors)](https://github.com/sponsors/chochb)

**A native Home Assistant dashboard for Shelly Wall Displays.**

[Deutsch](README.de.md) · [Wiki](docs/wiki/Home.md) · [Android app](https://github.com/chochb/hapanel)

HA Panel replaces the Shelly app on a Shelly Wall Display with an Android app that renders your
Lovelace dashboard **natively** (no WebView, no browser). This repository contains the Home Assistant
integration (`hapanel`) that installs, configures and connects the app. The app itself lives in
[chochb/hapanel](https://github.com/chochb/hapanel).

> Status: early public release. Tested on four displays (X2, X2i, XL). Use at your own risk; you can
> always switch back to the Shelly app (see [Switching back](#switching-back-to-the-shelly-app)).

## Supported devices

| Device | Android | Notes |
|---|---|---|
| Shelly Wall Display **X2** | 8.1 (32 bit) | relay, temperature/humidity, light and proximity sensor |
| Shelly Wall Display **X2i** | 11 | no power button |
| Shelly Wall Display **XL** | 11 | relays, no temperature/humidity sensor |

Requirements: Home Assistant **2025.1** or newer, the display on the same network, **adb over Wi-Fi**
enabled once on the display (see [Installation](#installation)).

## Features

**Dashboard**
- Renders a Lovelace dashboard natively: tiles, entities, buttons, headings, badges, areas, grids and
  stacks, thermostat, weather, calendar, to-do, map, logbook, media control, camera (live HLS),
  energy cards and many tile features.
- Popular custom cards: Mushroom, Bubble Card, button-card, clock-weather-card, vacuum-card and more.
- Every dashboard assigned to a display is checked against what the app supports. Unsupported items
  show up as **repairs** and can be replaced by a tile or removed there.
- Your HA theme, light/dark mode (manual, by sun or by time) and custom icon sets (`ios:`, `phu:` …).

**Display as a Home Assistant device**
- Entities are named after the Shelly scheme (`<room>_shelly_wall_display_<model>_<attribute>`), so
  existing automations keep working.
- Screen: on/off, brightness, auto brightness, wake on proximity/touch, sleep timer, restart app, reboot.
- Sensors: light, proximity, temperature, humidity, inputs, relays, RAM/CPU, connection.
- Events: buttons, swipes, taps, gestures.
- Notifications: `notify.hapanel_<display>` with the data format of the Companion App
  (title, image, actions, sticky, live updates with progress).

**Built-in functions (all optional, can be switched off per display)**
- **Screensaver**: clock (digital/analog) with date, weather and info entities, photos (media folder,
  image URLs, weather photos) or a dashboard page; optionally turns the screen off afterwards.
- **Thermostat** on the display: reads a Bluetooth sensor (BTHome or SwitchBot) directly and switches a
  relay by schedule and presets. Keeps regulating without Home Assistant.
- **Voice assistant**: wake word on the display (Okay Nabu, Hey Jarvis, Alexa, Hey Mycroft), Assist
  pipeline in HA, works as an `assist_satellite`.
- **Bluetooth proxy** for Home Assistant.
- **App updates** as normal HA update entities.

All display settings live in the **HA Panel** sidebar page in Home Assistant.

## Installation

### 1. Install the integration (HACS)

1. HACS › three dots › **Custom repositories** › add `https://github.com/chochb/hapanel-integration`,
   category **Integration**.
2. Install **HA Panel**, restart Home Assistant.
3. Settings › Devices & services › **Add integration** › *HA Panel*.

Manual alternative: copy `custom_components/hapanel` to `config/custom_components/` and restart.

### 2. Source for the app

Integration options › **Source for app updates**:
`https://github.com/chochb/hapanel/releases/latest/download`.
The integration downloads `hapanel.json` and `hapanel.apk`, checks the SHA-256 and offers new versions as
update entities. Without a source, put both files into `/config/hapanel/` yourself.

### 3. Enable adb on the display (once)

HA Panel installs via adb over Wi-Fi (port 5555).

1. On the display: Settings › General › About device. Tap the **Firmware (F)** and **Hardware (H)** rows:
   - X2 from firmware 2.8.4: `H F H H F F F F`
   - older firmware and other models: `F H F F H F H H`

   The Shelly developer options open; at the bottom tap **Open Android settings**.
2. Developer options: turn on **USB debugging**.
3. Connect a computer by USB, run `adb devices`, confirm on the display, then `adb tcpip 5555`.

### 4. Set up the display

- Displays known to the **Shelly integration** get a repair **“Set up HA Panel”**, or
- integration options › **Set up display** › IP address.

The wizard checks adb, asks you to confirm **“Allow USB debugging? – Always allow”** on the display,
lets you pick a dashboard and installs the app. HA Panel becomes the home screen; adb is switched off in
normal operation. Afterwards the repair **“Finish switch from Shelly”** can disable the Shelly entry and
hand the previous entity IDs over to HA Panel.

Details: [Wiki › Installation](docs/wiki/Installation.md).

## Security model

- The integration creates one **local, non-admin HA user “HA Panel”**. Each display gets its own
  refresh token (`HA Panel: <display>`); revoking it disconnects only that display.
- **New displays must be approved** (repair “… wants to connect”). On approval the display receives a
  random **key**; HA stores only its SHA-256. A sign-in with a known display ID but without the right key
  is held back and reported.
- adb uses the integration's own key (`/config/.storage/hapanel_adbkey`), confirmed once on the display.
  The app switches adb **off** in normal operation and only opens it for installs and updates.
- APKs are only installed when the SHA-256 from `hapanel.json` matches.

More: [Wiki › Security](docs/wiki/Security.md).

## Switching back to the Shelly app

Sidebar **HA Panel** › display › **Advanced**:

- **Switch to Shelly Stargate**: the Shelly app becomes the home screen again, HA Panel stays installed
  but idle, its HA device is disabled, the Shelly entry is enabled and entity IDs go back to Shelly.
  **Switch to HA Panel** reverses it.
- **Uninstall HA Panel**: removes the app and the display from HA Panel. Settings are kept for a later
  reinstall.
- **Factory reset**: uninstall, then reset the display through Shelly (Wi-Fi and settings are lost).

See [Wiki › Stargate, uninstall, reset](docs/wiki/Stargate-and-Uninstall.md).

## Troubleshooting

See [Wiki › Troubleshooting](docs/wiki/Troubleshooting.md). Bugs and ideas:
[issues](https://github.com/chochb/hapanel-integration/issues).

## Development

- Tests: `pytest` (analyzer tests run without Home Assistant; integration tests need
  `pytest-homeassistant-custom-component`). `tests/capabilities.json` holds sample app capabilities.

## Support

If HA Panel is useful to you, you can support its development via [GitHub Sponsors](https://github.com/sponsors/chochb).

## License

MIT, see [LICENSE](LICENSE).

## Disclaimer

HA Panel is not affiliated with Shelly / Allterco Robotics or Home Assistant. Shelly and Wall Display
are trademarks of their respective owners.
