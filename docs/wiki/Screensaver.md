# Screensaver

Sidebar **HA Panel** › display › **Screensaver** (switch in the card header).

- **Start after** _n_ seconds without touch. A touch ends it.
- **Turn screen off** _n_ seconds after the screensaver started (optional).
- Select entity `select.<display>_screen_state`: `off` / `saver` / `on` to control it from automations.

## Content

| Mode | Shows |
|---|---|
| Clock | digital or analog clock with date, weather and info entities (calendar, to-dos, sensor values, now playing) |
| Photos | photos with clock; sources: HA media folder (media browser), image URLs, `image.`/`camera.` entities, random photos, weather photos (current weather and the forecast for later / tomorrow, crossfading) |
| Dashboard page | one view of the assigned dashboard |

Tapping the weather or the media block opens the matching more-info dialog.
