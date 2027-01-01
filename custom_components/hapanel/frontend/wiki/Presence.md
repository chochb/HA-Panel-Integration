# Presence

A display can know whether someone is in the room, and then show **live activities and badges only when someone is there**.

![Presence flow](../images/wiki/presence-flow.svg)

## Set it up

![Area Presence in HA Panel](../images/wiki/presence-setup.jpg)

1. **HA Panel** › display › area **Hardware and presence**, card *Presence*: switch it on.
2. Under **Sensors**, pick presence or motion sensors, persons, devices or a whole area.
3. Set **Away after** (default 5 min; motion sensors often drop out briefly).
4. Optional: under **Screen › Wake and keep awake**, choose what the screen does when someone comes or goes.

> [!TIP]
> Automations can simply send live activities to **all** displays. Every display decides itself whether to show them.

## Typical setups

| When … | then … |
|---|---|
| nobody is in the room | live activities keep running invisibly |
| someone enters | they appear at once (bar, badge, screensaver) |
| nobody for *Away after* | screensaver or screen off (*When nobody is there*) |
| someone is there | the screen stays on (*When someone is there*: screensaver or dashboard) |

## In detail

<!-- help:sensors -->
<details><summary>Presence</summary>
<a id="sensors"></a>

![Presence](../images/wiki/help/presence.svg)

Someone is present as soon as one of the selected sensors triggers: motion, presence or occupancy sensor (on) or a person (home). Areas, floors, devices and labels count with all matching sensors; single ones can be excluded.

Nobody present means: all sensors off for longer than “Away after”. Motion sensors often drop out briefly, hence the delay.

What happens then is listed under *What presence controls* in the same card: screen, live activities and badges, timer announcements, screensaver. **Change** opens the area where it is set.

</details>
<!-- /help:sensors -->

<details>
<summary>All settings</summary>

| Where (sidebar *HA Panel* › display) | Setting | Meaning |
|---|---|---|
| **Presence** | on/off | switch in the card header |
| | Sensors | Home Assistant's own target picker: entities (presence/motion/occupancy `binary_sensor`, `person`, `device_tracker`, `input_boolean`, `switch`, `zone`), devices, areas, floors or labels. Devices, areas, floors and labels count with their presence, occupancy and motion sensors (and people placed there; network device trackers and helpers in an area do not count). **Exclude target** takes single sensors out again. Someone is there when one of them is `on` / `home` / `occupied` / `detected` / above 0 |
| | Away after | how long nobody must be detected (default 5 min) |
| **Live activities and badges** | Live activities and badges only when present | on (default): without presence, live activities keep running invisibly and appear as soon as someone is there |
| *Screen* › **Wake and keep awake** | When nobody is there | nothing (default) / screensaver / screen off (after *Away after*) |
| | When someone is there | nothing (default) / screensaver / dashboard: wakes the screen and keeps it there while someone is present |

</details>

<details>
<summary>Rules</summary>

- Until a sensor reports, the display counts as *present* (nothing is hidden).
- Turning the screen on by hand (touch, HA) lifts the presence lock until the screen goes off again.
- Screen actions use the normal [screen control](Screen.md); on displays without backlight control the screensaver is ended directly.

</details>
