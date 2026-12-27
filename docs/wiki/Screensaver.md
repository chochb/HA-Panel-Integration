# Screensaver

When nobody touches the display, it shows a clock, photos, moving weather or a dashboard page instead.

![Screen states](../images/wiki/screen-states.svg)

## Set it up

1. Open **HA Panel** in the sidebar, pick the display, section **Screen**, and switch on **Screensaver**.
2. Set **Time until screensaver** (seconds without touch).
3. Choose the content: **Clock**, **Photos** or **Dashboard page**.
4. With *Photos*: pick the source (*Weather*, *Theme*, *Own*, *Image entities*) and how often photos change.

> [!TIP]
> On the screensaver: swipe left/right for the next/previous photo, up to close, down to turn the screen off, double-tap to pause.

## Typical setups

| If … | then … |
|---|---|
| you want the weather outside as a picture | *Photos* › source **Weather**, **Moving weather** on |
| you want upcoming appointments and to-dos on the screensaver | card *Screensaver* › **Events & to-dos**: calendars, to-do lists, display time |
| you have your own weather station | card *Screensaver* › Weather › **Weather station**: temperature, humidity, rain sensor |
| you like nature or city photos | source **Theme** (free Pixabay key) |
| you have your own photos in HA, Immich or Google Photos | source **Own** › media folders |
| you want cameras while idle | source **Image entities** (up to 8, rotating or grid) |
| photos should fit the time of day | photo change **On time-of-day change** (own photos: folders like `Sunset`, `Night`) |
| an automation should show the screensaver | `switch.<display>_screensaver` on (held, no auto-off; see [Screen control](Screen.md)) |
| text is hard to read on a bright photo | the backdrop behind clock and infos adjusts by itself (*Photos › Readability*) |

<!-- help:screensaver -->
<a id="screensaver"></a>

## Screensaver

![Screensaver](../images/wiki/help/timeline.svg)

After the idle delay, the screensaver replaces the dashboard with a clock, photos or a dashboard view. Touch returns to the dashboard.

Screen › Timing controls when the screensaver starts and when the screen turns off. Info entities show items such as the next appointment, pending tasks or sensor readings; media players appear only during playback. Use ↑/↓ next to an entity to change the order in which they appear.

**Occasion animations** (app 3.4.7+, integration 3.2.8+): now and then a short, funny animation over the clock or photos – a snowman in winter, fireworks on New Year's Eve, the Easter bunny, pumpkins and bats for Halloween, Santa Claus in Advent and at Christmas, confetti at carnival, cake and confetti on birthdays with “Happy birthday, Anna!”. Birthdays come from the calendars you pick: events with “Birthday” (or “Geburtstag”) in the title. Priority: birthday, then holiday, then season. *Interval* sets the minutes between two animations; they rest at night (except the New Year's Eve fireworks) and in the modes *Do not disturb* and *Sleep*. *Test animation* plays one right away while the screensaver runs. The animations come from LottieFiles (Lottie Simple License) and are delivered by the integration, not by the app. *Also over the dashboard* plays them now and then over the dashboard page as well, while the screensaver is off (own interval, default 60 minutes): only characters in a corner or across the screen, no full-screen effects, and taps go through to the dashboard. While a weather animation runs in the screensaver, full-screen effects are skipped too.

<!-- /help:screensaver -->

<!-- help:photos -->
<a id="photos"></a>

## Photos

![Photos](../images/wiki/help/phases.svg)

![Photos](../images/wiki/help/glass.svg)

Photos come from one source: free weather photos (HA Panel or Pixabay), your own folders from HA media, or image and camera entities.

Moving weather (source Weather) builds the picture in four layers: the photo at the back, the weather in depth in front of it, then a clear pane of glass with drops, streaks or dust, and the clock and infos in front. The photo is tinted to match the weather. Preview: Photos › Preview › View photos; *View on display* there has the display draw it with the chosen weather.

Change photos by time, on time-of-day and on weather change, in any combination. Time of day follows the sun in 6 stages. Assign your own photos by subfolder or file name: morgendaemmerung, sonnenaufgang (or morgen), tag, sonnenuntergang (or abend), abenddaemmerung, nacht. If a stage is missing, the next coarser one is used, then photos without such a word.

**Ambient** (app 3.4.6+, integration 3.2.6+): calm video loops in the style of a TV screensaver – clouds, sea, forest, mountains, aerial views, waterfalls, starry sky, space – and/or still images on the same topics (*Content*: mixed, videos, still images). With *Follow the weather* it first picks scenes for the current weather and time of day. Needs a free Pixabay API key; HA downloads the files once, stores up to 1.5 GB and serves them itself, the display buffers them too. *Video quality* Automatic = 720p on weak displays (Shelly X2, NSPanel, Android 8), otherwise 1080p; *Still images only* plays no videos. Moving weather also runs over videos, without refraction.

