# Sonoff NSPanel Pro

> **Supported: Gen1 (86/120) and 86 Gen2** – tested by users on real units ([#15](https://github.com/chochb/HA-Panel/issues/15)).
> The Gen2 relay switches in HA Panel are still experimental; eWeLink/MQTT stays the recommended way to switch them.

## What is supported

| Model | Status |
|---|---|
| NSPanel Pro 86 (Gen1, 480×480, Android 8.1) | ✅ supported: light sensor, proximity, brightness, screen off/on – no relays (Gen1 has none) |
| NSPanel Pro 120 (Gen1, 750×1334) | ✅ supported: like the 86; instant screen off and wake by touch from app 2.51 / integration 2.4.4 |
| NSPanel Pro 86 Gen2 (RK3326-S, Android 11, 2 relays) | ✅ supported: own profile from app 2.43, eWeLink keeps running in the background (Zigbee/Matter); 2 relay switches experimental (switched via adb; can be turned off under *Features* if eWeLink/MQTT should keep them) |

**What the integration sets up on the panel (via adb):** Android's own screen sleep off (from integration 2.4.1 –
a Gen1 cannot wake by touch once Android has turned the screen off), and from 2.4.3b2 the "lock screen" right
(device admin, only *force-lock*) so HA Panel can switch the screen off at once. Uninstalling through the integration
gives that right back first; by hand: *Android settings › Security › Device admin apps*.

Needs **integration 1.1.0b1** and **app 2.32b1** or newer (beta channel, see [Beta channel](Beta-Channel.md)).

## Install

1. **Enable adb on the panel.**
   - Gen1: in the eWeLink app open the panel's settings and tap the **Device ID** 8 times (developer mode),
     then turn on ADB. Some units have adb on port 5555 already.
   - Gen2 / newer firmware: on the panel, *Settings › About*, tap the device info repeatedly until **Enable ADB** appears.
   - Note: on Gen1, Sonoff says enabling adb ends warranty support and firmware updates. The stock firmware accepts
     adb connections **without confirmation** – keep the panel on a trusted network.
2. In Home Assistant: **HA Panel › Configure › Set up display › IP address** of the panel. Pick a dashboard; the
   integration installs the app and makes it the home screen.
3. Turn on the beta update channel for the display (sidebar › Maintenance › Update channel) so you get fixes quickly.

## Proximity

The NSPanel Pro's proximity sensor reports reflected light, not a distance. HA Panel learns the resting level and
counts as "near" when the value rises by the **Proximity threshold** (number entity, default 20, 5–500). Too many
false wakes → raise it; no wake when you walk up → lower it. The diagnostics show the current resting level.

## Hardware report

Device page in HA › ⋮ › **Download diagnostics**. The file contains the hardware report of the app: Android build
data, sensors, backlight/LED/GPIO/input nodes and home apps. No IP or MAC addresses, keys or tokens. Attach it to
your test report.

## Back to the eWeLink interface

From integration 2.2.3b2: sidebar **HA Panel › your panel › System › Remote maintenance › Switch to eWeLink**. The
eWeLink launcher becomes the home screen again, HA Panel stays installed and rests; *Switch to HA Panel* brings it
back. adb stays on so HA Panel can switch back.
