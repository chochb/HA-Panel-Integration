# HA Panel Wiki

HA Panel is a native Home Assistant dashboard for Android wall displays and tablets:

- **Shelly Wall Display** X2, X2i, XL (in daily use), X1i (user report), X1 (first report),
- **Sonoff NSPanel Pro** 86/120 Gen1 and 86 Gen2 (user-tested, see [NSPanel Pro](NSPanel-Pro.md)),
- **Android tablets** from Android 7.0 (e.g. Teclast T65) and other Android wall panels
  ([please report](https://github.com/chochb/HA-Panel-Integration/issues/new)).

It consists of

- the **Android app** ([chochb/HA-Panel](https://github.com/chochb/HA-Panel)) that renders Lovelace natively, and
- the **Home Assistant integration** ([chochb/HA-Panel-Integration](https://github.com/chochb/HA-Panel-Integration))
  that installs, configures and connects the app.

Start with the README ([English](https://github.com/chochb/HA-Panel-Integration/blob/main/README.md) ·
[Deutsch](https://github.com/chochb/HA-Panel-Integration/blob/main/README.de.md)).

## Pages

- [Installation](Installation.md) – Marketplace/HACS, app source, adb, setting up a display
- [Security](Security.md) – HA user, display key, adb
- [Beta channel](Beta-Channel.md) – test new versions on chosen displays first
- [Display settings, zoom, gestures](Display-Settings.md) – settings page on the display, zoom, title bar, start page, swipes and gestures
- [Automatic dashboards](Automatic-Dashboards.md) – Overview, Areas, simon42, Grafit and other strategy dashboards; compatibility list
- [Supported cards](Cards.md) – every card type the app draws, with supported, partly supported and ignored options (generated from the app)
- [M3 Cards](M3-Cards.md) – all 65 Material 3 cards of j0sp0r/m3-cards, drawn natively; setup and known gaps
- [Notifications](Notifications.md) – notify service, live activities, dynamic badges (as badge, in the screensaver), mute, actions
- [Screen control](Screen.md) – on/screensaver/off, waking, entities for automations
- [Screensaver](Screensaver.md) – clock, photos, weather images, photo change, dashboard page
- [Presence](Presence.md) – live activities and badges only when someone is there; optional screen actions
- [Battery automation](Battery-Automation.md) – Android tablets: keep the battery between 20 and 80 % (device or outlet)
- [Original app and uninstall](Stargate-and-Uninstall.md) – switch back to Shelly Stargate, eWeLink or the previous home screen, uninstall, factory reset
- [Troubleshooting](Troubleshooting.md)
- [Contributing cards](Contributing-Cards.md) – card packages (JSON, no app update), AI prompt and pull request path for new cards
- Changelog: [app](https://github.com/chochb/HA-Panel/blob/main/CHANGELOG.md) · [integration](https://github.com/chochb/HA-Panel-Integration/blob/main/CHANGELOG.md)