<!-- /help:photos -->

<details>
<summary>Content modes</summary>

| Mode | Shows |
|---|---|
| Clock | digital or analog clock with date, weather and info entities (calendar, to-dos, sensor values, now playing); like the clock card: date in the clock, all dial styles, *Background* = disc behind the dial |
| Photos | photos with clock from **one source** |
| Dashboard page | one view of the assigned dashboard |

**First tap switches** (Dashboard page only, off by default): the page stays visible, only dimmed, so a tap on a card acts right away and ends the screensaver at the same time. Off: the first tap only ends the screensaver. A dark screen always just wakes up. Needs app 3.4.6 or newer.

**Weather on the glass** (Dashboard page only, off by default): the moving glass weather of the photo screensaver (drops, snow, fog, hail, lightning, sun, stars) lies over the dimmed page and follows the screensaver's weather entity and the time of day. Taps still reach the page. Costs some performance on weak displays. Needs app 3.4.6 or newer.

Tapping the weather or the media block opens the matching more-info dialog. Live activities and badges can show on the
screensaver ([Notifications](Notifications.md)).

**Now playing** (Media › Appearance): while a chosen media player plays, the screensaver shows a large cover, title, artist, progress and previous/play/next buttons; clock and weather sit at the

*Position of live badges*: top edge (default), bottom edge or below clock and weather; clock, weather and cover make room. *Radio, playlist, album* (under *Content*, only with “Now playing”) shows the station, playlist or album at the cover – as a badge (icon + name) or mini cover (picture of the station or playlist, only when it differs from the track cover; albums always as a badge, app 3.4.5+), at one of six positions, inside or centered on the edge. Tapping opens “Browse media” right there: radio stations, the playing playlist with its tracks or the album. Music Assistant does not pass a track's origin to HA; with the HOMEii Flow Engine HA Panel reads it from the queue, without it a tap opens the list of all playlists (app 3.4.5+).

