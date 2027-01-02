<div align="center">

<img src="docs/images/readme/hero.webp" alt="HA Panel on a Shelly Wall Display XL and, upright, on an X2i" width="760">

# HA Panel

**Your Home Assistant dashboard, native on the wall display.**<br>
Fast even on small panels, with screensaver, live activities, voice, users and modes.

[![Sponsor](https://img.shields.io/badge/Sponsor-GitHub-ea4aaa?logo=githubsponsors)](https://github.com/sponsors/chochb)
[![Buy Me a Coffee](https://img.shields.io/badge/Buy%20Me%20a%20Coffee-support-ffdd00?logo=buymeacoffee&logoColor=black)](https://buymeacoffee.com/chochb)
![Home Assistant](https://img.shields.io/badge/Home%20Assistant-2025.1%2B-41BDF5?logo=homeassistant)
![License](https://img.shields.io/badge/license-MIT-blue)

[Deutsch](README.de.md) · [Wiki](docs/wiki/Home.md) · [Android app](https://github.com/chochb/HA-Panel)

[![Open your Home Assistant instance and open a repository inside the Home Assistant Community Store.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=chochb&repository=HA-Panel-Integration&category=integration)

</div>

HA Panel is an Android app that draws your Lovelace dashboard **natively**: no WebView (only for single cards if you turn it on), no browser, no kiosk app. It
starts fast, scrolls smoothly on small panels and uses the device's own hardware (relays, buttons, light, proximity
and temperature sensors, battery). This repository holds the Home Assistant integration that installs, configures and
updates the app; the app itself lives in [chochb/HA-Panel](https://github.com/chochb/HA-Panel).

## What HA Panel does

<table>
<tr>
<td width="33%" valign="top">
<a href="docs/wiki/Cards.md"><img src="docs/images/readme/f-dash.webp" alt="M3 Cards dashboards, drawn natively"></a>
<p><b>Your dashboard, native</b><br>
The same cards as in HA, drawn by the app: Mushroom, Bubble Card, all 65 M3 Cards and many more.<br>
<a href="docs/wiki/Cards.md">All cards</a></p>
</td>
<td width="33%" valign="top">
<a href="docs/wiki/Screensaver.md"><img src="docs/images/readme/f-saver.webp" alt="Screensaver with thunderstorm behind glass"></a>
<p><b>Screensaver</b><br>
Clock, weather behind glass, photos, events and to-dos, music.<br>
<a href="docs/wiki/Screensaver.md">Screensaver</a></p>
</td>
<td width="33%" valign="top">
<a href="docs/wiki/Notifications.md"><img src="docs/images/readme/f-live.webp" alt="Live activities with progress at the top of the dashboard"></a>
<p><b>Live activities and timers</b><br>
Remaining time, progress, countdown. Swiped away, they carry on as a badge.<br>
<a href="docs/wiki/Notifications.md">Notifications</a></p>
</td>
</tr>
<tr>
<td width="33%" valign="top">
<a href="docs/wiki/Display-Settings.md"><img src="docs/images/readme/f-popups.webp" alt="More-info dialog of a light"></a>
<p><b>Pop-ups and more-info</b><br>
Like in HA, as a window or as a sheet from below.<br>
<a href="docs/wiki/Display-Settings.md">Dashboard and appearance</a></p>
</td>
<td width="33%" valign="top">
<a href="docs/wiki/Display-Settings.md"><img src="docs/images/readme/f-themes.webp" alt="Graphite and Liquid Glass themes, light and dark"></a>
<p><b>Your themes</b><br>
Light, dark or by the sun, with your HA themes.<br>
<a href="docs/wiki/Display-Settings.md">Dashboard and appearance</a></p>
</td>
<td width="33%" valign="top">
<a href="docs/wiki/Modes.md"><img src="docs/images/readme/f-modes.webp" alt="Mode and user as a circle in the screensaver"></a>
<p><b>Users and modes</b><br>
Sleep, Do not disturb or your own modes; every user with their own screensaver, events and to-dos.<br>
<a href="docs/wiki/Modes.md">Modes</a></p>
</td>
</tr>
</table>

Also: setup wizards, connection check, voice assistant with wake word, gestures and buttons, presence, thermostat without HA, battery automation, Bluetooth proxy, music player (Sendspin) · [all features](#all-features)

## See it in action

![Slideshow: native dashboard, themes, live activities, pop-ups, screensaver, M3 Cards, settings in Home Assistant and on the display](docs/images/gallery-en.webp)

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/images/performance/performance-en-dark.svg">
  <img alt="Indicative performance comparison on low/mid-range Android devices: WebView solutions vs. HA Panel" src="docs/images/performance/performance-en-light.svg" width="100%">
</picture>

## Runs on

<table>
<tr>
<td align="center" width="25%"><img src="docs/images/readme/dev-portrait.svg" height="80" alt=""><br><b>Shelly X2, X2i</b><br>tested</td>
<td align="center" width="25%"><img src="docs/images/readme/dev-landscape.svg" height="80" alt=""><br><b>Shelly XL, X1, X1i</b><br>tested</td>
<td align="center" width="25%"><img src="docs/images/readme/dev-square.svg" height="80" alt=""><br><b>Sonoff NSPanel Pro</b><br>tested</td>
<td align="center" width="25%"><img src="docs/images/readme/dev-tablet.svg" height="80" alt=""><br><b>Android tablets</b><br>Android 7.0+</td>
</tr>
</table>

Any device with **Android 7.0 or newer**. The integration recognises the device and only offers what it has.

<details>
<summary>Hardware HA Panel uses, per device</summary>

| Device | Status | Hardware HA Panel uses |
|---|---|---|
| Any Android device 7.0+ (tablet, panel, …) | ✅ | dashboard, screensaver, notifications, voice (with microphone), battery if present |
| Android tablets (e.g. Teclast T65) | ✅ | battery and charging, [battery automation](docs/wiki/Battery-Automation.md), camera as motion sensor (opt-in) |
| Sonoff NSPanel Pro 86/120 (Gen1), 86 Gen2 | ✅ | light and proximity sensor; Gen2: 2 relays (experimental) · [details](docs/wiki/NSPanel-Pro.md) |
| Shelly Wall Display X2, X2i, XL, X1i | ✅ | relays, buttons, temperature, humidity, light and proximity sensor |
| Shelly Wall Display X1 | ✅ | relay, input, temperature, humidity, light sensor (the X1 has no proximity sensor) |

</details>

The original app (eWeLink, Shelly, Companion App or launcher) stays installed; you can
[switch back](docs/wiki/Stargate-and-Uninstall.md) at any time.

## In three steps

<table>
<tr>
<td width="33%" valign="top"><b>1 · Install the integration</b><br>
Settings › <b>Marketplace</b> (HA 2026.11+) or <b>HACS</b> › add <code>https://github.com/chochb/HA-Panel-Integration</code>, install <b>HA Panel</b>, restart Home Assistant.</td>
<td width="33%" valign="top"><b>2 · Add the display</b><br>
Turn on <b>adb over Wi-Fi</b> once (<a href="docs/wiki/Installation.md">how, per device</a>). The display shows up under <b>Discovered</b>; the wizard installs the app, runs a self-check and offers the basic settings step by step.</td>
<td width="33%" valign="top"><b>3 · Pick a dashboard</b><br>
Everything else is on the sidebar page <b>HA Panel</b>, in 8 languages, with the wiki behind <b>Help</b>.</td>
</tr>
</table>

[![Open your Home Assistant instance and start setting up a new integration.](https://my.home-assistant.io/badges/config_flow_start.svg)](https://my.home-assistant.io/redirect/config_flow_start/?domain=hapanel)

Details, app source and manual install: [Wiki › Installation](docs/wiki/Installation.md).

## All features

| | |
|---|---|
| **Native dashboard** | sections, masonry, badges, conditions, more-info dialogs, live camera (optionally over WebRTC per display), energy, maps; your theme light or dark; swipe between views |
| **Automatic dashboards** | Overview, Areas, [simon42](https://github.com/TheRealSimon42/simon42-dashboard-strategy), [Grafit](https://github.com/dnlbbrg/grafit-cards) and other strategies, computed in HA · [wiki](docs/wiki/Automatic-Dashboards.md) |
| **Custom cards** | Mushroom, Bubble Card, button-card, all 65 [M3 Cards](docs/wiki/M3-Cards.md), card_mod, UIX Forge and more; iframe cards and, as an option, unsupported cards on the web · [all cards](docs/wiki/Cards.md) |
| **Screen and screensaver** | off / screensaver / dashboard as entities; clock, photos, weather behind glass, events & to-dos · [screen](docs/wiki/Screen.md) · [screensaver](docs/wiki/Screensaver.md) |
| **Users and modes** | users with their own dashboard, screensaver, calendars and to-dos, voice and rights; modes such as Sleep or Do not disturb; shown on the display as a circle or badge · [wiki](docs/wiki/Modes.md) |
| **Setup wizards** | eight step-by-step wizards with pictures, from the basic settings to presence · [wiki](docs/wiki/Setup-Wizards.md) |
| **Notifications** | Companion App format, live activities with progress, live badges, pop-up cards, [blueprint](docs/wiki/Notifications.md#blueprint) for notifications without YAML · [wiki](docs/wiki/Notifications.md) |
| **Presence** | show live activities only when someone is in the room · [wiki](docs/wiki/Presence.md) |
| **Thermostat** | the display switches its relay by schedule, also without HA or Wi-Fi |
| **Voice** | wake word on the display, Assist satellite, dictation on the keyboard; paused in Do not disturb or Sleep · [modes](docs/wiki/Modes.md) |
| **Gestures and buttons** | swipes, taps, own gestures and hardware buttons as event entities · [wiki](docs/wiki/Display-Settings.md) |
| **Dashboard check** | unsupported cards or options show up as issues, with a fix |
| **Connection check** | connection drops per display with their likely cause; a repair with recommendations when they pile up · [wiki](docs/wiki/Connection-Drops.md) |
| **Updates and history** | app updates from HA with beta channel, history of what the display did and why · [beta](docs/wiki/Beta-Channel.md) |
| **Bluetooth proxy** | every display can extend Bluetooth for HA |
| **Music player (Sendspin)** | the display plays music from Music Assistant, in sync with your other Sendspin players · [wiki](docs/wiki/Features.md) |

All settings live on the sidebar page **HA Panel** in Home Assistant, in 8 languages (EN, DE, FR, NL, ES, IT, PL, SK), with a wiki behind
*Help*. A settings page on the display works even without HA.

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
