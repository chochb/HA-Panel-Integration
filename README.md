# HA Panel

[![Sponsor](https://img.shields.io/badge/Sponsor-GitHub-ea4aaa?logo=githubsponsors)](https://github.com/sponsors/chochb)
[![Buy Me a Coffee](https://img.shields.io/badge/Buy%20Me%20a%20Coffee-support-ffdd00?logo=buymeacoffee&logoColor=black)](https://buymeacoffee.com/chochb)
![Home Assistant](https://img.shields.io/badge/Home%20Assistant-2025.1%2B-41BDF5?logo=homeassistant)
![License](https://img.shields.io/badge/license-MIT-blue)

**Turn any Android device into a native Home Assistant wall panel – tablet or dedicated panel.**

[Deutsch](README.de.md) · [Wiki](docs/wiki/Home.md) · [Android app](https://github.com/chochb/HA-Panel)

[![Open your Home Assistant instance and open a repository inside the Home Assistant Community Store.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=chochb&repository=HA-Panel-Integration&category=integration)

![Slideshow: native dashboard, themes, live activities, pop-ups, screensaver, M3 Cards, settings in Home Assistant and on the display](docs/images/gallery-en.webp)

HA Panel is an Android app that draws your Lovelace dashboard **natively**: no WebView (only for single cards if you turn it on), no browser, no kiosk app. It
starts fast, scrolls smoothly on small panels and uses the device's own hardware (relays, buttons, light, proximity
and temperature sensors, battery). This repository holds the Home Assistant integration that installs, configures and
updates the app; the app itself lives in [chochb/HA-Panel](https://github.com/chochb/HA-Panel).

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/images/performance/performance-en-dark.svg">
  <img alt="Indicative performance comparison on low/mid-range Android devices: WebView solutions vs. HA Panel" src="docs/images/performance/performance-en-light.svg" width="100%">
</picture>

## Devices

Any device with **Android 7.0 or newer**. The integration recognises the device and only offers what it has.

| Device | Status | Hardware HA Panel uses |
|---|---|---|
| Any Android device 7.0+ (tablet, panel, …) | ✅ | dashboard, screensaver, notifications, voice (with microphone), battery if present |
| Android tablets (e.g. Teclast T65) | ✅ | battery and charging, [battery automation](docs/wiki/Battery-Automation.md), camera as motion sensor (opt-in) |
| Sonoff NSPanel Pro 86/120 (Gen1), 86 Gen2 | ✅ | light and proximity sensor; Gen2: 2 relays (experimental) · [details](docs/wiki/NSPanel-Pro.md) |
| Shelly Wall Display X2, X2i, XL, X1i | ✅ | relays, buttons, temperature, humidity, light and proximity sensor |
| Shelly Wall Display X1 | ✅ | relay, input, temperature, humidity, light sensor (the X1 has no proximity sensor) |

The original app (eWeLink, Shelly, Companion App or launcher) stays installed; you can
[switch back](docs/wiki/Stargate-and-Uninstall.md) at any time.

## Features

| | |
|---|---|
| **Native dashboard** | sections, masonry, badges, conditions, more-info dialogs, live camera, energy, maps; your theme light or dark; swipe between views |
| **Automatic dashboards** | Overview, Areas, [simon42](https://github.com/TheRealSimon42/simon42-dashboard-strategy), [Grafit](https://github.com/dnlbbrg/grafit-cards) and other strategies, computed in HA · [wiki](docs/wiki/Automatic-Dashboards.md) |
| **Custom cards** | Mushroom, Bubble Card, button-card, all 65 [M3 Cards](docs/wiki/M3-Cards.md), card_mod, UIX Forge and more; iframe cards and, as an option, unsupported cards on the web · [all cards](docs/wiki/Cards.md) |
| **Screen and screensaver** | off / screensaver / dashboard as entities; clock, photos, weather behind glass, events & to-dos · [screen](docs/wiki/Screen.md) · [screensaver](docs/wiki/Screensaver.md) |
| **Notifications** | Companion App format, live activities with progress, live badges, pop-up cards, [blueprint](docs/wiki/Notifications.md#blueprint) for notifications without YAML · [wiki](docs/wiki/Notifications.md) |
| **Presence** | show live activities only when someone is in the room · [wiki](docs/wiki/Presence.md) |
| **Thermostat** | the display switches its relay by schedule, also without HA or Wi-Fi |
| **Voice** | wake word on the display, Assist satellite, dictation on the keyboard; paused in Do not disturb or Sleep · [modes](docs/wiki/Modes.md) |
| **Gestures and buttons** | swipes, taps, own gestures and hardware buttons as event entities · [wiki](docs/wiki/Display-Settings.md) |
| **Dashboard check** | unsupported cards or options show up as issues, with a fix |
| **Updates and history** | app updates from HA with beta channel, history of what the display did and why · [beta](docs/wiki/Beta-Channel.md) |
| **Bluetooth proxy** | every display can extend Bluetooth for HA |

All settings live on the sidebar page **HA Panel** in Home Assistant, in 8 languages (EN, DE, FR, NL, ES, IT, PL, SK), with a wiki behind the book
button. A settings page on the display works even without HA.

## Installation

1. Settings › **Marketplace** (HA 2026.11+) or **HACS** › add `https://github.com/chochb/HA-Panel-Integration`,
   install **HA Panel**, restart Home Assistant.
2. Settings › Devices & services › **Add integration** › *HA Panel*.
3. Turn on **adb over Wi-Fi** on the device once ([how, per device](docs/wiki/Installation.md)).
4. The device shows up under **Discovered** (or *Add device* › IP address). The wizard installs the app, picks a
   dashboard and runs a self-check.

[![Open your Home Assistant instance and start setting up a new integration.](https://my.home-assistant.io/badges/config_flow_start.svg)](https://my.home-assistant.io/redirect/config_flow_start/?domain=hapanel)

Details, app source and manual install: [Wiki › Installation](docs/wiki/Installation.md).

## Security

A restricted local HA user, a token and a key per display, new displays need approval, adb only while needed, APKs
checked by SHA-256. More: [Wiki › Security](docs/wiki/Security.md).

## Help and contributing

- [Troubleshooting](docs/wiki/Troubleshooting.md) · [issues](https://github.com/chochb/HA-Panel-Integration/issues)
- New cards: [Contributing cards](docs/wiki/Contributing-Cards.md) and the app's
  [CONTRIBUTING](https://github.com/chochb/HA-Panel/blob/main/CONTRIBUTING.md).
- Translations: one file per language in `custom_components/hapanel/frontend/i18n/<code>.json`; the wiki in
  `docs/wiki/<Page>.<code>.md`.
- Tests: `pytest` (needs `pytest-homeassistant-custom-component`), `node --test tests/frontend-i18n.test.mjs`.

## Support

If HA Panel is useful to you: [GitHub Sponsors](https://github.com/sponsors/chochb) or
[Buy Me a Coffee](https://buymeacoffee.com/chochb).

## License

MIT, see [LICENSE](LICENSE). Icons: [Material Design Icons](https://pictogrammers.com/library/mdi/) (Apache-2.0).
Screenshots are taken on our own displays. Weather photos CC0 / public domain
([credits](https://github.com/chochb/HA-Panel/blob/main/weather/CREDITS.md)); sky colours of the animated weather from
[Nimbus Weather Card](https://github.com/maxfok/nimbus-weather-card) (MIT).

HA Panel is not affiliated with Home Assistant, Shelly or Sonoff. All trademarks belong to their owners.
