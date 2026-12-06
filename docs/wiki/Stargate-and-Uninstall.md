# Switch back to the Shelly app, uninstall, factory reset

Sidebar **HA Panel** › display › **System** (cards *Remote maintenance* and *Danger zone*). Exactly one app is the home screen at
any time; HA Panel and the Shelly app (Stargate) never run side by side.

> Only on Shelly Wall Displays. On Android tablets and the Sonoff NSPanel Pro there is no Stargate: *Switch to
> Shelly Stargate* and *Factory reset* are hidden, and *Uninstall* just removes the app (Android uses its own home
> screen again).

## Switch to Shelly Stargate

- Stargate becomes the home screen. HA Panel **stays installed** and idles (starts nothing, keeps adb on so you
  can switch back, also after reboots).
- The HA Panel device in HA is disabled, the display's Shelly entry is enabled.
- Entity IDs taken over during setup go back to the Shelly entities.
- A repair **“<display> runs Shelly Stargate”** lists automations etc. that use HA Panel entities without a
  Shelly counterpart.

**Switch to HA Panel** reverses all of it.

## Uninstall HA Panel

Like switching to Stargate, plus: the app is removed from the display and the display is removed from HA Panel.
Settings (thermostat, voice assistant, functions, display) are kept and come back when you set the display up
again. You can also delete the device in HA (device page › delete).

## Factory reset

Uninstall, then a Shelly factory reset (`Shelly.FactoryReset`) through Stargate. The display loses Wi-Fi and all
settings and has to be set up in the Shelly app again.
