# Features

What the display brings beyond the dashboard: hardware, voice assistant, Bluetooth proxy and camera.

## Set it up

1. Open **HA Panel** in the sidebar, pick the display, section **Hardware**.
2. Turn off what you do not need; its entities disappear.

<!-- help:hardware -->
<a id="hardware"></a>

## Hardware

Disabled hardware is no longer read and its entities disappear from HA, reducing load and clutter.

A relay used by the thermostat remains locked. The Bluetooth proxy forwards packets to HA via ESPHome; add it under discovered devices afterwards.

Camera (motion): the front camera detects motion on the display itself, without storing or sending images. HA only gets motion yes/no; it wakes like proximity.

Which rows appear depends on the device: Shelly displays have relays, input and sensors (the X1 without proximity; the X2 has one relay, from app 3.4 it only shows relay 1); NSPanel Pro Gen1 only light and proximity, Gen2 also 2 relays; tablets light, proximity and camera.

**Temperature correction** (under Sensors, from integration 3.1.1b6 and app 3.3.2b7): the display warms itself (electronics, backlight), so the built-in sensor often reads too warm, on the X2 by about 3 to 4 °C. Enter the difference to a reference thermometer, e.g. −3.5 °C (−10 to +10 °C, steps of 0.1). The display applies it itself: the temperature sensor in HA, the display and a thermostat using the display sensor all see the same value, also without HA. Available as an entity in the device via the eye icon.

**Button LEDs** (Wall Display XL, from integration 3.2.0 and app 3.4): each of the four buttons has an LED, top to bottom *Button 1 LED* … *Button 4 LED*, as switches in HA. Use them e.g. to show that a light or the alarm is on.

<!-- /help:hardware -->

<!-- help:voice -->
<a id="voice"></a>

## Voice assistant

The display listens locally for the wake word, then sends speech to HA Assist (Settings › Voice assistants). The display’s Assistant entity selects which assistant answers.

**Set up in Home Assistant**: right after turning the voice assistant on, Home Assistant's own setup for voice satellites opens (test the wake word, choose assistant and voice), the same as *Set up voice assistant* on the device page. Later via **Set up …** in the card. If the dialog is not loaded yet, the device page opens instead.

Higher sensitivity detects quieter or more distant speech but may trigger accidentally more often.

**Sound**: a short tone when the wake word is heard (several tones or none) with its own volume; **Listen** plays it on the display.

**Visual cue** (optional, off by default): **Edge glow**, **Bubble** or **Both**, in a colour of your choice. It shows listening, thinking, answer and error, also above the screensaver.

**Paused**: no listening for the wake word, no sound, no glow – without turning the voice assistant off. Satellite, assistants and ESPHome device stay, so resuming starts no setup; announcements and timers keep working. Meant for modes like *Do not disturb* (see [Modes](Modes.md)). As an entity: switch *Voice paused* (eye icon).

Second wake word: pick a second word under **Second wake word**. It has its own sensitivity, sound, volume and colour, and the entity **Assistant 2** selects its assistant (like Voice PE). Both words are active at the same time; follow-up questions stay with the word that started the conversation.

Fast answers: if the assistant streams its answer (an LLM conversation agent with a TTS engine that supports streaming, e.g. Home Assistant Cloud or Piper), the display starts speaking after the first sentence instead of waiting for the whole answer. Other assistants work as before.

Custom wake word: under **Custom wake word** enter the address of a microWakeWord v2 model, the same format as ESPHome uses: the manifest (.json) with the .tflite model next to it. Put both files e.g. in `/config/www/wakewords/` and enter `/local/wakewords/hey_aether.json` (a full http(s) address works too). The display downloads and checks the model once; it then appears under the name from the manifest as wake word 1 or 2. If it cannot be loaded, the display listens for the built-in word (*Okay Nabu*, wake word 2 off) and Home Assistant shows a repair with the reason. Needs app 3.3.9 or later. With voice via ESPHome (see *Via ESPHome* below) custom wake words come from `/config/custom_wake_words/` instead; HA Panel copies an existing one there when switching over.

