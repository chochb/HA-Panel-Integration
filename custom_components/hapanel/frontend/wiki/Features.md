# Features

What the display brings beyond the dashboard: hardware (relays, sensors, buttons), voice assistant, Bluetooth proxy and camera.

## Set it up

![Area Hardware in HA Panel](../images/wiki/hardware-setup.jpg)

1. **HA Panel** › display › area **Hardware and presence**, cards *Relays and inputs*, *Sensors and camera*, *Bluetooth*.
2. **Relays and inputs**: turn off what is not connected; its entities disappear.
3. **Sensors and camera**: light, proximity, temperature (with correction), camera on tablets.
4. **Bluetooth**: Bluetooth proxy; afterwards add the ESPHome device HA discovers.
5. **Music player (Sendspin)**: the display becomes a player in Music Assistant.

![Area Voice assistant in HA Panel](../images/wiki/voice-setup.jpg)

1. **HA Panel** › display › area **Voice assistant**.
2. **General**: switch it on; Home Assistant's own setup opens (assistant, voice, wake word test). Pick the **Wake word** and optionally a **Second wake word**.
3. **Detection**: sensitivity and the sound when the wake word is heard (**Listen** plays it). **Tone after speaking** (off by default) gives a short tone on the display as soon as you have finished speaking, so you know the assistant is working.

## Typical setups

