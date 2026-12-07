# Presence

*Since app 2.47 / integration 2.4.0 (beta).* Each display can know whether someone is in the room. Its main use:
**show live activities and badges only when someone is there.** Automations simply send live activities to all
displays; every display decides itself whether to show them.

Settings: sidebar *HA Panel* › display › *Screen* › **Presence** (switch on in the card header).

| Setting | Meaning |
|---|---|
| Sensors | any number of entities: presence/motion/occupancy `binary_sensor`, `person`, `device_tracker`, `input_boolean`, `switch`, `zone` or a numeric `sensor` (> 0). Someone is there when one of them is `on` / `home` / `occupied` / `detected` / above 0 |
| Area | all presence, occupancy and motion sensors of this area count as well |
| Live activities and badges only when present | on (default): without presence, live activities keep running invisibly (no bar, no badge, not in the screensaver) and appear as soon as someone is there |
| On absence | nothing (default) / screensaver / screen off |
| Absent after | how long nobody must be detected (default 5 min; motion sensors often drop out briefly) |
| On return | nothing (default) / screensaver / dashboard |

Notes

- Until a sensor reports, the display counts as *present* (nothing is hidden).
- Screen actions use the normal [screen control](Screen.md); on displays without backlight control the
  screensaver is ended directly.
