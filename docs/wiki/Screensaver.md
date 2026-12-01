# Screensaver

Sidebar **HA Panel** › display › **Screensaver** (switch in the card header).

- **Time until screensaver** _n_ seconds without touch. A touch shows the dashboard.
- With **Turn off automatically** (card *Screen*) the screen goes off *Time until off* after the screensaver started.
- **Screensaver now**: switch `switch.<display>_screensaver` for automations; turned on by HA it is held (no
  auto-off). See [Screen control](Screen.md).

## Content

| Mode | Shows |
|---|---|
| Clock | digital or analog clock with date, weather and info entities (calendar, to-dos, sensor values, now playing) |
| Photos | photos with clock; sources: HA media folder (media browser), image URLs, `image.`/`camera.` entities, random photos, weather photos (current weather and the forecast for later / tomorrow, crossfading) |
| Dashboard page | one view of the assigned dashboard |

Tapping the weather or the media block opens the matching more-info dialog.

## Weather images

*Since app 2.27 / integration 0.58.0.* With weather photos as source, choose the **style**:

| Style | Shows |
|---|---|
| Photos | a free photo matching the current weather |
| Photos with moving weather (default) | the photo plus animated rain, snow, lightning, fog or stars |
| Animated | a drawn, animated sky with weather – no photos needed |

The images follow the **time of day** by sun elevation (dawn, day, dusk, night): photos for dawn, dusk and
night, day photos tinted at twilight. The sky colours of the animated style come from the
[Nimbus Weather Card](https://github.com/maxfok/nimbus-weather-card) (MIT). The photos are CC0 / public domain
and are loaded from the [app repository](https://github.com/chochb/HA-Panel/tree/main/weather)
([credits](https://github.com/chochb/HA-Panel/blob/main/weather/CREDITS.md)); Openverse is only a fallback.

## Photo change and transition

| Setting | Options |
|---|---|
| Photo change | after a time (interval), on a change of weather or time of day (weather photos only), no change |
| Transition | fade, fade with slow zoom (Ken Burns), cut |
| Transition duration | 200–5000 ms (not for *cut*) |
