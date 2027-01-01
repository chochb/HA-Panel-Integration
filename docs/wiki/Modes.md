# Modes

A mode is a **set of settings** you switch with one tap, like Focus on iOS: *Do not disturb* mutes notifications and the touch sound and pauses voice, *Sleep* makes the display dark and quiet. A mode only stores what **differs from Standard**; switching back to Standard restores everything.

![Mode and user on the display](../images/wiki/a/a-modes.webp)

1. The circle shows the mode (coloured ring with a small symbol) and the user (picture in the middle), here in the screensaver as a field of the layout.
2. Tapping it opens *Mode and user*: pick a mode or a user right there.

## Set it up

![Area Users and modes in HA Panel](../images/wiki/modes-setup.jpg)

1. **HA Panel** › display › **Users and modes** (under *Features*), cards *Current*, *Modes* and *Switch*. *Current* is also in *Overview*.
2. **Current**: change the active mode right away, optionally *Back to Standard* in 1, 3 or 8 hours (more ways below).
3. **Modes**: **Edit** on a mode, or **＋ New mode**. Its window shows *General* (name, icon, colour), *Switch on automatically* (schedule) and *Different from Standard*: everything the mode sets differently on this display (↺ = as Standard). Settings are grouped by area; each group shows *x of y differ from Standard* and folds open. Tick a setting to add it to the mode, untick it to remove it.
4. Optional: **Edit in the areas** shows all areas with this mode's values; a value you change applies **only in this mode** (● marks a difference). **Done** in the bar leaves.

The **switch icon** in the header (left of the wiki book) takes you there from any area: pick a mode or user to see and change its values. It does not switch anything on.

Name, icon, colour and schedule are shared by all displays; what a mode changes and the switching are per display. The copy button in the mode's window transfers it to other displays.

## Typical setups

| I want … | Setting |
|---|---|
| dark and quiet at night | *Sleep* with a schedule, e.g. 22:00–07:00 |
| no banners during a film | *Do not disturb* for 3 hours (*Overview › Current › Back to Standard*) |
| the bedroom display dark when I go to bed | automation with `hapanel.set_mode` (example below) |
| a timer to stay silent in *Sleep* | in *Sleep*: **Rings on** *Nowhere* (card *Timer · Ringing*) |
| the active mode visible in the screensaver | *Screensaver* › *Contents* › *Live activities* › **Mode icon** |

## In detail

<details><summary>Switch a mode</summary>
<a id="switch"></a>

- **Users and modes › Current** (also *Overview*): *Active mode*, optionally *Back to Standard* in 1, 3 or 8 hours.
- **On the display**: settings page › Users and modes, or a button or gesture set to *Mode*.
- **Entity**: select *Mode* of the display, e.g. in a dashboard.
- **Schedule**: a schedule helper on the mode; a block starting switches the mode on, its end back to Standard.
- **Automation**:

```yaml
action: hapanel.set_mode
data:
  area_id: bedroom
  mode: Sleep          # name or id of the mode, "Standard" switches back
  duration: "08:00:00" # optional; or until: "2026-12-14 07:00:00"
```

</details>

<details><summary>Users</summary>
<a id="users"></a>

A **user** is a layer above *Default* like a mode, but for a person: own dashboard, theme, screensaver photos, playback, calendars and to-do lists in the screensaver, voice pipeline and sounds. **Precedence: Default < User < Mode**, so a mode wins (e.g. *Sleep* stays dark). **No user** is the default: then the display's own settings apply. If you want a guest, create it as a user of its own.

![Cards User, On the display and Switch](../images/wiki/users-setup.jpg)

