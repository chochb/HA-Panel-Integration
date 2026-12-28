# Screensaver

When nobody touches the display, it shows a clock, photos or a dashboard page. A touch brings the dashboard back.

![Screensaver: clock, photos, weather behind glass](../images/screens/screensaver.jpg)

## Set it up

![Area Screensaver in HA Panel](../images/wiki/saver-setup.jpg)

1. **HA Panel** in the HA sidebar › pick the display › area **Screensaver**.
2. Switch on **Screensaver**.
3. Set **Time until screensaver** and pick the content: **Clock and infos**, **Photos with clock** or **Dashboard view**.
4. Tap a tile to choose what is shown: **Clock**, **Weather**, **Information entities**, **Playback**, **Events & to-dos**.

**Preview › View screensaver** lets the display build the screensaver invisibly and send a picture. Nothing is saved.

## Typical setups

| I want … | Setting |
|---|---|
| the weather outside as a picture | *Photos with clock* › Photos › **Weather**, *Moving weather* on |
| calm video loops like a TV screensaver | Photos › **Ambient** (free Pixabay key) |
| nature or city photos | Photos › **Subject** (free Pixabay key) |
| my own photos (HA media, Immich, Google Photos) | Photos › **Own** › media folders |
| cameras while idle | Photos › **Image entities** (up to 8, rotating or grid) |
| appointments and to-dos | tile **Events & to-dos** |
| large cover and controls while music plays | tile **Playback** › *“Now playing” view* |
| the screensaver from an automation | `switch.<display>_screensaver` on (held, see [Screen control](Screen.md)) |

On the screensaver: swipe left/right = next/previous photo, up = dashboard, down = screen off, double-tap = pause. Change this under **Gestures in screensaver**.

<!-- help:screensaver -->
<a id="screensaver"></a>

## Screensaver

![Screensaver](../images/wiki/help/timeline.svg)

After *Time until screensaver* without touch, the screensaver replaces the dashboard. When the screen turns off is set under **Screen › Timing**. Information entities show e.g. the next appointment or sensor values; media players appear only while they play. ↑/↓ next to an entity changes the order.

<!-- /help:screensaver -->

<!-- help:photos -->
<a id="photos"></a>

## Photos

![Photos card](../images/wiki/saver-photos.jpg)

Photos come from **one** source:

| Source | Shows |
|---|---|
| Weather | photos matching the current weather (HA Panel photos or Pixabay), optionally with moving weather |
| Subject | Pixabay photos on chosen topics: nature, landscape, mountains, sea, forest, flowers, city, sky |
| Own | HA media folders (also Immich or Google Photos via HA); image URL under *More sources* |
| Image entities | up to 8 `image.` / `camera.` entities, rotating or as a grid |
| Ambient | video loops and/or still images (clouds, sea, forest, mountains, aerial views, starry sky, space, waterfall) |

**Image rotation**: after a time, on a time-of-day change, on a weather change, freely combined. Without a trigger the first photo stays. **Preview › View photos** shows the photos the display picks from, with the reason (weather, time of day, season, subject).

<!-- /help:photos -->

## In detail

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

Tile **Weather**: the weather entity for photo, animation and forecast. Optionally sensors of your own **weather station**:

| Sensor | Effect |
|---|---|
| Temperature | replaces the service's temperature |
| Humidity | shown next to it |
| Rain | corrects the condition: dry → clouds instead of rain; rain → rain (binary sensor or rain rate like mm/h, not a daily total) |

While a sensor is unavailable, the weather entity applies.

</details>

<details>
<summary>Events & to-dos</summary>

Up to 8 calendars and 8 to-do lists per display, each entry with symbol, title and time.

| Setting | Effect |
|---|---|
| Show before / after | how long before the start and after the end an entry shows (default 1 h before) |
| Show until | *End* or *Start* of the event |
| Keep overdue | overdue to-dos stay until done (default on) |
| To-dos without date | off by default |
| Per calendar / list | own values, also **All upcoming** |
| Look | list by day, tiles or timeline |
| On tap | details pop-up (to-dos with **Done**), card, or nothing |

A line in the description overrides the times for one entry: `[show -1d +2h]`, `[show always]` (German: `[anzeige -2t]`, `[anzeige immer]`).

</details>

<details>
<summary>“Now playing” view</summary>

While a chosen player plays, the screensaver shows a large cover, title, artist, progress and buttons.

| Setting | Effect |
|---|---|
| Background | *Cover colour* (gradient) or *Screensaver photo* (photo and weather behind glass, *Darken glass*, *Cover gradient*) |
| Clock / weather position | top or bottom, left, centre or right |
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
- **Layout**: position and size of each content are set in its tile (*Layout*); card **Layout › Reset** restores the default. **Burn-in protection** shifts the content every minute (only for OLED).
- **Readability**: the backdrop behind clock and infos adapts to bright photos.
- **Image rotation › Transition**: crossfade, fade with slow zoom, cut; 200–5000 ms.

</details>
