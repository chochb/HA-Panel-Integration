# Presence

*Since app 2.47 / integration 2.4.0 (beta).* Each display can know whether someone is in the room. Its main use:
**show live activities and badges only when someone is there.** Automations simply send live activities to all
displays; every display decides itself whether to show them.

Settings are split by what they affect (*since integration 2.4.0b4*):

| Where (sidebar *HA Panel* › display) | Setting | Meaning |
|---|---|---|
| *System* › **Presence** | on/off | switch on in the card header |
| | Sensors | Home Assistant's own target picker, like triggers and conditions in automations: search by name, device, area or entity ID in any order. Pick entities (presence/motion/occupancy `binary_sensor`, `person`, `device_tracker`, `input_boolean`, `switch`, `zone`), devices, areas, floors or labels. Devices, areas, floors and labels count with their presence, occupancy and motion sensors (and people placed there; network device trackers and helpers in an area do not count); use **Exclude target** to take single sensors (or a whole device or area) out again. Someone is there when one of them is `on` / `home` / `occupied` / `detected` / above 0 |
| | Absent after | how long nobody must be detected (default 5 min; motion sensors often drop out briefly) |
| *Functions* › **Live badges** | Live activities and badges only when present | on (default): without presence, live activities keep running invisibly (no bar, no badge, not in the screensaver) and appear as soon as someone is there |
| *Screen* › **Presence** | When nobody is there | nothing (default) / screensaver / screen off (after *Absent after*) |
| | When someone is there | nothing (default) / screensaver / dashboard – wakes the screen and keeps it at least there while someone is present (screensaver: never off; dashboard: neither screensaver nor off; app 2.47b4) |

Notes

- Until a sensor reports, the display counts as *present* (nothing is hidden).
- Screen actions use the normal [screen control](Screen.md); on displays without backlight control the
  screensaver is ended directly.
