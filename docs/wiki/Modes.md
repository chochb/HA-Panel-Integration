# Modes

A mode is a **set of settings** you switch with one tap, like Focus on iOS: *Do not disturb* mutes notifications and the touch sound and pauses voice, *Sleep* makes the display dark and quiet. A mode only stores what **differs from Standard**; switching back to Standard restores everything.

Presets: **Do not disturb**, **Focus** and **Sleep**. You can change them, delete them and add your own. Name, icon, colour and schedule are shared by all displays; **what a mode changes and the switching are per display**.

## Edit a mode

![Page title with the mode pill](../images/wiki/modes-pills.png)

1. Open **HA Panel** in the sidebar and pick a display.
2. Open the section **Modes** and tap a mode in the list, or **＋ New mode**. The **mode pill** next to the page title (icon and name, *Standard* at first) does the same from any section.
3. All areas now show **that mode's settings**. A banner at the top names the mode.
4. Change a value: it applies **only in this mode** (● marks a difference, ↺ goes back to Standard).
5. Tap **Done** in the banner (or pick *Standard*) to leave the mode.

Picking a mode in the pill does **not** switch it on; it only shows its settings.

![Settings of the Sleep mode](../images/wiki/modes-layer.jpg)

| Row shows | Meaning |
|---|---|
| ● and ↺ | this mode sets its own value |
| *as Standard* | the mode leaves this setting alone |
| *all modes* | no mode can change this setting; a change here applies everywhere |

**Overview** holds the mode's name, icon, colour, schedule, *Delete mode* and a list of all its differences. Every difference applies only to the selected display. To transfer a mode to other displays use the copy button in the banner (one mode) or in the *Modes* card (several modes). New displays start with the mode's presets.

<a id="more"></a>

Mode settings without a row of their own in that area (e.g. *Notifications muted*, or the screensaver settings while the screensaver is off in Standard) are in the card **More settings of this mode**.

## What a mode can change

| Area | Settings |
|---|---|
| Screen | brightness, auto brightness, auto-off and delay, wake on touch/proximity, start page |
| Screensaver | on/off, content, delay, dimming, photo interval, weather effects |
| Notifications | action, mute, live badges, live badges in the screensaver |
| Sound and voice | touch sound, voice assistant, wake word, wake-word tone, voice paused, timer end sound |
| Appearance | light/dark, theme, title bar, dashboard |
| Presence | what the screen does when someone comes or goes |

> [!NOTE]
> **Voice paused** instead of *Voice assistant off*: the display does not listen for the wake word, plays no sound and shows no glow. Satellite, assistants and ESPHome device stay in place, so resuming starts no setup. Announcements and timers keep working. *Do not disturb* and *Sleep* use this automatically from integration 3.2.4 (app 3.4.4).

> [!NOTE]
> **Timers ring in every mode**, like an alarm clock: from integration 3.2.8 (app 3.4.7) a timer that ends also sounds, wakes the display and shows its message while notifications are muted (*Do not disturb*, *Sleep*), as long as the display has a *Timer end sound*. To keep a mode quiet, set **Timer end sound** to *Off* in that mode (area *Timers & live activities*, card *Timer*). If the sound is *Off* for the display, nothing changes: a muted display stays silent.

Buttons and gestures are the same in every mode.

## Switch a mode

- **Overview › Now**: select *Mode*, optionally *For a while* (1, 3 or 8 hours, then back to Standard).
- **On the display**: Settings › Screen › Mode, or a button or gesture set to *Mode*.
- **Entity**: select *Mode* of the display, e.g. in a dashboard.
- **Automation**: action `hapanel.set_mode` (displays or areas, optional duration or end time).
- **Schedule**: give the mode a schedule helper (Settings › Devices & services › Helpers › Schedule) and pick the displays. A block starting switches the mode on, its end switches back to Standard.

```yaml
action: hapanel.set_mode
data:
  area_id: bedroom
  mode: Sleep          # name or id of the mode, "Standard" switches back
  duration: "08:00:00" # optional; or until: "2026-12-14 07:00:00"
```

> [!TIP]
> Under **Live badges › In the screensaver** you can show the active mode's icon on the left of the screensaver's badge bar (*Mode icon*, off by default).