| I want … | Setting |
|---|---|
| the built-in temperature to match my thermometer | **Temperature correction** under *Sensors*, e.g. −3.5 °C |
| the SW input to switch relay 1 | area *Gestures and buttons* › input › *Toggle entity* |
| an LED on an XL button to show the alarm is armed | switch *Button n LED* in an automation |
| voice not to react at night | *Paused*, ideally in the mode *Sleep* |
| answers and timers to come from a speaker (HomePod, Sonos, Music Assistant) | card *Output*: **Speaker**, then *Voice replies and announcements*; card *Timer*: *Timer end on* |
| to hear that my sentence arrived while the answer still takes a moment (especially with a speaker) | **Tone after speaking** (card *Detection*); it always comes from the display |
| “No text recognized” too often | **Microphone volume** 2× to 4× (card *Microphone*) |
| answers to start speaking sooner | an assistant that streams (LLM + streaming TTS, e.g. HA Cloud or Piper) |
| “Set a pasta timer for 8 minutes” | works as soon as voice is on, see [Timers](Notifications.md#timers) |

## In detail

<!-- help:hardware -->
<details><summary>Hardware</summary>
<a id="hardware"></a>

Disabled hardware is no longer read and its entities disappear from HA, reducing load and clutter. A relay used by the thermostat stays locked. Each row shows what the function is currently used for (e.g. light sensor controls brightness, buttons assigned).

Which rows appear depends on the device: Shelly displays have relays, input and sensors (X1 without proximity, X2 one relay); NSPanel Pro Gen1 light and proximity, Gen2 also 2 relays; tablets light, proximity and camera.

**Temperature correction**: the display warms itself, so the built-in sensor often reads too warm (X2 about 3 to 4 °C). Enter the difference to a reference thermometer; HA, the display and the thermostat all use the corrected value.

**Camera (motion)**: the front camera detects motion on the display itself, without storing or sending images. HA only gets motion yes/no; it wakes like proximity.

</details>
<!-- /help:hardware -->

<!-- help:voice -->
<details><summary>Voice assistant</summary>
<a id="voice"></a>

The display listens locally for the wake word, then sends speech to HA Assist (Settings › Voice assistants). The display's *Assistant* entity selects which assistant answers.

Higher sensitivity hears quieter or more distant speech but triggers by mistake more often. *Paused* stops listening, sound and glow without turning voice off; announcements and timers keep working.

**Display speech gain** (card *Output*, integration 3.2.9, app 3.4.8): makes voice replies and announcements on the display 0–15 dB louder, for small displays that stay too quiet at full volume. Only the reply itself is amplified; music, timers and system volume stay as they are. High values can distort. 0 dB = off (default).

**Speaker** (card *Output*): voice replies and announcements on a media player instead of, or together with, the display. Follow-up questions keep working: the display listens again once the speaker has finished. Works with voice via HA Panel and via ESPHome. If the speaker is not available, the display plays the answer itself. On Music Assistant players the **pre-announce chime** (about 2 s) can be switched off, completely with *Never* or with *Not for voice replies* just for voice replies, so replies start sooner while announcements keep their chime. Timer ends have their own row *Chime before timer end* in the *Timer* card.

</details>
<!-- /help:voice -->

<details>
<summary>Second wake word, own wake words</summary>

The **Second wake word** has its own sensitivity, sound, volume and colour; the entity **Assistant 2** selects its assistant (like Voice PE). Both are active at once; follow-up questions stay with the word that started.

**Custom wake word**: the address of a microWakeWord v2 model (manifest `.json` with the `.tflite` next to it), e.g. files in `/config/www/wakewords/` and the address `/local/wakewords/hey_aether.json`. The display downloads and checks it once. If it cannot be loaded, the display uses *Okay Nabu* and HA shows a repair. With voice via ESPHome, custom words come from `/config/custom_wake_words/` instead.

</details>

<details>
<summary>Microphone, visual cue</summary>

**Microphone**: Home Assistant can process the audio before it is recognised, like on ESPHome satellites: **Auto gain** (0–31 dB), **Noise suppression** and **Microphone volume** (Default, 2× … 10×). If speech is too quiet, raise the volume first (2× to 4×); too much clips. All off by default, for both wake words.

**Visual cue** (off by default): **Edge glow**, **Bubble** or **Both** in a colour of your choice; shows listening, thinking, answer and error, also above the screensaver.

</details>

<details>
<summary>Voice via ESPHome</summary>

With the voice assistant on, the display is also an ESPHome device (the same one the Bluetooth proxy uses). Once HA has added it under *Settings › Devices & services › ESPHome*, voice runs the standard ESPHome way, like on Voice PE: the ESPHome device gets the satellite, wake words 1 and 2, assistants 1 and 2, finished speaking detection and the timer list.

HA Panel switches over by itself: its own satellite and assistant entities are removed and their entity IDs move to the ESPHome entities (automations keep working), wake words and assistants are taken over, and a custom wake word is copied to `/config/custom_wake_words/` (a repair asks for one restart). Sound, cue and microphone stay in HA Panel; **Open ESPHome device** leads to the rest. To go back, disable the ESPHome entry.

**Wake word verification** (Home Assistant 2026.12, *Settings › System › Labs › Next-generation voice*): the display sends the last 1.5 s of audio along; chime and glow come only once HA has accepted the word. Works when every selected wake word has a verifier (*Okay Nabu*, *Hey Jarvis*, *Hey Mycroft*). Thanks to @slawekwawrzyniak-glitch ([#85](https://github.com/chochb/HA-Panel/pull/85)).

</details>

<details>
<summary>Button LEDs (Wall Display XL)</summary>

Each of the four buttons has an LED, *Button 1 LED* … *Button 4 LED* (top to bottom), as switches in HA, e.g. to show that a light or the alarm is on.

</details>

<details><summary>Music player (Sendspin)</summary>

Since app 3.4.11b2 and integration 3.3.3b3 the display can play music from [Music Assistant](https://www.music-assistant.io/) as a **Sendspin** player, in sync with your other Sendspin players.

1. **HA Panel** › display › area **Hardware and presence** › card *Music player (Sendspin)* › **Music player** on.
2. The display finds Music Assistant on its own. If not, enter the address under **Server**, e.g. `192.168.1.5:8927`.
3. **Pairing:** in Music Assistant choose *Pair* on the new player and enter the **Pairing token** shown on the card (button *Copy*). Or switch on **Allow without pairing** – then any Sendspin server on your network may use the display.
4. The player appears in Music Assistant (and as a `media_player` in HA) with the display's name.

While the voice assistant listens or replies, the music is muted and comes back afterwards. The player uses little memory (about 17 MB more while idle) and holds no audio focus while nothing plays. Status on the display: *Settings › Connection › Music player*.

</details>
