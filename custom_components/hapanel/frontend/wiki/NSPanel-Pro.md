# Sonoff NSPanel Pro

HA Panel runs on the NSPanel Pro 86 and 120 (Gen1) and the 86 Gen2. eWeLink keeps running in the background for Zigbee and Matter.

## Set it up

1. **Switch on adb on the panel:**
   - Gen1: eWeLink app › panel settings › tap the **Device ID** 8 times (developer mode) › turn on ADB.
   - Gen2 / newer firmware: on the panel *Settings › About*, tap the device info until **Enable ADB** appears.
2. Home Assistant: Settings › Devices & services › HA Panel › **Add device** › IP address of the panel.
3. Follow the wizard (dashboard, functions, self-check). The app becomes the home screen.

> [!WARNING]
> The stock firmware accepts adb **without confirmation**. Keep the panel on a trusted network. On Gen1, Sonoff says
> enabling adb ends warranty support and firmware updates.

## Typical setups

| If … | then … |
|---|---|
| it wakes too often by itself | raise **Proximity threshold** (number entity, default 20, 5–500) |
| it does not wake when you walk up | lower **Proximity threshold** |
| you want eWeLink back | *System › Remote maintenance* › **Switch to eWeLink** |
| eWeLink/MQTT should keep the Gen2 relays | untick the relays under *Hardware* |
| you report a problem | device page › ⋮ › **Download diagnostics** and attach the file |

## In detail

<details>
<summary>Models</summary>

| Model | Status |
|---|---|
| NSPanel Pro 86 (Gen1, 480×480, Android 8.1) | ✅ light sensor, proximity, brightness, screen off/on; no relays |
| NSPanel Pro 120 (Gen1, 750×1334) | ✅ like the 86; instant screen off and wake by touch |
| NSPanel Pro 86 Gen2 (RK3326-S, Android 11, 2 relays) | ✅ own profile; 2 relay switches **experimental** (via adb) |

Tested by users on real units ([#15](https://github.com/chochb/HA-Panel/issues/15)).

</details>

<details>
<summary>What the integration changes on the panel</summary>

- Android's own screen sleep off (a Gen1 cannot wake by touch once Android has turned the screen off).
- The "lock screen" right (device admin, only *force-lock*) so HA Panel can switch the screen off at once.
  Uninstalling through the integration gives it back first; by hand: *Android settings › Security › Device admin apps*.

</details>

<details>
<summary>Proximity and hardware report</summary>

- The proximity sensor reports reflected light, not a distance. HA Panel learns the resting level and counts as
  "near" when the value rises by the **Proximity threshold**. The diagnostics show the current resting level.
- The diagnostics file contains the hardware report: Android build data, sensors, backlight/LED/GPIO/input nodes and
  home apps. No IP or MAC addresses, keys or tokens.

</details>
