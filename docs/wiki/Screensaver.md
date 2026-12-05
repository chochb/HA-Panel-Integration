# Screensaver

Sidebar **HA Panel** › display › **Screensaver** (switch in the card header).

- **Time until screensaver** _n_ seconds without touch. A touch shows the dashboard.
- With **Turn off automatically** (card *Screen*) the screen goes off *Time until off* after the screensaver started.
- **Screensaver now**: switch `switch.<display>_screensaver` for automations; turned on by HA it is held (no
  auto-off). See [Screen control](Screen.md).

## Content

| Mode | Shows |
|---|---|
| Clock | digital or analog clock with date, weather and info entities (calendar, to-dos, sensor values, now playing). From 1.2.0 like the clock card: **Date in the clock** (weekday, day, month, year; analog inside the dial, digital below the time), all dial styles; *Background* on an analog clock is a round disc behind the dial |
| Photos | photos with clock from **one source** (see below) |
| Dashboard page | one view of the assigned dashboard |

Tapping the weather or the media block opens the matching more-info dialog.

## Photo sources

*Since integration 0.63.0 / app 2.30.* The **Photos** card starts with the source; only its options are shown.

| Source | Shows | Options |
|---|---|---|
| Weather | photos matching the current weather (needs a weather entity, card *Screensaver* › Weather) | photo source HA-Panel or Pixabay (+ motif), **Moving weather** (rain, snow, lightning, fog, stars over the photo), **Forecast image** (from 1.2.0, off by default: a day photo for today's/tomorrow's forecast in rotation) |
| Theme | Pixabay photos on one or more topics, independent of the weather: nature, landscape, mountains, sea, forest, flowers, city, sky | topics (multi-select); needs a free Pixabay API key |
| Own | HA media folders (also Immich or Google Photos via HA); image URL under *Advanced* | folders |
| Image entities | up to 8 `image.` / `camera.` entities | rotating or grid, refresh interval (new camera still), fill or show whole |

The weather images follow the **time of day** by sun elevation (dawn, day, dusk, night): photos for dawn, dusk and
night, day photos tinted at twilight. HA-Panel photos are CC0 / public domain and are loaded from the
[app repository](https://github.com/chochb/HA-Panel/tree/main/weather)
([credits](https://github.com/chochb/HA-Panel/blob/main/weather/CREDITS.md)). Pixabay photos are searched and served
by Home Assistant (the key never leaves HA); **Doesn't fit** hides the current Pixabay photo for good.

**Time of day in 6 steps** (from 1.1.0b4 / app 2.32b4) by sun elevation: night (below −6°), dawn twilight (−6…0°,
rising), sunrise (0…8°), day, sunset (8…0°, setting), dusk twilight (0…−6°).

**Own photos by time of day** (from 1.1.0b2 / app 2.32b2): with the trigger *On time-of-day change*, the
screensaver shows only photos whose subfolder or file name contains a time-of-day word, e.g. a media folder
`Screensaver` with subfolders `Dawn`, `Sunrise`, `Day`, `Sunset`, `Dusk`, `Night` (German *Morgendämmerung,
Sonnenaufgang, Tag, Sonnenuntergang, Abenddämmerung, Nacht*; *Morning/Morgen* counts as sunrise, *Evening/Abend* as
sunset; other panel languages too), or file names like `lake_sunset.jpg`. If a step has no photos, the coarser step
(morning/evening) is used, then photos without such a word, then day photos.
Only one subfolder level below an added folder is read. **Test time of day** (Weather, Theme, Own) shows the images of
a chosen time of day for 2 minutes while the screensaver runs.

Changes in 0.63.0: "Random photos (Internet)" (picsum.photos) became **Theme**, the drawn **Animated** weather style
was removed (now photos with moving weather). Existing settings are migrated automatically.

## Photo change and transition

| Setting | Options |
|---|---|
| Photo change | triggers, combine freely: after a time, on a time-of-day change (Weather, Theme, Own: photos then match morning, day, evening or night), on a weather change (Weather); none = first image stays. Image entities: *Change after* plus refresh interval |
| Transition | fade, fade with slow zoom (Ken Burns), cut |
| Transition duration | 200–5000 ms (not for *cut*) |
