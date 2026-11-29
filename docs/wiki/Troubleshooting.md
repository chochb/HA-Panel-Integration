# Troubleshooting

| Problem | What to do |
|---|---|
| Wizard: display does not answer on port 5555 | Switch on adb as in [Installation](Installation.md#3-adb-on-the-display); after a factory reset it is off again. |
| Repair “allow adb access on the display” | Confirm “Allow USB debugging?” with *Always allow*. No prompt shown: run the action **HA Panel: allow adb access**. |
| Repair “<display> wants to connect” after reinstalling the app | Expected: the new installation has a new key. Approve it. |
| Repair “Dashboard … not supported” | The dashboard uses cards or options the app does not render. Replace them by tiles, remove them or ignore the finding. See [Contributing cards](Contributing-Cards.md) to add support. |
| Display shows the Shelly app after a reboot | Sidebar › Advanced: check whether it is set to Stargate; *Switch to HA Panel*. Fixed for the stuck case in integration 0.56.2 / app 2.23. |
| Thermostat repair “sensor not reachable via Bluetooth” | Sensor too far away or battery empty; the display uses the value from HA meanwhile. |
| App update fails | Check that adb can be switched on (sidebar › Advanced); check the app source URL in the integration options. |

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
