# Screensaver

When nobody touches the display, it shows a clock, photos or a dashboard page. A touch brings the dashboard back.

![Screensaver with clock, appointments, weather and playback](../images/wiki/a/a-saver.webp)

1. **Clock**, here analogue; set it up under *Contents › Clock*.
2. **Events & to-dos**: appointments and open to-dos from the calendars and lists you pick.
3. **Weather** with the date; the same weather picks the matching photo.
4. **Playback**: what is playing right now, with its cover.
5. **Photos** in the background, here a weather photo. Alternatives: black or a dashboard view.

## Set it up

![Area Screensaver in HA Panel](../images/wiki/saver-setup.jpg)

1. **HA Panel** in the HA sidebar › pick the display › area **Screensaver**.
2. Switch on **Screensaver**.
3. Pick the **Background**: **Black**, **Photos** or **Dashboard view**. When it starts and how bright it is: **Screen**.
4. **Preview › View** lets the display build the screensaver invisibly and send a picture. Nothing is saved.

![Card Contents in the Screensaver area](../images/wiki/saver-content.jpg)

What it shows is set in the card **Contents**: tap **Edit** on a row for **Clock**, **Weather**, **Info**, **Playback**, **Events & to-dos**.

## Typical setups

| I want … | Setting |
|---|---|
| the weather outside as a picture | *Photos* › Photos › **Weather**, *Moving weather* on |
| calm video loops like a TV screensaver | Photos › **Ambient** (free Pixabay key) |
| nature or city photos | Photos › **Subject** (free Pixabay key) |
| my own photos (HA media, Immich, Google Photos) | Photos › **Own** › media folders |
| cameras while idle | Photos › **Image entities** (up to 8, rotating or grid) |
| appointments and to-dos | Contents › **Events & to-dos** |
| large cover and controls while music plays | Contents › **Playback** › *Large view* › *“Now playing” view* |
| the screensaver from an automation | `switch.<display>_screensaver` on (held, see [Screen control](Screen.md)) |

On the screensaver: swipe left/right = next/previous photo, up = dashboard, down = screen off, double-tap = pause. Change this under **Tap and swipe in the screensaver**.

## In detail

<!-- help:screensaver -->
<details><summary>Screensaver</summary>
<a id="screensaver"></a>

After the delay, the screensaver replaces the dashboard. *Background*: **Black** (clock and info on black), **Photos** (clock and info on photos) or a dimmed **Dashboard view**. A touch returns to the dashboard.

*Weather* applies to everything in the screensaver: weather info, weather photos and moving weather. *Moving weather* plays the weather behind a pane of glass. *Preview › View* lets the display build the screensaver invisibly and send a picture; *All photos* shows the photos it picks from.

When the screensaver starts, how bright it is and when the screen turns off afterwards: area **Screen**.

</details>
<!-- /help:screensaver -->

<!-- help:photos -->
<details><summary>Photos</summary>
<a id="photos"></a>

![Photos card](../images/wiki/saver-photos.jpg)

Photos come from **one** source:

| Source | Shows |
|---|---|
| Weather | photos matching the current weather (HA Panel photos or Pixabay), optionally with moving weather |
| Subject | Pixabay photos on chosen topics: nature, landscape, mountains, sea, forest, flowers, city, sky |
| Own | HA media folders (also Immich or Google Photos via HA); image URL under *Photos* |
| Image entities | up to 8 `image.` / `camera.` entities, rotating or as a grid |
| Ambient | video loops and/or still images (clouds, sea, forest, mountains, aerial views, starry sky, space, waterfall) |

**Image rotation**: after a time, on a time-of-day change, on a weather change, freely combined. Without a trigger the first photo stays. **Preview › All photos** shows the photos the display picks from, with the reason (weather, time of day, season, subject).

</details>
<!-- /help:photos -->

<!-- help:contents -->
<details><summary>Contents</summary>
<a id="contents"></a>

One row per content with a summary; **Edit** opens its settings: *Clock*, *Weather*, *Info* (information entities), *Playback*, *Events & to-dos*. Media players appear only while they play.

