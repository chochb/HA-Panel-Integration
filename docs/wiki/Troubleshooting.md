# Troubleshooting

| Problem | What to do |
|---|---|
| Wizard: display does not answer on port 5555 | Switch on adb as in [Installation](Installation.md#3-adb-on-the-display); after a factory reset it is off again. |
| Repair “allow adb access on the display” | Confirm “Allow USB debugging?” with *Always allow*. No prompt shown: run the action **HA Panel: allow adb access**. |
| Repair “<display> wants to connect” after reinstalling the app | Expected: the new installation has a new key. Approve it. |
| Repair “Dashboard … not supported” | The dashboard uses cards or options the app does not render. Replace them by tiles, remove them or ignore the finding. See [Contributing cards](Contributing-Cards.md) to add support. |
| Display shows the Shelly app after a reboot | Sidebar › System: check whether it is set to Stargate; *Switch to HA Panel*. Fixed for the stuck case in integration 0.56.2 / app 2.23. |
| Thermostat repair “sensor not reachable via Bluetooth” | Sensor too far away or battery empty; the display uses the value from HA meanwhile. Since app 2.27 the display switches Bluetooth on by itself and restarts it when Android stops accepting scans (at most hourly). |
| Repair names the display “Pegasus”, “Jenna” or “Blake” | Android codenames; integration 0.58.0 renames such devices to the Shelly model name. |
| Live activity disappeared after swiping | Since app 2.27 it runs on as a dynamic badge in the view's badge row (or the glow bar, if dynamic badges are off; with *start page only* it shows only there). Hold the badge to show it again. |
| Update to a newer beta is not offered | Fixed in integration 0.58.0 (beta versions are compared correctly). |
| Shelly display dims after a few seconds or turns black on its own | Shelly Stargate keeps running in the background and still applies its own display settings. Turn off dimming and screen off in the Stargate display settings; HA Panel's *Automatically turn off* and the screensaver take over. Since integration 2.4.6b1 HA Panel also switches off Android's own screen timeout whenever the display connects ([#32](https://github.com/chochb/HA-Panel-Integration/issues/32)). |
| App update fails | Check that adb can be switched on (sidebar › System); check the app source URL in the integration options. |

## Logs

- Home Assistant: Settings › System › Logs, filter `hapanel`. For more detail:
  ```yaml
  logger:
    logs:
      custom_components.hapanel: debug
  ```
- Display (adb on): `adb logcat -G 4M` (bigger buffer, the camera decoder fills the default one), then
  `adb logcat | grep -i hapanel`.

When opening an [issue](https://github.com/chochb/HA-Panel-Integration/issues), include display model, app and
integration version and the log lines.
