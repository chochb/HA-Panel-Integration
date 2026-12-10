# Switch back to the original app, uninstall, factory reset

Sidebar **HA Panel** › display › **System** (cards *Remote maintenance* and *Danger zone*). Exactly one app is the
home screen at any time; HA Panel and the original app never run in front side by side.

Which app is the original depends on the device:

| Device | Original app | Factory reset |
|---|---|---|
| Shelly Wall Display | Shelly app (Stargate) | ✅ through Shelly |
| Sonoff NSPanel Pro | eWeLink (keeps running in the background for Zigbee/Matter) | – |
| Android tablets and other panels | HA Companion App if installed, otherwise the previous home screen (launcher) | – |

## Switch to the original app

The button is named after the original app, e.g. *Switch to Shelly Stargate*, *Switch to eWeLink*.

- The original app becomes the home screen. HA Panel **stays installed** and idles (starts nothing, keeps adb on so
  you can switch back, also after reboots).
- Shelly only: the HA Panel device in HA is disabled, the display's Shelly entry is enabled, entity IDs taken over
  during setup go back to the Shelly entities, and a repair **“<display> runs Shelly Stargate”** lists automations
  etc. that use HA Panel entities without a Shelly counterpart.

**Switch to HA Panel** reverses all of it.

## Uninstall HA Panel

Like switching to the original app, plus: the app is removed from the device and the device is removed from HA
Panel. Settings (thermostat, voice assistant, functions, display) are kept and come back when you set the device up
again. You can also delete the device in HA (device page › delete). On the NSPanel Pro, the "lock screen" right
(device admin) is given back first.

## Factory reset (Shelly only)

Uninstall, then a Shelly factory reset (`Shelly.FactoryReset`) through Stargate. The display loses Wi-Fi and all
settings and has to be set up in the Shelly app again.
