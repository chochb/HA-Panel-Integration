# Troubleshooting

Find your problem below. Each answer starts with what to do.

> [!TIP]
> First look at **HA Panel › display › System › Check and report issues › Self-check**, and at **System › Check and report issues › History** for what the display did and why.

> [!NOTE]
> Diagnostic sensors of the display (device page › Diagnostic): system load, memory, app CPU/RAM and **Storage free** and **CPU temperature** (attribute *thermal_status*: none, light, moderate, severe … from Android). A full storage or a hot CPU explains many slow or crashing displays.

<details>
<summary>The display loses the connection again and again</summary>

Look under *Settings › System › Repairs*: from 5 drops in 24 hours HA Panel names the probable cause and what to do. Details in [Connection drops](Connection-Drops.md).

</details>

<details>
<summary>The wizard says the display does not answer on port 5555</summary>

Switch on adb as in [Installation](Installation.md). After a factory reset it is off again.

</details>

<details>
<summary>Another app uses a different adb port (e.g. Glassworks: 5556)</summary>

Enter the port in **HA Panel › display › System › Remote maintenance › adb port** (default 5555). Installation, updates and restart then use it. When setting up a new display, enter it in the wizard's adb step. Glassworks blocks 5555; turn on network adb in its manage page (port 8099) under *Security*, then confirm “Allow USB debugging?” once with *Always allow*.

</details>

<details>
<summary>The display's ESPHome device does not show up in Home Assistant</summary>

Switch on the voice assistant or the Bluetooth proxy of the display: the ESPHome connection (port 6053) only runs while one of them is on. Home Assistant then lists the display under *Settings › Devices & services › Discovered*. If it does not (e.g. mDNS is blocked between networks), add it by hand: *Add integration › ESPHome*, host = IP address of the display, port 6053.

</details>

<details>
<summary>The ESPHome device stays offline: another app uses port 6053 (e.g. Glassworks)</summary>

Only one app can serve port 6053. Remove the other app or switch off its ESPHome part (Glassworks: undo it completely with its installer). HA Panel tries again by itself after 10 s and then up to every 60 s, so no app restart is needed once the port is free.

</details>

<details>
<summary>The voice satellite is unavailable after a Home Assistant restart</summary>

ESPHome gives up if the display answers too slowly while Home Assistant starts. Reload the display's ESPHome entry (*Settings › Devices & services › ESPHome › ⋮ › Reload*).

</details>

<details>
<summary>After switching to ESPHome, entity IDs end in _2/_3 or wake word 2 is empty</summary>

Update the integration: from 3.2.2b2 the old entity IDs come back at the next Home Assistant start; from 3.2.2b3 both wake words set in HA Panel are kept and the other ESPHome entities get the HA Panel prefix. If wake word 2 is still empty, pick it again on the ESPHome device. Entity IDs that are already taken are left alone; rename them in the entity settings.

</details>

<details>
<summary>Log: “…-assist_satellite already exists - ignoring”</summary>

Up to integration 3.2.2 this can mean a dead satellite: after the move to ESPHome, the next app restart (for example an app update) leaves an old copy of the satellite behind. The display hears the wake word, but Home Assistant starts nothing and announcements do not arrive. Fix: restart Home Assistant once. From 3.2.2.1 the integration renames the entities only while the ESPHome entry is unloaded, so this no longer happens.

</details>

<details>
<summary>Back to voice via HA Panel (or before installing an integration older than 3.2.2)</summary>

Disable the display's ESPHome entry (*Settings › Devices & services › ESPHome › ⋮ › Disable*). HA Panel takes its satellite and assistant entities back under the old entity IDs. Enable the entry again to switch back to ESPHome.

</details>

<details>
<summary>Repair “allow adb access on the display”</summary>

Confirm “Allow USB debugging?” with *Always allow*. No prompt shown: run the action **HA Panel: allow adb access**. An app update that fails with “USB debugging is not allowed” has the same cause: displays can forget the permission, e.g. after a firmware update. During an app update or switch-over HA Panel waits up to 60 s for you to tap *Allow* and shows the matching repair.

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
HA Panel switches off Stargate's automatic brightness, auto-dim and radar wake-up whenever the
display connects (Shelly RPC) and restores them when you switch back to Stargate. It also switches off Android's own
screen timeout once after installing or switching to HA Panel (the previous values are kept and written back when you
switch back to Stargate or uninstall). HA Panel's *Screen off automatically* and the screensaver take over.

</details>

<details>
<summary>Thermostat repair “sensor not reachable via Bluetooth”</summary>

The sensor is too far away or its battery is empty; meanwhile the display uses the value from HA. The display switches
Bluetooth on by itself and restarts it when Android stops scanning (at most hourly).

</details>

<details>
<summary>A live activity disappeared after swiping</summary>

It runs on as a badge in the badge row (or the glow bar if live badges are off). Tap the badge to show it again.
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
<summary>The display shows Stargate (or another app) instead of HA Panel</summary>

Some apps stop HA Panel from outside – Shelly Stargate did so on a Wall Display XL after an update from the Shelly cloud. Android then does not start HA Panel again by itself. HA Panel notices this: if a display stays disconnected and the app is no longer running, it starts the app again via network adb (after 2, 7 and 22 minutes) and shows the repair *HA Panel restarted*. If adb is not reachable, the repair *HA Panel is not running* appears: start HA Panel on the display and keep network adb switched on. It also starts the app after every app update, and it brings HA Panel to the front if the app is running only in the background while another app (e.g. Android settings or Stargate) is in front. Network adb also stays on as long as the app cannot show that it starts by itself after the display boots (some displays, e.g. the X2, block this); otherwise nothing could bring HA Panel back after a power cut. Since integration 3.2.8 it then also sets HA Panel as home screen again and re-adds it to the vendor's autostart list each time the display connects (at most every 6 hours); the diagnostics file shows the state found under start_check.

</details>

<details>
<summary>Report a problem</summary>

Download the diagnostics of the display and open a bug report: [Reporting issues](Reporting-Issues.md).

</details>