*Live activities* shows timers and running processes in the screensaver too (*Single row*, *Mode icon*). *Mode and user* shows whether the icon from *Users and modes › On the display* appears in the screensaver; it is set there (*Change* opens the tab *Screensaver*: show, position, placement, size, tap). *Position and size › Reset* restores the default. *Burn-in protection* shifts the content every minute (OLED only).

</details>
<!-- /help:contents -->

<!-- help:touch -->
<details><summary>Tap and swipe in the screensaver</summary>
<a id="touch"></a>

*Gestures* (default): swipe left/right = next/previous photo, up = dashboard, down = screen off, double-tap = pause. They now live in the shared gesture list: **Swipe and double tap › Gestures and buttons**. There the screensaver gets every action (also view, entity, script) and swipes with 2 or 3 fingers; “Event only” reports the gesture by its name to the *Gesture* entity.

*Tap on weather*, *Tap on media* and *Tap on live activity* set what a tap on that content does. A tap elsewhere ends the screensaver.

</details>
<!-- /help:touch -->

<details>
<summary>Moving weather behind glass</summary>

![Layers from back to front](../images/wiki/help/glass.svg)

With source *Weather* (also *Ambient*, without refraction) the picture is built in four layers: **photo** (tinted to the weather) › **weather in depth** (rain, snow, lightning, fog, sun, stars) › **pane of glass** with drops, crystals or dust › **clock and infos**.

