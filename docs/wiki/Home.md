# HA Panel Wiki

HA Panel shows your Home Assistant dashboards **natively** on any Android device – tablet or wall panel: fast, without a browser.

| ![Your dashboard, drawn natively](../images/screens/hero-xl.jpg) | ![Your theme, light or dark](../images/screens/themes.jpg) | ![Live activities and live badges](../images/screens/live-activities.jpg) | ![Pop-ups and more-info dialogs](../images/screens/popups.jpg) | ![Screensaver: clock, photos, weather behind glass](../images/screens/screensaver.jpg) | ![M3 Cards and popular custom cards](../images/screens/m3-overview-light.jpg) | ![Every setting in Home Assistant](../images/screens/sidebar-overview.jpg) | ![Settings on the display, even without HA](../images/screens/settings-display.jpg) |
|---|---|---|---|---|---|---|---|

| I want to … | Page |
|---|---|
| set up a display | [Installation](Installation.md) |
| set up the big features step by step | [Setup wizards](Setup-Wizards.md) |
| control when the screen is on, dimmed or off | [Screen control](Screen.md) |
| show a clock, photos or weather when idle | [Screensaver](Screensaver.md) |
| send messages and live activities to a display | [Notifications](Notifications.md) |
| create notifications without YAML | [Notifications › Blueprint](Notifications.md#blueprint) |
| show things only when someone is in the room | [Presence](Presence.md) |
| switch several settings at once (Do not disturb, Sleep …) | [Modes](Modes.md) |
| change zoom, title bar, start page or swipes | [Display settings](Display-Settings.md) |
| use Overview, Areas, simon42 or Grafit dashboards | [Automatic dashboards](Automatic-Dashboards.md) |
| check whether my cards are supported | [Supported cards](Cards.md) · [M3 Cards](M3-Cards.md) · [HOMEii Music Flow](HOMEii-Music-Flow.md) |
| let the display regulate the heating | [Thermostat](Thermostat.md) |
| use voice, Bluetooth proxy or camera | [Features](Features.md) |
| keep a tablet battery healthy | [Battery automation](Battery-Automation.md) |
| use a Sonoff NSPanel Pro | [NSPanel Pro](NSPanel-Pro.md) |
| use an ESP32 touch display (experimental) | [ESP displays](ESP-Displays.md) |
| try new versions first | [Beta channel](Beta-Channel.md) |
| go back to the original app or uninstall | [Original app and uninstall](Stargate-and-Uninstall.md) |
| fix a problem | [Troubleshooting](Troubleshooting.md) |
| report a problem | [Reporting issues](Reporting-Issues.md) |
| add support for a card | [Contributing cards](Contributing-Cards.md) |
| understand what is protected how | [Security](Security.md) |

> [!TIP]
> In Home Assistant, the book icon in the **HA Panel** page header opens this wiki in your language.

<details>
<summary>Supported devices</summary>

- **Shelly Wall Display** X2, X2i, XL (in daily use), X1i, X1 (user reports; the X1 has no proximity sensor)
- **Sonoff NSPanel Pro** 86/120 Gen1 and 86 Gen2 (see [NSPanel Pro](NSPanel-Pro.md))
- **Android tablets** from Android 7.0 (e.g. Teclast T65) and other Android wall panels
  ([please report](https://github.com/chochb/HA-Panel-Integration/issues/new))

</details>

<details>
<summary>How it is built</summary>

- The **Android app** ([chochb/HA-Panel](https://github.com/chochb/HA-Panel)) draws Lovelace natively.
- The **Home Assistant integration** ([chochb/HA-Panel-Integration](https://github.com/chochb/HA-Panel-Integration))
  installs, configures and connects the app.
- README: [English](https://github.com/chochb/HA-Panel-Integration/blob/main/README.md) ·
  [Deutsch](https://github.com/chochb/HA-Panel-Integration/blob/main/README.de.md)
- Changelog: [app](https://github.com/chochb/HA-Panel/blob/main/CHANGELOG.md) ·
  [integration](https://github.com/chochb/HA-Panel-Integration/blob/main/CHANGELOG.md)

</details>
