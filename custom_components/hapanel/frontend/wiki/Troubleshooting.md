# Troubleshooting

Find your problem below. Each answer starts with what to do.

> [!TIP]
> First look at **HA Panel › display › System › Diagnostics › Self-check**, and at **System › History** for what the display did and why.

> [!NOTE]
> Diagnostic sensors of the display (device page › Diagnostic): system load, memory, app CPU/RAM and, from integration 3.2.0 with app 3.4, **Storage free** and **CPU temperature** (attribute *thermal_status*: none, light, moderate, severe … from Android). A full storage or a hot CPU explains many slow or crashing displays.

<details>
<summary>The wizard says the display does not answer on port 5555</summary>

Switch on adb as in [Installation](Installation.md). After a factory reset it is off again.

</details>

<details>
<summary>Another app uses a different adb port (e.g. Glassworks: 5556)</summary>

Enter the port in **HA Panel › display › System › Remote maintenance › adb port** (default 5555). Installation, updates and restart then use it. When setting up a new display, enter it in the wizard's adb step. Glassworks blocks 5555; turn on network adb in its manage page (port 8099) under *Security*, then confirm “Allow USB debugging?” once with *Always allow*.

</details>

<details>
<summary>Repair “allow adb access on the display”</summary>

Confirm “Allow USB debugging?” with *Always allow*. No prompt shown: run the action **HA Panel: allow adb access**. An app update that fails with “USB debugging is not allowed” has the same cause: displays can forget the permission, e.g. after a firmware update.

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
screen timeout once after installing or switching to HA Panel (the previous values are kept and written back when you
switch back to Stargate or uninstall). HA Panel's *Turn off automatically* and the screensaver take over.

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
<summary>Report a problem</summary>

Download the diagnostics of the display and open a bug report: [Reporting issues](Reporting-Issues.md).

</details>