1. **Users and modes** › card **User**: **People from Home Assistant** takes picture and name from the persons, **＋ New user** creates one without a person. **Edit** opens its window like for a mode. *General › Image*: by default the picture of the person from Home Assistant, alternatively **Own** (upload) or just **Icon**. *End the user*: *Never*, *After the screensaver* (the screensaver still shows the user's photos and events, on waking no user is active any more) or *When nobody is there* (needs presence in *Hardware and presence*).
2. **On the display** (card): Tabs **Dashboard**, **Screensaver** and **Music screensaver**, each with *Show*, *Show as* **Circle** (user picture with a ring in the mode colour and a small mode icon) or **Badge** (sits first in the badge row like a live badge, without its own position), *Shows* (*Mode*, *User* or *Both*; the icon only appears when a mode or a user is selected), *Also without mode and user* (always shows it), *Position* (9-field grid; in the music screensaver without the middle, that is the cover), *Placement* (*On the edge*/*In the image*), *Size* and *Tap* (*Choice*: list of modes and users, *Cycle*, *Nothing*). In the screensaver, *In the image* makes the circle a field of the screensaver layout (covers nothing), *On the edge* puts it close to the screen edge and keeps the field free. In the music screensaver (*“Now playing”* view, off by default) clock, weather, cover and live badges make room for the circle. With *Badge*, *Position*, *Placement* and *Size* do not apply. In the screensaver area, the rows *Contents › Mode and user* and *Playback › Large view › Mode and user* only show the state; *Change* opens the matching tab here. **Apply to** copies the open tab's settings to another tab or to *Both*; if the copied position is the middle, the music screensaver keeps its own. Needs app 3.4.10 or newer (older apps use the *Dashboard* tab's *Show as*, *Shows* and *Also without mode and user* everywhere).
3. **Switch** (card with all ways): card *Current* › *User* (also *Overview › Current › Active user*), the display's *User* entity, action `hapanel.set_person` (`person`: name or ID, `none` = no user), on the display via the icon or a key/gesture with **Switch user**.

Switching to a user with **more rights** (settings access) needs the settings PIN.

In a mode or user the areas show all rows as usual; what it cannot change is **locked** (faded, with 🔒 next to the name; its tooltip says *Applies in every mode, change it in Standard.* or *Applies to all users, change it in Standard.*). The card *More settings* lists values the mode or user changes that have no row on the page. In a mode's window only one section is open at a time. In the screensaver, *Clock*, *Playback* and *Events & to-dos* look as in Standard; *Edit* opens the same window with the clock style, players, calendars and lists of the mode or user, everything else in it is locked. If you change a row in *Standard* while a mode or user sets it, the change applies right away and stays as Standard afterwards; a note under the row says what the active mode or user sets.

</details>

<a id="more"></a>
<details>
<summary>What the rows show</summary>

![Settings of the Sleep mode](../images/wiki/modes-layer.jpg)

1. **Bar**: you are editing this mode; **Done** leaves it.
2. **●** and *Default: …*: the mode sets its own value here.
3. **🔒** on an area or row: no mode changes that.

| Row shows | Meaning |
|---|---|
| ● and *Standard: …* | this mode sets its own value; below it the Standard value |
| nothing below the name | no mode can change this setting; a change here applies everywhere |

Mode settings without a row of their own in an area (e.g. *Notifications muted*, or screensaver settings while the screensaver is off in Standard) are set in the mode's window under *Different from Standard* (tick it).

</details>

<details>
<summary>What a mode can change</summary>

| Area | Settings |
|---|---|
| Dashboard and appearance | dashboard, title bar, zoom, theme, light/dark, back button, larger tap area |
| Screen | screensaver after, screen off, wake on touch/proximity/notification, presence, after waking, fixed/auto brightness, brightness, brightness in the screensaver |
| Screensaver | on/off, background, moving weather, photo source, photo interval, dashboard page, clock, player |
| Timer | notification/glow at the end, rings on, ringtone, ring duration, ring volume, only ring when someone is there |
| Live activities and badges | live on/off, show as, only when someone is there, notifications muted |
| Voice assistant | paused, wake word and second wake word, sensitivity, tones, visual cue, speaker output and volume |
| Thermostat | operation (schedule, comfort, eco …), comfort temperature |
| System | settings access |

Buttons and gestures are the same in every mode.

**Voice paused** instead of *Voice assistant off*: the display does not listen, plays no sound and shows no glow, but satellite and ESPHome device stay in place, so resuming needs no setup. Announcements and timers keep working. *Do not disturb* and *Sleep* use it.

**Timers ring in every mode**, like an alarm clock: a timer that ends also sounds and wakes the display while notifications are muted, as set under *Rings on*. By default *Do not disturb* and *Sleep* don't change that. In the card *Timer · Ringing* a mode can set **Rings on** (*Nowhere*: display and speaker silent, the notification still appears; *Display*: the speaker stays silent; *Speaker*; *Both*), **Ringtone**, **Ring duration** and **Ring volume** differently, e.g. *Sleep*: quieter and short. In a mode these rows look as in *Standard*, with ● and ↺. When the mode ends, *Standard* applies again.

</details>