**Burn-in protection** (*Layout*): shifts the screensaver content by a few pixels every minute against OLED burn-in. Off by default, because on LCD displays it only makes clock and weather jump (app 3.4.5+).
top. *Background*: *Cover colour* (calm gradient from the cover) or *Screensaver photo* (photo and weather animation behind glass, *Darken glass* 0–90 %). *Cover gradient* (with *Screensaver photo*) also lays the colour gradient from the cover over the photo, 0–100 % (0 = off). Tapping the cover or title/artist/album opens the player like *Tap on media*; tapping elsewhere ends the screensaver; a new cover and the gradient fade over smoothly. *Only for apps*: “Now playing” only while one of the chosen apps runs on the player (e.g. Apple TV: Music, Spotify; picked from the player's apps/sources). With *Cover colour*, *Without cover: screensaver photo* shows the photo and weather behind glass when the playback has no cover. *Clock position* and *Weather position*: each top or bottom, left, centre or right (same position = stacked). Optionally it turns on by itself when playback starts (display on and untouched for 10 s); off by default. With several players, *Triggered by* picks which of them show it (the others stay small in the screensaver). Content (title, artist, album, app) and *Show cover* apply here too. *Date* off hides every date, also inside the clock.

**Clock styles** (Clock › Content › Style): digital, analog, flip clock, wall clock, word clock (German or English grid, minutes as dots in the corners), M3 clock, Clock-Weather (weather symbol and condition next to the time, needs a weather entity), big bold with a colour gradient taken from the photo, minimal stacked. Under Appearance: font (system, light, serif, monospace, condensed, rounded) and colour (automatic or fixed).

</details>

<details>
<summary>Local weather station</summary>

Next to the weather entity you can pick sensors of your own weather station, per display: card *Screensaver* › Weather › **Weather station**.

| Sensor | Effect |
|---|---|
| Temperature | shown instead of the weather service's temperature |
| Humidity | shown next to the temperature (only with a sensor) |
| Rain | corrects the condition: reports dry while the service says rain → clouds instead of rain (thunderstorm stays a thunderstorm, sleet becomes snow); reports rain while the service says dry → rain. Applies to the photo, the moving weather and the icon |

The condition, the forecast and the weather photos still come from the weather entity. A rain sensor can be a binary sensor (on = rain) or a sensor with a rain rate such as mm/h (above 0 = rain); a daily rain total is not suitable. While a sensor is unavailable, the weather entity's value applies. Needs app 3.3.5 or later.

</details>

<details>
<summary>Events & to-dos</summary>

Card *Screensaver* › **Events & to-dos** shows appointments from calendars and open items from to-do lists right on the screensaver, each with symbol, title and time. Pick up to 8 calendars and 8 to-do lists per display. Position and size work as for the other contents (*Layout*).

**When an entry shows** (*Display time*):

| Setting | Effect |
|---|---|
| Show before | the entry appears this long before the start (event) or due time (to-do), e.g. 1 day; default 1 h |
| Show after | it stays this long after the end; default off |
| Show until | *End*: until the end of the event plus *Show after*; *Start*: from the start only *Show after* |
| Keep overdue | overdue to-dos stay visible (marked) until done; default on |
| To-dos without date | off by default; then only with `[show always]` |

**Per entry**, a line in the event or to-do description overrides the times: `[show -1d +2h]` (1 day before, 2 hours after), `[show always]`. German works too: `[anzeige -2t]`, `[anzeige immer]`. Units: `d`, `h`, `m` (also `HH:MM`). A to-do with only a date counts as the whole day.

**Per calendar / list** (from 3.2.4, app from 3.4.4): each calendar and to-do list uses the values from *Display time* but can set its own: *Show before* (also **All upcoming**), *Show after*, for calendars *Show until* and *Days ahead*, for to-do lists *Keep overdue* and *To-dos without date*. Example: list “Routines” with *All upcoming*, all other sources 1 h before. *All upcoming* is also available as the general value; events then reach as far as *Days ahead*. An entry's own `[show …]` line still wins.

*Appearance*: *At most* 1–10 entries (overdue first, then by time), *Days ahead* how far events are loaded. With no visible entry the block disappears. The screensaver only redraws when an entry appears or disappears (plus at midnight), not every minute. Needs app 3.4.3 or later.

*Look* (app 3.4.4 or later): **List by day** (default; day heading, time on the left, calendar colour as a bar), **Tiles** (one glass tile per entry with a coloured edge, large time, location below) or **Timeline** (line with dots in the calendar colour and a *now* marker).

*On tap*: **Details** (default) opens a pop-up with time, calendar, location and description; to-dos get **Done** to tick them off. **Card** opens the calendar or to-do list card as a pop-up. **Nothing** only ends the screensaver. Like all pop-ups over the screensaver they close after the set time (default 60 s).

</details>

<details>
<summary>Photo sources and time of day</summary>

The **Photos** card starts with the source; only its options are shown.

| Source | Shows | Options |
|---|---|---|
| Weather | photos matching the current weather (needs a weather entity, card *Screensaver* › Weather) | photo source HA-Panel or Pixabay (+ motif), **Moving weather** (see below) |
| Theme | Pixabay photos on one or more topics, independent of the weather: nature, landscape, mountains, sea, forest, flowers, city, sky | topics (multi-select); needs a free Pixabay API key |
| Own | HA media folders (also Immich or Google Photos via HA); image URL under *More sources* | folders |
| Image entities | up to 8 `image.` / `camera.` entities | rotating or grid, refresh interval (new camera still), fill or show whole |

The weather images follow the **time of day** by sun elevation (dawn, day, dusk, night): photos for dawn, dusk and
night, day photos tinted at twilight. HA-Panel photos are CC0 / public domain and are loaded from the
[app repository](https://github.com/chochb/HA-Panel/tree/main/weather)
([credits](https://github.com/chochb/HA-Panel/blob/main/weather/CREDITS.md)). Pixabay photos are searched and served
by Home Assistant (the key never leaves HA); **Doesn't fit** hides the current Pixabay photo for good. **Season and region** (on by default) keeps Pixabay photos in step with the current season and the climate zone of your HA location: no snow in summer, no palm trees in Central Europe; seasons are mirrored in the southern hemisphere.

**Time of day in 6 steps** by sun elevation: night (below −6°), dawn twilight (−6…0°,
rising), sunrise (0…8°), day, sunset (8…0°, setting), dusk twilight (0…−6°).

**Own photos by time of day**: with the trigger *On time-of-day change*, the
screensaver shows only photos whose subfolder or file name contains a time-of-day word, e.g. a media folder
`Screensaver` with subfolders `Dawn`, `Sunrise`, `Day`, `Sunset`, `Dusk`, `Night` (German *Morgendämmerung,
Sonnenaufgang, Tag, Sonnenuntergang, Abenddämmerung, Nacht*; *Morning/Morgen* counts as sunrise, *Evening/Abend* as
sunset; other panel languages too), or file names like `lake_sunset.jpg`. If a step has no photos, the coarser step
(morning/evening) is used, then photos without such a word, then day photos.
Only one subfolder level below an added folder is read. **Test time of day** (Weather, Theme, Own) shows the images of
a chosen time of day for 2 minutes while the screensaver runs.

</details>

<details>
<summary>Weather behind glass (animations)</summary>

With source *Weather* and **Moving weather** on, the screensaver builds the picture in
four layers, inspired by Apple Weather:

1. **Photo** – tinted per weather (rain darker and desaturated, night bluer).
2. **Weather in depth** – rain, snow, hail, lightning, fog, wind, sun and stars between photo and glass.
3. **Clear pane of glass** – drops, crystals, fog or dust that sit *on* the glass and refract the photo.
4. **Clock and infos** in front.

| Weather | What moves | |
|---|---|---|
| **Sunny** | sun rays, lens flare, dust in the light | ![Sunny: screensaver animation](https://raw.githubusercontent.com/chochb/HA-Panel-Integration/main/docs/images/weather/sunny.webp) |
| **Partly cloudy** | softer rays, drifting cloud shadows, dust | ![Partly cloudy: screensaver animation](https://raw.githubusercontent.com/chochb/HA-Panel-Integration/main/docs/images/weather/partlycloudy.webp) |
| **Cloudy** | drifting cloud shadows, muted photo | ![Cloudy: screensaver animation](https://raw.githubusercontent.com/chochb/HA-Panel-Integration/main/docs/images/weather/cloudy.webp) |
| **Rainy** | fine streaks in three depths; drops on the glass slide, merge and refract the photo | ![Rainy: screensaver animation](https://raw.githubusercontent.com/chochb/HA-Panel-Integration/main/docs/images/weather/rainy.webp) |
| **Pouring** | denser rain with curtains, more and bigger drops | ![Pouring: screensaver animation](https://raw.githubusercontent.com/chochb/HA-Panel-Integration/main/docs/images/weather/pouring.webp) |
| **Thunderstorm** | branching bolt that lights up the scene, rain | ![Thunderstorm: screensaver animation](https://raw.githubusercontent.com/chochb/HA-Panel-Integration/main/docs/images/weather/lightning-rainy.webp) |
| **Snowy** | flakes in three depths, crystals melting on the glass, frost in the corners | ![Snowy: screensaver animation](https://raw.githubusercontent.com/chochb/HA-Panel-Integration/main/docs/images/weather/snowy.webp) |
| **Hail** | hailstones bouncing off the glass | ![Hail: screensaver animation](https://raw.githubusercontent.com/chochb/HA-Panel-Integration/main/docs/images/weather/hail.webp) |
| **Fog** | fogged-up glass, runnels wipe clear tracks | ![Fog: screensaver animation](https://raw.githubusercontent.com/chochb/HA-Panel-Integration/main/docs/images/weather/fog.webp) |
| **Windy** | gusts that swell and ease off, cloud wisps, dust in three depths | ![Windy: screensaver animation](https://raw.githubusercontent.com/chochb/HA-Panel-Integration/main/docs/images/weather/windy.webp) |
| **Clear night** | twinkling stars only in dark parts of the photo, shooting stars | ![Clear night: screensaver animation](https://raw.githubusercontent.com/chochb/HA-Panel-Integration/main/docs/images/weather/clear-night.webp) |

Recorded in the emulator (Shelly Wall Display XL profile) with the HA-Panel photos. Android 8 devices (X2) draw half the particles at 20 fps. **Screensaver › Preview › View screensaver** (from app 3.3.8) has the display build the screensaver invisibly with its own settings and send an image; content, photo source, weather and time of day can be switched just for the preview, nothing is saved. If the screensaver is running, it stays as it is; the preview is built invisibly next to it, so the choices apply then too (from app 3.3.8). **Photos › Preview** shows, per display and with its settings, the photos the screensaver picks from, each with its tags coloured by reason (weather, time of day, season, region, subject), plus the animation for the chosen weather; unsuitable Pixabay photos can be removed right there. The display does not need to be running. **Try it › Test time of day** shows any time of day for 2 minutes while the screensaver runs. Repository photos that already show drops on glass are skipped while the animation is on.

</details>

<details>
<summary>Photo change and transition</summary>

| Setting | Options |
|---|---|
| Photo change | triggers, combine freely: after a time, on a time-of-day change (Weather, Theme, Own: photos then match morning, day, evening or night), on a weather change (Weather); none = first image stays. Image entities: *Change after* plus refresh interval |
| Transition | fade, fade with slow zoom (Ken Burns), cut |
| Transition duration | 200–5000 ms (not for *cut*) |

</details>