**Microphone** (from integration 3.2.1b1, any app version): if many commands end in *“No text recognized”*, the display's microphone is too quiet for speech-to-text. Under **Microphone** you can let Home Assistant process the audio before it is recognised, the same settings ESPHome voice satellites have: **Auto gain** (0–31 dB, boosts quiet speech), **Noise suppression** (off to maximum, filters fans or hum) and **Microphone volume** (Default, 2× up to 10×; the entity takes the factor 1–10). If speech is simply too quiet, raise the microphone volume first (e.g. 2× to 4×; this fixed it in Int#64); too much clips the audio. Auto gain and noise suppression can help in addition. All three are off by default and apply to both wake words. They are also available as entities of the display (eye icon).

**Via ESPHome** (from integration 3.2.2 and app 3.4.2): with the voice assistant on, the display also is an ESPHome device (the same one the Bluetooth proxy uses, linked to the HA Panel device by its MAC). Once Home Assistant has added it under *Settings › Devices & services › ESPHome*, voice runs the standard ESPHome way, like on Voice PE: the ESPHome device gets the satellite, **Wake word** 1 and 2, **Assistant** 1 and 2, **Finished speaking detection** and the timer list. Custom wake words then come from `/config/custom_wake_words/` (manifest .json and .tflite with the same name, read when Home Assistant starts) and can be picked like the built-in ones. HA Panel switches over by itself: its own satellite and assistant entities are removed and their entity IDs move to the ESPHome entities (automations keep working), assistants and wake words are taken over, the area goes to the ESPHome device if it has none, and a custom wake word from `/config/www` is copied to `/config/custom_wake_words/` (a repair asks for one restart). The other ESPHome entities (wake words, finished speaking detection, Bluetooth proxy, timer list) get the same entity ID prefix as the HA Panel entities, and the wake words set in HA Panel are kept. Sound, display hint and microphone stay in this card; **Open ESPHome device** leads to the rest. The ESPHome device also has the **Bluetooth proxy** switch and the **Set up** card of Home Assistant; **Configure** in its device info (and in that of the HA Panel device) opens this sidebar with the display. To go back, disable the ESPHome entry: HA Panel takes its satellite and assistant entities back under the old entity IDs. Do this before installing an integration older than 3.2.2.

**Wake word verification** (from app 3.4.5 and Home Assistant 2026.12, voice over ESPHome only): when Home Assistant checks the wake word a second time (Settings › System › Labs › *Next-generation voice*; HA installs the *Voice Support* app for it), the display sends the last 1.5 s of audio along. The chime and the glow only come once HA has accepted the word (usually after about 0.4 s); if HA rejects it, the display silently keeps listening. HA only verifies when every selected wake word has a verifier (currently *Okay Nabu*, *Hey Jarvis* and *Hey Mycroft*, no custom words); otherwise everything stays as before. With app 3.4.5, Home Assistant could keep the old state after a wake word was changed (no verification yet, or **Wake word 2** reset to "no wake word"); from app 3.4.6 the change applies right away. Thanks to @slawekwawrzyniak-glitch ([#85](https://github.com/chochb/HA-Panel/pull/85)).

**Voice timers** (from integration 3.2.0 and app 3.4): say e.g. *“Set a timer for 10 minutes”* or *“Set a pasta timer for 8 minutes”*. Running timers show as live activities (from app 3.4.6), like the notify service’s: as a bar under the header or as a live badge, depending on the display’s live activity setting (also on the screensaver), with name, countdown and progress; swiping one away collapses it, the timer keeps running; pause, add time and cancel work by voice too. When a timer ends, the integration shows a live notification on that display (no buttons; tap or swipe confirms it on all displays); optionally the screen edge pulses orange. Tapping a running timer shows *+5 min*, *Time left …*, *Pause*/*Resume* and *Stop* (app 3.4.6, integration 3.2.7); the end sound is set per display (off, system sound, alarm, wake word tones). More: [Notifications › Voice timers](Notifications.md#voice-timers).

<!-- /help:voice -->
