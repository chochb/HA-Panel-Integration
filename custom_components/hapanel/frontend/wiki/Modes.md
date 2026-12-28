# Modes

A mode is a **set of settings** you switch with one tap, like Focus on iOS: *Do not disturb* mutes notifications and the touch sound and pauses voice, *Sleep* makes the display dark and quiet. A mode only stores what **differs from Standard**; switching back to Standard restores everything.

![Page title with the mode pill](../images/wiki/modes-pills.jpg)

## Set it up

![Area Modes in HA Panel](../images/wiki/modes-setup.jpg)

1. **HA Panel** › display › area **Modes**.
2. **Active mode**: switch a mode on now (more ways below).
3. **Modes**: tap a mode or **＋ New mode** to edit it. All areas now show that mode's settings; a value you change applies **only in this mode** (● marks a difference, ↺ goes back to Standard). **Done** in the banner leaves.
4. Optional: give the mode a **schedule** (its Overview) so it switches by itself.

The **mode pill** next to the page title opens a mode's settings from any area; it does not switch the mode on.

Name, icon, colour and schedule are shared by all displays; what a mode changes and the switching are per display. The copy button in the banner transfers a mode to other displays.

## Typical setups

| I want … | Setting |
|---|---|
| dark and quiet at night | *Sleep* with a schedule, e.g. 22:00–07:00 |
| no banners during a film | *Do not disturb* for 3 hours (*Overview › Current › For a while*) |
| the bedroom display dark when I go to bed | automation with `hapanel.set_mode` (example below) |
| a timer to stay silent in *Sleep* | in *Sleep*: **Rings on** *Nowhere* (card *Timer · Ringing*) |
| the active mode visible in the screensaver | *Timers & live activities* › *In the screensaver* › **Mode icon** |

## Switch a mode

- **Overview › Current**: *Mode*, optionally *For a while* (1, 3 or 8 hours, then back to Standard).
- **On the display**: settings page › Screen › Mode, or a button or gesture set to *Mode*.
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

## In detail

<a id="more"></a>
<details>
<summary>What the rows show, “More settings of this mode”</summary>

![Settings of the Sleep mode](../images/wiki/modes-layer.jpg)

| Row shows | Meaning |
|---|---|
| ● and ↺ | this mode sets its own value |
| *Standard: …* without ● | the mode can change this setting, but uses the Standard value shown |
| nothing below the name | no mode can change this setting; a change here applies everywhere |

The mode's **Overview** holds name, icon, colour, schedule, *Delete mode* and a list of all its differences. Mode settings without a row of their own in an area (e.g. *Notifications muted*, or screensaver settings while the screensaver is off in Standard) are in the card **More settings of this mode**.

</details>

<details>
<summary>What a mode can change</summary>

| Area | Settings |
|---|---|
| Screen | brightness, auto brightness, auto-off and delay, wake on touch/proximity, home view |
| Screensaver | on/off, content, delay, dimming, photo interval, weather effects |
| Notifications | action, mute, live badges, live badges in the screensaver |
| Sound and voice | touch sound, voice assistant, wake word, wake-word tone, tone after speaking, voice paused, rings on, ringtone, ring duration, ring volume (timers) |
| Appearance | light/dark, theme, title bar, dashboard |
| Presence | what the screen does when someone comes or goes |

Buttons and gestures are the same in every mode.

**Voice paused** instead of *Voice assistant off*: the display does not listen, plays no sound and shows no glow, but satellite and ESPHome device stay in place, so resuming needs no setup. Announcements and timers keep working. *Do not disturb* and *Sleep* use it.

**Timers ring in every mode**, like an alarm clock: a timer that ends also sounds and wakes the display while notifications are muted, as set under *Rings on*. By default *Do not disturb* and *Sleep* don't change that. In the card *Timer · Ringing* a mode can set **Rings on** (*Nowhere*: display and speaker silent, the notification still appears; *Display*: the speaker stays silent; *Speaker*; *Both*), **Ringtone**, **Ring duration** and **Ring volume** differently, e.g. *Sleep*: quieter and short. In a mode these rows look as in *Standard*, with ● and ↺. When the mode ends, *Standard* applies again.

</details>