| | | |
|---|---|---|
| ![Sunny](https://raw.githubusercontent.com/chochb/HA-Panel-Integration/main/docs/images/weather/sunny.webp) Sunny | ![Partly cloudy](https://raw.githubusercontent.com/chochb/HA-Panel-Integration/main/docs/images/weather/partlycloudy.webp) Partly cloudy | ![Cloudy](https://raw.githubusercontent.com/chochb/HA-Panel-Integration/main/docs/images/weather/cloudy.webp) Cloudy |
| ![Rainy](https://raw.githubusercontent.com/chochb/HA-Panel-Integration/main/docs/images/weather/rainy.webp) Rainy | ![Pouring](https://raw.githubusercontent.com/chochb/HA-Panel-Integration/main/docs/images/weather/pouring.webp) Pouring | ![Thunderstorm](https://raw.githubusercontent.com/chochb/HA-Panel-Integration/main/docs/images/weather/lightning-rainy.webp) Thunderstorm |
| ![Snowy](https://raw.githubusercontent.com/chochb/HA-Panel-Integration/main/docs/images/weather/snowy.webp) Snowy | ![Hail](https://raw.githubusercontent.com/chochb/HA-Panel-Integration/main/docs/images/weather/hail.webp) Hail | ![Fog](https://raw.githubusercontent.com/chochb/HA-Panel-Integration/main/docs/images/weather/fog.webp) Fog |
| ![Windy](https://raw.githubusercontent.com/chochb/HA-Panel-Integration/main/docs/images/weather/windy.webp) Windy | ![Clear night](https://raw.githubusercontent.com/chochb/HA-Panel-Integration/main/docs/images/weather/clear-night.webp) Clear night | |

Weak displays (Android 8, e.g. Shelly X2) draw half the particles. Repository photos that already show drops on glass are skipped while the animation runs.

</details>

<details>
<summary>Time of day and own photos</summary>

![Stages of the day](../images/wiki/help/phases.svg)

The day follows the sun in 6 stages: night, dawn, sunrise, day, sunset, dusk. With *On time-of-day change* the photos change with the stage.

**Own photos by time of day**: put them into subfolders (one level) or name files with a stage word, e.g. `Sunrise`, `Day`, `Sunset`, `Night` (German *Morgendämmerung, Sonnenaufgang, Tag, Sonnenuntergang, Abenddämmerung, Nacht* and the other panel languages work too; *Morning* = sunrise, *Evening* = sunset). Missing stages fall back to the coarser one, then to photos without a stage word.

**Season and region** (Pixabay, on by default): no snow in summer, no palm trees in Central Europe; mirrored in the southern hemisphere. **Current picture does not fit** hides a Pixabay photo for good. HA Panel photos are CC0 ([credits](https://github.com/chochb/HA-Panel/blob/main/weather/CREDITS.md)).

**Ambient**: *Content* mixed, videos or still images; *Follow the weather* picks scenes for the current weather and time of day; *Video quality* Automatic = 720p on weak displays, otherwise 1080p. HA downloads the files once (up to 1.5 GB) and serves them itself.

</details>

<details>
<summary>Clock</summary>

| Setting | Options |
|---|---|
| Style | digital, analog, flip clock, wall clock, word clock (German/English), M3 clock, clock-weather, big bold with colour from the photo, minimal stacked |
| Appearance | font (system, light, serif, monospace, condensed, rounded), colour (automatic or fixed), seconds, date |

</details>

<details>
<summary>Weather and weather station</summary>

Contents › **Weather**: the weather entity for photo, animation and forecast. Optionally sensors of your own **weather station**:

| Sensor | Effect |
|---|---|
| Temperature | replaces the service's temperature |
| Humidity | shown next to it |
| Rain | corrects the condition: dry → clouds instead of rain; rain → rain (binary sensor or rain rate like mm/h, not a daily total) |

While a sensor is unavailable, the weather entity applies.

</details>

<details>
<summary>Events & to-dos</summary>

Any number of calendars and to-do lists per display, each entry with symbol, title and time.

The window has five parts: *Calendars and lists* (collapsed, **Change** shows the selection), *Display time* (only the rows that fit the chosen sources), *Per calendar / list* (one row per source, **Change** opens its own values), *Appearance* and *Layout*.

| Setting | Effect |
|---|---|
| Show before / after | how long before the start and after the end an entry shows (default 1 h before) |
| Show until | *End* or *Start* of the event |
| Days ahead | how far ahead events are loaded (default 7) |
| Keep overdue | overdue to-dos stay until done (default on) |
| To-dos without date | off by default |
| Per calendar / list | own values, also **All upcoming** |
| Look | list by day, tiles or timeline |
| On tap | details pop-up (to-dos with **Done**), card, or nothing |

A line in the description overrides the times for one entry: `[show -1d +2h]`, `[show always]` (German: `[anzeige -2t]`, `[anzeige immer]`).

</details>

<details>
<summary>“Now playing” view</summary>

The **Playback** window has three tabs: *Both* (players, content and cover – apply to widget and large view), *Widget* (layout of the small row on the screensaver) and *Large view* (everything below).

While a chosen player plays, the screensaver shows a large cover, title, artist, progress and buttons.

| Setting | Effect |
|---|---|
| Background | *Cover colour* (gradient) or *Screensaver photo* (photo and weather behind glass, *Darken glass*, *Cover gradient*) |
| Clock / weather position | top or bottom, left, centre or right |
| Mode and user | state only; set in *Users and modes › On the display*, tab *Music screensaver* (*Change* opens it): circle in eight positions (not the middle, that is the cover), clock, weather, cover and live badges make room; badge in the badge row; off by default |
| Turn on automatically when playback starts | when playback starts (display on and untouched for 10 s), off by default |
| Triggered by / Only for apps | which players or apps (e.g. Spotify on Apple TV) show it |
| Radio, playlist, album | station, playlist or album at the cover as badge or mini cover; tap opens “Browse media” |

Tapping the cover opens the player; tapping elsewhere ends the screensaver.

</details>

<details>
<summary>Dashboard view as screensaver</summary>

The chosen page stays visible, dimmed.

- **First tap switches** (off by default): a tap on a card acts right away and ends the screensaver. Off: the first tap only ends it.
- **Weather on the glass** (off by default): the moving glass weather over the dimmed page. Costs some performance on weak displays.

</details>

<details>
<summary>Brightness, layout, readability</summary>

- **Screensaver brightness**: 0 = same as dashboard.
- **Layout**: position and size of each content are set in its tile (*Layout*); *Contents* › **Position and size › Reset** restores the default. **Burn-in protection** shifts the content every minute (only for OLED).
- **Readability**: the backdrop behind clock and infos adapts to bright photos.
- **Image rotation › Transition**: crossfade, fade with slow zoom, cut; 200–5000 ms.

</details>
