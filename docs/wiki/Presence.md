# Presence

*Since app 2.47 / integration 2.4.0 (beta).* Each display can know whether someone is in the room. Its main use:
**show live activities and badges only when someone is there.** Automations simply send live activities to all
displays; every display decides itself whether to show them.

Settings are split by what they affect (*since integration 2.4.0b4*):

| Where (sidebar *HA Panel* › display) | Setting | Meaning |
|---|---|---|
| *System* › **Presence** | on/off | switch on in the card header |
| | Sensors | Home Assistant's own target picker, like triggers and conditions in automations: search by name, device, area or entity ID in any order. Pick entities (presence/motion/occupancy `binary_sensor`, `person`, `device_tracker`, `input_boolean`, `switch`, `zone`), devices, areas, floors or labels. Devices, areas, floors and labels count with their presence, occupancy and motion sensors (and people, trackers, input_booleans placed there); use **Exclude target** to take single sensors (or a whole device or area) out again. Someone is there when one of them is `on` / `home` / `occupied` / `detected` / above 0 |
| | Absent after | how long nobody must be detected (default 5 min; motion sensors often drop out briefly) |
| *Functions* › **Live badges** | Live activities and badges only when present | on (default): without presence, live activities keep running invisibly (no bar, no badge, not in the screensaver) and appear as soon as someone is there |
| *Screen* › **Presence** | On absence | nothing (default) / screensaver / screen off |
| | On return | nothing (default) / screensaver / dashboard |

Notes

- Until a sensor reports, the display counts as *present* (nothing is hidden).
- Screen actions use the normal [screen control](Screen.md); on displays without backlight control the
  screensaver is ended directly.
