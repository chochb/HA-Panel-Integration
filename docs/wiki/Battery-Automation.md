# Battery automation (Android tablets)

*Since app 2.47 / integration 2.4.0 (beta).* Tablets that run around the clock on the charger age their battery
fast. The battery automation keeps the battery between two limits: **charging on at ≤ 20 %, off at ≥ 80 %**
(both adjustable). The card appears for every display that reports a battery (Shelly displays have none).

Settings: sidebar *HA Panel* › display › *Functions* › **Battery automation** (switch on in the card header).

## Control charging via

| Option | How |
|---|---|
| **Automatic** (default) | device if the display can do it, otherwise the outlet |
| **Device** | HA Panel stops and starts **Android's own charging** on the tablet – no extra hardware |
| **Outlet** (optional) | HA switches the plug the power supply is plugged into (`switch`, `input_boolean`, `light`, `fan`) |

The card shows the battery level and whether *charging can be stopped on the device*.

### Device: requirements

Android has **no public API** to stop charging. HA Panel uses a kernel charging switch under
`/sys/class/power_supply` (e.g. `battery/charging_enabled`, `battery/input_suspend`, `battery/store_mode`), the
same switches tools like *Advanced Charging Controller* use. Writing them needs **root** on almost all devices
(HA Panel asks via `su`). Without root the card shows *no (no root)* – use an outlet, or the charge limit some
manufacturers build in (e.g. Samsung *Protect battery* 85 %, Pixel *Charging optimization* 80 %).

Safety on the device: below **10 %** the app always turns charging back on, even if Home Assistant is
unreachable. Turning the automation off (or switching to *Outlet*) turns charging back on.

### Outlet: safety

If the display stays disconnected for *after* minutes (default 10; battery empty?), the outlet is turned on.

## Entities

The battery level and charging state are available as sensors of the display (`sensor.<display>_battery`,
`binary_sensor.<display>_charging`) for your own automations.
