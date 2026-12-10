# Features

What the display brings beyond the dashboard: hardware, voice assistant, Bluetooth proxy and camera.

## Set it up

1. Open **HA Panel** in the sidebar, pick the display, section **Features**.
2. Turn off what you do not need; its entities disappear.

<!-- help:hardware -->
<a id="hardware"></a>

## Hardware

Disabled hardware is no longer read and its entities disappear from HA, reducing load and clutter.

A relay used by the thermostat remains locked. The Bluetooth proxy forwards packets to HA via ESPHome; add it under discovered devices afterwards.

Camera (motion): the front camera detects motion on the display itself, without storing or sending images. HA only gets motion yes/no; it wakes like proximity.

Which rows appear depends on the device: Shelly displays have relays, input and sensors; NSPanel Pro Gen1 only light and proximity, Gen2 also 2 relays; tablets light, proximity and camera.

<!-- /help:hardware -->

<!-- help:voice -->
<a id="voice"></a>

## Voice assistant

The display listens locally for the wake word, then sends speech to HA Assist (Settings › Voice assistants). The display’s Assistant entity selects which assistant answers.

Higher sensitivity detects quieter or more distant speech but may trigger accidentally more often.

<!-- /help:voice -->
