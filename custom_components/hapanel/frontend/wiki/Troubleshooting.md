# Troubleshooting

Find your problem below. Each answer starts with what to do.

> [!TIP]
> First look at **HA Panel › display › System › Diagnostics › Self-check**, and at **System › History** for what the display did and why.

<details>
<summary>The wizard says the display does not answer on port 5555</summary>

Switch on adb as in [Installation](Installation.md). After a factory reset it is off again.

</details>

<details>
<summary>Repair “allow adb access on the display”</summary>

Confirm “Allow USB debugging?” with *Always allow*. No prompt shown: run the action **HA Panel: allow adb access**.

</details>

<details>
<summary>“<display> wants to connect” after reinstalling the app</summary>

Expected: the new installation has a new key. Approve it.

</details>

<details>
<summary>Repair “Dashboard … not supported”</summary>

The dashboard uses cards or options the app does not draw. Replace them (e.g. by tiles), remove them or ignore the
issue. See [Supported cards](Cards.md) and [Contributing cards](Contributing-Cards.md).

</details>

<details>
<summary>The display shows the Shelly app after a reboot</summary>

Sidebar › System: check whether it is set to Stargate, then *Switch to HA Panel*.

</details>

<details>
<summary>A Shelly display dims after a few seconds or turns black on its own</summary>

Shelly Stargate is a protected system app that keeps running in the background and applies its own display settings.
From integration 3.0.1 HA Panel switches off Stargate's automatic brightness, auto-dim and radar wake-up whenever the
display connects (Shelly RPC) and restores them when you switch back to Stargate. It also switches off Android's own
screen timeout. HA Panel's *Turn off automatically* and the screensaver take over.

</details>

<details>
<summary>Thermostat repair “sensor not reachable via Bluetooth”</summary>

The sensor is too far away or its battery is empty; meanwhile the display uses the value from HA. The display switches
Bluetooth on by itself and restarts it when Android stops scanning (at most hourly).

</details>

<details>
<summary>A live activity disappeared after swiping</summary>

It runs on as a badge in the badge row (or the glow bar if live badges are off). Hold the badge to show it again.
See [Notifications](Notifications.md).

</details>

<details>
<summary>An app update fails or is not offered</summary>

Check that adb can be switched on (sidebar › System) and the app source URL in the integration options. Betas only
come with update channel *Beta* ([Beta channel](Beta-Channel.md)).

</details>

<details>
<summary>The display is called “Pegasus”, “Jenna” or “Blake”</summary>

These are Android codenames. HA Panel renames such devices to the model name; update the integration.

</details>

<details>
<summary>Collect logs for an issue</summary>

- Home Assistant: Settings › System › Logs, filter `hapanel`. More detail:
  ```yaml
  logger:
    logs:
      custom_components.hapanel: debug
  ```
- Display (adb on): `adb logcat -G 4M`, then `adb logcat | grep -i hapanel`.

Open an [issue](https://github.com/chochb/HA-Panel-Integration/issues) with display model, app and integration
version and the log lines.

</details>
